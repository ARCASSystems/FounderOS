"""The free tools: one list, two doors, and a checksum in front of everything.

`scripts/tools.json` names each tool's address, version, size and checksum.
`scripts/get_tools.py` fetches ffmpeg and faster-whisper. `scripts/get-tools.ps1`
and `scripts/get-tools.sh` fetch Python and hand over the rest. The installer's
tick boxes, the start files, setup and /update all go through them.

Nothing here reaches the internet and nothing is installed. Files come from a
small server on this machine, made of harmless stand-ins, and land in a
temporary folder. "Missing" is pretended with a switch.

What it pins:
- the shipped list and its template copy are the same, and every entry is whole
- a file that does not match its checksum is deleted and never used
- a dead address ends in a plain sentence, not an error, and never in a half tool
- no is remembered, and a silent install is offered nothing
"""

from __future__ import annotations

import hashlib
import http.server
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import zipfile
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))
import get_tools as tools  # noqa: E402

LIST = json.loads((SCRIPTS / "tools.json").read_text(encoding="utf-8"))
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
DEAD = "http://127.0.0.1:9"      # nothing listens on this port
BASH = shutil.which("bash")
if BASH and "system32" in BASH.lower():
    BASH = None
CAN_FETCH = bool(BASH) and subprocess.run([BASH, "-c", "command -v curl && (command -v shasum || command -v sha256sum)"], capture_output=True,
                                          creationflags=NO_WINDOW).returncode == 0


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Shelf(http.server.BaseHTTPRequestHandler):
    """Hands out what is in `files`, and can carry on part way like the real sites."""
    files: dict[str, bytes] = {}
    asked: list[tuple[str, str]] = []
    drops: dict[str, int] = {}      # the first answer for this name stops after so many bytes

    def do_GET(self):  # noqa: N802
        name = self.path.lstrip("/")
        span = self.headers.get("Range", "")
        self.asked.append((name, span))
        body = self.files.get(name)
        if body is None:
            return self.send_error(404)
        start = int(re.match(r"bytes=(\d+)-", span).group(1)) if span else 0
        if start and start >= len(body):
            return self.send_error(416)
        self.send_response(206 if span else 200)
        self.send_header("Content-Type", "text/html" if name.endswith("/") else "application/octet-stream")
        self.send_header("Content-Length", str(len(body) - start))
        if span:
            self.send_header("Content-Range", f"bytes {start}-{len(body) - 1}/{len(body)}")
        self.end_headers()
        self.wfile.write(body[start:][:self.drops.pop(name, None)])

    def log_message(self, *args):
        pass


class ServedCase(unittest.TestCase):
    """A temporary tools folder, a local server, and no waiting between tries."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.home = self.tmp / "tools"
        Shelf.files, Shelf.asked, Shelf.drops = {}, [], {}
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Shelf)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"
        env = {"FOUNDER_OS_TOOLS_HOME": str(self.home), "FOUNDER_OS_TOOLS_FROM": self.base,
               "FOUNDER_OS_TOOLS_PRETEND_MISSING": ""}
        for patch in (mock.patch.dict(os.environ, env), mock.patch.object(tools, "PAUSE", 0),
                      mock.patch.object(sys, "path", list(sys.path))):
            patch.start()
            self.addCleanup(patch.stop)

    def leftovers(self) -> list[str]:
        return sorted(str(p.relative_to(self.home)).replace("\\", "/")
                      for p in self.home.rglob("*") if p.is_file()) if self.home.exists() else []


class ListTests(unittest.TestCase):
    def test_the_shipped_files_match_their_template_copies(self):
        for name in ("tools.json", "get_tools.py"):
            with self.subTest(name=name):
                self.assertEqual((SCRIPTS / name).read_text(encoding="utf-8"),
                                 (REPO / "templates" / "scripts" / name).read_text(encoding="utf-8"))

    def test_each_download_is_pinned_and_official(self):
        homes = {"python_windows": "https://www.python.org/ftp/python/",
                 "python_mac": "https://www.python.org/ftp/python/",
                 "ffmpeg_windows": "https://github.com/GyanD/codexffmpeg/releases/download/"}
        for tool, home in homes.items():
            with self.subTest(tool=tool):
                url = LIST[f"{tool}_url"]
                self.assertTrue(url.startswith(home), url)
                self.assertIn(LIST[f"{tool.split('_')[0]}_version"], url)
                self.assertRegex(LIST[f"{tool}_sha256"], r"^[0-9a-f]{64}$")
                self.assertGreater(LIST[f"{tool}_bytes"], 1_000_000)

    def test_every_caption_package_has_one_version_and_its_checksums(self):
        names = [p["name"] for p in LIST["words_packages"]]
        self.assertEqual(len(names), len(set(names)))
        for package in LIST["words_packages"]:
            with self.subTest(package=package["name"]):
                self.assertRegex(package["version"], r"^[0-9][0-9.]*$")
                self.assertTrue(package["sha256"])
                self.assertTrue(all(re.fullmatch(r"[0-9a-f]{64}", h) for h in package["sha256"]))
        whisper = next(p for p in LIST["words_packages"] if p["name"] == "faster-whisper")
        self.assertEqual(whisper["version"], LIST["words_version"])

    def test_the_python_it_gets_is_one_the_captions_tool_supports(self):
        self.assertEqual(".".join(LIST["python_version"].split(".")[:2]), LIST["words_python_max"])

    def test_addresses_live_in_the_list_and_nowhere_else(self):
        for name in ("scripts/get_tools.py", "scripts/get-tools.ps1", "scripts/get-tools.sh",
                     ".github/installer/tools.iss", ".github/installer/founder-os.iss"):
            text = (REPO / name).read_text(encoding="utf-8")
            with self.subTest(name=name):
                self.assertNotIn(LIST["python_version"], text)
                self.assertNotIn("python.org/ftp", text)
                self.assertNotIn("GyanD", text)

    def test_the_scripts_are_plain_ascii(self):
        for name in ("get_tools.py", "get-tools.ps1", "get-tools.sh", "tools.json"):
            (SCRIPTS / name).read_text(encoding="ascii")


class DownloadTests(ServedCase):
    def fetch(self, name: str, wanted: bytes, stop=lambda: False) -> Path:
        dest = self.home / "downloads" / name
        tools.download(f"https://example.invalid/{name}", dest, sha(wanted), len(wanted), stop=stop)
        return dest

    def test_the_right_file_arrives(self):
        Shelf.files["a.bin"] = b"x" * 50_000
        self.assertEqual(self.fetch("a.bin", Shelf.files["a.bin"]).read_bytes(), Shelf.files["a.bin"])
        self.assertEqual(self.leftovers(), ["downloads/a.bin"])

    def test_a_different_file_of_the_same_size_is_deleted(self):
        Shelf.files["a.bin"] = b"y" * 50_000
        with self.assertRaises(tools.ToolError) as caught:
            self.fetch("a.bin", b"x" * 50_000)
        self.assertEqual(str(caught.exception), tools.WRONG_FILE)
        self.assertEqual(self.leftovers(), [])

    def test_a_login_page_in_place_of_the_file_is_deleted(self):
        Shelf.files["a.bin"] = b"<html>Please sign in to the hotel wifi</html>"
        with self.assertRaises(tools.ToolError) as caught:
            self.fetch("a.bin", b"x" * 50_000)
        self.assertEqual(str(caught.exception), tools.WRONG_FILE)
        self.assertEqual(self.leftovers(), [])

    def test_a_dead_address_says_so_in_plain_words(self):
        with mock.patch.dict(os.environ, {"FOUNDER_OS_TOOLS_FROM": DEAD}):
            with self.assertRaises(tools.ToolError) as caught:
                self.fetch("a.bin", b"x")
        self.assertEqual(str(caught.exception), tools.NO_CONNECTION)

    @unittest.skipUnless(tools._curl(), "carrying on part way needs curl")
    def test_a_dropped_download_carries_on_from_what_came(self):
        Shelf.files["a.bin"] = bytes(range(256)) * 200
        part = self.home / "downloads" / "a.bin.part"
        part.parent.mkdir(parents=True)
        part.write_bytes(Shelf.files["a.bin"][:20_000])
        self.assertEqual(self.fetch("a.bin", Shelf.files["a.bin"]).read_bytes(), Shelf.files["a.bin"])
        self.assertEqual(Shelf.asked, [("a.bin", "bytes=20000-")])

    def test_skip_stops_it(self):
        with mock.patch.dict(os.environ, {"FOUNDER_OS_TOOLS_FROM": DEAD}), self.assertRaises(tools.Stopped):
            self.fetch("a.bin", b"x", stop=lambda: True)

    def test_only_https_or_this_machine_can_stand_in_for_the_address(self):
        for bad in ("http://example.com", "file:///c:/x", "http://127.0.0.1.example.com"):
            with self.subTest(bad=bad), mock.patch.dict(os.environ, {"FOUNDER_OS_TOOLS_FROM": bad}):
                with self.assertRaises(tools.ToolError):
                    tools.address("https://www.python.org/a.exe")


class FfmpegTests(ServedCase):
    def setUp(self):
        super().setUp()
        pack = io.BytesIO()
        with zipfile.ZipFile(pack, "w") as z:
            for name in ("bin/ffmpeg.exe", "bin/ffprobe.exe", "bin/ffplay.exe", "LICENSE", "README.txt", "doc/x.html"):
                z.writestr(f"ffmpeg-9.1-essentials_build/{name}", name)
            z.writestr("../../ffmpeg.exe/../evil.txt", "evil")
        body = pack.getvalue()
        Shelf.files["ffmpeg.zip"] = body
        self.list = dict(LIST, ffmpeg_windows_url="https://example.invalid/ffmpeg.zip",
                         ffmpeg_windows_sha256=sha(body), ffmpeg_windows_bytes=len(body))
        patch = mock.patch.object(tools.platform, "system", lambda: "Windows")
        patch.start()
        self.addCleanup(patch.stop)
        curl = tools._curl() if os.name == "nt" else shutil.which("curl")
        patch = mock.patch.object(tools, "_curl", lambda: curl)
        patch.start()
        self.addCleanup(patch.stop)

    def get(self, starts: str = "9.1") -> str:
        said = io.StringIO()
        with mock.patch.object(tools, "read_list", lambda: self.list), \
                mock.patch.object(tools, "ffmpeg_version", lambda exe, probe: starts if exe and "partial" in exe else ""), \
                mock.patch("sys.stdout", said):
            self.good = tools.get(["ffmpeg"], tools.Report(machine=True))
        return said.getvalue()

    def test_it_lands_in_one_folder_with_its_licence(self):
        out = self.get()
        self.assertTrue(self.good, out)
        self.assertIn("##progress ffmpeg 100", out)
        self.assertIn("##result ffmpeg ok", out)
        folder = f"ffmpeg-{LIST['ffmpeg_version']}"
        self.assertEqual(self.leftovers(), [f"{folder}/LICENSE", f"{folder}/README.txt",
                                            f"{folder}/bin/ffmpeg.exe", f"{folder}/bin/ffprobe.exe"])

    def test_a_tool_that_will_not_start_leaves_nothing_that_looks_ready(self):
        out = self.get(starts="")
        self.assertFalse(self.good)
        self.assertIn("##result ffmpeg failed It arrived and passed its check, but Windows did not let it start.", out)
        self.assertIsNone(tools._own_ffmpeg())
        self.assertFalse([p for p in self.leftovers() if p.startswith("ffmpeg-")])

    def test_only_this_process_sees_it(self):
        self.get()
        with mock.patch.dict(os.environ, {"PATH": "somewhere"}):
            tools.use()
            tools.use()
            self.assertEqual(os.environ["PATH"].split(os.pathsep),
                             [str(self.home / f"ffmpeg-{LIST['ffmpeg_version']}" / "bin"), "somewhere"])
        with mock.patch.dict(os.environ, {"PATH": "somewhere", "FOUNDER_OS_TOOLS_PRETEND_MISSING": "ffmpeg"}):
            tools.use()
            self.assertEqual(os.environ["PATH"], "somewhere")


def wheel(name: str, module: str) -> tuple[str, bytes]:
    """The smallest package pip will install: one module and its two record files."""
    body, info = io.BytesIO(), f"{module}-1.0.dist-info"
    with zipfile.ZipFile(body, "w") as z:
        z.writestr(f"{module}/__init__.py", "")
        z.writestr(f"{info}/METADATA", f"Metadata-Version: 2.1\nName: {name}\nVersion: 1.0\n")
        z.writestr(f"{info}/WHEEL", "Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: true\nTag: py3-none-any\n")
        z.writestr(f"{info}/RECORD", "")
    return f"{module}-1.0-py3-none-any.whl", body.getvalue()


@unittest.skipUnless(tools.importlib.util.find_spec("pip"), "this Python has no pip")
class WordsTests(ServedCase):
    def setUp(self):
        super().setUp()
        self.list = dict(LIST, words_packages=[], words_version="1.0", words_windows_bytes=1000, words_mac_bytes=1000)
        for name, module in (("faster-whisper", "faster_whisper"), ("onnxruntime", "onnxruntime")):
            file, body = wheel(name, module)
            Shelf.files[file] = body
            Shelf.files[f"simple/{name}/"] = f'<a href="/{file}">{file}</a>'.encode()
            self.list["words_packages"].append({"name": name, "version": "1.0", "sha256": [sha(body)]})

    def get(self, **patches) -> str:
        said = io.StringIO()
        patches = {"why_not": lambda tool, data: "", "_runtime_missing": lambda: False,
                   "read_list": lambda: self.list, "PIP_TRIES": 1, "words_version": lambda: "", **patches}
        with mock.patch.multiple(tools, **patches), mock.patch("sys.stdout", said):
            self.good = tools.get(["words"], tools.Report(machine=True))
        return said.getvalue()

    def test_pip_gets_the_pinned_set_into_its_own_folder(self):
        out = self.get()
        self.assertTrue(self.good, out)
        folder = self.home / f"words-1.0-{tools._python_tag()}"
        self.assertTrue((folder / "faster_whisper" / "__init__.py").is_file())
        self.assertFalse([p for p in self.leftovers() if p.startswith("downloads/")])
        tools.use()
        self.assertEqual(sys.path[0], str(folder))

    def test_a_package_that_is_not_the_checked_one_is_refused(self):
        self.list["words_packages"][1]["sha256"] = ["0" * 64]
        out = self.get()
        self.assertFalse(self.good)
        self.assertIn(f"##result words failed {tools.WRONG_FILE}", out)
        self.assertIsNone(tools._newest("words-*"))

    def test_a_computer_without_the_microsoft_runtime_is_told_where_it_is(self):
        out = self.get(_runtime_missing=lambda: True)
        self.assertFalse(self.good)
        self.assertIn(tools.RUNTIME_PAGE, out)
        self.assertEqual(Shelf.asked, [], "nothing is downloaded that could not work")

    def test_the_runtime_is_looked_for_by_its_files(self):
        windows = self.tmp / "Windows"
        (windows / "System32").mkdir(parents=True)
        with mock.patch.object(tools.platform, "system", lambda: "Windows"), \
                mock.patch.dict(os.environ, {"SystemRoot": str(windows)}):
            self.assertTrue(tools._runtime_missing())
            for name in ("msvcp140.dll", "msvcp140_1.dll", "vcruntime140_1.dll"):
                (windows / "System32" / name).touch()
            self.assertFalse(tools._runtime_missing())


class WhatThisMachineCanDoTests(unittest.TestCase):
    def reason(self, tool: str, system: str, machine: str, version=(3, 14)) -> str:
        with mock.patch.object(tools.platform, "system", lambda: system), \
                mock.patch.object(tools.platform, "machine", lambda: machine), \
                mock.patch.object(tools, "_brew", lambda: None), \
                mock.patch.object(tools.sys, "version_info", (*version, 0)):
            return tools.why_not(tool, LIST)

    def test_a_tool_that_cannot_work_here_says_why(self):
        self.assertEqual(self.reason("words", "Windows", "AMD64"), "")
        self.assertEqual(self.reason("words", "Darwin", "arm64", (3, 11)), "")
        self.assertIn("3.15", self.reason("words", "Windows", "AMD64", (3, 15)))
        self.assertIn("3.10", self.reason("words", "Windows", "AMD64", (3, 10)))
        self.assertIn("Intel", self.reason("words", "Darwin", "x86_64"))
        self.assertIn("this kind of Windows", self.reason("words", "Windows", "ARM64"))
        self.assertEqual(self.reason("ffmpeg", "Windows", "AMD64"), "")
        self.assertIn("Homebrew", self.reason("ffmpeg", "Darwin", "arm64"))
        self.assertIn("apt install ffmpeg", self.reason("ffmpeg", "Linux", "x86_64"))

    def test_how_names_one_command_and_its_size(self):
        with mock.patch.object(tools.platform, "system", lambda: "Windows"), \
                mock.patch.object(tools, "why_not", lambda tool, data: ""):
            for tool, size in (("ffmpeg", "119 MB"), ("words", "87 MB")):
                command, about = tools.how(tool)
                self.assertTrue(command.endswith(f"scripts/get_tools.py get {tool}"), command)
                self.assertIn(size, about)

    def test_pretend_missing_is_what_check_reports(self):
        with mock.patch.dict(os.environ, {"FOUNDER_OS_TOOLS_PRETEND_MISSING": "ffmpeg,words"}):
            found = tools.check()
        self.assertEqual(found["python"]["state"], "have")
        for tool in ("ffmpeg", "words"):
            self.assertIn(found[tool]["state"], ("missing", "cannot"))

    def test_an_ffmpeg_that_cannot_draw_captions_is_not_ready(self):
        def answers(filters: str, encoders: str = " V....D libx264  H.264"):
            return lambda cmd, timeout=60: {"-version": "ffmpeg version 9.1-essentials_build-www.x.dev Copyright",
                                            "-encoders": encoders, "-filters": filters}[cmd[-1]]
        with mock.patch.object(tools, "_output", answers(" .. subtitles  V->V")):
            self.assertEqual(tools.ffmpeg_version("a", "b"), "9.1")
            self.assertEqual(tools.ffmpeg_version("a", None), "")
        with mock.patch.object(tools, "_output", answers(" .. scale  V->V")):
            self.assertEqual(tools.ffmpeg_version("a", "b"), "")


class DoorCase(ServedCase):
    """A copy of the scripts in a folder of its own, run the way the start files run them."""

    def setUp(self):
        super().setUp()
        self.root = self.tmp / "Founder OS"
        (self.root / "scripts").mkdir(parents=True)
        for name in ("get-tools.ps1", "get-tools.sh", "get_tools.py", "tools.json"):
            shutil.copy(SCRIPTS / name, self.root / "scripts" / name)
        self.env = dict(os.environ, FOUNDER_OS_TOOLS_PRETEND_MISSING="python,ffmpeg,words",
                        FOUNDER_OS_TOOLS_FROM=DEAD)
        self.env.pop("FOUNDER_OS_NO_FORM", None)

    def offer(self) -> dict:
        kept = self.root / "state" / "tools-offer.json"
        return json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}

    def stand_in(self, prefix: str, name: str, body: bytes) -> None:
        """Point the copy's list at a harmless file served from this machine."""
        path = self.root / "scripts" / "tools.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update({f"{prefix}_url": f"https://example.invalid/{name}", f"{prefix}_sha256": sha(body),
                     f"{prefix}_bytes": len(body)})
        lines = [f"  {json.dumps(k)}: {json.dumps(v)}," for k, v in data.items() if k != "words_packages"]
        path.write_text("{\n" + "\n".join(lines) + '\n  "words_packages": []\n}\n', encoding="utf-8")
        Shelf.files[name] = body
        self.env["FOUNDER_OS_TOOLS_FROM"] = self.base


@unittest.skipUnless(os.name == "nt", "PowerShell's door is for Windows")
class WindowsDoorTests(DoorCase):
    def run_it(self, *args: str) -> subprocess.CompletedProcess:
        exe = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
        return subprocess.run([str(exe), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                               str(self.root / "scripts" / "get-tools.ps1"), *args],
                              env=self.env, capture_output=True, text=True, timeout=180,
                              stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)

    def test_check_reports_an_empty_machine_and_writes_nothing(self):
        done = self.run_it("-Check")
        self.assertEqual(done.stdout.split("\n")[:3], ["##missing python", "##missing ffmpeg", "##missing words"])
        self.assertEqual((done.returncode, self.offer()), (0, {}))

    def test_a_dead_address_is_one_plain_line_a_tool_and_asks_again_later(self):
        report = self.tmp / "report.txt"
        done = self.run_it("-Get", "python,ffmpeg,words", "-Report", str(report))
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual([line[:23] for line in report.read_text(encoding="utf-8").splitlines()],
                         ["##result python failed ", "##result ffmpeg failed ", "##result words failed I"])
        self.assertIs(self.offer()["settled"], False)
        self.assertEqual(self.leftovers(), [])

    def test_a_wrong_python_file_is_deleted_and_never_run(self):
        self.stand_in("python_windows", "python.exe", b"the real one")
        Shelf.files["python.exe"] = b"another one"
        done = self.run_it("-Get", "python")
        self.assertEqual(done.returncode, 1)
        self.assertIn("so it was deleted and nothing in it ran", done.stdout)
        self.assertEqual(self.leftovers(), [])

    def test_a_python_installer_that_fails_says_so(self):
        # whoami.exe stands in for the installer: it refuses the switches and stops with 1.
        body = (Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe").read_bytes()
        self.stand_in("python_windows", "python.exe", body)
        done = self.run_it("-Get", "python")
        self.assertIn("Python did not arrive. Its own installer stopped with code 1.", done.stdout)
        self.assertEqual(self.leftovers(), [])

    def test_a_dropped_python_download_carries_on_from_what_came(self):
        body = (Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe").read_bytes()
        self.stand_in("python_windows", "python.exe", body)
        Shelf.drops["python.exe"] = 30_000
        done = self.run_it("-Get", "python")
        self.assertEqual(Shelf.asked, [("python.exe", ""), ("python.exe", "bytes=30000-")])
        self.assertIn("Its own installer stopped with code 1.", done.stdout, "the whole file passed its check")

    def test_python_is_installed_for_one_person_without_a_password(self):
        text = (SCRIPTS / "get-tools.ps1").read_text(encoding="ascii")
        self.assertIn("/quiet InstallAllUsers=0 Include_launcher=0 InstallLauncherAllUsers=0 PrependPath=1", text)

    def test_no_is_remembered_and_settles_it(self):
        self.run_it("-SaidNo", "ffmpeg,words")
        self.assertEqual((self.offer()["said_no"], self.offer()["settled"]), (["ffmpeg", "words"], False))
        self.run_it("-SaidNo", "python")
        self.assertEqual((self.offer()["said_no"], self.offer()["settled"]), (["python", "ffmpeg", "words"], True))
        # With every one refused there is nothing left to offer, so no window opens.
        self.assertEqual(self.run_it("-Ask").returncode, 0)

    def test_an_unknown_tool_is_refused(self):
        done = self.run_it("-Get", "pithon")
        self.assertEqual(done.returncode, 2)
        self.assertIn("Unknown tool 'pithon'", done.stderr)

    def test_a_scripted_run_is_asked_nothing(self):
        self.env["FOUNDER_OS_NO_FORM"] = "1"
        self.assertEqual(self.run_it("-Ask").returncode, 0)
        self.assertEqual(self.offer(), {})

    def test_the_window_can_be_drawn_without_showing_it(self):
        picture = self.tmp / "window.png"
        done = self.run_it("-Preview", str(picture))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(picture.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")


@unittest.skipUnless(BASH, "the Mac door needs bash")
class MacDoorTests(DoorCase):
    """The real script under bash, with stand-ins for the parts only a Mac has."""

    def setUp(self):
        super().setUp()
        self.stubs = self.tmp / "stubs"
        self.stubs.mkdir()
        self.stub("uname", 'if [ "${1:-}" = "-m" ]; then echo arm64; else echo Darwin; fi')
        self.stub("xcode-select", "exit 1")
        self.stub("brew", "exit 0")
        self.stub("open", 'echo "OPENED $1 ${2##*/}"')
        self.stub("osascript", "echo false")
        if BASH and subprocess.run([BASH, "-c", "command -v shasum"], capture_output=True,
                                     creationflags=NO_WINDOW).returncode:
            self.stub("shasum", '[ "$*" = "-a 256" ] || exit 2; exec sha256sum')
        # Git for Windows prepends its own uname before the incoming PATH.
        # Put the simulated Mac first inside bash, after its startup changes.
        self.env["BASH_ENV"] = str(self.root / "mac-env")
        (self.root / "mac-env").write_bytes(b'export PATH="$PWD/../stubs:$PATH"\n')
        self.env["PATH"] = str(self.stubs) + os.pathsep + self.env["PATH"]

    def stub(self, name: str, body: str) -> None:
        path = self.stubs / name
        path.write_bytes(f"#!/usr/bin/env bash\n{body}\n".encode("ascii"))
        path.chmod(0o755)

    def run_it(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([BASH, "scripts/get-tools.sh", *args], cwd=self.root, env=self.env,
                              capture_output=True, text=True, timeout=180, stdin=subprocess.DEVNULL,
                              creationflags=NO_WINDOW)

    def test_check_reports_an_empty_mac(self):
        self.assertEqual(self.run_it("check").stdout.split("\n")[:3],
                         ["missing python", "missing ffmpeg", "missing words"])

    def test_the_box_offers_each_with_its_size_without_preselection(self):
        self.stub("osascript", 'printf "%s" "$2" > "$0.asked"; echo false')
        self.run_it("ask")
        asked = (self.stubs / "osascript.asked").read_text(encoding="utf-8")
        items = re.search(r"choose from list (\{.*?\}) with title", asked).group(1)
        self.assertNotIn("default items", asked)
        self.assertIn("Python - runs the Founder OS scripts. About 75 MB. Asks for your Mac password", items)
        self.assertIn("faster-whisper - writes captions. About 57 MB, and 486 MB more the first time", items)
        self.assertIn("with multiple selections allowed", asked)

    def test_skip_is_remembered(self):
        self.assertEqual(self.run_it("ask").returncode, 0)
        self.assertEqual((self.offer()["said_no"], self.offer()["settled"]), (["python", "ffmpeg", "words"], True))
        self.stub("osascript", "echo ASKED AGAIN >&2; exit 1")
        self.assertNotIn("ASKED AGAIN", self.run_it("ask").stderr)

    def test_a_box_that_fails_to_open_answers_nothing(self):
        self.stub("osascript", "exit 1")
        self.assertEqual(self.run_it("ask").returncode, 0)
        self.assertEqual(self.offer(), {})

    def test_said_no_from_an_update_is_remembered(self):
        self.run_it("said-no", "ffmpeg", "words")
        self.assertEqual((self.offer()["said_no"], self.offer()["settled"]), (["ffmpeg", "words"], False))

    @unittest.skipUnless(CAN_FETCH, "needs curl and a SHA-256 utility")
    def test_python_opens_in_apples_installer_only_after_its_check(self):
        self.stand_in("python_mac", "python.pkg", b"p" * 4000)
        done = self.run_it("get", "python")
        self.assertIn("OPENED -W python.pkg", done.stdout)
        self.assertIn("It asks for your Mac password", done.stdout)
        # Nothing was really installed, and it says that and not that it worked.
        self.assertIn("Python did not arrive", done.stdout)
        self.assertEqual(done.returncode, 1)

    @unittest.skipUnless(CAN_FETCH, "needs curl and a SHA-256 utility")
    def test_a_wrong_python_package_is_deleted_and_never_opened(self):
        self.stand_in("python_mac", "python.pkg", b"p" * 4000)
        Shelf.files["python.pkg"] = b"q" * 4000
        done = self.run_it("get", "python")
        self.assertNotIn("OPENED", done.stdout)
        self.assertIn("so it was deleted and nothing in it ran", done.stdout)
        self.assertEqual(self.leftovers(), [])


class StartFileTests(unittest.TestCase):
    """Both start files make the offer, before the search for the AI tool."""

    def test_the_offer_comes_before_the_tool_search(self):
        bat = (REPO / "Start Founder OS.bat").read_text(encoding="ascii")
        self.assertLess(bat.index("get-tools.ps1\" -Ask"), bat.index("if errorlevel 1 goto no_claude"))
        mac = (REPO / "Start Founder OS.command").read_text(encoding="ascii")
        self.assertLess(mac.index('bash "scripts/get-tools.sh" ask'), mac.index("! command -v claude"))

    @unittest.skipUnless(os.name == "nt", "the .bat runs only on Windows")
    def test_the_bat_asks_until_it_is_settled(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "Founder OS"
            (root / "scripts").mkdir(parents=True)
            (root / "state").mkdir()
            (root / "CLAUDE.md").write_text("x", encoding="utf-8")
            (root / "state" / "onboarding.json").write_text('{"tool":"claude"}', encoding="utf-8")
            (root / "scripts" / "get-tools.ps1").write_text('[Console]::Out.WriteLine("OFFERED")', encoding="ascii")
            text = (REPO / "Start Founder OS.bat").read_text(encoding="ascii")
            text = re.sub(r'(?m)^([ \t]*)start "" "https://[^"\r\n]+"[ \t]*$', r"\1rem", text)
            text = re.sub(r"(?m)^(\s*)pause\s*$", r"\1rem", text)
            text = re.sub(r"(?m)^([ \t]*)(claude|codex|gemini)\b", r"\1echo LAUNCH \2", text)
            (root / "Start Founder OS.bat").write_bytes(text.replace("\n", "\r\n").encode("ascii"))
            # A Python where python.org's installer puts it, and nowhere on PATH.
            python = Path(folder) / "local" / "Programs" / "Python" / "Python314"
            python.mkdir(parents=True)
            shutil.copy(Path(os.environ["SystemRoot"]) / "System32" / "where.exe", python / "python.exe")
            system = str(Path(os.environ["SystemRoot"]) / "System32")
            env = {"SystemRoot": os.environ["SystemRoot"], "PATHEXT": ".COM;.EXE;.BAT;.CMD",
                   "ComSpec": os.path.join(system, "cmd.exe"), "USERPROFILE": folder, "APPDATA": folder,
                   "LOCALAPPDATA": str(Path(folder) / "local"), "TEMP": folder, "TMP": folder,
                   "PATH": system + ";" + os.path.join(system, "WindowsPowerShell", "v1.0")}

            def run_it() -> str:
                done = subprocess.run(["cmd", "/d", "/c", str(root / "Start Founder OS.bat")], cwd=folder, env=env,
                                      stdin=subprocess.DEVNULL, capture_output=True, timeout=90,
                                      creationflags=NO_WINDOW)
                return done.stdout.decode("ascii", "replace")
            out = run_it()
            self.assertIn("OFFERED", out)
            self.assertIn("Python 3.11 or newer was not found", out)
            # settled counts only while a Python answers: where.exe cannot, so it still asks.
            (root / "state" / "tools-offer.json").write_text('{"settled":true,"said_no":[]}', encoding="ascii")
            self.assertIn("OFFERED", run_it())
            # With a Python that answers and nothing left to ask, it is quiet.
            if sys.version_info >= (3, 11):
                env["PATH"] += ";" + str(Path(sys.executable).parent)
                out = run_it()
                self.assertNotIn("OFFERED", out)
                self.assertNotIn("was not found on this machine", out)


class InstallerRecipeTests(unittest.TestCase):
    TOOLS = (REPO / ".github" / "installer" / "tools.iss").read_text(encoding="utf-8")
    MAIN = (REPO / ".github" / "installer" / "founder-os.iss").read_text(encoding="utf-8")

    def test_missing_video_tools_require_a_deliberate_choice(self):
        tasks = self.TOOLS.split("[Tasks]")[1].split("[Files]")[0]
        lines = [line for line in tasks.splitlines() if line.startswith("Name:")]
        self.assertEqual(len(lines), 3)
        for line, tool in zip(lines, ("python", "ffmpeg", "words")):
            self.assertIn(f'Name: "{tool}"', line)
            self.assertIn(f"Check: OfferTool('{tool}')", line)
            self.assertIn("MB}", line)
            self.assertEqual("unchecked" in line, tool != "python")
        self.assertIn("UpdateReadyMemo", self.TOOLS)
        self.assertIn("DisableReadyPage=no", self.MAIN)
        self.assertNotIn("default items $list", (SCRIPTS / "get-tools.sh").read_text(encoding="utf8"))
        self.assertIn("$b.Checked = ($t -eq 'python')", (SCRIPTS / "get-tools.ps1").read_text(encoding="utf8"))

    def test_a_silent_install_gets_nothing_unless_it_names_a_tool(self):
        self.assertIn("not WizardSilent or (ExpandConstant('{param:TASKS|}{param:MERGETASKS|}') <> '')", self.TOOLS)

    def test_the_tools_come_after_the_files_and_cannot_stop_them(self):
        self.assertRegex(self.MAIN, r"if CurStep = ssPostInstall then\s+GetTools")
        body = self.TOOLS.split("procedure GetTools(")[1]
        self.assertIn("except", body)
        self.assertNotIn("Abort", body)

    def test_the_installer_uses_the_same_script_as_the_start_file(self):
        for name in ("get-tools.ps1", "get_tools.py", "tools.json"):
            self.assertIn(f'Source: "{{#SourceDir}}\\scripts\\{name}"; Flags: dontcopy', self.TOOLS)
        self.assertIn('#include "tools.iss"', self.MAIN)

    def test_the_sizes_on_the_boxes_come_from_the_list(self):
        import build_release
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "scripts").mkdir()
            shutil.copy(SCRIPTS / "tools.json", Path(folder) / "scripts")
            self.assertEqual(build_release.tool_sizes(Path(folder)),
                             ["/DPythonMB=33", "/DFfmpegMB=119", "/DWordsMB=87", "/DModelMB=486",
                              "/DPythonBytes=33396784", "/DFfmpegBytes=119467219", "/DWordsBytes=87254012"])

    def test_no_page_or_message_promises_a_time(self):
        for name in (".github/installer/tools.iss", ".github/installer/founder-os.iss", "scripts/get_tools.py",
                     "scripts/get-tools.ps1", "scripts/get-tools.sh", "updates/1.60.0-tools-in-the-installer.md"):
            with self.subTest(name=name):
                self.assertIsNone(re.search(r"\b(minutes?|takes a|quick|fast(er)?(?!-whisper|_whisper))\b",
                                            (REPO / name).read_text(encoding="utf-8"), re.I))


if __name__ == "__main__":
    unittest.main()
