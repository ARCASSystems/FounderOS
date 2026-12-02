from datetime import date, timedelta
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from query import decay_flag


class QueryDecayFieldTests(unittest.TestCase):
    def test_documented_and_legacy_fields_mark_expired_dates(self):
        yesterday = date.today() - timedelta(days=1)
        for field in ("Decay after", "decay_after"):
            with self.subTest(field=field):
                entry = f"## Example\n{field}: {yesterday}\n"
                self.assertEqual(decay_flag(entry), f"DECAY (past {yesterday})")
