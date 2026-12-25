"""The skill refresh an update runs must never replace a skill the founder wrote.

A release can promote a name the founder already uses. In a rehearsal of 1.57 to
1.59, a founder's own `video-edit` was one refresh away from being deleted.
"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("skills_sync", REPO / "scripts" / "skills_sync.py")
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)


def skill(folder: Path, name: str, body: str) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {body}\n---\n{body}\n", encoding="utf-8")


class SkillsSyncTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.native = self.root / ".claude" / "skills"
        for name in ("today", "video-edit"):
            skill(self.root / "skills" / name, name, "shipped now")
        self.man = {"discoverable": ["today", "video-edit"], "never_touch": []}

    def body(self, name: str) -> str:
        return (self.native / name / "SKILL.md").read_text(encoding="utf-8")

    def check(self):
        return sync.check(self.root, self.man, user_skills_dir=self.root / "none")

    def test_a_founders_own_skill_survives_a_newly_promoted_name(self):
        skill(self.native / "video-edit", "video-edit", "mine")
        actions = sync.apply(self.root, self.man)
        self.assertIn("mine", self.body("video-edit"))
        self.assertTrue(any("kept your own video-edit" in a for a in actions), actions)
        errors, drift, warnings = self.check()
        self.assertEqual((errors, drift), ([], []))
        self.assertTrue(any("your own skill" in w for w in warnings))
        sync.apply(self.root, self.man)
        self.assertIn("mine", self.body("video-edit"))

    def test_an_unverified_legacy_copy_is_preserved(self):
        """Installs up to 1.57 have copies and no record of who wrote them."""
        skill(self.native / "today", "today", "shipped long ago")
        extra = self.native / "today" / "notes.md"
        extra.write_text("mine")
        for _ in range(2):
            sync.apply(self.root, self.man)
            self.assertIn("shipped long ago", self.body("today"))
            self.assertEqual(extra.read_text(), "mine")

    def test_edits_survive_a_refresh_and_removal(self):
        sync.apply(self.root, self.man)
        skill(self.native / "today", "today", "mine")
        (self.native / "video-edit" / "extra").write_text("keep")
        sync.apply(self.root, self.man)
        sync.apply(self.root, {"discoverable": []})
        self.assertIn("mine", self.body("today"))
        self.assertEqual((self.native / "video-edit" / "extra").read_text(), "keep")

    def test_old_name_list_does_not_prove_ownership(self):
        (self.root / "state").mkdir()
        (self.root / sync.COPY_RECORD).write_text('["video-edit"]')
        skill(self.native / "video-edit", "video-edit", "mine")
        sync.apply(self.root, self.man)
        self.assertIn("mine", self.body("video-edit"))

    def test_legacy_refresh_requires_both_a_name_and_verified_old_contents(self):
        (self.root / "state").mkdir()
        (self.root / sync.COPY_RECORD).write_text('["today"]')
        for name in ("today", "video-edit"):
            skill(self.native / name, name, "old public version")
        # Stand in for the published archive with two synthetic, known baselines.
        published = {name: sync.tree_digest(self.native / name) for name in ("today", "video-edit")}
        previous = getattr(sync, "LEGACY_DIGESTS", {})
        self.addCleanup(setattr, sync, "LEGACY_DIGESTS", previous)
        sync.LEGACY_DIGESTS = published
        sync.apply(self.root, self.man)
        self.assertIn("shipped now", self.body("today"))
        self.assertIn("old public version", self.body("video-edit"))
        self.assertIn("today", sync.our_copies(self.root))
        self.assertNotIn("video-edit", sync.our_copies(self.root))

    def test_an_edited_legacy_copy_is_preserved_even_with_a_known_name(self):
        (self.root / "state").mkdir()
        (self.root / sync.COPY_RECORD).write_text('["today"]')
        skill(self.native / "today", "today", "old public version")
        previous = getattr(sync, "LEGACY_DIGESTS", {})
        self.addCleanup(setattr, sync, "LEGACY_DIGESTS", previous)
        sync.LEGACY_DIGESTS = {"today": sync.tree_digest(self.native / "today")}
        (self.native / "today" / "mine.md").write_text("private addition")
        sync.apply(self.root, self.man)
        self.assertEqual((self.native / "today" / "mine.md").read_text(), "private addition")
        self.assertIn("old public version", self.body("today"))
        self.assertNotIn("today", sync.our_copies(self.root))

    def test_a_recorded_copy_is_refreshed_by_the_next_release(self):
        sync.apply(self.root, self.man)
        self.assertEqual(sorted(json.loads((self.root / sync.COPY_RECORD).read_text(encoding="utf-8"))),
                         ["today", "video-edit"])
        skill(self.root / "skills" / "video-edit", "video-edit", "shipped later")
        self.assertIn("updated video-edit", sync.apply(self.root, self.man))
        self.assertIn("shipped later", self.body("video-edit"))
        backups = list((self.root / "state" / "skill-backups").glob("*/video-edit/SKILL.md"))
        self.assertEqual(len(backups), 1)
        self.assertIn("shipped now", backups[0].read_text())

    def test_only_our_own_copy_is_removed_when_a_name_leaves_the_manifest(self):
        sync.apply(self.root, self.man)
        skill(self.root / "skills" / "linkedin-post", "linkedin-post", "shipped now")
        skill(self.native / "linkedin-post", "linkedin-post", "mine")
        sync.apply(self.root, {"discoverable": ["today"], "never_touch": []})
        self.assertFalse((self.native / "video-edit").exists())
        self.assertIn("mine", self.body("linkedin-post"))

    def test_a_broken_record_does_not_stop_the_refresh(self):
        (self.root / "state").mkdir()
        for text in ("", "{", "5", "[1, null]"):
            with self.subTest(text=text):
                (self.root / sync.COPY_RECORD).write_text(text, encoding="utf-8")
                self.assertFalse(sync.our_copies(self.root))

    def test_the_shipped_copies_match(self):
        self.assertEqual((REPO / "scripts/skills_sync.py").read_bytes(),
                         (REPO / "templates/scripts/skills_sync.py").read_bytes())


if __name__ == "__main__":
    unittest.main()
