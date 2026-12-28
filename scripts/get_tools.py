#!/usr/bin/env python3
"""get_tools.py - fetches the free tools Founder OS uses for video clips, after you say yes.

    python scripts/get_tools.py check                what is here and what is missing
    python scripts/get_tools.py get ffmpeg words     fetch one or both

Two tools:

    ffmpeg   cuts, joins and levels your clips.
    words    faster-whisper, which writes down what you say with the time of
             each word, so a clip can follow your words and carry captions.

Python itself is the third tool. It cannot be fetched from here, because this
file needs it to run. scripts/get-tools.ps1 (Windows) and scripts/get-tools.sh
(Mac) fetch Python, then hand the other two to this file. The installer, the
start files, setup and /update all come through those doors, and all of them
read one list, scripts/tools.json.

Invariants:
  - Nothing is fetched unless a person asked. `check` only looks.
  - Each file comes from the address in scripts/tools.json and is used only when
    its SHA-256 checksum matches the one in that list. A file that does not
    match is deleted, and nothing in it runs.
  - Everything lands in one folder, ~/.founder-os/tools. PATH, your own Python
    packages and any ffmpeg you already have are left as they are. Delete the
    folder and it is all gone.
  - A half-finished fetch never looks finished. Work happens in a folder ending
    in .partial, which gets its real name only after the tool has run once.
  - Standard library only.

Exit codes: 0 everything asked for is here, 1 something did not arrive, 2 the
command was not understood.

Switches the tests use. Neither can make a wrong file pass its checksum:
  FOUNDER_OS_TOOLS_HOME              another folder in place of ~/.founder-os/tools
  FOUNDER_OS_TOOLS_PRETEND_MISSING   python,ffmpeg,words: say these are missing
  FOUNDER_OS_TOOLS_FROM              another address to fetch the same files from
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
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
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {"python": "Python", "ffmpeg": "ffmpeg", "words": "faster-whisper"}
NO_PROGRESS_TRIES = 8       # tries in a row that brought nothing before giving up
NO_PROGRESS_SECONDS = 45    # the same, by the clock
PIP_TRIES = 4
PAUSE = 1.0                 # seconds, grows with each try

NO_CONNECTION = ("The download did not finish. Check the internet connection and try again. "
                 "What did arrive is kept, so the next try carries on from there.")
WRONG_FILE = ("The file that arrived is not the one Founder OS checked, so it was deleted and "
              "nothing in it ran. A network that filters downloads can cause this. "
              "Try another connection.")
RUNTIME_PAGE = "https://aka.ms/vs/17/release/vc_redist.x64.exe"
NO_BREW = ("On a Mac, ffmpeg comes through Homebrew, and Homebrew is not on this one. "
           "Its page, brew.sh, shows how to add it. It asks for your Mac password. Then ask for this again.")
NO_RUNTIME = ("It also needs Microsoft's free Visual C++ runtime, which this computer does not have. "
              f"Get it from Microsoft: {RUNTIME_PAGE} "
              "Windows asks for an administrator's yes to install it. Then ask for this again.")


class ToolError(Exception):
    """Why a tool did not arrive, in words the person can act on."""


class Stopped(Exception):
    """The person pressed Skip."""


# ---------------------------------------------------------------------------
# what the list says, and where things live


def read_list() -> dict:
    return json.loads((HERE / "tools.json").read_text(encoding="utf-8"))


def tools_home() -> Path:
    # Not in the Founder OS folder: people put that in OneDrive, and these files
    # are large. Not in AppData: Python from the Microsoft Store quietly sends
    # what it writes there to a private folder nothing else can see.
    other = os.environ.get("FOUNDER_OS_TOOLS_HOME", "").strip()
    return Path(other) if other else Path.home() / ".founder-os" / "tools"


def pretend_missing() -> set[str]:
    return {t.strip() for t in os.environ.get("FOUNDER_OS_TOOLS_PRETEND_MISSING", "").split(",") if t.strip()}


def address(url: str) -> str:
    base = os.environ.get("FOUNDER_OS_TOOLS_FROM", "").strip().rstrip("/")
    if not base:
        return url
    if not re.match(r"https://|http://127\.0\.0\.1(:\d+)?(/|$)", base):
        raise ToolError("FOUNDER_OS_TOOLS_FROM has to be an https address.")
    return base + "/" + url.rsplit("/", 1)[1]


def megabytes(count: int) -> int:
    return max(1, round(count / 1_000_000))


def _python_tag() -> str:
    return f"py{sys.version_info[0]}{sys.version_info[1]}"


def _newest(pattern: str) -> Path | None:
    def number(path: Path) -> tuple[int, ...]:
        return tuple(int(n) for n in re.findall(r"\d+", path.name.split("-")[1]))
    try:
        found = [p for p in tools_home().glob(pattern) if p.is_dir() and not p.name.endswith(".partial")]
        return max(found, key=number) if found else None
    except (OSError, ValueError, IndexError):
        return None


def _own_ffmpeg() -> Path | None:
    """The folder holding an ffmpeg this file fetched, or Homebrew's full one."""
    folder = _newest("ffmpeg-*")
    if folder and (folder / "bin").is_dir():
        return folder / "bin"
    if platform.system() == "Darwin":
        # Homebrew keeps ffmpeg-full off PATH on purpose, so it is looked up here.
        for prefix in ("/opt/homebrew", "/usr/local"):
            keg = Path(prefix) / "opt" / "ffmpeg-full" / "bin"
            if (keg / "ffmpeg").exists():
                return keg
    return None


def use() -> None:
    """Make the fetched tools visible to this one process. Nothing outside it changes."""
    gone = pretend_missing()
    folder = None if "ffmpeg" in gone else _own_ffmpeg()
    if folder:
        parts = os.environ.get("PATH", "").split(os.pathsep)
        if str(folder) not in parts:
            os.environ["PATH"] = os.pathsep.join([str(folder), *parts])
    words = None if "words" in gone else _newest(f"words-*-{_python_tag()}")
    if words and str(words) not in sys.path:
        sys.path.insert(0, str(words))
        importlib.invalidate_caches()


# ---------------------------------------------------------------------------
# check: what is here


def _output(cmd: list[str], timeout: int = 60) -> str:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, stdin=subprocess.DEVNULL)
        return done.stdout if done.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def ffmpeg_version(exe: str | None, probe: str | None) -> str:
    """The version, when this ffmpeg can do all the video kit asks. Otherwise ''.

    All of it means: write the mp4 phones play (libx264) and draw captions on
    the picture (the subtitles filter). Some builds can do neither.
    """
    if not exe or not probe:
        return ""
    found = re.match(r"ffmpeg version (\S+)", _output([exe, "-version"]))
    if not found or not _output([probe, "-version"]):
        return ""
    encoders = _output([exe, "-hide_banner", "-encoders"])
    filters = _output([exe, "-hide_banner", "-filters"])
    if " libx264 " not in encoders or " subtitles " not in filters:
        return ""
    return found.group(1).split("-essentials")[0]


def words_version() -> str:
    if importlib.util.find_spec("faster_whisper") is None:
        return ""
    try:
        return importlib.metadata.version("faster-whisper")
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def _brew() -> str | None:
    return next((p for p in (shutil.which("brew"), "/opt/homebrew/bin/brew", "/usr/local/bin/brew")
                 if p and Path(p).exists()), None)


def why_not(tool: str, data: dict) -> str:
    """Why this file cannot fetch the tool on this machine, or '' when it can."""
    system, machine = platform.system(), platform.machine().lower()
    if tool == "ffmpeg":
        if system == "Darwin":
            return "" if _brew() else NO_BREW
        return "" if system == "Windows" else "Your own package tool brings it: sudo apt install ffmpeg"
    top = tuple(int(n) for n in data["words_python_max"].split("."))
    needs = tuple(int(n) for n in data["python_needs"].split("."))
    here = sys.version_info[:2]
    if here < needs:
        return f"It needs Python {data['python_needs']} or newer, and this is {here[0]}.{here[1]}."
    if here > top:
        return (f"It has no ready-made version for Python {here[0]}.{here[1]} yet. "
                f"Python {data['words_python_max']} works.")
    if sys.maxsize < 2 ** 32:
        return "It needs the 64-bit Python, and this is the 32-bit one."
    if system == "Darwin" and machine != "arm64":
        return "It has no ready-made version for a Mac with an Intel chip."
    if system == "Windows" and machine not in ("amd64", "x86_64"):
        return "It has no ready-made version for this kind of Windows computer."
    return ""


def check() -> dict[str, dict]:
    """For each tool: state is have, missing or cannot, with a version or a reason."""
    data, gone = read_list(), pretend_missing()
    use()
    versions = {"python": platform.python_version()}
    versions["ffmpeg"] = ffmpeg_version(shutil.which("ffmpeg"), shutil.which("ffprobe"))
    versions["words"] = words_version()
    out = {}
    for tool, version in versions.items():
        if version and tool not in gone:
            out[tool] = {"state": "have", "version": version, "why": ""}
            continue
        why = "" if tool == "python" else why_not(tool, data)
        out[tool] = {"state": "cannot" if why else "missing", "version": "", "why": why}
    return out


def how(tool: str) -> list[str]:
    """The one command that brings a missing tool, then what to know about it."""
    data = read_list()
    why = why_not(tool, data)
    command = f"{Path(sys.executable).name} scripts/get_tools.py get {tool}"
    if tool == "ffmpeg" and platform.system() not in ("Windows", "Darwin"):
        return ["sudo apt install ffmpeg", "or your system's own package tool"]
    if why:
        return [why]
    if tool == "ffmpeg" and platform.system() == "Darwin":
        return [command, "free, through Homebrew"]
    if tool == "ffmpeg":
        return [command, f"free, about {megabytes(data['ffmpeg_windows_bytes'])} MB, "
                         "from the builder ffmpeg.org links to"]
    size = data["words_mac_bytes" if platform.system() == "Darwin" else "words_windows_bytes"]
    return [command, f"free, about {megabytes(size)} MB, and about {megabytes(data['words_model_bytes'])} MB more "
                     "the first time you make captions"]


# ---------------------------------------------------------------------------
# saying what is going on


class Report:
    """Plain lines for a person, or ## lines for the installer and the start files."""

    def __init__(self, machine: bool = False):
        self.machine = machine
        self.last: dict[str, int] = {}

    def say(self, text: str) -> None:
        if not self.machine:
            print(text, flush=True)

    def progress(self, tool: str, done: int, total: int) -> None:
        percent = min(100, int(done * 100 / total)) if total else 0
        step = percent if self.machine else percent // 10
        if self.last.get(tool) == step:
            return
        self.last[tool] = step
        if self.machine:
            print(f"##progress {tool} {percent}", flush=True)
        else:
            print(f"  {NAMES[tool]}: {megabytes(done)} of {megabytes(total)} MB", flush=True)

    def result(self, tool: str, state: str, why: str = "") -> None:
        if self.machine:
            print(f"##result {tool} {state} {why}".rstrip(), flush=True)
        elif state == "ok":
            print(f"{NAMES[tool]} is ready.", flush=True)
        elif state == "already":
            print(f"{NAMES[tool]} was already here.", flush=True)
        else:
            print(f"{NAMES[tool]} did not arrive. {why}", flush=True)


# ---------------------------------------------------------------------------
# fetching, with the checksum as the gate


def _never() -> bool:
    return False


def _size(path: Path) -> int:
    try:
        return path.stat().st_size
    except OSError:
        return 0


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(1 << 20):
            digest.update(block)
    return digest.hexdigest()


def _curl() -> str | None:
    # The system's own curl trusts what the system trusts. A new Python from
    # python.org on a Mac has no list of trusted sites until a second step is run.
    if platform.system() == "Windows":
        own = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "curl.exe"
        return str(own) if own.is_file() else None
    return "/usr/bin/curl" if Path("/usr/bin/curl").is_file() else shutil.which("curl")


def _fetch_once(url: str, part: Path, tick, stop) -> bool:
    """One try. True when the server says the whole file was sent."""
    curl = _curl()
    if curl:
        kinds = "=https" if url.startswith("https://") else "=http"
        cmd = [curl, "-fsSL", "--proto", kinds, "--proto-redir", kinds, "--connect-timeout", "20",
               "--speed-time", "30", "--speed-limit", "1000", "-C", "-", "-o", str(part), url]
        work = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        try:
            while work.poll() is None:
                if stop():
                    raise Stopped
                tick(_size(part))
                time.sleep(0.2)
        finally:
            if work.poll() is None:
                work.terminate()
                work.wait(timeout=10)
        if work.returncode == 33:       # this server cannot carry on part way, so start over
            part.unlink(missing_ok=True)
        return work.returncode == 0
    try:
        with urllib.request.urlopen(url, timeout=30) as reply, part.open("wb") as out:
            while block := reply.read(1 << 18):
                if stop():
                    raise Stopped
                out.write(block)
                tick(out.tell())
        return True
    except OSError:
        return False


def download(url: str, dest: Path, sha256: str, size: int, tick=lambda done: None, stop=_never) -> None:
    """Bring one file to dest, or raise ToolError. dest exists only when its checksum matched."""
    url = address(url)
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    if _size(part) > size:
        part.unlink()
    tries, since = 0, time.monotonic()
    while _size(part) != size:
        before = _size(part)
        if _fetch_once(url, part, tick, stop):
            break
        if _size(part) > before:
            tries, since = 0, time.monotonic()
            continue
        tries += 1
        if tries >= NO_PROGRESS_TRIES or time.monotonic() - since > NO_PROGRESS_SECONDS:
            raise ToolError(NO_CONNECTION)
        for _ in range(tries * 5):
            if stop():
                raise Stopped
            time.sleep(PAUSE / 5)
    if not part.is_file() or _sha256(part) != sha256:
        part.unlink(missing_ok=True)
        raise ToolError(WRONG_FILE)
    tick(size)
    part.replace(dest)


def _room(needed: int) -> None:
    home = tools_home()
    home.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(home).free
    if free < needed:
        raise ToolError(f"It needs about {megabytes(needed)} MB of free space to unpack, "
                        f"and this disk has {megabytes(free)} MB.")


def _settle(partial: Path, final: Path) -> None:
    """Give the finished folder its real name. A virus scan can hold a new file for a moment."""
    if final.exists():
        shutil.rmtree(final, ignore_errors=True)
    for attempt in range(10):
        try:
            partial.rename(final)
            return
        except OSError:
            if attempt == 9:
                raise
            time.sleep(PAUSE)


def _keep_log(text: str) -> Path:
    log = tools_home() / "last-problem.txt"
    log.write_text(text, encoding="utf-8", errors="replace")
    return log


# ---------------------------------------------------------------------------
# the two tools


def get_ffmpeg(data: dict, report: Report, stop=_never) -> None:
    why = why_not("ffmpeg", data)
    if why:
        raise ToolError(why)
    if platform.system() == "Darwin":
        return _get_ffmpeg_mac(report, stop)
    # Fetched on the person's own machine, not packed into Founder OS. This build is
    # under the GPL, version 3, and Founder OS is not. Handing out a copy ourselves would
    # mean handing out its source code too, and would add its full size to every download.
    size = data["ffmpeg_windows_bytes"]
    _room(size * 3)
    url = data["ffmpeg_windows_url"]
    pack = tools_home() / "downloads" / url.rsplit("/", 1)[1]
    download(url, pack, data["ffmpeg_windows_sha256"], size,
             lambda done: report.progress("ffmpeg", done, size), stop)
    final = tools_home() / f"ffmpeg-{data['ffmpeg_version']}"
    partial = final.with_name(final.name + ".partial")
    shutil.rmtree(partial, ignore_errors=True)
    (partial / "bin").mkdir(parents=True)
    wanted = {"ffmpeg.exe": partial / "bin", "ffprobe.exe": partial / "bin",
              "LICENSE": partial, "README.txt": partial}
    with zipfile.ZipFile(pack) as packed:
        for item in packed.infolist():
            name = item.filename.rsplit("/", 1)[-1]
            if name in wanted:
                with packed.open(item) as source, (wanted[name] / name).open("wb") as target:
                    shutil.copyfileobj(source, target, 1 << 20)
    if not ffmpeg_version(str(partial / "bin" / "ffmpeg.exe"), str(partial / "bin" / "ffprobe.exe")):
        shutil.rmtree(partial, ignore_errors=True)
        raise ToolError("It arrived and passed its check, but Windows did not let it start. "
                        "A virus scanner or Smart App Control can do that.")
    _settle(partial, final)
    pack.unlink(missing_ok=True)


def _get_ffmpeg_mac(report: Report, stop) -> None:
    # ffmpeg.org links to no ready-made build for Macs with an Apple chip, so this
    # goes through Homebrew. Its plain ffmpeg cannot draw captions. ffmpeg-full can.
    report.say("Homebrew is fetching ffmpeg. It prints its own lines.")
    work = subprocess.Popen([_brew(), "install", "ffmpeg-full"], stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL if report.machine else None)
    while work.poll() is None:
        if stop():
            work.terminate()
            work.wait(timeout=30)
            raise Stopped
        time.sleep(0.3)
    use()
    if not ffmpeg_version(shutil.which("ffmpeg"), shutil.which("ffprobe")):
        raise ToolError("Homebrew did not finish. Run this in Terminal to see why: brew install ffmpeg-full")


def _runtime_missing() -> bool:
    """Two parts of faster-whisper are built on Microsoft's C++ runtime. Python brings only half of it."""
    if platform.system() != "Windows":
        return False
    folder = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
    return not all((folder / name).is_file() for name in ("msvcp140.dll", "msvcp140_1.dll", "vcruntime140_1.dll"))


def _pip(args: list[str], stop) -> tuple[bool, str]:
    cmd = [sys.executable, "-m", "pip", "--isolated", "--disable-pip-version-check", "--no-input",
           "--no-cache-dir", *args]
    log = tools_home() / "downloads" / "pip.log"
    with log.open("wb") as out:
        work = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)
        while work.poll() is None:
            if stop():
                work.terminate()
                work.wait(timeout=10)
                raise Stopped
            time.sleep(0.2)
    text = log.read_text(encoding="utf-8", errors="replace")
    log.unlink(missing_ok=True)
    return work.returncode == 0, text


def _pinned(package: dict) -> str:
    return f"{package['name']}=={package['version']} " + " ".join(f"--hash=sha256:{h}" for h in package["sha256"])


def get_words(data: dict, report: Report, stop=_never) -> None:
    why = why_not("words", data)
    if why:
        raise ToolError(why)
    if _runtime_missing():
        raise ToolError(NO_RUNTIME)
    if importlib.util.find_spec("pip") is None:
        raise ToolError("This Python came without pip, the part that fetches packages. "
                        "Python from python.org has it.")
    total = data["words_mac_bytes" if platform.system() == "Darwin" else "words_windows_bytes"]
    _room(total * 5)
    final = tools_home() / f"words-{data['words_version']}-{_python_tag()}"
    store = tools_home() / "downloads" / final.name
    store.mkdir(parents=True, exist_ok=True)
    base = os.environ.get("FOUNDER_OS_TOOLS_FROM", "").strip()
    index = address("x/simple") if base else "https://pypi.org/simple"
    # Every package is pinned to one version, and pip refuses a file whose checksum
    # is not in the list. --no-deps: nothing outside the list can come along.
    strict = ["--no-deps", "--require-hashes", "--only-binary", ":all:"]
    want = tools_home() / "downloads" / "wanted.txt"
    for package in data["words_packages"]:
        want.write_text(_pinned(package) + "\n", encoding="utf-8")
        for attempt in range(PIP_TRIES):
            good, text = _pip(["download", *strict, "--index-url", index, "--timeout", "20", "--retries", "2",
                               "-d", str(store), "-r", str(want)], stop)
            if good or "DO NOT MATCH" in text:
                break
            time.sleep(PAUSE * (attempt + 1))
        if not good:
            _keep_log(text)
            raise ToolError(WRONG_FILE if "DO NOT MATCH" in text else NO_CONNECTION)
        report.progress("words", sum(_size(p) for p in store.iterdir()), total)
    partial = final.with_name(final.name + ".partial")
    shutil.rmtree(partial, ignore_errors=True)
    want.write_text("\n".join(_pinned(p) for p in data["words_packages"]) + "\n", encoding="utf-8")
    good, text = _pip(["install", *strict, "--no-index", "--find-links", str(store), "--no-compile",
                       "--target", str(partial), "-r", str(want)], stop)
    if good:
        test = "import sys; sys.path.insert(0, sys.argv[1]); import faster_whisper, onnxruntime; print('ready')"
        good = "ready" in _output([sys.executable, "-I", "-c", test, str(partial)], timeout=300)
        text += "\nThe packages arrived, but Python could not load them."
    if not good:
        shutil.rmtree(partial, ignore_errors=True)
        raise ToolError(f"It arrived and passed its check, but it did not start. Details: {_keep_log(text)}")
    _settle(partial, final)
    want.unlink(missing_ok=True)
    shutil.rmtree(store, ignore_errors=True)


def get(tools: list[str], report: Report, stop=_never) -> bool:
    """Fetch what was asked for, one at a time. One that fails never stops the next."""
    data, here, good = read_list(), check(), True
    fetch = {"ffmpeg": get_ffmpeg, "words": get_words}
    for tool in tools:
        if here[tool]["state"] == "have":
            report.result(tool, "already")
            continue
        try:
            if stop():
                raise Stopped
            report.say(f"Getting {NAMES[tool]}.")
            fetch[tool](data, report, stop)
            report.result(tool, "ok")
        except Stopped:
            good = False
            report.result(tool, "stopped", "You skipped it.")
        except ToolError as error:
            good = False
            report.result(tool, "failed", str(error))
        except (OSError, subprocess.SubprocessError, zipfile.BadZipFile) as error:
            good = False
            report.result(tool, "failed", f"This computer did not let Founder OS save it. ({error})".replace("\n", " "))
    return good


# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check for, or fetch, the free tools Founder OS uses for video clips.")
    commands = parser.add_subparsers(dest="command", required=True)
    looking = commands.add_parser("check", help="what is here and what is missing. Changes nothing")
    looking.add_argument("--json", action="store_true")
    looking.add_argument("--machine", action="store_true", help=argparse.SUPPRESS)
    getting = commands.add_parser("get", help="fetch ffmpeg, words, or both")
    getting.add_argument("tools", nargs="+", choices=["ffmpeg", "words"])
    getting.add_argument("--machine", action="store_true", help=argparse.SUPPRESS)
    getting.add_argument("--stop-file", default="", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    if args.command == "get":
        stop = (lambda: Path(args.stop_file).exists()) if args.stop_file else _never
        return 0 if get(list(dict.fromkeys(args.tools)), Report(args.machine), stop) else 1

    found = check()
    if args.json:
        print(json.dumps(found, indent=2))
        return 0
    for tool, facts in found.items():
        if args.machine:
            print(f"##{facts['state']} {tool} {facts['version'] or facts['why']}".rstrip())
        elif facts["state"] == "have":
            print(f"{NAMES[tool]:<15} here, {facts['version']}")
        else:
            print(f"{NAMES[tool]:<15} not here. {facts['why'] or how(tool)[0] if tool != 'python' else ''}".rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
