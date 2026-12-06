from datetime import date, timedelta
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from query import decay_flag, hit_decay


class QueryDecayFieldTests(unittest.TestCase):
    def test_documented_and_legacy_fields_mark_expired_dates(self):
        yesterday = date.today() - timedelta(days=1)
        for field in ("Decay after", "decay_after", "- Decay after", "**Decay after**", "- **Decay after**"):
            with self.subTest(field=field):
                entry = f"## Example\n{field}: {yesterday}\n"
                self.assertEqual(decay_flag(entry), f"DECAY (past {yesterday})")
        self.assertEqual(decay_flag(f"**Decay after:** {yesterday}"), f"DECAY (past {yesterday})")

    def test_duration_uses_an_entry_anchor(self):
        yesterday = date.today() - timedelta(days=1)
        start = yesterday - timedelta(days=14)
        for anchor in ("First observed:", "- Date parked:", "## Flag opened"):
            with self.subTest(anchor=anchor):
                entry = f"{anchor} {start}\n- Decay after: 14d"
                self.assertEqual(decay_flag(entry), f"DECAY (past {yesterday})")
        self.assertIsNone(decay_flag("- Decay after: 14d"))

    def test_first_observed_wins_even_when_it_follows_the_duration(self):
        today = date.today()
        entry = f"## 2000-01-01\nDate parked: 2000-01-02\nDecay after: 14d\nFirst observed: {today - timedelta(days=14)}"
        self.assertEqual(decay_flag(entry), f"DECAY soon ({today})")


class HitDecayTests(unittest.TestCase):
    """A search hit is labelled from its own entry, never from the top of the file."""

    def setUp(self):
        today = date.today()
        self.old_start = today - timedelta(days=60)
        self.old_due = self.old_start + timedelta(days=14)
        self.new_start = today - timedelta(days=1)
        self.two_entries = (
            f"## {self.old_start} - Supplier keeps slipping\n"
            f"- First observed: {self.old_start}\n- Decay after: 14d\n- The oven supplier moved the date again\n\n"
            f"## {self.new_start} - Parked: second kitchen\n"
            f"- Date parked: {self.new_start}\n- Decay after: 14d\n- Not this quarter, rent is too high\n"
        )

    def test_a_fresh_entry_is_not_given_an_older_entrys_date(self):
        self.assertIsNone(hit_decay(self.two_entries, "- Not this quarter, rent is too high", None))

    def test_the_expired_entry_keeps_its_own_label(self):
        self.assertEqual(hit_decay(self.two_entries, "- The oven supplier moved the date again", None),
                         f"DECAY (past {self.old_due})")

    def test_a_hit_on_a_heading_is_scoped_to_that_entry(self):
        self.assertEqual(hit_decay(self.two_entries, f"{self.old_start} - Supplier keeps slipping", None),
                         f"DECAY (past {self.old_due})")
        self.assertIsNone(hit_decay(self.two_entries, f"{self.new_start} - Parked: second kitchen", None))

    def test_a_format_line_in_the_header_does_not_hide_a_real_entry(self):
        header = "# Flags\n\nFormat of an entry:\n- Decay after: <Nd, e.g. 90d>\n\n"
        self.assertEqual(hit_decay(header + self.two_entries, "- The oven supplier moved the date again", None),
                         f"DECAY (past {self.old_due})")

    def test_a_hit_above_every_entry_says_nothing(self):
        text = "# Flags\n\nA note about this file.\n\n" + self.two_entries
        self.assertIsNone(hit_decay(text, "A note about this file.", None))

    def test_a_date_in_the_frontmatter_covers_every_hit_in_the_file(self):
        yesterday = date.today() - timedelta(days=1)
        text = f"---\ndecay_after: {yesterday}\n---\n# One topic\n\nFirst part\n\n## Detail\nSecond part\n"
        self.assertEqual(hit_decay(text, "Second part", None), f"DECAY (past {yesterday})")

    def test_a_line_that_is_not_in_the_file_says_nothing(self):
        self.assertIsNone(hit_decay(self.two_entries, "words that are nowhere in it", None))
