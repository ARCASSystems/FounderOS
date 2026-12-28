"""Read public release sizes and optional main activity. Never applies updates."""
import argparse
from http.client import HTTPException
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com/repos/ARCASSystems/FounderOS/"
VERSION = re.compile(r"\d{1,6}\.\d{1,6}\.\d{1,6}")
FILES = {"windows": "FounderOS-{}-Setup.exe", "mac": "FounderOS-{}.pkg", "zip": "FounderOS-{}.zip"}
DAY = 86400


def size(value):
    if value < 1000:
        return f"{value} B"
    for factor, unit in [(10**9, "GB"), (10**6, "MB"), (1000, "KB")]:
        if value >= factor:
            return f"{value / factor:.2f}".rstrip("0").rstrip(".") + " " + unit


def host_system():
    return {"darwin": "mac", "win32": "windows"}.get(sys.platform, "linux")


def tools(system, selected):
    data = json.loads((ROOT / "scripts/tools.json").read_text(encoding="utf8"))
    total, unknown = 0, []
    for key in sorted(set(selected)):
        value = data.get(f"{key}_{system}_bytes")
        if type(value) is int and value > 0:
            total += value
        else:
            unknown.append(key)
    later = data["words_model_bytes"] if "words" in selected else 0
    message = "Estimated extra download now: " + size(total)
    if unknown:
        message += " plus a variable download for " + ", ".join(unknown)
    if later:
        message += ". First use of captions can add " + size(later)
    return dict(download_bytes=total, unknown=unknown, later_bytes=later, message=message)


def fetch(path):
    req = Request(API + path, headers={"User-Agent": "FounderOS-release-check",
                                       "Accept": "application/vnd.github+json"})
    with urlopen(req, timeout=2) as response:
        data = response.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise ValueError("Unexpected response size.")
    return json.loads(data)


def assets(data):
    if not isinstance(data, dict) or data.get("draft") or data.get("prerelease"):
        raise ValueError("No stable release.")
    tag = data.get("tag_name")
    if not isinstance(tag, str) or not VERSION.fullmatch(tag.removeprefix("v")):
        raise ValueError("Invalid release tag.")
    version = tag.removeprefix("v")
    files = {}
    if not isinstance(data.get("assets"), list):
        raise ValueError("No assets.")
    for item in data["assets"]:
        if not isinstance(item, dict) or item.get("state") != "uploaded":
            continue
        for kind, pattern in FILES.items():
            n = item.get("size")
            if item.get("name") == pattern.format(version) and type(n) is int and n > 0:
                files[kind] = n
    if "zip" not in files:
        raise ValueError("Incomplete release.")
    return version, files


def check(root=ROOT, read=fetch):
    version, files = assets(read("releases/latest"))
    try:
        local = (root / "VERSION").read_text(encoding="utf-8-sig").strip()
    except (OSError, UnicodeError):
        local = ""
    status, prior = "unknown", {}
    if VERSION.fullmatch(local):
        current = tuple(map(int, local.split(".")))
        remote = tuple(map(int, version.split(".")))
        status = "current" if current == remote else "ahead" if current > remote else "available"
        if status == "available":
            try:
                previous, sizes = assets(read("releases/tags/v" + local))
                if previous == local:
                    prior = sizes
            except (HTTPException, OSError, ValueError):
                pass
    else:
        local = None
    details, parts = {}, []
    for kind, count in files.items():
        delta = count - prior[kind] if kind in prior else None
        details[kind] = dict(bytes=count, change_bytes=delta)
        part = f"{kind}: {size(count)}"
        if delta is not None:
            part += " (unchanged)" if not delta else f" ({'+' if delta > 0 else '-'}{size(abs(delta))})"
        parts.append(part)
    msg = f"Founder OS {local or 'unknown'} / public {version} ({status}). Release downloads: " + ", ".join(parts)
    if status == "available":
        msg += ". Ask to review the update before installing."
    return dict(local=local, release=version, status=status, files=details, message=msg)


def location(root):
    path = root.resolve() / "state/release-notices.json"
    if path.resolve() != path:
        raise ValueError("Use an unlinked notice file.")
    return path


def write(path, state):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=path.parent, delete=False) as handle:
        json.dump(state, handle)
    try:
        os.replace(handle.name, path)
    finally:
        Path(handle.name).unlink(missing_ok=True)


def configure(root, enabled):
    write(location(root), {"enabled": enabled})


def notice(root=ROOT, read=fetch, now=None):
    """Opt in per installation. One lookup per day and one notice per change."""
    now = int(time.time()) if now is None else now
    try:
        path = location(root)
        if not path.is_file() or path.stat().st_size > 2048:
            return ""
        original = path.read_bytes()
        state = json.loads(original)
        if not isinstance(state, dict) or state.get("enabled") is not True:
            return ""
        last = state.get("checked")
        if type(last) is int and 0 <= now - last < DAY:
            return ""
        state["checked"] = now
        message = ""
        try:
            report = check(root, read)
            if report["status"] == "available" and report["release"] != state.get("release"):
                message = report["message"]
            state["release"] = report["release"]
            main = read("commits/main")
            tip = main.get("sha") if isinstance(main, dict) else None
            if isinstance(tip, str) and re.fullmatch("[a-f0-9]{40}", tip):
                if not message and state.get("main") and state["main"] != tip:
                    message = f"Founder OS main changed ({tip[:7]}). Review the changelog. No installation was started."
                state["main"] = tip
        except (HTTPException, OSError, ValueError):
            pass
        if path.read_bytes() != original:
            return ""
        write(path, state)
        return message
    except (HTTPException, OSError, ValueError, RuntimeError):
        return ""


def review(root, since=None, target=None):
    """Index every recorded release and pack in a local copy, without executing it."""
    def key(value):
        if not VERSION.fullmatch(value):
            raise ValueError("Invalid version.")
        return tuple(int(x) for x in value.split("."))

    lower = key(since) if since else (-1, -1, -1)
    target = target or (root / "VERSION").read_text(encoding="utf-8-sig").strip()
    upper = key(target)
    if upper < lower:
        raise ValueError("Reversed range.")
    versions = {}
    def entry(v):
        return versions.setdefault(v, {"version": v, "changelog_lines": [], "packs": []})

    for number, line in enumerate((root / "CHANGELOG.md").read_text(encoding="utf8").splitlines(), 1):
        match = re.match(r"^## v(\d+\.\d+\.\d+)\b", line)
        if match and lower < key(match[1]) <= upper:
            entry(match[1])["changelog_lines"].append(number)
    for path in sorted((root / "updates").glob("*.md")):
        match = re.fullmatch(r"(\d+\.\d+\.\d+)-[a-zA-Z0-9_.-]+\.md", path.name)
        if match and lower < key(match[1]) <= upper:
            entry(match[1])["packs"].append("updates/" + path.name)
    if upper > lower:
        entry(target)
    return {"after": since, "through": target,
            "releases": [versions[v] for v in sorted(versions, key=key)],
            "also_review": ["CHANGELOG.md", "updates/README.md", "README.md", "docs/install.md",
                            "docs/first-month.md", "docs/updates.md", "skills/index.md", "docs/commands.md",
                            "scripts/tools.json", "templates/rules/approval-gates.md", ".claude/commands/update.md"]}


def rollback_plan(root, stamp):
    """Compare installed bytes to both manifests. Never change files or follow links."""
    root = root.resolve()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", stamp):
        raise ValueError("Invalid update identifier.")
    folder = root / "state/.update-manifests" / stamp
    files = {"AGENTS.md", "GEMINI.md", "README.md", "CHANGELOG.md", "VERSION",
             "Start Founder OS.bat", "Start Founder OS.command", "install.sh", "uninstall.sh",
             ".gitattributes", "LICENSE", "SECURITY.md", "CONTRIBUTING.md", "llms.txt", "CLAUDE.md"}
    trees = {".claude-plugin", ".githooks", "skills", "scripts", "templates", "notion-package",
             "updates", "docs", "assets", "rules"}

    def read_manifest(name):
        path = folder / name
        if path.resolve() != path:
            raise ValueError("Linked manifest.")
        entries = {}
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            digest, _, rel = line.partition("  ")
            parts = rel.split("/")
            if (not re.fullmatch("[0-9a-f]{64}", digest) or rel in entries
                    or any(c in rel for c in "\\:\0") or any(
                        not part or part in {".", ".."} or part.endswith((" ", ".")) for part in parts)):
                raise ValueError("Invalid manifest line.")
            allowed = (rel in files or len(parts) > 1 and parts[0] in trees
                       or rel == ".claude/settings.json"
                       or len(parts) > 2 and parts[0] == ".claude" and parts[1] in {"commands", "hooks", "agents"})
            if not allowed or (root / rel).resolve() != root / rel:
                raise ValueError("Unexpected path in update manifest.")
            entries[rel] = digest
        if not entries:
            raise ValueError("Empty update manifest.")
        return entries

    pre = read_manifest("pre.txt")
    incoming = read_manifest("incoming.txt")
    plan = {"restore": [], "remove": [], "review": []}
    for rel, digest in sorted(incoming.items()):
        path = root / rel
        if rel in {"CLAUDE.md", ".claude/settings.json"} or rel.startswith("rules/"):
            plan["review"].append(rel)
            continue
        if not path.exists() and rel not in pre:
            continue
        live = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
        if live is not None and live == pre.get(rel):
            continue
        if live != digest:
            plan["review"].append(rel)
        else:
            plan["restore" if rel in pre else "remove"].append(rel)
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", nargs="?", default="check",
                        choices=["check", "enable", "disable", "on-open", "tools", "review", "rollback-plan"])
    parser.add_argument("--stamp", help="Identifier under state/.update-manifests")
    parser.add_argument("--since", help="Last installed version for local review")
    parser.add_argument("--target", help="Last version to review, defaults to this copy")
    parser.add_argument("--system", choices=["windows", "mac", "linux"], default=host_system())
    parser.add_argument("--select", nargs="*", choices=["python", "ffmpeg", "words"], default=[])
    args = parser.parse_args()
    try:
        if args.action == "rollback-plan":
            if not args.stamp:
                parser.error("Provide --stamp from the matching update backup.")
            print(json.dumps(rollback_plan(ROOT, args.stamp), indent=2))
        elif args.action == "review":
            print(json.dumps(review(ROOT, args.since, args.target), indent=2))
        elif args.action == "on-open":
            message = notice()
            if message:
                print(message)
        elif args.action in ("enable", "disable"):
            configure(ROOT, args.action == "enable")
            print("Founder OS update notices " + args.action + "d.")
        else:
            result = tools(args.system, args.select) if args.action == "tools" else check()
            print(json.dumps(result, indent=2))
    except (HTTPException, OSError, ValueError, RuntimeError):
        if args.action == "rollback-plan":
            parser.error("Cannot verify both update manifests and paths. Stop before restoring anything.")
        parser.error("Cannot verify release information or settings. Nothing was installed.")


if __name__ == "__main__":
    main()
