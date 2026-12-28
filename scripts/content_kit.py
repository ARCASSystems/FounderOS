#!/usr/bin/env python3
"""content_kit.py - from one recording of you talking to captioned clips, on your own laptop.

The problem it exists for: a founder records ten minutes on a phone and then
nothing happens, because the next step is an editing app, a subscription, or a
person to pay. Everything between "I recorded it" and "I can post it" is a cut,
a caption and a volume level, and a laptop can do all three for free.

What it does, one step per command. Each step writes plain files you can open.

    python scripts/content_kit.py system --write        what this machine can do
    python scripts/content_kit.py probe talk.mp4        size, length, sound, HDR
    python scripts/content_kit.py transcribe talk.mp4   every word with its time
    python scripts/content_kit.py lines WORDS.json      numbered lines to choose from
    python scripts/content_kit.py cut PLAN.json         the clips, captioned and levelled
    python scripts/content_kit.py check CLIP.mp4        measured faults, pass or fail
    python scripts/content_kit.py sheet CLIP.mp4        twelve frames on one picture

Three levels, decided by `system` from what is installed, never assumed:

    0 words            no ffmpeg. Scripts, captions as text and shot lists only.
    1 cut              ffmpeg. Trim, join, reshape, level the sound, run the checks.
    2 cut and caption  ffmpeg and faster-whisper. Words with times, so the cut
                       follows what you said and the captions are burned in.

Invariants:
  - Standard library only. ffmpeg and faster-whisper are found, never bundled,
    and a missing one is reported with the one command that brings it. That
    command runs scripts/get_tools.py, and this kit uses what it fetched.
  - Nothing is sent anywhere. The single network event is faster-whisper
    downloading its speech model the first time `transcribe` runs.
  - The source recording is never changed. Every output goes under the folder
    the plan sits in.
  - Only words that are in the transcript can be kept, so a clip cannot say
    something the founder did not say.
  - `check` measures. It cannot watch or listen. It prints what it did not
    judge, and a pass is not a claim that the clip is good.
"""

from __future__ import annotations

import argparse
import ctypes
import importlib.metadata
import importlib.util
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

try:
    import get_tools  # sits beside this file
except ImportError:   # an older install, or this file copied out on its own
    get_tools = None

KIT_VERSION = 1

# Sound and picture targets. One place, so the cut and the check agree.
LOUD_I = -16.0          # integrated loudness, LUFS
LOUD_TP = -1.5          # true peak ceiling, dBTP
LOUD_LRA = 11.0
PAD_IN = 0.08           # seconds kept before the first word of a piece
PAD_OUT = 0.15          # seconds kept after its last word
MAX_PAUSE = 0.6         # a silence longer than this inside a kept line is cut
TAIL_SILENCE = 0.6      # silence given to the transcriber after the file ends
LINE_GAP = 0.7          # a pause this long starts a new line
SHAPES = {"9x16": (1080, 1920), "16x9": (1920, 1080), "1x1": (1080, 1080), "4x5": (1080, 1350)}
HDR_TRANSFERS = {"arib-std-b67", "smpte2084"}
SENTENCE_END = (".", "?", "!")


class KitError(Exception):
    """A fault the founder can act on. The message is the whole explanation."""


def say(text: str = "") -> None:
    print(text, flush=True)


def run(cmd: list[str], cwd: Path | None = None, timeout: int | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout)


# ---------------------------------------------------------------------------
# system: what this machine can do


def _ram_gb() -> float | None:
    try:
        system = platform.system()
        if system == "Windows":
            class MemoryStatus(ctypes.Structure):
                _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                            ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
            status = MemoryStatus()
            status.dwLength = ctypes.sizeof(MemoryStatus)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
            return round(status.ullTotalPhys / 1024 ** 3, 1)
        if system == "Darwin":
            out = run(["sysctl", "-n", "hw.memsize"], timeout=10).stdout.strip()
            return round(int(out) / 1024 ** 3, 1)
        for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("MemTotal:"):
                return round(int(line.split()[1]) / 1024 ** 2, 1)
    except Exception:
        return None
    return None


def _ffmpeg_names(flag: str) -> set[str]:
    """The names ffmpeg lists under -filters or -encoders. Empty when ffmpeg is missing."""
    exe = shutil.which("ffmpeg")
    if not exe:
        return set()
    try:
        out = run([exe, "-hide_banner", flag], timeout=30).stdout
    except Exception:
        return set()
    names = set()
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and not line.startswith(("Filters", "Encoders", " -")) and "=" not in parts[0]:
            names.add(parts[1])
    return names


def _gpu() -> dict:
    if platform.system() == "Darwin" and platform.machine() == "arm64":
        return {"kind": "apple", "name": "Apple silicon"}
    exe = shutil.which("nvidia-smi")
    if exe:
        try:
            out = run([exe, "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"], timeout=15)
            first = out.stdout.strip().splitlines()[0]
            name, memory = [part.strip() for part in first.split(",")[:2]]
            return {"kind": "nvidia", "name": name, "memory_gb": round(int(memory) / 1024, 1)}
        except Exception:
            pass
    return {"kind": "none", "name": ""}


def _install_steps(missing: str) -> list[str]:
    if get_tools:
        return get_tools.how("ffmpeg" if missing == "ffmpeg" else "words")
    system = platform.system()
    if missing == "ffmpeg":
        if system == "Windows":
            return ["winget install Gyan.FFmpeg", "then close this app fully and open it again"]
        if system == "Darwin":
            return ["brew install ffmpeg", "this needs Homebrew, from brew.sh"]
        return ["sudo apt install ffmpeg", "or your system's own package tool"]
    return [f"{Path(sys.executable).name} -m pip install faster-whisper"]


def system_facts(root: Path) -> dict:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    version = ""
    if ffmpeg:
        try:
            first = run([ffmpeg, "-version"], timeout=20).stdout.splitlines()[0]
            match = re.search(r"ffmpeg version (\S+)", first)
            version = match.group(1) if match else first
        except Exception:
            version = ""
    filters = _ffmpeg_names("-filters")
    encoders = _ffmpeg_names("-encoders")
    whisper = importlib.util.find_spec("faster_whisper") is not None
    whisper_version = ""
    if whisper:
        try:
            whisper_version = importlib.metadata.version("faster-whisper")
        except Exception:
            whisper_version = ""
    try:
        free_gb = round(shutil.disk_usage(root).free / 1024 ** 3, 1)
    except Exception:
        free_gb = None

    can_cut = bool(ffmpeg and ffprobe and "libx264" in encoders)
    burn = "subtitles" in filters
    if not can_cut:
        level, name = 0, "words"
    elif not whisper:
        level, name = 1, "cut"
    else:
        level, name = 2, "cut and caption"

    notes: list[str] = []
    steps: list[dict] = []
    if not (ffmpeg and ffprobe):
        steps.append({"gets_you": "level 1, cut", "install": "ffmpeg", "how": _install_steps("ffmpeg")})
    elif "libx264" not in encoders:
        notes.append("This ffmpeg has no libx264 encoder, so it cannot write the mp4 the phones play. "
                     "Install a full build.")
        steps.append({"gets_you": "level 1, cut", "install": "ffmpeg (full build)", "how": _install_steps("ffmpeg")})
    if not whisper:
        steps.append({"gets_you": "level 2, cut and caption", "install": "faster-whisper",
                      "how": _install_steps("faster-whisper")})
    if can_cut and whisper and not burn:
        notes.append("This ffmpeg cannot draw captions onto the picture (no subtitles filter). "
                     "Clips still come out, with the captions beside them as an .srt file.")
    if can_cut and not ({"libplacebo", "zscale"} & filters):
        notes.append("This ffmpeg cannot convert HDR video. If your phone records in HDR, turn HDR off "
                     "before you record, or the colours will look flat.")
    if free_gb is not None and free_gb < 5:
        notes.append(f"Only {free_gb} GB is free on this disk. Video files are large. Clear space first.")
    gpu = _gpu()
    if level == 2 and gpu["kind"] != "nvidia":
        notes.append("Words are read on the processor here. It works on any laptop and takes longer "
                     "on a long recording.")

    return {
        "kit_version": KIT_VERSION,
        "checked": time.strftime("%Y-%m-%d %H:%M"),
        "os": platform.system(), "os_version": platform.release(), "machine": platform.machine(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(), "ram_gb": _ram_gb(), "disk_free_gb": free_gb,
        "ffmpeg": {"found": bool(ffmpeg), "version": version, "ffprobe": bool(ffprobe),
                   "libx264": "libx264" in encoders, "burn_captions": burn,
                   "hdr_convert": sorted({"libplacebo", "zscale"} & filters)},
        "transcriber": {"found": whisper, "name": "faster-whisper", "version": whisper_version},
        "gpu": gpu,
        "level": level, "level_name": name,
        "notes": notes, "next_steps": steps,
    }


def cmd_system(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    facts = system_facts(root)
    if args.write:
        state = root / "state"
        state.mkdir(parents=True, exist_ok=True)
        (state / "content-kit.json").write_text(json.dumps(facts, indent=2) + "\n", encoding="utf-8")
    if args.json:
        say(json.dumps(facts, indent=2))
        return 0
    say(f"Level {facts['level']}: {facts['level_name']}")
    say(f"  machine      {facts['os']} {facts['os_version']}, {facts['cpu_count']} cores, "
        f"{facts['ram_gb']} GB memory, {facts['disk_free_gb']} GB free")
    ff = facts["ffmpeg"]
    say(f"  ffmpeg       {'yes, ' + ff['version'] if ff['found'] else 'not found'}")
    tr = facts["transcriber"]
    say(f"  transcriber  {'yes, faster-whisper ' + tr['version'] if tr['found'] else 'not found'}")
    say(f"  graphics     {facts['gpu']['name'] or 'none found (not needed)'}")
    for note in facts["notes"]:
        say(f"  note         {note}")
    for step in facts["next_steps"]:
        say(f"  to reach {step['gets_you']}: {step['how'][0]}")
        for extra in step["how"][1:]:
            say(f"      {extra}")
    if args.write:
        say("  saved        state/content-kit.json")
    return 0


# ---------------------------------------------------------------------------
# probe


def need(tool: str) -> str:
    exe = shutil.which(tool)
    if not exe:
        raise KitError(f"{tool} is not installed on this machine. Run "
                       f"`python scripts/content_kit.py system` to see the one command that installs it.")
    return exe


def probe(path: Path) -> dict:
    if not path.is_file():
        raise KitError(f"No file at {path}")
    out = run([need("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams",
               str(path)], timeout=120)
    try:
        data = json.loads(out.stdout or "{}")
    except json.JSONDecodeError:
        data = {}
    streams = data.get("streams") or []
    video = next((s for s in streams if s.get("codec_type") == "video"
                  and (s.get("disposition") or {}).get("attached_pic", 0) != 1), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not video:
        raise KitError(f"{path.name} has no picture track that ffprobe can read.")
    width, height = int(video.get("width", 0)), int(video.get("height", 0))
    rotation = 0
    for side in video.get("side_data_list") or []:
        if "rotation" in side:
            rotation = int(float(side["rotation"]))
    if not rotation:
        try:
            rotation = int((video.get("tags") or {}).get("rotate", 0))
        except ValueError:
            rotation = 0
    if abs(rotation) % 180 == 90:
        width, height = height, width
    fps = 0.0
    for key in ("avg_frame_rate", "r_frame_rate"):
        try:
            top, bottom = (video.get(key) or "0/1").split("/")
            if float(bottom):
                fps = float(top) / float(bottom)
        except (ValueError, ZeroDivisionError):
            fps = 0.0
        if fps:
            break
    duration = float((data.get("format") or {}).get("duration") or video.get("duration") or 0)
    transfer = video.get("color_transfer") or ""
    return {
        "file": str(path), "duration": round(duration, 3), "width": width, "height": height,
        "fps": round(fps, 3), "video_codec": video.get("codec_name", ""), "pix_fmt": video.get("pix_fmt", ""),
        "transfer": transfer, "hdr": transfer in HDR_TRANSFERS,
        "shape": "tall" if height > width else ("square" if height == width else "wide"),
        "has_audio": audio is not None,
        "audio_codec": (audio or {}).get("codec_name", ""),
        "audio_rate": int((audio or {}).get("sample_rate") or 0),
    }


def cmd_probe(args: argparse.Namespace) -> int:
    facts = probe(Path(args.file))
    if args.json:
        say(json.dumps(facts, indent=2))
        return 0
    say(f"{Path(facts['file']).name}: {facts['duration']} s, {facts['width']}x{facts['height']} "
        f"({facts['shape']}), {facts['fps']} frames a second")
    say(f"  sound  {'yes' if facts['has_audio'] else 'NO SOUND TRACK'}")
    if facts["hdr"]:
        say("  HDR    yes. It is converted to normal colour when a clip is cut.")
    return 0


# ---------------------------------------------------------------------------
# transcribe and lines


def _model_run(wav: Path, model: str, device: str) -> tuple[list, str]:
    from faster_whisper import WhisperModel  # imported here so levels 0 and 1 never need it
    compute = "float16" if device == "cuda" else "int8"
    engine = WhisperModel(model, device=device, compute_type=compute)
    segments, info = engine.transcribe(str(wav), word_timestamps=True, vad_filter=True, beam_size=5)
    words = []
    for segment in segments:
        for word in segment.words or []:
            text = (word.word or "").strip()
            if text:
                words.append((text, float(word.start), float(word.end)))
    return words, getattr(info, "language", "") or ""


def build_lines(words: list[dict]) -> list[dict]:
    lines: list[dict] = []
    first = 0
    for i, word in enumerate(words):
        last_one = i == len(words) - 1
        gap = 0.0 if last_one else words[i + 1]["s"] - word["e"]
        if last_one or word["w"].endswith(SENTENCE_END) or gap > LINE_GAP or i - first >= 29:
            chunk = words[first:i + 1]
            lines.append({"n": len(lines) + 1, "s": chunk[0]["s"], "e": chunk[-1]["e"],
                          "first": first, "last": i, "text": " ".join(w["w"] for w in chunk)})
            first = i + 1
    return lines


def transcribe(source: Path, out: Path, model: str = "small") -> dict:
    if importlib.util.find_spec("faster_whisper") is None:
        raise KitError("The transcriber is not installed, so this machine is at level 1. "
                       f"To get it: {_install_steps('faster-whisper')[0]}")
    facts = probe(source)
    if not facts["has_audio"]:
        raise KitError(f"{source.name} has no sound track, so there are no words to read.")
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = out.parent / "_sound16k.wav"
    made = run([need("ffmpeg"), "-y", "-v", "error", "-i", str(source), "-vn", "-ac", "1", "-ar", "16000",
                "-af", f"apad=pad_dur={TAIL_SILENCE}", str(wav)], timeout=3600)
    if made.returncode != 0 or not wav.is_file():
        raise KitError("ffmpeg could not read the sound of this recording:\n" + made.stderr.strip()[-400:])
    device = "cuda" if _gpu()["kind"] == "nvidia" else "cpu"
    used = device
    try:
        try:
            raw, language = _model_run(wav, model, device)
        except Exception:
            if device == "cpu":
                raise
            used = "cpu"
            raw, language = _model_run(wav, model, "cpu")
    finally:
        try:
            wav.unlink()
        except OSError:
            pass
    length = facts["duration"]
    words = []
    for text, start, end in raw:
        start = max(0.0, min(start, length))
        end = max(start, min(end, length))
        words.append({"i": len(words), "w": text, "s": round(start, 3), "e": round(end, 3)})
    result = {"kit_version": KIT_VERSION, "source": str(source), "duration": length, "language": language,
              "model": model, "read_on": used, "words": words, "lines": build_lines(words)}
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def print_lines(data: dict) -> None:
    for line in data.get("lines", []):
        say(f"{line['n']:>3}  {line['s']:7.2f}-{line['e']:7.2f}  {line['text']}")


def cmd_transcribe(args: argparse.Namespace) -> int:
    source = Path(args.file)
    out = Path(args.out) if args.out else source.with_suffix(".words.json")
    data = transcribe(source, out, args.model)
    say(f"{len(data['words'])} words in {len(data['lines'])} lines, language '{data['language']}', "
        f"read on the {'graphics card' if data['read_on'] == 'cuda' else 'processor'}")
    say(f"saved {out}")
    return 0


def repeats(words: list[dict], size: int = 3, within: float = 20.0) -> list[tuple[float, float, str]]:
    """Where the same few words come twice close together: (first time, second time, the words)."""
    plain = [re.sub(r"[^\w']", "", w["w"].lower()) for w in words]
    seen: dict[tuple[str, ...], int] = {}
    found: list[tuple[float, float, str]] = []
    quiet_until = 0
    for i in range(len(plain) - size + 1):
        run_of = tuple(plain[i:i + size])
        if not all(run_of):
            continue
        before = seen.get(run_of)
        if (before is not None and i >= quiet_until and i - before >= size
                and words[i]["s"] - words[before]["s"] <= within):
            found.append((words[before]["s"], words[i]["s"], " ".join(w["w"] for w in words[i:i + size])))
            quiet_until = i + size
        seen[run_of] = i
    return found


def cmd_lines(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.words).read_text(encoding="utf-8"))
    print_lines(data)
    twice = repeats(data.get("words", []))
    if twice:
        say("")
        say("Said twice close together. Often a restart, sometimes on purpose. Listen to both before choosing.")
        for first, second, text in twice:
            say(f"     {first:7.2f} and {second:7.2f}  {text}")
    return 0


# ---------------------------------------------------------------------------
# the plan: which words are kept, and where each piece starts and ends


def keep_ranges(keep: list, data: dict) -> list[tuple[int, int]]:
    """Each keep item becomes a run of word numbers, first to last, in the order given."""
    words, lines = data["words"], data["lines"]
    ranges: list[tuple[int, int]] = []
    for item in keep:
        if isinstance(item, dict) and "s" in item and "e" in item:
            inside = [w["i"] for w in words if item["s"] <= (w["s"] + w["e"]) / 2 <= item["e"]]
            if not inside:
                raise KitError(f"No words between {item['s']} and {item['e']} seconds.")
            ranges.append((inside[0], inside[-1]))
            continue
        if isinstance(item, dict) and "from_word" in item:
            ranges.append((int(item["from_word"]), int(item["to_word"])))
            continue
        text = str(item).strip()
        match = re.fullmatch(r"(\d+)(?:\s*-\s*(\d+))?", text)
        if not match:
            raise KitError(f"Cannot read the keep item {item!r}. Use a line number such as 4 or a run such as 4-6.")
        a, b = int(match.group(1)), int(match.group(2) or match.group(1))
        if not (1 <= a <= b <= len(lines)):
            raise KitError(f"Lines {text} are not in the transcript, which has lines 1 to {len(lines)}.")
        ranges.append((lines[a - 1]["first"], lines[b - 1]["last"]))
    for a, b in ranges:
        if not (0 <= a <= b < len(words)):
            raise KitError(f"Words {a} to {b} are not in the transcript.")
    return ranges


def pieces_for(ranges: list[tuple[int, int]], data: dict, tighten: bool, max_pause: float) -> list[dict]:
    """Source in and out times for each piece, set on word edges, long pauses cut."""
    words, length = data["words"], data["duration"]
    runs: list[tuple[int, int]] = []
    for a, b in ranges:
        start = a
        for i in range(a, b):
            if tighten and words[i + 1]["s"] - words[i]["e"] > max_pause:
                runs.append((start, i))
                start = i + 1
        runs.append((start, b))
    pieces: list[dict] = []
    for a, b in runs:
        before = (words[a - 1]["e"] + words[a]["s"]) / 2 if a > 0 else 0.0
        after = (words[b]["e"] + words[b + 1]["s"]) / 2 if b + 1 < len(words) else length
        start = max(words[a]["s"] - PAD_IN, before, 0.0)
        end = min(words[b]["e"] + PAD_OUT, after, length)
        if end - start < 0.05:
            continue
        last = pieces[-1] if pieces else None
        if last and last["last"] + 1 == a and start - last["e"] < 0.05:
            last["e"], last["last"] = round(end, 3), b
        else:
            pieces.append({"s": round(start, 3), "e": round(end, 3), "first": a, "last": b})
    if not pieces:
        raise KitError("The plan keeps no words.")
    return pieces


def timed_pieces(keep: list, length: float) -> list[dict]:
    """Level 1, no transcript: the plan gives in and out seconds and they are cut as given."""
    pieces = []
    for item in keep:
        if not (isinstance(item, dict) and "s" in item and "e" in item):
            raise KitError("With no transcript, each keep item is a time range such as {\"s\": 12.0, \"e\": 31.5}.")
        start, end = max(0.0, float(item["s"])), min(float(item["e"]), length)
        if end - start < 0.2:
            raise KitError(f"The range {item['s']} to {item['e']} is outside this recording, which is {length} s long.")
        pieces.append({"s": round(start, 3), "e": round(end, 3), "first": 0, "last": -1})
    if not pieces:
        raise KitError("The plan keeps nothing.")
    return pieces


def fix_word(text: str, fixes: dict) -> str:
    core = text.strip(".,!?;:\"'")
    swap = fixes.get(core.lower())
    return text.replace(core, swap) if swap is not None and core else text


def build_cards(pieces: list[dict], data: dict, max_chars: int, max_words: int, fixes: dict) -> list[dict]:
    """Caption cards on the clip's own clock. A card never crosses a cut."""
    words = data["words"]
    cards: list[dict] = []
    clock = 0.0
    for piece in pieces:
        current: list[dict] = []

        def close() -> None:
            if current:
                cards.append({"words": list(current), "piece_end": piece_end})
                current.clear()

        piece_end = clock + (piece["e"] - piece["s"])
        for i in range(piece["first"], piece["last"] + 1):
            word = words[i]
            text = fix_word(word["w"], fixes)
            if not text:
                continue
            start = clock + max(0.0, word["s"] - piece["s"])
            end = min(clock + (word["e"] - piece["s"]), piece_end)
            length = len(" ".join(w["w"] for w in current)) + len(text) + (1 if current else 0)
            if current and (length > max_chars or len(current) >= max_words):
                close()
            current.append({"w": text, "s": start, "e": max(end, start)})
            if text.endswith(SENTENCE_END + (",",)):
                close()
        close()
        clock = piece_end
    # A last word left alone on a card reads as a stumble. Give it the word before it.
    for index in range(1, len(cards)):
        before, alone = cards[index - 1]["words"], cards[index]["words"]
        if (len(alone) == 1 and len(before) >= 3 and cards[index - 1]["piece_end"] == cards[index]["piece_end"]
                and not before[-1]["w"].endswith(SENTENCE_END + (",",))):
            alone.insert(0, before.pop())
    for card in cards:
        card["s"], card["e"] = card["words"][0]["s"], card["words"][-1]["e"]
        card["text"] = " ".join(w["w"] for w in card.pop("words"))
    for index, card in enumerate(cards):
        nxt = cards[index + 1]["s"] if index + 1 < len(cards) else card["piece_end"]
        limit = min(nxt, card["piece_end"])
        wanted = max(card["e"] + 0.15, card["s"] + 0.3)
        if limit - card["e"] < 0.35:
            wanted = limit
        card["e"] = round(max(card["e"], min(wanted, limit)), 3)
        card["s"] = round(card["s"], 3)
        card.pop("piece_end")
    return cards


def _ass_time(seconds: float) -> str:
    total = max(0, int(round(seconds * 100)))
    return f"{total // 360000}:{total // 6000 % 60:02d}:{total // 100 % 60:02d}.{total % 100:02d}"


def _srt_time(seconds: float) -> str:
    total = max(0, int(round(seconds * 1000)))
    return f"{total // 3600000:02d}:{total // 60000 % 60:02d}:{total // 1000 % 60:02d},{total % 1000:03d}"


def _ass_colour(hex_colour: str, fallback: str) -> str:
    match = re.fullmatch(r"#?([0-9a-fA-F]{6})", (hex_colour or "").strip())
    value = match.group(1) if match else fallback
    return f"&H00{value[4:6]}{value[2:4]}{value[0:2]}".upper()


def write_captions(cards: list[dict], width: int, height: int, look: dict, ass: Path, srt: Path) -> None:
    size = int(look.get("size") or round(min(width, height) * 0.064))
    place = float(look.get("caption_at") or (0.72 if height > width else 0.86))
    margin = max(0, int(round(height * (1 - place))))
    font = (look.get("font") or "Arial").replace(",", " ")
    text_colour = _ass_colour(look.get("text", ""), "FFFFFF")
    edge_colour = _ass_colour(look.get("edge", ""), "000000")
    upper = bool(look.get("caps"))
    head = ("[Script Info]\nScriptType: v4.00+\n"
            f"PlayResX: {width}\nPlayResY: {height}\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n"
            "[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: Cap,{font},{size},{text_colour},&H000000FF,{edge_colour},&H64000000,1,0,0,0,100,100,0,0,"
            f"1,{max(2, size // 16)},0,2,60,60,{margin},1\n\n"
            "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    events, blocks = [], []
    for number, card in enumerate(cards, 1):
        text = card["text"].upper() if upper else card["text"]
        safe = text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ")
        events.append(f"Dialogue: 0,{_ass_time(card['s'])},{_ass_time(card['e'])},Cap,,0,0,0,,{safe}")
        blocks.append(f"{number}\n{_srt_time(card['s'])} --> {_srt_time(card['e'])}\n{text}\n")
    ass.write_text(head + "\n".join(events) + "\n", encoding="utf-8")
    srt.write_text("\n".join(blocks), encoding="utf-8")


# ---------------------------------------------------------------------------
# cut


def _loudnorm_numbers(stderr: str) -> dict | None:
    found = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr, flags=re.S)
    if not found:
        return None
    try:
        numbers = json.loads(found[-1])
    except json.JSONDecodeError:
        return None
    for key in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset"):
        try:
            if not -99 < float(numbers[key]) < 99:
                return None
        except (KeyError, ValueError):
            return None
    return numbers


def measure_loudness(clip: Path, ffmpeg: str) -> dict | None:
    out = run([ffmpeg, "-hide_banner", "-nostdin", "-i", str(clip), "-vn", "-af",
               f"loudnorm=I={LOUD_I}:TP={LOUD_TP}:print_format=json", "-f", "null", "-"], timeout=3600)
    return _loudnorm_numbers(out.stderr)


def settle_loudness(clip: Path, ffmpeg: str) -> str:
    """Measure the finished clip and, when it missed the target, correct the sound alone.

    The first levelling pass is right on a clip of normal length. On a very short one, or speech
    with sharp peaks, it can land a few units low. This turns the sound up by the measured gap,
    holds the peaks under the ceiling, and leaves the picture untouched. Two tries, then it says so.
    """
    ceiling = round(10 ** ((LOUD_TP - 0.5) / 20), 4)
    for _ in range(2):
        numbers = measure_loudness(clip, ffmpeg)
        if not numbers:
            return ""
        gap = LOUD_I - float(numbers["input_i"])
        if abs(gap) <= 0.7 and float(numbers["input_tp"]) <= LOUD_TP + 0.3:
            return ""
        fixed = clip.with_name(clip.stem + ".level.mp4")
        made = run([ffmpeg, "-y", "-hide_banner", "-nostdin", "-v", "error", "-i", str(clip), "-c:v", "copy",
                    "-af", f"volume={gap:.2f}dB,alimiter=limit={ceiling}:level=0:attack=5:release=50,aresample=48000",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(fixed)], timeout=3600)
        if made.returncode != 0 or not fixed.is_file():
            return "The loudness could not be corrected on a second pass."
        fixed.replace(clip)
    numbers = measure_loudness(clip, ffmpeg)
    if numbers and abs(LOUD_I - float(numbers["input_i"])) > 1.5:
        return f"The loudness is {numbers['input_i']} LUFS after two corrections. The target is {LOUD_I}."
    return ""


def _hdr_chain(facts: dict, filters: set[str], ffmpeg: str) -> tuple[str, str]:
    """The filter that turns HDR into normal colour, and a note when none is available."""
    if not facts["hdr"]:
        return "", ""
    tag = f"setparams=color_trc={facts['transfer']}:color_primaries=bt2020:colorspace=bt2020nc"
    if "libplacebo" in filters:
        trial = run([ffmpeg, "-v", "error", "-f", "lavfi", "-i", "color=c=gray:s=64x64:d=0.1",
                     "-vf", "libplacebo=colorspace=bt709", "-frames:v", "1", "-f", "null", "-"], timeout=60)
        if trial.returncode == 0:
            return (tag + ",libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:"
                    "format=yuv420p:tonemapping=spline", "")
    if {"zscale", "tonemap"} <= filters:
        return (tag + ",zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv420p", "")
    return "", ("This recording is HDR and this ffmpeg cannot convert it, so the colours will look flat. "
                "Record with HDR off, or install a full ffmpeg build.")


def _reshape(facts: dict, shape: str, crop_x: float) -> tuple[str, int, int]:
    src_w, src_h = facts["width"], facts["height"]
    if shape in ("source", "", None):
        scale = min(1.0, 1920 / max(src_w, src_h))
        width, height = int(src_w * scale) // 2 * 2, int(src_h * scale) // 2 * 2
        return f"scale={width}:{height}:flags=lanczos,setsar=1", width, height
    if shape not in SHAPES:
        raise KitError(f"Unknown shape {shape!r}. Use one of: source, {', '.join(SHAPES)}.")
    width, height = SHAPES[shape]
    want, have = width / height, src_w / src_h
    crop_x = min(1.0, max(0.0, crop_x))
    if have > want:
        crop = f"crop=trunc(ih*{want:.6f}/2)*2:ih:(iw-ow)*{crop_x:.3f}:0"
    else:
        crop = f"crop=iw:trunc(iw/{want:.6f}/2)*2:0:(ih-oh)*0.5"
    return f"{crop},scale={width}:{height}:flags=lanczos,setsar=1", width, height


def cut_clip(clip: dict, plan: dict, data: dict, source: Path, out_dir: Path, sysfacts: dict) -> dict:
    ffmpeg = need("ffmpeg")
    name = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(clip.get("name") or "clip")).strip("-") or "clip"
    facts = probe(source)
    look = dict(plan.get("look") or {})
    look.update(clip.get("look") or {})
    fixes = {str(k).lower(): str(v) for k, v in (plan.get("fixes") or {}).items()}
    tighten = clip.get("tighten", plan.get("tighten", True)) is not False
    max_pause = float(clip.get("max_pause", plan.get("max_pause", MAX_PAUSE)))
    if data["words"]:
        pieces = pieces_for(keep_ranges(clip.get("keep") or [], data), data, tighten, max_pause)
    else:
        pieces = timed_pieces(clip.get("keep") or [], facts["duration"])
    total =round(sum(p["e"] - p["s"] for p in pieces), 3)

    shape_filter, width, height = _reshape(facts, clip.get("shape", plan.get("shape", "9x16")),
                                           float(clip.get("crop_x", 0.5)))
    tall = height > width
    cards = build_cards(pieces, data, int(look.get("max_chars") or (22 if tall else 38)),
                        int(look.get("max_words") or (4 if tall else 7)), fixes)
    ass, srt = out_dir / f"{name}.ass", out_dir / f"{name}.srt"
    if cards:
        write_captions(cards, width, height, look, ass, srt)

    notes: list[str] = []
    filters = set(sysfacts["ffmpeg"]["hdr_convert"]) | ({"subtitles"} if sysfacts["ffmpeg"]["burn_captions"] else set())
    all_filters = _ffmpeg_names("-filters")
    hdr, hdr_note = _hdr_chain(facts, all_filters, ffmpeg)
    if hdr_note:
        notes.append(hdr_note)
    want_captions = bool(cards) and clip.get("captions", plan.get("captions", True)) is not False
    burn = want_captions and "subtitles" in filters
    if want_captions and not burn:
        notes.append(f"Captions were not drawn on the picture. They are in {srt.name}.")
    fps = facts["fps"] or 30.0
    fps = 30 if fps > 30.5 or fps < 15 else round(fps, 3)

    inputs: list[str] = []
    for piece in pieces:
        inputs += ["-ss", f"{piece['s']:.3f}", "-t", f"{piece['e'] - piece['s']:.3f}", "-i", str(source.resolve())]
    count = len(pieces)
    sound = facts["has_audio"]

    def audio_graph(tail: str) -> str:
        parts = []
        for i, piece in enumerate(pieces):
            length = piece["e"] - piece["s"]
            parts.append(f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.01,"
                         f"afade=t=out:st={max(0.0, length - 0.01):.3f}:d=0.01[a{i}]")
        joined = "".join(f"[a{i}]" for i in range(count))
        parts.append(f"{joined}concat=n={count}:v=0:a=1[ac]")
        parts.append(f"[ac]{tail}[aout]")
        return ";".join(parts)

    target = f"loudnorm=I={LOUD_I}:TP={LOUD_TP}:LRA={LOUD_LRA}"
    measured = None
    if sound:
        first = run([ffmpeg, "-hide_banner", "-nostdin", *inputs, "-filter_complex",
                     audio_graph(target + ":print_format=json"), "-map", "[aout]", "-vn", "-f", "null", "-"],
                    timeout=3600)
        measured = _loudnorm_numbers(first.stderr)
    if sound and measured:
        level = (f"{target}:measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
                 f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
                 f"offset={measured['target_offset']}:linear=true,aresample=48000")
    else:
        level = target + ",aresample=48000"

    video_parts = [f"[{i}:v]setpts=PTS-STARTPTS[v{i}]" for i in range(count)]
    video_parts.append("".join(f"[v{i}]" for i in range(count)) + f"concat=n={count}:v=1:a=0[vc]")
    chain = [part for part in (hdr, shape_filter, f"fps={fps}") if part]
    if burn:
        chain.append(f"subtitles={ass.name}")
    chain.append("format=yuv420p")
    video_parts.append("[vc]" + ",".join(chain) + "[vout]")
    graph = ";".join(video_parts)
    maps = ["-map", "[vout]"]
    if sound:
        graph += ";" + audio_graph(level)
        maps += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]

    out = out_dir / f"{name}.mp4"
    made = run([ffmpeg, "-y", "-hide_banner", "-nostdin", "-v", "error", *inputs, "-filter_complex", graph, *maps,
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-movflags", "+faststart", f"{name}.mp4"], cwd=out_dir, timeout=7200)
    if made.returncode != 0 or not out.is_file():
        raise KitError(f"ffmpeg could not make {name}.mp4:\n" + made.stderr.strip()[-600:])
    try:
        ass.unlink()
    except OSError:
        pass
    if sound:
        note = settle_loudness(out, ffmpeg)
        if note:
            notes.append(note)

    words = data["words"]
    script = " ".join(fix_word(words[i]["w"], fixes) for p in pieces for i in range(p["first"], p["last"] + 1))
    record = {"kit_version": KIT_VERSION, "clip": out.name, "source": str(source), "made": time.strftime("%Y-%m-%d %H:%M"),
              "seconds": total, "width": width, "height": height, "fps": fps, "pieces": pieces,
              "joins": count - 1, "captions_wanted": want_captions, "captions_drawn": burn, "cards": cards, "says": script, "notes": notes}
    (out_dir / f"{name}.cut.json").write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return record


def cmd_cut(args: argparse.Namespace) -> int:
    plan_path = Path(args.plan).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    base = plan_path.parent

    def find(value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else (base / path if (base / path).exists() else Path.cwd() / path)

    source = find(plan["source"])
    if plan.get("words"):
        data = json.loads(find(plan["words"]).read_text(encoding="utf-8"))
    else:
        data = {"words": [], "lines": [], "duration": 0.0}
    out_dir = base / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    sysfacts = system_facts(Path.cwd())
    if sysfacts["level"] < 1:
        raise KitError("This machine is at level 0, so it cannot cut video yet. Run "
                       "`python scripts/content_kit.py system` for the one command that changes that.")
    clips = plan.get("clips") or []
    if args.only:
        clips = [c for c in clips if c.get("name") == args.only]
    if not clips:
        raise KitError("The plan names no clip to cut.")
    failed = 0
    for clip in clips:
        record = cut_clip(clip, plan, data, source, out_dir, sysfacts)
        say(f"made out/{record['clip']}  {record['seconds']} s, {record['joins']} joins, "
            f"{len(record['cards'])} caption cards")
        if record["says"]:
            say(f"  says: {record['says']}")
        for note in record["notes"]:
            say(f"  note: {note}")
        if not args.no_check:
            result = check_clip(out_dir / record["clip"])
            failed += print_check(result)
    return 1 if failed else 0


# ---------------------------------------------------------------------------
# check and sheet


def check_clip(clip: Path) -> dict:
    ffmpeg = need("ffmpeg")
    facts = probe(clip)
    rows: list[dict] = []

    def row(name: str, level: str, text: str) -> None:
        rows.append({"check": name, "result": level, "said": text})

    record_path = clip.with_suffix(".cut.json")
    record = json.loads(record_path.read_text(encoding="utf-8")) if record_path.is_file() else {}

    row("file", "pass" if facts["video_codec"] == "h264" and facts["pix_fmt"] == "yuv420p" else "fail",
        f"{facts['video_codec']} {facts['pix_fmt']}, {facts['width']}x{facts['height']}, {facts['fps']} frames a second")
    if record:
        drift = abs(facts["duration"] - record["seconds"])
        row("length", "pass" if drift <= 0.25 else "fail",
            f"{facts['duration']} s on disk, {record['seconds']} s planned")
        if (facts["width"], facts["height"]) != (record["width"], record["height"]):
            row("shape", "fail", f"planned {record['width']}x{record['height']}")

    video_filter = "blackdetect=d=0.3:pix_th=0.10,freezedetect=n=0.003:d=1.5"
    cmd = [ffmpeg, "-hide_banner", "-nostdin", "-i", str(clip), "-vf", video_filter]
    if facts["has_audio"]:
        cmd += ["-af", f"silencedetect=noise=-45dB:d=1.2,loudnorm=I={LOUD_I}:TP={LOUD_TP}:print_format=json"]
    measured = run(cmd + ["-f", "null", "-"], timeout=3600).stderr

    blacks = re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", measured)
    row("black frames", "fail" if blacks else "pass",
        ", ".join(f"{float(a):.2f}-{float(b):.2f} s" for a, b in blacks) or "none")
    freezes = [(float(a), float(b)) for a, b in
               zip(re.findall(r"freeze_start: ([\d.]+)", measured), re.findall(r"freeze_duration: ([\d.]+)", measured))]
    row("still picture", "warn" if freezes else "pass",
        ", ".join(f"from {a:.2f} s for {b:.2f} s" for a, b in freezes) or "none over 1.5 s")

    if not facts["has_audio"]:
        row("sound", "warn", "no sound track")
    else:
        numbers = _loudnorm_numbers(measured)
        if numbers:
            loud, peak = float(numbers["input_i"]), float(numbers["input_tp"])
            row("loudness", "pass" if abs(loud - LOUD_I) <= 1.5 else "fail", f"{loud} LUFS, target {LOUD_I}")
            row("peak", "pass" if peak <= -0.9 else "fail", f"{peak} dBTP, ceiling {LOUD_TP}")
        else:
            row("loudness", "warn", "too short or too quiet to measure")
        quiet = [(float(a), float(b)) for a, b in
                 zip(re.findall(r"silence_end: ([\d.]+)", measured), re.findall(r"silence_duration: ([\d.]+)", measured))]
        row("silence", "warn" if quiet else "pass",
            ", ".join(f"{b:.2f} s ending at {a:.2f} s" for a, b in quiet) or "none over 1.2 s")

    cards = record.get("cards") or []
    if cards:
        fast = [c for c in cards if len(c["text"]) / max(0.05, c["e"] - c["s"]) > 22]
        brief = [c for c in cards if c["e"] - c["s"] < 0.28]
        row("caption speed", "warn" if fast else "pass",
            f"{len(fast)} of {len(cards)} cards pass faster than 22 letters a second" if fast else f"{len(cards)} cards")
        row("caption time", "warn" if brief else "pass",
            f"{len(brief)} cards are up for under 0.28 s" if brief else "every card is up long enough to read")
        if record.get("captions_wanted", True) and not record.get("captions_drawn"):
            row("captions", "warn", "not drawn on the picture, see the .srt file")

    result = {"kit_version": KIT_VERSION, "clip": clip.name, "checked": time.strftime("%Y-%m-%d %H:%M"),
              "passed": not any(r["result"] == "fail" for r in rows), "rows": rows,
              "says": record.get("says", ""),
              "not_judged": ["how it looks and sounds when played", "whether the cut tells the story",
                             "whether a caption covers a face", "whether every word was heard right"]}
    clip.with_suffix(".check.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def print_check(result: dict) -> int:
    say(f"  check {result['clip']}: {'PASS' if result['passed'] else 'FAIL'}")
    for item in result["rows"]:
        if item["result"] != "pass":
            say(f"    {item['result'].upper():4} {item['check']}: {item['said']}")
    say("    not judged: " + ", ".join(result["not_judged"]))
    return 0 if result["passed"] else 1


def cmd_check(args: argparse.Namespace) -> int:
    result = check_clip(Path(args.clip).resolve())
    if args.json:
        say(json.dumps(result, indent=1))
        return 0 if result["passed"] else 1
    for item in result["rows"]:
        say(f"  {item['result'].upper():4} {item['check']}: {item['said']}")
    return print_check(result)


def sheet(clip: Path, out: Path) -> Path:
    facts = probe(clip)
    rate = 12 / max(facts["duration"], 0.5)
    made = run([need("ffmpeg"), "-y", "-v", "error", "-i", str(clip), "-vf",
                f"fps={rate:.5f},scale=-2:480,tile=6x2", "-frames:v", "1", "-q:v", "3", str(out)], timeout=1800)
    if made.returncode != 0 or not out.is_file():
        raise KitError("ffmpeg could not make the sheet:\n" + made.stderr.strip()[-400:])
    return out


def cmd_sheet(args: argparse.Namespace) -> int:
    clip = Path(args.clip).resolve()
    out = Path(args.out) if args.out else clip.with_suffix(".sheet.jpg")
    say(f"saved {sheet(clip, out)}")
    return 0


# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    parser = argparse.ArgumentParser(description="From one recording to captioned clips, on this machine.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("system", help="what this machine can do")
    p.add_argument("--root", default=".")
    p.add_argument("--write", action="store_true", help="save the result to state/content-kit.json")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_system)

    p = sub.add_parser("probe", help="facts about one recording")
    p.add_argument("file")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_probe)

    p = sub.add_parser("transcribe", help="every word with its time")
    p.add_argument("file")
    p.add_argument("--out")
    p.add_argument("--model", default="small", help="faster-whisper model name, small by default")
    p.set_defaults(func=cmd_transcribe)

    p = sub.add_parser("lines", help="print the numbered lines of a transcript")
    p.add_argument("words")
    p.set_defaults(func=cmd_lines)

    p = sub.add_parser("cut", help="make the clips a plan names")
    p.add_argument("plan")
    p.add_argument("--only", help="cut one clip by name")
    p.add_argument("--no-check", action="store_true")
    p.set_defaults(func=cmd_cut)

    p = sub.add_parser("check", help="measure one finished clip")
    p.add_argument("clip")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("sheet", help="twelve frames of a clip on one picture")
    p.add_argument("clip")
    p.add_argument("--out")
    p.set_defaults(func=cmd_sheet)

    args = parser.parse_args(argv)
    if get_tools:
        get_tools.use()
    try:
        return args.func(args)
    except KitError as fault:
        say(f"STOP: {fault}")
        return 2
    except subprocess.TimeoutExpired:
        say("STOP: ffmpeg ran past its time limit and was stopped.")
        return 2
    except FileNotFoundError as fault:
        say(f"STOP: no file at {fault.filename}")
        return 2
    except (json.JSONDecodeError, KeyError) as fault:
        say(f"STOP: a plan or transcript file is not in the shape this kit writes ({fault}).")
        return 2


if __name__ == "__main__":
    sys.exit(main())
