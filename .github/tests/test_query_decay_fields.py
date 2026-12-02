from datetime import date, timedelta
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from query import decay_flag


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
