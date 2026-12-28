#!/usr/bin/env python3
"""refresh_tools_list.py - keep scripts/tools.json true. For maintainers, never run on a founder's machine.

    python .github/scripts/refresh_tools_list.py          fill in the package checksums and sizes from PyPI
    python .github/scripts/refresh_tools_list.py --check  change nothing, say what no longer matches

To move a tool to a newer version, edit the version in scripts/tools.json first.
For Python and ffmpeg also edit the address, the checksum and the size by hand,
from the page the tool's own makers publish, and download the file once to see
that the checksum matches. For the captions set, resolve the new set with pip
before you type the versions in, then run this file.

A package's checksums cover its ready-made builds for Python 3.11 up to
words_python_max, on Windows, on a Mac with an Apple chip and on Linux.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIST = ROOT / "scripts" / "tools.json"
COPY = ROOT / "templates" / "scripts" / "tools.json"
TRIES = 8


def fetch(url: str, method: str = "GET"):
    for attempt in range(TRIES):
        try:
            request = urllib.request.Request(url, method=method, headers={"User-Agent": "tools-list-check"})
            with urllib.request.urlopen(request, timeout=40) as reply:
                return reply.read() if method == "GET" else int(reply.headers.get("Content-Length") or 0)
        except OSError as error:
            if attempt == TRIES - 1:
                raise SystemExit(f"Could not read {url}: {error}")
            time.sleep(1 + attempt)


def wheel_tags(name: str) -> tuple[str, str, str]:
    python, abi, platform = name[: -len(".whl")].split("-")[-3:]
    return python, abi, platform


def runs_on(name: str, minor: int, system: str) -> bool:
    """Can this ready-made build be installed on Python 3.<minor> on this system?"""
    python, abi, platform = wheel_tags(name)
    if abi == "none":
        python_ok = "py3" in python.split(".") or f"cp3{minor}" in python.split(".")
    elif abi == "abi3":
        found = re.search(r"cp3(\d+)", python)
        python_ok = bool(found) and int(found.group(1)) <= minor
    else:
        python_ok = abi == f"cp3{minor}"
    systems = {
        "windows": platform == "win_amd64",
        "mac": platform.startswith("macosx") and platform.endswith(("arm64", "universal2")),
        "linux": "manylinux" in platform and platform.endswith(("x86_64", "aarch64")),
    }
    return python_ok and (platform == "any" or systems[system])


def refreshed(data: dict) -> dict:
    top = int(data["words_python_max"].split(".")[1])
    minors = range(int(data["python_needs"].split(".")[1]), top + 1)
    sizes = {"windows": 0, "mac": 0}
    for package in data["words_packages"]:
        page = json.loads(fetch(f"https://pypi.org/pypi/{package['name']}/{package['version']}/json"))
        wheels = [f for f in page["urls"] if f["packagetype"] == "bdist_wheel" and not f["yanked"]]
        wanted = [f for f in wheels
                  if any(runs_on(f["filename"], m, s) for m in minors for s in ("windows", "mac", "linux"))]
        package["sha256"] = sorted(f["digests"]["sha256"] for f in wanted)
        for system in sizes:
            fits = [f for f in wheels if runs_on(f["filename"], top, system)]
            if not fits:
                raise SystemExit(f"{package['name']} {package['version']} has no build for {system}")
            exact = [f for f in fits if wheel_tags(f["filename"])[1] == f"cp3{top}"] or fits
            sizes[system] += min(f["size"] for f in exact)
    data["words_windows_bytes"], data["words_mac_bytes"] = sizes["windows"], sizes["mac"]
    return data


def as_text(data: dict) -> str:
    """One key a line and one package a line. The Mac script reads the top part with sed."""
    lines = [f"  {json.dumps(k)}: {json.dumps(v)}," for k, v in data.items() if k != "words_packages"]
    packages = ",\n".join("    " + json.dumps(p) for p in data["words_packages"])
    return "{\n" + "\n".join(lines) + '\n  "words_packages": [\n' + packages + "\n  ]\n}\n"


def main() -> int:
    data = json.loads(LIST.read_text(encoding="utf-8"))
    text = as_text(refreshed(json.loads(json.dumps(data))))
    if "--check" not in sys.argv[1:]:
        for path in (LIST, COPY):
            path.write_text(text, encoding="utf-8", newline="\n")
        print(f"Wrote {len(data['words_packages'])} packages to scripts/tools.json and its template copy.")
        return 0
    wrong = [str(p.relative_to(ROOT)) for p in (LIST, COPY)
             if p.read_text(encoding="utf-8") != text]
    for tool in ("python_windows", "python_mac", "ffmpeg_windows"):
        size = fetch(data[f"{tool}_url"], "HEAD")
        if size != data[f"{tool}_bytes"]:
            wrong.append(f"{tool}: the address now gives {size} bytes, the list says {data[f'{tool}_bytes']}")
    print("\n".join(wrong) if wrong else "The tools list matches PyPI, python.org and the ffmpeg build.")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
