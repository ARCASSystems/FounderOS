"""The prompt hook's `[content]` note: which asks get it, and what it names.

Without it, a set-up install answered most asks for a post or a script with no
voice profile, story bank or skill opened.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "user-prompt-capture.py"


def install(root: Path, *, setup: bool = True, voice: str = "voice:\n  rhythm: short\n", stories: bool = True) -> Path:
    (root / "core").mkdir()
    (root / "brain").mkdir()
    (root / "CLAUDE.md").write_text("# Founder OS\n", encoding="utf-8")
    if setup:
        (root / "core/identity.md").write_text("# Identity\n", encoding="utf-8")
    if voice:
        (root / "core/voice-profile.yml").write_text(voice, encoding="utf-8")
    if stories:
        (root / "core/story-bank.md").write_text("# Stories\n", encoding="utf-8")
    return root


def ask(root: Path, prompt: str) -> str:
    """Run the hook as Claude Code does and return only the content note."""
    done = subprocess.run(
        [sys.executable, str(SCRIPT)], input=json.dumps({"prompt": prompt}),
        capture_output=True, text=True, encoding="utf-8", timeout=60,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(root), "PYTHONUTF8": "1"})
    if done.returncode != 0:
        raise AssertionError(done.stderr)
    return "\n".join(line for line in done.stdout.splitlines() if line.startswith("[content]"))


class ContentNudgeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = install(Path(self.tmp.name))

    def test_a_content_ask_names_the_founders_files_and_no_writing_guide(self):
        """A guide named here made the drafts flatter, so only the files are named."""
        for prompt in (
            "Write me a LinkedIn post about the van that died on a Thursday",
            "turn this voice note into a post for linkedin",
            "I want to record a 30 second reel for restaurant owners",
            "write a script for my next video",
            "what do I say on camera about this",
            "draft an instagram caption for this photo",
            "Write a post about our API launch",
            "Write a LinkedIn post about our API launch",
            "Write a LinkedIn post about our database migration",
            "Write me a 30-second script for Orchard",
            "Turn this Python tutorial into a reel",
        ):
            with self.subTest(prompt=prompt):
                note = ask(self.root, prompt)
                self.assertIn("core/voice-profile.yml", note)
                self.assertIn("core/story-bank.md", note)
                self.assertIn("core/identity.md", note)
                self.assertIn("In public line", note)
                self.assertIn("never quote one or take a fact from one", note)
                self.assertNotIn("skills/", note)

    def test_an_ask_for_ideas_goes_to_the_front_door(self):
        door = self.root / "skills/content-start/SKILL.md"
        door.parent.mkdir(parents=True)
        door.write_text("# Content Start\n", encoding="utf-8")
        for prompt in ("what should I post this week", "turn this idea into a week of content", "give me some content ideas"):
            with self.subTest(prompt=prompt):
                self.assertIn("skills/content-start/SKILL.md", ask(self.root, prompt))

    def test_a_plugin_install_is_not_sent_to_a_file_it_does_not_have(self):
        """There the skills live with the plugin, so the skill is named and no path is given."""
        note = ask(self.root, "what should I post this week")
        self.assertNotIn("skills/", note)
        self.assertIn("Use the content-start skill", note)

    def test_a_brand_voice_is_named_only_where_brands_exist(self):
        self.assertNotIn("brands/", ask(self.root, "write me a linkedin post"))
        (self.root / "brands").mkdir()
        self.assertIn("brands/<slug>/voice.yml", ask(self.root, "write me a linkedin post for the shop"))

    def test_other_work_gets_no_note(self):
        for prompt in (
            "write a Python script that renames these files",
            "Write a Python script to count LinkedIn posts",
            "Make a POST request to the captions API",
            "why does this POST request fail",
            "make a POST endpoint for the form",
            "write the post-mortem for the outage",
            "what is on my plate today",
            "draft an email to the landlord about the lease",
            "go to the post office and send the contract",
            "/founder-os:today",
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual("", ask(self.root, prompt))

    def test_nothing_before_setup(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual("", ask(install(Path(tmp), setup=False), "write me a linkedin post"))

    def test_an_empty_voice_profile_still_gets_a_draft(self):
        for voice in ("", "voice:\n  rhythm: {{RHYTHM}}\n", "voice:\n  rhythm: [CHOOSE ONE]\n"):
            with self.subTest(voice=voice), tempfile.TemporaryDirectory() as tmp:
                note = ask(install(Path(tmp), voice=voice, stories=False), "write me a linkedin post about today")
                self.assertIn("Still write the draft", note)
                self.assertIn("set up my voice profile", note)
                self.assertNotIn("core/voice-profile.yml", note)
                self.assertNotIn("core/story-bank.md", note)

    def test_the_shipped_copies_match(self):
        self.assertEqual(SCRIPT.read_bytes(), (REPO / "templates/scripts/user-prompt-capture.py").read_bytes())
        self.assertTrue((REPO / "skills/content-start/SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
