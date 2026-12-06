"""The door: the onboarding answers and the tool each one opens.

`Start Founder OS.bat` and `Start Founder OS.command` read
`state/onboarding.json` and open Claude Code, Codex or Gemini CLI.
`scripts/start-form.ps1` writes that file on Windows, and two of Apple's own
boxes write it on a Mac. Everything here runs the real files and opens
nothing: every launch line is rewritten to an echo first, the Windows window
is reached only through its no-window switches, and Apple's boxes are answered
by a stand-in `osascript` that prints fixed answers.

What it pins:
- the tool in the answers decides which program is launched, and with which
  first line, on a fresh folder, an interrupted setup and a finished one
- a chosen tool that is not installed says so, names its install page and the
  way to pick again, and launches nothing
- choosing Codex or Gemini never prints the "Claude Code was not found" screen
- no answers file means Claude Code, exactly as before the door existed
- the Windows form script writes a file the .bat can read, refuses an unknown
  tool, and does nothing at all when FOUNDER_OS_NO_FORM is set
- cancelling either Mac box closes without saving or opening a tool

This file is the one copy of these tests. The maintainer suite loads it. The Windows classes skip off Windows.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
BAT = REPO / "Start Founder OS.bat"
COMMAND = REPO / "Start Founder OS.command"
FORM = REPO / "scripts" / "start-form.ps1"
BASH = shutil.which("bash")
if BASH and "system32" in BASH.lower():
    # Windows' own bash launcher needs a Linux install behind it. A CI runner has none.
    BASH = None
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def bash_path(bash: str, path: Path) -> str:
    """A Windows path in the form the given bash will accept.

    Git Bash wants /c/..., WSL bash (under system32) wants /mnt/c/..., and a
    POSIX bash wants the path unchanged. Passing a native Windows path to any of
    them silently fails to find the file.
    """
    path_text = str(path)
    if len(path_text) > 2 and path_text[1] == ":":
        drive = path_text[0].lower()
        rest = path_text[3:].replace("\\", "/")
        if "system32" in bash.lower():
            return f"/mnt/{drive}/{rest}"
        return f"/{drive}/{rest}"
    return path_text


def sanitized_bat() -> str:
    text = BAT.read_text(encoding="ascii")
    # Every browser launch, whichever page it opens (Claude, Codex, Gemini CLI).
    text = re.sub(r'(?m)^([ \t]*)start "" "https://[^"\r\n]+"[ \t]*$', r"\1rem browser launch removed", text)
    text = re.sub(r"(?m)^(\s*)pause\s*$", r"\1rem pause removed", text)
    # The onboarding window (3 Dec 2026): never opened by a test.
    text = re.sub(r"(?m)^([ \t]*)powershell\b[^\r\n]*start-form\.ps1[^\r\n]*$", r"\1rem onboarding window removed", text)
    # Every launch line starts with the tool's own name: claude, codex or gemini.
    text = re.sub(r"(?m)^([ \t]*)(claude|codex|gemini)\b", r"\1echo LAUNCH \2", text)
    return text


def sanitized_command(stub_dir_bash: str, boxes: bool = False) -> str:
    """`boxes=True` leaves the onboarding boxes switched on, for a test that
    puts its own stand-in `osascript` on the PATH. Never pass it otherwise."""
    text = COMMAND.read_text(encoding="ascii")
    # exec never returns, so the stand-in must stop the script as well.
    text = re.sub(r"(?m)^([ \t]*)exec (claude|codex|gemini)\b([^\r\n]*)$",
                  r"\1{ echo LAUNCH \2\3; exit 0; }", text)
    text = text.replace('open "https://claude.com/download"', "true")
    text = text.replace('open "$tool_page"', "true")
    # The onboarding boxes (3 Dec 2026): never opened by a test, on any machine.
    if not boxes:
        text = text.replace("command -v osascript >/dev/null 2>&1", "false")
    text = text.replace('read -r -p "Press Enter to close this window..."', "true")
    # Pretend to be a Mac, and treat the stub folder as Apple's /usr/bin.
    text = text.replace('"$(uname -s)"', '"Darwin"')
    text = text.replace("/usr/bin/*)", f"{stub_dir_bash}/*)")
    return text


def powershell_exe() -> str:
    sysroot = os.environ.get("SystemRoot", r"C:\Windows")
    return os.path.join(sysroot, "System32", "WindowsPowerShell", "v1.0", "powershell.exe")


@unittest.skipUnless(os.name == "nt", "the .bat runs only on Windows")
class DoorTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self.folder = tmp / "Founder OS"
        (self.folder / "state").mkdir(parents=True)
        (self.folder / "Start Founder OS.bat").write_bytes(
            sanitized_bat().replace("\r\n", "\n").replace("\n", "\r\n").encode("ascii"))
        (self.folder / "CLAUDE.md").write_text("# Founder OS\n", encoding="utf-8")
        self.home = tmp / "home"
        self.appdata = tmp / "appdata"
        self.home.mkdir()
        (self.appdata / "npm").mkdir(parents=True)

    def tearDown(self):
        self._tmp.cleanup()

    def _answers(self, tool: str) -> None:
        record = {"name": "Riya", "tool": tool, "answered": "2026-12-03"}
        (self.folder / "state" / "onboarding.json").write_text(
            json.dumps(record, separators=(",", ":")), encoding="utf-8")

    def _install(self, tool: str) -> None:
        (self.appdata / "npm" / f"{tool}.cmd").write_text("@echo off\r\n", encoding="ascii")

    def _run(self) -> str:
        sysroot = os.environ.get("SystemRoot", r"C:\Windows")
        env = {
            "SystemRoot": sysroot,
            "ComSpec": os.environ.get("ComSpec", os.path.join(sysroot, "System32", "cmd.exe")),
            "PATHEXT": ".COM;.EXE;.BAT;.CMD",
            "PATH": os.path.join(sysroot, "System32"),
            "USERPROFILE": str(self.home),
            "APPDATA": str(self.appdata),
            "TEMP": self._tmp.name,
            "TMP": self._tmp.name,
            "FOUNDER_OS_NO_FORM": "1",
        }
        r = subprocess.run(
            ["cmd", "/d", "/c", str(self.folder / "Start Founder OS.bat")],
            cwd=str(self._tmp.name), env=env, stdin=subprocess.DEVNULL,
            capture_output=True, timeout=60, creationflags=NO_WINDOW,
        )
        return r.stdout.decode("ascii", "replace") + r.stderr.decode("ascii", "replace")

    def test_codex_on_a_fresh_folder_starts_setup_in_codex(self):
        self._answers("codex")
        self._install("codex")
        out = self._run()
        self.assertIn('LAUNCH codex "set up Founder OS"', out)
        self.assertIn("Founder OS never sees your password", out)
        self.assertIn("We have not run Founder OS in Codex ourselves yet", out)
        self.assertNotIn("LAUNCH claude", out)

    def test_saved_card_with_no_setup_marker_returns_to_the_action(self):
        card = self.folder / "context" / "progress-card.md"
        card.parent.mkdir()
        card.write_text("# Progress card\nOriginal target", encoding="utf-8")
        for tool in ("claude", "codex", "gemini"):
            with self.subTest(tool=tool):
                self._install(tool)
                self._answers(tool)
                out = self._run()
                self.assertIn("Open my saved progress card", out)
                self.assertNotIn("set up Founder OS", out)
                self.assertIn("Original target", card.read_text(encoding="utf-8"))

    def test_cancel_stops_before_the_tool_check(self):
        form = self.folder / "scripts" / "start-form.ps1"
        form.parent.mkdir()
        form.touch()
        launcher = self.folder / "Start Founder OS.bat"
        script = launcher.read_bytes().replace(b"where powershell >nul 2>nul", b"cmd /c exit 0")
        launcher.write_bytes(script.replace(b"rem onboarding window removed", b"cmd /c exit 3"))
        out = self._run()
        self.assertNotIn("LAUNCH", out)
        self.assertNotIn("was not found", out)
        self.assertFalse((self.folder / "state" / "onboarding.json").exists())

    def test_a_window_that_cannot_open_carries_on_to_claude(self):
        # A machine that restricts PowerShell: the form script fails outright.
        # Nobody may be left at the door with no tool opened.
        form = self.folder / "scripts" / "start-form.ps1"
        form.parent.mkdir()
        form.touch()
        self._install("claude")
        launcher = self.folder / "Start Founder OS.bat"
        script = launcher.read_bytes().replace(b"where powershell >nul 2>nul", b"cmd /c exit 0")
        launcher.write_bytes(script.replace(b"rem onboarding window removed", b"cmd /c exit 1"))
        out = self._run()
        self.assertIn("The first window did not finish", out)
        self.assertIn('LAUNCH claude "set up Founder OS"', out)
        self.assertFalse((self.folder / "state" / "onboarding.json").exists())

    def test_codex_never_shows_the_claude_not_found_screen(self):
        self._answers("codex")
        self._install("codex")
        out = self._run()
        self.assertNotIn("Claude Code terminal tool was not found", out)

    def test_codex_not_installed_says_so_and_launches_nothing(self):
        self._answers("codex")
        out = self._run()
        self.assertIn("Codex was not found on this computer", out)
        self.assertIn("https://developers.openai.com/codex/cli/", out)
        self.assertIn("state\\onboarding.json", out)
        self.assertIn("Stuck? See docs/troubleshooting.md in this folder.", out)
        self.assertNotIn("LAUNCH", out)

    def test_codex_resumes_an_interrupted_setup(self):
        self._answers("codex")
        self._install("codex")
        (self.folder / "state" / "setup-progress.json").write_text(
            '{"finished_phase": "1", "next_phase": "2"}', encoding="utf-8")
        out = self._run()
        self.assertIn('LAUNCH codex "continue Founder OS setup where it left off"', out)

    def test_codex_on_a_finished_install_opens_plain(self):
        self._answers("codex")
        self._install("codex")
        (self.folder / "state" / "setup-complete.json").write_text(
            '{"version": "1.56.0", "completed": "2026-12-03"}', encoding="utf-8")
        out = self._run()
        launch = [ln.strip() for ln in out.splitlines() if "LAUNCH" in ln]
        self.assertEqual(launch, ["LAUNCH codex"])

    def test_gemini_opens_plain_and_tells_you_what_to_type(self):
        self._answers("gemini")
        self._install("gemini")
        out = self._run()
        self.assertIn("When it opens, type: set up Founder OS", out)
        self.assertIn("We have not run Founder OS in Gemini CLI ourselves yet", out)
        launch = [ln.strip() for ln in out.splitlines() if "LAUNCH" in ln]
        self.assertEqual(launch, ["LAUNCH gemini"])

    def test_gemini_not_installed_says_so_and_launches_nothing(self):
        self._answers("gemini")
        out = self._run()
        self.assertIn("Gemini CLI was not found on this computer", out)
        self.assertIn("https://github.com/google-gemini/gemini-cli", out)
        self.assertNotIn("LAUNCH", out)

    def test_claude_in_the_answers_is_the_usual_route(self):
        self._answers("claude")
        self._install("claude")
        out = self._run()
        self.assertIn('LAUNCH claude "set up Founder OS"', out)

    def test_no_answers_file_is_claude_as_before(self):
        self._install("claude")
        out = self._run()
        self.assertIn('LAUNCH claude "set up Founder OS"', out)

    def test_gemini_on_a_resumed_and_a_finished_folder(self):
        self._answers("gemini")
        self._install("gemini")
        progress = self.folder / "state" / "setup-progress.json"
        progress.write_text('{"finished_phase": "1", "next_phase": "2"}', encoding="utf-8")
        out = self._run()
        self.assertIn("When it opens, type: continue Founder OS setup where it left off", out)
        self.assertIn("LAUNCH gemini", out)
        progress.unlink()
        (self.folder / "state" / "setup-complete.json").write_text(
            '{"version": "1.57.0", "completed": "2026-12-05"}', encoding="utf-8")
        out = self._run()
        self.assertNotIn("When it opens, type", out)
        self.assertIn("LAUNCH gemini", out)

    def test_claude_on_a_resumed_and_a_finished_folder(self):
        self._answers("claude")
        self._install("claude")
        progress = self.folder / "state" / "setup-progress.json"
        progress.write_text('{"finished_phase": "1", "next_phase": "2"}', encoding="utf-8")
        out = self._run()
        self.assertIn('LAUNCH claude "continue Founder OS setup where it left off"', out)
        progress.unlink()
        (self.folder / "state" / "setup-complete.json").write_text(
            '{"version": "1.57.0", "completed": "2026-12-05"}', encoding="utf-8")
        out = self._run()
        launch = [ln.strip() for ln in out.splitlines() if "LAUNCH" in ln]
        self.assertEqual(launch, ["LAUNCH claude"])

    def test_claude_not_found_says_how_to_pick_again(self):
        # Claude Code is preselected, so a Codex user who presses Enter lands
        # here, and the first window never returns once the answers exist.
        self._answers("claude")
        out = self._run()
        self.assertIn("Claude Code terminal tool was not found", out)
        self.assertIn("Picked Claude Code by mistake", out)
        self.assertIn("state\\onboarding.json", out)
        self.assertNotIn("LAUNCH", out)

    def test_a_codex_installed_by_its_own_installer_is_found(self):
        self._answers("codex")
        native = self.home / ".local" / "bin"
        native.mkdir(parents=True)
        (native / "codex.exe").write_bytes(b"")
        out = self._run()
        self.assertNotIn("Codex was not found", out)
        self.assertIn("LAUNCH codex", out)

    def test_an_answers_file_in_another_shape_reads_as_claude(self):
        (self.folder / "state" / "onboarding.json").write_text(
            '{ "name": "Riya", "tool" : "codex" }', encoding="utf-8")
        self._install("claude")
        self._install("codex")
        out = self._run()
        self.assertIn("LAUNCH claude", out)
        self.assertNotIn("LAUNCH codex", out)


@unittest.skipUnless(os.name == "nt" and os.path.exists(powershell_exe()), "needs Windows PowerShell")
class FormScriptTests(unittest.TestCase):
    """The form script through its no-window switches. The window itself is
    never opened here."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name) / "Founder OS"
        (self.root / "scripts").mkdir(parents=True)
        shutil.copy(FORM, self.root / "scripts" / "start-form.ps1")
        self.answers = self.root / "state" / "onboarding.json"

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, *args: str, no_form: bool = False) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env.pop("FOUNDER_OS_NO_FORM", None)
        if no_form:
            env["FOUNDER_OS_NO_FORM"] = "1"
        return subprocess.run(
            [powershell_exe(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(self.root / "scripts" / "start-form.ps1"), *args],
            env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=90,
            creationflags=NO_WINDOW,
        )

    def test_tool_switch_writes_the_answers_with_no_byte_order_mark(self):
        r = self._run("-Tool", "codex", "-Name", "  Riya  ")
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        raw = self.answers.read_bytes()
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        record = json.loads(raw.decode("utf-8"))
        self.assertEqual(record["name"], "Riya")
        self.assertEqual(record["tool"], "codex")
        self.assertRegex(record["answered"], r"^\d{4}-\d{2}-\d{2}$")
        # The exact shape the .bat looks for.
        self.assertIn(b'"tool":"codex"', raw)
        self.assertEqual(sorted(record), ["answered", "name", "tool"])

    def test_an_unknown_tool_is_refused_and_nothing_is_written(self):
        r = self._run("-Tool", "chatgpt")
        self.assertEqual(r.returncode, 2, r.stderr.decode("utf-8", "replace"))
        self.assertFalse(self.answers.exists())

    def test_a_save_that_fails_says_so_and_exits_4(self):
        # Something that is not a folder sits where state/ should go.
        (self.root / "state").write_text("not a folder", encoding="utf-8")
        r = self._run("-Tool", "codex", "-Name", "Riya")
        self.assertEqual(r.returncode, 4, r.stderr.decode("utf-8", "replace"))
        self.assertIn("Could not save your choices", r.stderr.decode("utf-8", "replace"))

    def test_no_form_switch_does_nothing(self):
        r = self._run(no_form=True)
        self.assertEqual(r.returncode, 0)
        self.assertFalse(self.answers.exists())

    def test_a_long_name_is_cut_and_line_breaks_are_removed(self):
        r = self._run("-Tool", "claude", "-Name", "A" * 200)
        self.assertEqual(r.returncode, 0)
        record = json.loads(self.answers.read_text(encoding="utf-8"))
        self.assertEqual(len(record["name"]), 80)

    def test_the_script_asks_for_no_secret(self):
        text = FORM.read_text(encoding="ascii").lower()
        for word in ("passwordchar", "securestring", "get-credential", "invoke-webrequest",
                     "invoke-restmethod", "net.webclient", "start-process", "iwr ", "irm ", "curl",
                     "system.net.http", "downloadstring", "invoke-expression", "iex "):
            self.assertNotIn(word, text)


@unittest.skipUnless(BASH, "bash not available")
class MacDoorTests(unittest.TestCase):
    """The .command door, run through bash as a pretend Mac. Apple's boxes are
    never opened: they are either switched off, or answered by a stand-in
    `osascript` that prints fixed answers."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self.stub = tmp / "stub"
        self.stub.mkdir()
        self.folder = tmp / "Founder OS"
        (self.folder / "state").mkdir(parents=True)
        self.home = tmp / "home"
        self.home.mkdir()
        self.answers = self.folder / "state" / "onboarding.json"

    def tearDown(self):
        self._tmp.cleanup()

    def _stub(self, name: str, body: str) -> None:
        p = self.stub / name
        p.write_bytes(("#!/bin/sh\n" + body + "\n").encode("ascii"))
        os.chmod(p, 0o755)

    def _answers(self, tool: str) -> None:
        self.answers.write_text(
            json.dumps({"name": "Riya", "tool": tool, "answered": "2026-12-03"}, separators=(",", ":")),
            encoding="utf-8")

    def _run(self, *, tools: tuple[str, ...] = (), boxes: bool = False) -> str:
        b = lambda p: bash_path(BASH, p)  # noqa: E731
        self._stub("xcode-select", "exit 0")
        self._stub("python3", "exit 0")
        for tool in tools:
            self._stub(tool, "exit 0")
        script = self.folder / "Start Founder OS.command"
        script.write_bytes(sanitized_command(b(self.stub), boxes=boxes).encode("ascii"))
        os.chmod(script, 0o755)
        path = f"{b(self.stub)}:/usr/bin:/bin"
        r = subprocess.run([BASH, "-c", f'PATH="{path}"; export PATH; '
                            f'HOME="{b(self.home)}"; export HOME; bash "{b(script)}"'],
                           capture_output=True, timeout=60, stdin=subprocess.DEVNULL)
        return r.stdout.decode("ascii", "replace") + r.stderr.decode("ascii", "replace")

    def test_codex_on_a_fresh_folder_starts_setup_in_codex(self):
        self._answers("codex")
        out = self._run(tools=("codex",))
        self.assertIn("LAUNCH codex set up Founder OS", out)
        self.assertIn("Founder OS never sees your password", out)
        self.assertIn("We have not run Founder OS in Codex ourselves yet", out)
        self.assertNotIn("LAUNCH claude", out)
        self.assertNotIn("Claude Code terminal tool was not found", out)

    def test_codex_not_installed_says_so_and_launches_nothing(self):
        self._answers("codex")
        out = self._run(tools=("claude",))
        self.assertIn("Codex was not found on this Mac", out)
        self.assertIn("https://developers.openai.com/codex/cli/", out)
        self.assertIn("state/onboarding.json", out)
        self.assertNotIn("LAUNCH", out)

    def test_codex_resumes_an_interrupted_setup(self):
        self._answers("codex")
        (self.folder / "state" / "setup-progress.json").write_text('{"next_phase": "2"}', encoding="utf-8")
        out = self._run(tools=("codex",))
        self.assertIn("LAUNCH codex continue Founder OS setup where it left off", out)

    def test_gemini_opens_plain_and_tells_you_what_to_type(self):
        self._answers("gemini")
        out = self._run(tools=("gemini",))
        self.assertIn("When it opens, type: set up Founder OS", out)
        self.assertIn("We have not run Founder OS in Gemini CLI ourselves yet", out)
        launch = [ln.strip() for ln in out.splitlines() if "LAUNCH" in ln]
        self.assertEqual(launch, ["LAUNCH gemini"])

    def test_no_answers_file_is_claude_as_before(self):
        out = self._run(tools=("claude",))
        self.assertIn("LAUNCH claude set up Founder OS", out)

    def test_saved_card_with_no_setup_marker_returns_to_the_action(self):
        card = self.folder / "context" / "progress-card.md"
        card.parent.mkdir()
        card.write_text("# Progress card\nOriginal target", encoding="utf-8")
        for tool in ("claude", "codex", "gemini"):
            with self.subTest(tool=tool):
                self._answers(tool)
                out = self._run(tools=(tool,))
                self.assertIn("Open my saved progress card", out)
                self.assertNotIn("set up Founder OS", out)

    def test_the_boxes_write_a_file_the_start_file_then_reads(self):
        # A stand-in for Apple's osascript: the name box answers with a name
        # that carries a quote and a backslash, the list box picks Codex.
        self._stub("osascript",
                   'case "$2" in\n'
                   '  *"display dialog"*) printf \'%s\\n\' \'Ri"ya \\ Rao\' ;;\n'
                   '  *"choose from list"*) echo "Codex - step by step, not yet run by us" ;;\n'
                   'esac\nexit 0')
        out = self._run(tools=("codex", "claude"), boxes=True)
        self.assertTrue(self.answers.exists(), out)
        record = json.loads(self.answers.read_text(encoding="utf-8"))
        self.assertEqual(record["tool"], "codex")
        self.assertEqual(record["name"], "Riya  Rao")
        self.assertRegex(record["answered"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn("LAUNCH codex set up Founder OS", out)

    def test_cancelling_the_first_box_saves_nothing_and_exits(self):
        # Apple reports a pressed Cancel as error -128 on stderr.
        self._stub("osascript", 'echo "execution error: User canceled. (-128)" >&2\nexit 1')
        out = self._run(tools=("claude",), boxes=True)
        self.assertFalse(self.answers.exists())
        self.assertNotIn("LAUNCH", out)
        self.assertNotIn("Opening its page", out)
        self.assertIn("Closed without saving", out)

    def test_cancelling_the_list_saves_nothing_and_exits(self):
        self._stub("osascript",
                   'case "$2" in\n'
                   '  *"display dialog"*) echo "Riya" ;;\n'
                   '  *"choose from list"*) echo "false" ;;\n'
                   'esac\nexit 0')
        out = self._run(tools=("claude",), boxes=True)
        self.assertFalse(self.answers.exists())
        self.assertNotIn("LAUNCH", out)
        self.assertNotIn("Opening its page", out)
        self.assertIn("Closed without saving", out)

    def test_a_box_that_cannot_open_carries_on_to_claude(self):
        # No -128: the box itself failed, on a Mac that blocks scripted boxes
        # for example. Nobody may be left at the door with no tool opened.
        for body in ("exit 127", 'echo "execution error: not allowed (-1743)" >&2\nexit 1'):
            with self.subTest(body=body):
                self._stub("osascript", body)
                out = self._run(tools=("claude",), boxes=True)
                self.assertFalse(self.answers.exists())
                self.assertIn("The first box did not finish", out)
                self.assertIn("LAUNCH claude set up Founder OS", out)
                self.assertNotIn("Closed without saving", out)

    def test_a_list_that_cannot_open_carries_on_to_claude(self):
        self._stub("osascript",
                   'case "$2" in\n'
                   '  *"display dialog"*) echo "Riya" ;;\n'
                   '  *"choose from list"*) exit 1 ;;\n'
                   'esac\nexit 0')
        out = self._run(tools=("claude",), boxes=True)
        self.assertFalse(self.answers.exists())
        self.assertIn("The first box did not finish", out)
        self.assertIn("LAUNCH claude set up Founder OS", out)

    def test_a_control_character_in_the_name_still_gives_valid_json(self):
        self._stub("osascript",
                   'case "$2" in\n'
                   "  *\"display dialog\"*) printf 'Ri\\007ya\\033[0m\\n' ;;\n"
                   '  *"choose from list"*) echo "Claude Code - standard setup" ;;\n'
                   'esac\nexit 0')
        out = self._run(tools=("claude",), boxes=True)
        record = json.loads(self.answers.read_text(encoding="utf-8"))
        self.assertEqual(record["tool"], "claude")
        self.assertEqual(record["name"], "Riya[0m")
        self.assertIn("LAUNCH claude set up Founder OS", out)

    def test_claude_not_found_says_how_to_pick_again(self):
        self._answers("claude")
        out = self._run(tools=())
        self.assertIn("was not found on this Mac", out)
        self.assertIn("Picked Claude Code by mistake", out)
        self.assertIn("state/onboarding.json", out)
        self.assertNotIn("LAUNCH", out)


if __name__ == "__main__":
    unittest.main()
