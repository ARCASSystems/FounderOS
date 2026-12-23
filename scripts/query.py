#!/usr/bin/env python3
"""Plain-file query helper for Founder OS."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter, defaultdict, deque
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (  # noqa: E402
    ENTRY_DATE_HEADING,
    WIKI_LAYER_EXCLUDED_PARTS,
    normalize_wikilink_target,
    wiki_layer_files,
)

EDGE_TYPES = {"from", "to", "source", "target"}
DEFAULT_FILES = [
    "CLAUDE.md",
    "core/identity.md",
    "context/priorities.md",
    "context/decisions.md",
    "rules/operating-rules.md",
    "brain/patterns.md",
    "brain/flags.md",
    "brain/relations.yaml",
]

# Stop words filtered out of question tokens. Hardcoded so the query layer
# stays stdlib-only. Free-tier accessibility floor: no NLTK, no PyStemmer.
STOP_WORDS = frozenset({
    "a", "an", "the", "of", "to", "in", "on", "for", "with", "by", "at",
    "from", "is", "was", "are", "were", "be", "been", "has", "have", "had",
    "do", "does", "did", "this", "that", "these", "those", "what", "when",
    "where", "why", "how", "who", "my", "your", "our", "their", "can",
    "could", "should",
})

# Light stemming: strip these suffixes in order. The first match wins so
# longer suffixes are tried first (e.g. -tion before -s). Hardcoded; no
# external stemmer.
STEM_SUFFIXES = ("tion", "ing", "es", "ed", "ly", "s")
MIN_STEM_LENGTH = 4

# Substrings that signal a question is about rants. Detection runs on the
# raw query string before tokenization so the suffix stripping in stemming
# does not erase the cue. Case-insensitive.
RANT_TRIGGERS = ("rant", "dump", "avoidance", "vent", "raw")

# Recency bonus: files modified within this window get a score boost so a
# fresh entry can beat an older equivalent.
RECENCY_WINDOW_DAYS = 7
RECENCY_BONUS = 0.5

# Raw captures rank below distilled brain entries but are never invisible.
# The old behavior excluded brain/rants/ from the index unless the question
# contained a rant trigger - which meant the mobile-capture path (catch-up
# files every inbox drop into rants/) wrote to the one folder search skipped.
# A capture the user can only find by knowing a magic word is a silent loss.
RANT_SCORE_PENALTY = 0.5

# Mode caps and per-hit budgets.
INDEX_HIT_CAP = 10
INDEX_CONTEXT_CHARS = 200
TIMELINE_HIT_CAP = 20
TIMELINE_BODY_CHARS = 600
TIMELINE_WINDOW_DAYS = 7


def stem(token: str) -> str:
    """Light suffix-stripping stemmer.

    Strips one common English suffix from the end of a token if the result
    is at least MIN_STEM_LENGTH characters. The first matching suffix wins,
    so STEM_SUFFIXES is ordered longest-first (-tion before -s). Hardcoded;
    no PyStemmer dependency. Stems are returned for both the question side
    and the file side so plurals and gerunds match.
    """
    for suffix in STEM_SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= MIN_STEM_LENGTH:
            return token[: -len(suffix)]
    return token


def _combining_marks_class() -> str:
    """A regex class of every combining mark in the Basic Multilingual Plane.

    Python's \\w covers letters and digits in every script but not combining
    marks, and Hindi and Urdu words are full of them: the vowel signs of
    "हिंदी" are marks, so \\w alone splits the word into single letters."""
    import unicodedata

    ranges: list[tuple[int, int]] = []
    for cp in range(0x300, 0x10000):
        if unicodedata.category(chr(cp)) in ("Mn", "Mc", "Me"):
            if ranges and ranges[-1][1] == cp - 1:
                ranges[-1] = (ranges[-1][0], cp)
            else:
                ranges.append((cp, cp))
    return "".join(
        f"\\u{a:04x}" if a == b else f"\\u{a:04x}-\\u{b:04x}" for a, b in ranges)


_MARKS = _combining_marks_class()
# A token is a letter or digit in ANY script (never _ or - first), then letters,
# digits, marks, _ or -. The old [a-zA-Z0-9] class made Arabic, Hindi and Urdu
# unsearchable: "No searchable tokens in the question".
TOKEN_RE = re.compile(rf"[^\W_](?:[\w\-]|[{_MARKS}])+")
# Arabic short-vowel marks and the tatweel are optional in writing, so a name
# typed without them must match the same name written with them.
_ARABIC_OPTIONAL = re.compile("[ً-ٰٟـ]")


def tokenize(text: str) -> list[str]:
    """Lowercase, strip stop words, light-stem the rest.

    Stop-word filter and stemming run on both the question and the file
    bodies so they stay symmetrical: a stemmed question token must match
    a stemmed file token. Unicode-aware: a word in any script is a token.
    Stdlib-only.
    """
    raw = [_ARABIC_OPTIONAL.sub("", t.lower()) for t in TOKEN_RE.findall(text)]
    return [stem(t) for t in raw if len(t) >= 2 and t not in STOP_WORDS]


def is_rant_query(question: str) -> bool:
    """True when the raw question string mentions any rant trigger.

    Detection runs before tokenization. Substring match, case-insensitive.
    Stemming would strip 'rant' from 'rants' or 'avoidance' to 'avoid', so
    we test the original string.
    """
    lowered = question.lower()
    return any(trigger in lowered for trigger in RANT_TRIGGERS)


GLOSSARY_ROW = re.compile(r"^\|([^|]+)\|([^|]*)\|")


def load_glossary(root: Path) -> list[set[str]]:
    """Alias groups from context/names.md, one set per table row.

    Each row of the People / Companies tables becomes one set holding the
    canonical name plus every listed mishearing, lowercased. The glossary
    already corrects names at capture time; reading it at ASK time closes the
    other half of the loop - a founder who asks about "Janice" must still find
    the facts filed under "Jansi". Header/separator rows and template
    placeholders are skipped. Returns [] when the file is absent.
    """
    text = safe_read(root / "context" / "names.md")
    groups: list[set[str]] = []
    for line in text.splitlines():
        m = GLOSSARY_ROW.match(line.strip())
        if not m:
            continue
        canonical = m.group(1).strip()
        heard = m.group(2).strip()
        if not canonical or canonical.startswith("-") or canonical.lower() == "canonical name":
            continue
        if "{{" in canonical:
            continue
        names = {canonical.lower()}
        for alias in re.split(r"[,;/]", heard):
            alias = alias.strip().lower()
            if alias:
                names.add(alias)
        if names:
            groups.append(names)
    return groups


def expand_tokens_with_glossary(
    question: str, q_tokens: set[str], groups: list[set[str]]
) -> set[str]:
    """Add every alias-group token when the question names any member.

    Matching is on the raw lowercased question (substring on whole names) so
    stemming cannot erase a name before it is compared. Expansion adds the
    tokenized form of every name in the matched group, so a question asking
    by the canonical spelling scores files that hold a mishearing and the
    other way round.
    """
    lowered = question.lower()
    expanded = set(q_tokens)
    for names in groups:
        if any(re.search(rf"\b{re.escape(n)}\b", lowered) for n in names if n):
            for n in names:
                expanded.update(tokenize(n))
    return expanded


def glossary_suggestions(question: str, groups: list[set[str]]) -> list[str]:
    """Near-miss name suggestions for the no-match block, via difflib.

    A misspelled name is the most common silent retrieval failure: the fact
    exists, the spelling differs by one letter, and the user gets nothing.
    stdlib get_close_matches keeps the free-tier floor.
    """
    import difflib

    all_names = sorted({n for g in groups for n in g if n and " " not in n})
    words = [w.lower() for w in re.findall(rf"[^\W\d_](?:[\w'\-]|[{_MARKS}]){{2,}}", question)]
    out: list[str] = []
    for w in words:
        if any(w in g for g in groups):
            continue
        for hit in difflib.get_close_matches(w, all_names, n=1, cutoff=0.8):
            if hit not in out:
                out.append(hit)
    return out[:3]


def safe_read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def all_markdown_files(
    root: Path, include_rants: bool = False, include_archive: bool = False
) -> list[Path]:
    """All in-scope markdown/yaml files under root, used by timeline and full modes.

    Broader than wiki_layer_files: includes top-level files (e.g. CLAUDE.md)
    and .yaml/.yml so timeline output can surface them. Excluded-parts set is
    sourced from _common so this stays in lockstep with the wiki-layer walk.
    include_archive lifts the brain/archive/ exclusion - full and timeline
    modes pass True, because an exact-ID lookup or a date question that cannot
    see archived months reports an honest-looking "not found" that is a lie
    about the user's own data.
    """
    excluded = set(WIKI_LAYER_EXCLUDED_PARTS)
    if include_rants:
        excluded.discard("rants")
    if include_archive:
        excluded.discard("archive")
    out: list[Path] = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() not in {".md", ".yaml", ".yml"}:
            continue
        try:
            parts = set(p.relative_to(root).parts)
        except ValueError:
            continue
        if parts & excluded:
            continue
        out.append(p)
    return sorted(out)


def candidate_files(
    root: Path, include_rants: bool = False, include_archive: bool = False
) -> list[Path]:
    """All in-scope wiki-layer files. Walks every wiki-layer prefix via
    _common.wiki_layer_files so a node the persisted graph references can
    also surface as a query candidate. DEFAULT_FILES are listed first so the
    canonical seeded files lead the index. Falls back to all in-scope
    markdown if neither survives.

    Index mode passes include_rants=True and include_archive=True: raw
    captures and archived months are in scope by default (rants at a score
    penalty, applied by the caller). The parameters remain for callers that
    want the narrow scope.
    """
    specific = [root / p for p in DEFAULT_FILES if (root / p).exists()]
    extra = wiki_layer_files(root, include_rants=include_rants, include_archive=include_archive)
    combined = sorted(set(specific + extra))
    if combined:
        return combined
    return all_markdown_files(root, include_rants=include_rants, include_archive=include_archive)


def heading_or_match(text: str, tokens: set[str]) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("# ")[:140]
    for line in text.splitlines():
        low = line.lower()
        if any(t in low for t in tokens):
            return line.strip()[:140]
    return "Relevant OS node"


def best_match_context(text: str, tokens: set[str]) -> tuple[str | None, str | None]:
    """(context_line, nearest_entry_id) for the line that actually matched.

    The old behavior cited the file's FIRST id and FIRST heading regardless of
    where the match sat - in a 300-line log that presents the newest entry's id
    as the answer to a question matched 200 lines down, and in a doc it can
    cite a worked example from the prose. Instead: score each line by token
    hits, track the most recent entry ID seen at or above it (a structured
    `id:` line or a trailing-paren heading id, not a prose mention), and
    return both for the best-scoring line. Returns (None, None) when no line
    hits, and the caller falls back to the old heading/top-id behavior.
    """
    best_score = 0
    best_line: str | None = None
    best_id: str | None = None
    current_id: str | None = None
    for line in text.splitlines():
        id_line = ID_LINE_PATTERN.match(line)
        if id_line:
            current_id = id_line.group(1)
        elif line.lstrip().startswith("#"):
            trailing = re.search(r"\(\s*(" + ID_PATTERN.pattern + r")\s*\)\s*$", line)
            if trailing:
                current_id = trailing.group(1)
        lowered = line.lower()
        score = sum(1 for t in tokens if t in lowered)
        if score > best_score:
            best_score = score
            best_line = line.strip()[:140]
            best_id = current_id
    return best_line, best_id


def first_heading(text: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("# ").strip()[:140]
    return ""


ID_PATTERN = re.compile(r"\b(log|pattern|flag|parked|need|know)-\d{4}-\d{2}-\d{2}-\d{3}\b")
ID_LINE_PATTERN = re.compile(r"^\s*id:\s*((?:log|pattern|flag|parked|need|know)-\d{4}-\d{2}-\d{2}-\d{3})\s*$")
ID_DATE_PATTERN = re.compile(r"-(\d{4})-(\d{2})-(\d{2})-\d{3}$")
DECAY_LINE_PATTERN = re.compile(
    r"^\s*(?:-\s+)?(?:decay[ _]after:|\*\*decay[ _]after(?:\*\*:|:\*\*))\s*(\S+)",
    re.IGNORECASE,
)
DECAY_ANCHORS = (
    re.compile(r"^\s*-?\s*First observed:\s*(\d{4}-\d{2}-\d{2})", re.IGNORECASE),
    re.compile(r"^\s*-?\s*Date parked:\s*(\d{4}-\d{2}-\d{2})", re.IGNORECASE),
    re.compile(r"^#{1,6}\s+.*?(\d{4}-\d{2}-\d{2})"),
)
FRONTMATTER_DATE_PATTERN = re.compile(r"^\s*(updated|date):\s*(\S+)", re.IGNORECASE)


def top_entry_id(text: str) -> str | None:
    """Return the ID of the first (top-most) entry in the file.

    For brain files using the newest-at-top convention this is the most
    recent entry's ID. Scans for an `id: <id>` frontmatter line first, then
    falls back to a trailing parenthetical ID on a heading or list line.
    Returns None if no ID convention match is present.
    """
    for line in text.splitlines():
        match = ID_LINE_PATTERN.match(line)
        if match:
            return match.group(1)
    match = ID_PATTERN.search(text)
    if match:
        return match.group(0)
    return None


def parse_date_str(value: str) -> date | None:
    """Parse a YYYY-MM-DD string into a date. Returns None if invalid."""
    value = value.strip().strip('"\'')
    try:
        return datetime.strptime(value[:10], "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def date_from_id(entry_id: str) -> date | None:
    """Extract YYYY-MM-DD date from a brain ID like log-2026-05-07-001."""
    match = ID_DATE_PATTERN.search(entry_id)
    if not match:
        return None
    try:
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
    except ValueError:
        return None


def file_date(path: Path, text: str | None = None) -> date | None:
    """Best-effort date for a file: frontmatter updated/date, then mtime."""
    if text is None:
        text = safe_read(path)
    in_fm = False
    fm_seen = 0
    for line in text.splitlines()[:40]:
        stripped = line.strip()
        if stripped == "---":
            fm_seen += 1
            in_fm = fm_seen == 1
            if fm_seen >= 2:
                break
            continue
        if in_fm:
            match = FRONTMATTER_DATE_PATTERN.match(line)
            if match:
                parsed = parse_date_str(match.group(2))
                if parsed:
                    return parsed
    try:
        return date.fromtimestamp(path.stat().st_mtime)
    except OSError:
        return None


def decay_flag(text: str) -> str | None:
    """Return a short decay marker if this text has a decay_after that is past or imminent.

    Give it one entry, or a file's frontmatter, never a whole file of entries:
    it reads the first usable decay line it finds. `hit_decay` does the scoping.
    A line whose value is neither a date nor a number of days, such as the
    format line in a template header, is skipped.
    """
    today = date.today()
    lines = text.splitlines()
    for line in lines:
        match = DECAY_LINE_PATTERN.match(line)
        if not match:
            continue
        value = match.group(1)
        parsed = parse_date_str(value)
        duration = re.fullmatch(r"(\d+)d", value)
        if not parsed and not duration:
            continue
        if duration:
            for pattern in DECAY_ANCHORS:
                for candidate in lines:
                    anchor = pattern.match(candidate)
                    if anchor and (start := parse_date_str(anchor.group(1))):
                        try:
                            parsed = start + timedelta(days=int(duration.group(1)))
                        except (ValueError, OverflowError):
                            return None
                        break
                if parsed:
                    break
        if not parsed:
            return None
        if parsed < today:
            return f"DECAY (past {parsed.isoformat()})"
        if parsed - today <= timedelta(days=7):
            return f"DECAY soon ({parsed.isoformat()})"
        return None
    return None


def frontmatter(text: str) -> str:
    """The YAML block at the very top of a file, or an empty string."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for index, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            return "\n".join(lines[1:index])
    return ""


def entry_block(text: str, context: str | None, entry_id: str | None) -> str | None:
    """The lines of the one entry a search hit points at, or None when that cannot be told.

    By id when the hit carries one. Otherwise from the nearest heading above
    the matched line down to the next heading of the same or a higher level.
    A block that holds more than one usable decay line is several entries, not
    one, and is refused: a label from the wrong entry is worse than none.
    """
    block: str | None = None
    if entry_id:
        block = extract_full_block(text, entry_id)
    if block is None:
        needle = (context or "").strip().lstrip("#").strip()
        if not needle:
            return None
        lines = text.splitlines()
        hit = next((i for i, line in enumerate(lines) if needle in line), None)
        if hit is None:
            return None
        start = hit
        while start > 0 and heading_level(lines[start]) is None:
            start -= 1
        level = heading_level(lines[start])
        if level is None:
            return None
        end = start + 1
        while end < len(lines):
            next_level = heading_level(lines[end])
            if next_level is not None and next_level <= level:
                break
            end += 1
        block = "\n".join(lines[start:end])
    usable = 0
    for line in block.splitlines():
        match = DECAY_LINE_PATTERN.match(line)
        if match and (parse_date_str(match.group(1)) or re.fullmatch(r"(\d+)d", match.group(1))):
            usable += 1
    return block if usable <= 1 else None


def hit_decay(text: str, context: str | None, entry_id: str | None) -> str | None:
    """The decay marker for the one entry a search hit points at.

    A file such as brain/flags.md holds many entries, each with its own date.
    Reading the top of the file gave every hit the first entry's date, so a
    flag opened yesterday could be shown as past its review. This reads a
    file-level decay_after in the frontmatter first, then only the entry the
    hit sits in.
    """
    top = decay_flag(frontmatter(text))
    if top:
        return top
    block = entry_block(text, context, entry_id)
    return decay_flag(block) if block else None


def parse_edges(relations_text: str) -> list[tuple[str, str]]:
    """Parse edges out of brain/relations.yaml.

    Supports three shapes that coexist in the file:
      1. Flat curated entries under `relations:` -- `- source: a` / `target: b`
         or `- from: a` / `to: b`.
      2. The auto-generated `wiki_links:` block written by
         scripts/wiki-build.py, which uses `- source: a` followed by
         `targets:` and a nested list of quoted target strings.
      3. Both, in the same file.

    Stdlib only. No PyYAML dependency.
    """
    edges: list[tuple[str, str]] = []
    pending: dict[str, str] = {}
    current_source: str | None = None
    in_targets_block = False
    # Quoted form is what scripts/wiki-build.py emits and is always a target,
    # even if the inner value happens to start with `source:` or `target:`.
    # Group 1 captures the entire quoted token (including the outer quotes)
    # so the same `unquote` helper used by the flat path can strip and
    # unescape it.
    target_quoted_re = re.compile(r'^\s+-\s+((["\']).*\2)\s*$')
    # Unquoted form -- a hand-written list item in YAML.
    target_unquoted_re = re.compile(r'^\s+-\s+([^"\'\s].*?)\s*$')
    flat_key_re = re.compile(r'^(from|to|source|target):\s')

    def unquote(value: str) -> str:
        """Strip surrounding quotes and reverse the matching escape only.

        scripts/wiki-build.py escapes an inner `"` inside a double-quoted
        YAML value as `\\"`. A hand-written single-quoted value may escape
        an inner `'` as `\\'`. The unescape must be quote-character-aware:
        crossing the two would corrupt literal backslashes in the other
        shape (e.g. `'foo\\"bar'` round-trips as `foo\\"bar`, not `foo"bar`).
        Unquoted values pass through unchanged. Used by both the nested
        `targets:` list handling and the flat `source:` / `target:` /
        `from:` / `to:` handling so the two stay in sync.
        """
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            quote = value[0]
            inner = value[1:-1]
            if quote == '"':
                return inner.replace('\\"', '"')
            return inner.replace("\\'", "'")
        return value

    for raw in relations_text.splitlines():
        # Inside a `targets:` list, each `- "name"` (quoted) or `- name`
        # (unquoted) is one edge target for the most recent source. A
        # `- source:` boundary ends the block. Quoted values are always
        # treated as targets; only unquoted values can signal a record
        # boundary by matching the flat-key pattern.
        if in_targets_block:
            quoted = target_quoted_re.match(raw)
            if quoted:
                target = unquote(quoted.group(1))
                if current_source and target:
                    edges.append((current_source, target))
                continue
            unquoted = target_unquoted_re.match(raw)
            if unquoted:
                candidate = unquoted.group(1).strip()
                if flat_key_re.match(candidate):
                    in_targets_block = False  # fall through to flat handling
                else:
                    if current_source and candidate:
                        edges.append((current_source, candidate))
                    continue
            else:
                in_targets_block = False  # fall through to flat handling

        line = raw.strip()
        if line == 'targets:':
            in_targets_block = True
            continue

        match = re.match(r"(?:-\s+)?(from|to|source|target):\s*(.*)$", line)
        if not match:
            continue
        key, value = match.groups()
        value = unquote(value)

        if key in {"from", "source"}:
            if pending:
                pending = {}
            pending["from"] = value
            current_source = value if key == "source" else None
        elif key in {"to", "target"}:
            pending["to"] = value

        if "from" in pending and "to" in pending:
            edges.append((pending["from"], pending["to"]))
            pending = {}
    return edges


def wikilink_edges(files: Iterable[Path], root: Path) -> list[tuple[str, str]]:
    """Extract [[wikilinks]] and produce (source, target) edges.

    Targets are normalized via _common.normalize_wikilink_target so edges
    agree with the persisted graph in brain/relations.yaml (wiki-build uses
    the same helper).
    """
    edges: list[tuple[str, str]] = []
    pattern = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]+)?(?:\|[^\]]+)?\]\]")
    for path in files:
        text = safe_read(path)
        source = rel(path, root)
        for target in pattern.findall(text):
            normalized = normalize_wikilink_target(target)
            if normalized:
                edges.append((source, normalized))
    return edges


def build_graph(edges: Iterable[tuple[str, str]]) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = defaultdict(set)
    for a, b in edges:
        if not a or not b:
            continue
        graph[a].add(b)
        graph[b].add(a)
    return graph


def score_files(
    files: Iterable[Path],
    root: Path,
    question_tokens: set[str],
    today: date | None = None,
) -> dict[str, tuple[float, str, str | None]]:
    """Score each file against the question tokens.

    Score is the sum of token hits across the file body and node path.
    Files modified within RECENCY_WINDOW_DAYS get a small recency bonus
    (RECENCY_BONUS) added on top, so a recent entry beats an older
    equivalent. The recency bonus only applies when the base text-match
    score is non-zero, so a freshly-touched but irrelevant file does NOT
    surface ahead of a real match. today is injected for testability.
    """
    if today is None:
        today = date.today()
    cutoff = today - timedelta(days=RECENCY_WINDOW_DAYS)
    scores: dict[str, tuple[float, str, str | None]] = {}
    for path in files:
        text = safe_read(path)
        node = rel(path, root)
        words = Counter(tokenize(node + "\n" + text[:12000]))
        score: float = float(sum(words[t] for t in question_tokens))
        context: str | None = None
        entry_id: str | None = None
        if score:
            score += sum(2 for t in question_tokens if t in node.lower())
            try:
                mtime = date.fromtimestamp(path.stat().st_mtime)
            except OSError:
                mtime = None
            if mtime is not None and mtime >= cutoff:
                score += RECENCY_BONUS
            # Cite the entry that matched, not the file's first entry.
            context, entry_id = best_match_context(text[:12000], question_tokens)
        if context is None:
            context = heading_or_match(text, question_tokens)
        if entry_id is None:
            entry_id = top_entry_id(text)
        scores[node] = (score, context, entry_id)
    return scores


def traverse(starts: list[str], graph: dict[str, set[str]], limit: int = 3) -> dict[str, str]:
    paths: dict[str, str] = {}
    queue = deque((s, [s], 0) for s in starts)
    seen = set(starts)
    while queue:
        node, path, depth = queue.popleft()
        paths.setdefault(node, " -> ".join(path))
        if depth >= limit:
            continue
        for nxt in sorted(graph.get(node, [])):
            if nxt in seen:
                continue
            seen.add(nxt)
            queue.append((nxt, path + [nxt], depth + 1))
    return paths


# ---------- Mode: index ----------


def print_no_match(question: str, glossary_groups: list[set[str]] | None = None) -> None:
    """Print the no-positive-match block.

    Honest fallback when the highest-scoring candidate has score 0.
    Returning the top-N graph-popular nodes in that case fakes a result
    that no token actually justifies. The block tells the user what they
    can try next - and when a word in the question is one letter away from
    a name in the glossary, it says so, because a misspelled name is the
    most common silent retrieval failure.
    """
    print(f"QUERY: {question}")
    print("---")
    print(f'No positive match for "{question}".')
    if glossary_groups:
        near = glossary_suggestions(question, glossary_groups)
        if near:
            print(f"Did you mean: {', '.join(near)}?")
    print("Suggestions:")
    print("- Rephrase with a more specific term.")
    print(f'- Run /founder-os:brain-pass "{question}" for a synthesis across the whole brain layer.')


def scoped_files(root: Path, names: list[str]) -> list[Path]:
    """Explicit Markdown sources only. No wider fallback on missing files."""
    result = []
    for name in names:
        relative = Path(name)
        path = root / relative
        if (not name or ":" in name or relative.anchor or ".." in relative.parts
                or path.suffix.lower() != ".md" or path.resolve() != path
                or not path.is_file()):
            raise ValueError("Choose an existing relative Markdown file inside this folder without links.")
        if path not in result:
            result.append(path)
    return result


def run_index_mode(question: str, root: Path, only: list[Path] | None = None) -> int:
    # Preflight ordering: common-case checks run before edge-case checks.
    # Validating the question string is the most-frequent failure path
    # (empty question, punctuation-only, all stop words). Walking the
    # filesystem to gather candidate files is the rare edge case (only
    # fails on a fresh / empty corpus). Running the common path first
    # means the typical fixture pass does not pay for an unnecessary
    # filesystem walk just to discover the question is unsearchable.
    q_tokens = set(tokenize(question))
    if not q_tokens:
        print(
            f"QUERY: {question}\n---\nNo searchable tokens in the question. "
            "Try a question with at least one word or identifier (e.g. 'what blocks the launch?')."
        )
        return 2

    # Names glossary read at ASK time: a question asking by the canonical
    # spelling must find facts filed under a mishearing, and the reverse.
    glossary_groups = [] if only is not None else load_glossary(root)
    q_tokens = expand_tokens_with_glossary(question, q_tokens, glossary_groups)

    files = only if only is not None else candidate_files(root, include_rants=True, include_archive=True)
    if not files:
        print(f"QUERY: {question}\n---\nTop results:\n\nNo markdown files found under {root}.")
        return 1

    file_scores = score_files(files, root, q_tokens)
    if only is not None:
        file_scores = {name: hit for name, hit in file_scores.items() if hit[0] > 0}
        if not file_scores:
            print("No match in the selected files. Scope unchanged.")
            return 0

    # Raw captures stay findable but rank below distilled entries - unless
    # the question is explicitly about rants, which restores full weight.
    if not is_rant_query(question):
        for node in list(file_scores):
            if node.startswith("brain/rants/"):
                score, context, entry_id = file_scores[node]
                file_scores[node] = (score * RANT_SCORE_PENALTY, context, entry_id)

    # Zero-score fallback: if no file has a positive match, surface the
    # honest no-match block instead of returning graph-popular junk. The
    # graph fallback in the previous version returned the top-5 zero-score
    # nodes by edge count, which looks like a result but isn't one.
    if not any(score > 0 for score, _, _ in file_scores.values()):
        print_no_match(question, glossary_groups)
        return 0

    relations_path = root / "brain" / "relations.yaml"
    all_edges = []
    if only is None:
        if relations_path.exists():
            all_edges.extend(parse_edges(safe_read(relations_path)))
        all_edges.extend(wikilink_edges(files, root))
    graph = build_graph(all_edges)

    ranked = sorted(
        file_scores.items(),
        key=lambda item: (item[1][0], len(graph.get(item[0], set())), item[0]),
        reverse=True,
    )
    starts = [node for node, (score, _, _) in ranked if score > 0][:5]
    if not starts:
        starts = [node for node, _ in ranked[:5]]

    paths = traverse(starts, graph, 3)
    combined = []
    for node, (score, context, entry_id) in ranked:
        edge_bonus = len(graph.get(node, set()))
        path = paths.get(node)
        if score == 0 and not path and len(combined) >= 3:
            continue
        combined.append((score + edge_bonus, node, context, path or node, entry_id))

    combined.sort(key=lambda item: (file_scores[item[1]][0] > 0, item[0], item[1]), reverse=True)
    top = combined[:INDEX_HIT_CAP]

    print(f"QUERY: {question}")
    print("---")
    print("Top results:\n")
    for idx, (_, node, context, path, entry_id) in enumerate(top, 1):
        text = safe_read(root / node) if (root / node).exists() else ""
        decay = hit_decay(text, context, entry_id) if text else None
        id_part = f" (id: {entry_id})" if entry_id else ""
        decay_part = f" [{decay}]" if decay else ""
        trimmed_context = context[:INDEX_CONTEXT_CHARS]
        print(f"{idx}. {node}{id_part}{decay_part} - {trimmed_context} - reached via: {path}")
    if top:
        print(f"\nRecommend reading: {top[0][1]}")
    return 0


# ---------- Mode: timeline ----------


def find_anchor_file(anchor: str, root: Path) -> Path | None:
    """Resolve anchor (slug or path) to an actual file under root.

    When the slug matches more than one file (typically `companies/<slug>.md`
    AND `companies/prospects/<slug>.md`), prefer the file that is NOT under
    a `prospects/` subdirectory. Without this, alphabetical-within-directory
    sort makes the result depend on whether the slug sorts before or after
    `prospects/` lexicographically, which breaks the operator-first contract
    for slugs starting with q-z.
    """
    candidate = root / anchor
    if candidate.is_file():
        return candidate
    matches = [p for p in all_markdown_files(root) if rel(p, root) == anchor]
    if matches:
        return matches[0]
    base = anchor.lower()
    stem_matches = [
        p for p in all_markdown_files(root)
        if p.name.lower() == base or p.stem.lower() == base
    ]
    if not stem_matches:
        return None
    non_prospect = [
        p for p in stem_matches
        if "prospects" not in p.relative_to(root).parts
    ]
    return non_prospect[0] if non_prospect else stem_matches[0]


def find_id_in_corpus(entry_id: str, root: Path) -> Path | None:
    """Find the file in the corpus that defines entry_id.

    Structured match against frontmatter `id:` line OR heading trailing-paren -
    not a substring search. A plain prose mention or wikilink containing the
    ID does not count as a definition and is ignored, so cross-references in
    other files cannot cause wrong-file attribution.
    """
    fm_pattern = re.compile(rf"^\s*id:\s*{re.escape(entry_id)}\s*$")
    heading_with_id = re.compile(rf"^#+\s+.*\(\s*{re.escape(entry_id)}\s*\)\s*$")
    for p in all_markdown_files(root, include_archive=True):
        text = safe_read(p)
        if entry_id not in text:
            continue
        for line in text.splitlines():
            if fm_pattern.match(line) or heading_with_id.match(line):
                return p
    return None


def anchor_date(anchor: str, root: Path) -> tuple[date | None, Path | None]:
    """Resolve anchor to a (date, path) pair. Path may be None for ID anchors with no file match."""
    match = ID_PATTERN.search(anchor)
    if match:
        entry_id = match.group(0)
        d = date_from_id(entry_id)
        path = find_id_in_corpus(entry_id, root)
        return d, path
    path = find_anchor_file(anchor, root)
    if not path:
        return None, None
    d = file_date(path)
    return d, path


def dated_entries(text: str) -> list[tuple[date, str, str]]:
    """Per-entry (date, heading, body) list from dated entry headings.

    The file used to be the timeline's atom, dated by frontmatter or mtime -
    which stamped every brain file "today" and made "what happened in March"
    unanswerable. Every entry in every brain channel already carries its date
    in the heading; this parses what is already written. Files with no dated
    headings return [] and the caller falls back to whole-file dating.
    """
    out: list[tuple[date, str, str]] = []
    lines = text.splitlines()
    current: tuple[date, str, list[str]] | None = None
    for line in lines:
        m = ENTRY_DATE_HEADING.match(line)
        if m:
            if current:
                out.append((current[0], current[1], "\n".join(current[2]).strip()))
            d = parse_date_str(m.group(1))
            if d:
                current = (d, line.strip().lstrip("# ")[:140], [])
            else:
                current = None
            continue
        if current:
            current[2].append(line)
    if current:
        out.append((current[0], current[1], "\n".join(current[2]).strip()))
    return out


def run_timeline_mode(anchor: str, root: Path, from_str: str = "", to_str: str = "") -> int:
    # Window: an explicit --from/--to range wins; otherwise +/- 7 days
    # around the anchor. Archive months are in scope - a date question that
    # cannot see them answers from a censored corpus.
    if from_str or to_str:
        window_start = parse_date_str(from_str) if from_str else date(1970, 1, 1)
        window_end = parse_date_str(to_str) if to_str else date.today()
        if window_start is None or window_end is None:
            print("timeline: bad --from/--to date, expected YYYY-MM-DD")
            return 2
        label = f"{window_start.isoformat()} .. {window_end.isoformat()}"
    elif anchor:
        a_date, a_path = anchor_date(anchor, root)
        if a_date is None:
            print(f"timeline: anchor not found or undated: {anchor}")
            return 1
        window_start = a_date - timedelta(days=TIMELINE_WINDOW_DAYS)
        window_end = a_date + timedelta(days=TIMELINE_WINDOW_DAYS)
        anchor_label = rel(a_path, root) if a_path else anchor
        label = f"{anchor_label} ({a_date.isoformat()}) +/- {TIMELINE_WINDOW_DAYS} days"
    else:
        print("Usage: python scripts/query.py --mode timeline --anchor <slug-or-id> | --from <date> [--to <date>]")
        return 2

    entries: list[tuple[date, str, str, str | None, str]] = []
    for path in all_markdown_files(root, include_archive=True):
        text = safe_read(path)
        node = rel(path, root)
        per_entry = dated_entries(text)
        if per_entry:
            # The entry is the atom: each dated block carries its own date,
            # heading, and nearest ID, so the answer is the entry, not
            # "go read a 300-line file".
            for d, heading, body in per_entry:
                if d < window_start or d > window_end:
                    continue
                id_match = ID_PATTERN.search(heading) or ID_PATTERN.search(body)
                entry_id = id_match.group(0) if id_match else None
                if len(body) > TIMELINE_BODY_CHARS:
                    body = body[:TIMELINE_BODY_CHARS].rstrip() + "..."
                entries.append((d, node, heading, entry_id, body))
            continue
        d = file_date(path, text)
        if d is None or d < window_start or d > window_end:
            continue
        heading = first_heading(text) or node
        entry_id = top_entry_id(text)
        body = text.strip()
        if len(body) > TIMELINE_BODY_CHARS:
            body = body[:TIMELINE_BODY_CHARS].rstrip() + "..."
        entries.append((d, node, heading, entry_id, body))

    entries.sort(key=lambda item: (item[0], item[1]))
    entries = entries[:TIMELINE_HIT_CAP]

    print(f"TIMELINE: {label}")
    print("---")
    if not entries:
        print("No entries found in window.")
        return 0
    for d, node, heading, entry_id, body in entries:
        id_part = f" (id: {entry_id})" if entry_id else ""
        print(f"\n{d.isoformat()} - {node}{id_part}")
        print(f"  {heading}")
        for line in body.splitlines()[:6]:
            print(f"  {line}")
    return 0


# ---------- Mode: full ----------


HEADING_PATTERN = re.compile(r"^(#+)\s+")


def heading_level(line: str) -> int | None:
    match = HEADING_PATTERN.match(line)
    if not match:
        return None
    return len(match.group(1))


def extract_full_block(text: str, entry_id: str) -> str | None:
    """Return the body block matching entry_id within text.

    Match modes (structured only - prose-only references are ignored):
      1. Heading line ending with `(<id>)`: return that heading and all
         lines until the next heading at equal-or-shallower depth.
      2. Frontmatter line `id: <id>` between two `---` fences: return from
         the line after the closing `---` up to the first heading (or end
         of file). If the closing `---` is not found, fall back to the
         line after the matched `id:` line.

    A plain ID mention in prose, wikilinks, or comments does NOT match.
    Returns None if no structured match is found; the caller treats that
    as "id <X>: not found".
    """
    lines = text.splitlines()

    # Mode 1: heading with trailing (<id>)
    heading_with_id = re.compile(rf"^(#+)\s+.*\(\s*{re.escape(entry_id)}\s*\)\s*$")
    for i, line in enumerate(lines):
        match = heading_with_id.match(line)
        if not match:
            continue
        level = len(match.group(1))
        out = [line]
        for j in range(i + 1, len(lines)):
            nxt_level = heading_level(lines[j])
            if nxt_level is not None and nxt_level <= level:
                break
            out.append(lines[j])
        return "\n".join(out).rstrip() + "\n"

    # Mode 2: frontmatter id line. Only match if the id: is genuinely inside a
    # frontmatter block bounded by `---` fences. A bare `id:` line outside a
    # block (malformed file or inline reference) must not match - otherwise the
    # function returns raw YAML / prose instead of the entry body.
    fm_pattern = re.compile(rf"^\s*id:\s*{re.escape(entry_id)}\s*$")
    for i, line in enumerate(lines):
        if not fm_pattern.match(line):
            continue

        # Verify the id: line is preceded by an opening `---` fence with no
        # heading or closing fence between. Frontmatter must start within the
        # first few lines or after a heading; we only accept the canonical
        # case: file starts with `---`, frontmatter, id line, closing `---`.
        opening_fence_found = False
        for k in range(i - 1, -1, -1):
            stripped = lines[k].strip()
            if stripped == "---":
                opening_fence_found = True
                break
            if heading_level(lines[k]) is not None:
                break
            if stripped == "":
                continue
        if not opening_fence_found:
            continue

        # Require a closing `---` after the id line, before any heading.
        closing_fence_idx = None
        for k in range(i + 1, len(lines)):
            stripped = lines[k].strip()
            if stripped == "---":
                closing_fence_idx = k
                break
            if heading_level(lines[k]) is not None:
                break
        if closing_fence_idx is None:
            continue

        body_start = closing_fence_idx + 1
        out = []
        for j in range(body_start, len(lines)):
            if heading_level(lines[j]) is not None:
                break
            out.append(lines[j])
        return "\n".join(out).rstrip() + "\n"

    return None


def run_full_mode(ids_arg: str, root: Path) -> int:
    if not ids_arg:
        print("Usage: python scripts/query.py --mode full --ids <id1,id2,...>")
        return 2
    ids = [i.strip() for i in ids_arg.split(",") if i.strip()]
    if not ids:
        print("Usage: python scripts/query.py --mode full --ids <id1,id2,...>")
        return 2

    # Archive is in scope: an exact-ID lookup that cannot see archived months
    # returns "not found" for an entry sitting on the user's own disk. Cost is
    # bounded - the substring prefilter skips any file not containing the id.
    files = all_markdown_files(root, include_archive=True)

    print(f"FULL: {', '.join(ids)}")
    print("---")
    for entry_id in ids:
        found = False
        for path in files:
            text = safe_read(path)
            if entry_id not in text:
                continue
            block = extract_full_block(text, entry_id)
            if block is None:
                continue
            node = rel(path, root)
            print(f"\n=== {entry_id} ({node}) ===")
            print(block.rstrip())
            found = True
            break
        if not found:
            print(f"\nid {entry_id}: not found")
    return 0


# ---------- main ----------


def _force_utf8_streams() -> None:
    """Print UTF-8 whatever the console's codepage. A Windows pipe is cp1252 by
    default, and one Arabic name or arrow in a matched line raised
    UnicodeEncodeError mid-answer, so a founder whose notes are not plain
    English got a traceback instead of a result."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main() -> int:
    _force_utf8_streams()
    parser = argparse.ArgumentParser(description="Query Founder OS markdown graph")
    parser.add_argument("question", nargs="*", help="Question to query (index mode)")
    parser.add_argument("--only", action="append", help="Search only this approved Markdown file. Repeat for more files.")
    parser.add_argument("--question-file", type=Path, help="Question from a UTF-8 text file")
    parser.add_argument("--root", default=".", help="Founder OS root")
    parser.add_argument(
        "--mode",
        choices=("index", "timeline", "full"),
        default="index",
        help="Output mode (default: index)",
    )
    parser.add_argument("--anchor", default="", help="Anchor slug or ID for timeline mode")
    parser.add_argument("--ids", default="", help="Comma-separated IDs for full mode")
    parser.add_argument("--from", dest="from_date", default="",
                        help="Timeline window start YYYY-MM-DD (alternative to --anchor)")
    parser.add_argument("--to", dest="to_date", default="",
                        help="Timeline window end YYYY-MM-DD (defaults to today)")
    args = parser.parse_args()

    root = Path(args.root).resolve()

    selected = None
    if args.only:
        if args.mode != "index":
            parser.error("Selected files require index mode.")
        try:
            selected = scoped_files(root, args.only)
        except (ValueError, OSError, RuntimeError) as exc:
            parser.error(str(exc))

    if args.question_file is not None:
        if args.mode != "index" or args.question:
            parser.error("Use a question file alone in index mode.")
        try:
            args.question = [args.question_file.read_text(encoding="utf-8-sig")]
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
    if args.mode == "timeline":
        return run_timeline_mode(args.anchor, root, args.from_date, args.to_date)
    if args.mode == "full":
        return run_full_mode(args.ids, root)

    # index mode (default)
    question = " ".join(args.question).strip()
    if not question:
        print("Usage: python scripts/query.py <question>")
        return 2
    return run_index_mode(question, root, selected)


if __name__ == "__main__":
    raise SystemExit(main())
