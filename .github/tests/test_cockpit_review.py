"""Public install, decision and cross-session checks using synthetic work."""
import concurrent.futures
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import artifact_review as review
from cockpit_review import Workspace


class ReviewTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.work = Workspace(self.root)
        self.file = self.work.media / "report.txt"
        self.file.write_text("Draft one")
        self.key = self.work.add("Report", "media/report.txt", "launch", None)

    def decision(self):
        card = self.work.cards()[0]
        info = review.describe(card, self.root, [self.work.media])
        return dict(id=self.key, action="approve", revision=info["revision"], sequence=info["sequence"])

    def test_retry_and_changed_bytes(self):
        data = self.decision()
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            receipts = list(pool.map(self.work.decide, [data, data]))
        self.assertEqual(receipts[0], receipts[1])
        self.assertEqual(len(Workspace(self.root).cards()[0]["reviews"]), 1)
        self.file.write_text("Draft two")
        with self.assertRaises(ValueError):
            self.work.decide(data)
        self.work.decide(dict(self.decision(), action="changes", note="Check date"))
        self.assertEqual(self.work.cards()[0]["status"], "triage")

    def test_related_item_and_scope(self):
        self.work.add("Other", "media/report.txt", "other", None)
        related = self.work.add("Post", "media/report.txt", "launch", "Full caption")
        self.assertEqual(self.work.decide(self.decision())["next"], related)
        self.assertFalse(Workspace(self.root / "second").cards())
        with self.assertRaises(ValueError):
            self.work.add("Outside", "../example.txt", None, None)

    def test_capture_once_across_sessions(self):
        self.work.capture("drive-1", "Check the timetable")
        other = Workspace(self.root)
        other.capture("drive-1", "Check the timetable")
        self.assertEqual(other.drafts(), {"drive-1": "Check the timetable"})
        with self.assertRaises(ValueError):
            other.capture("drive-1", "Different")

    def test_templates(self):
        for name in ("artifact_review.py", "review_page.py", "cockpit_review.py"):
            self.assertEqual((ROOT / "scripts" / name).read_bytes(),
                             (ROOT / "templates/scripts" / name).read_bytes())
