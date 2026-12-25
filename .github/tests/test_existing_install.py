"""What a founder who already runs an older version meets after an update.

Found on 23 Dec 2026 by running the documented commands on a 1.57 install: the
private archive refused every path its own guide gives, left brands out without a
word, and an older .gitignore let a save commit private buyer records.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


class ExistingInstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / "Founder OS"
        shutil.copytree(REPO / "templates/scripts", self.root / "scripts")

    def put(self, name, text="mine"):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def run_tool(self, tool, *args, data=None):
        return subprocess.run([sys.executable, "-B", f"scripts/{tool}.py", *map(str, args)], cwd=self.root,
                              capture_output=True, text=True, encoding="utf-8", timeout=60,
                              input=None if data is None else json.dumps(data))

    def ok(self, tool, *args, data=None):
        done = self.run_tool(tool, *args, data=data)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def archive(self):
        """The two commands exactly as docs/owner-recovery.md prints them."""
        for cmd in (("export", "../founder-records.zip"),
                    ("restore", "../founder-records.zip", "../recovered-records")):
            self.ok("owner_archive", *cmd, "--confirm", self.ok("owner_archive", *cmd)["revision"])
        return self.base / "recovered-records"

    def test_the_documented_archive_commands_bring_everything_back(self):
        kept = ("core/identity.md", "brands/acme/voice.yml", "MEMORY.md", "system/quarantine.md")
        for name in kept:
            self.put(name, "mine: " + name)
        out = self.archive()
        for name in kept:
            self.assertEqual((out / name).read_text(encoding="utf-8"), "mine: " + name)

    def test_what_is_left_out_is_named(self):
        self.put("core/identity.md")
        self.put("invoices/2026.md")
        self.put("CLAUDE.md")
        self.put("clients/acme/logo.psd")
        for i in range(60):
            self.put(f"clients/acme/site/part{i}/app.js")
        skipped = self.ok("owner_archive", "export", "../a.zip")["skipped"]
        self.assertIn("invoices/", skipped)
        self.assertIn("CLAUDE.md", skipped)
        self.assertIn("clients/acme/site/ (60 files)", skipped)
        self.assertNotIn("scripts/", skipped)
        self.assertLess(len(skipped), 10)

    def test_a_project_lock_file_does_not_stop_the_archive(self):
        self.put("clients/acme/site/yarn.lock")
        self.put("core/identity.md")
        self.ok("owner_archive", "export", "../a.zip")
        self.put("user/work/orchard.lock")
        stopped = self.run_tool("owner_archive", "export", "../a.zip")
        self.assertNotEqual(stopped.returncode, 0)
        self.assertIn("user/work/orchard.lock", stopped.stderr)

    def test_private_records_stay_out_of_history_under_an_older_gitignore(self):
        self.put(".gitignore", ".env\nstate/\n")
        for args in (("init", "-q"), ("config", "user.email", "a@example.com"), ("config", "user.name", "A")):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)
        entry = dict(kind="decline", id="no", date=date.today().isoformat(), source="call", note="Too wide", reason="fit")
        cmd = ("orchard", "shop-a", "--add")
        done = self.run_tool("buyer_journey", *cmd, data=entry)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.ok("buyer_journey", *cmd, "--confirm", json.loads(done.stdout)["revision"], data=entry)
        self.ok("cockpit_review", "capture", "--request", "one", "--text", "private draft")
        work = dict(kind="capacity", id="limits", date=date.today().isoformat(), minutes=15, committed=10,
                    budget="no spend", priority="Find a manager", blocker="access", until=date.today().isoformat())
        self.ok("founder_work", "orchard", "--add", "--confirm",
                self.ok("founder_work", "orchard", "--add", data=work)["revision"], data=work)
        patch = self.put("p.json", '{"voice": "plain"}')
        self.ok("work_profile", "orchard", "post", "--patch", patch, "--confirm",
                self.ok("work_profile", "orchard", "post", "--patch", patch)["revision"])
        for name in ("user/journeys/orchard/shop-a.json", "user/review/reviews.sqlite3", "user/work/orchard.json",
                     "user/preferences/orchard/post.json"):
            self.assertTrue((self.root / name).is_file(), name)
        subprocess.run(["git", "add", "-A"], cwd=self.root, check=True, capture_output=True)
        staged = subprocess.run(["git", "ls-files"], cwd=self.root, capture_output=True, text=True).stdout
        self.assertIn("scripts/", staged)
        self.assertNotIn("user/", staged)

    def test_a_save_cut_off_earlier_says_what_to_delete(self):
        self.put("user/work/orchard.lock", "")
        work = dict(kind="capacity", id="limits", date=date.today().isoformat(), minutes=15, committed=10,
                    budget="no spend", priority="Find a manager", blocker="access", until=date.today().isoformat())
        token = self.ok("founder_work", "orchard", "--add", data=work)["revision"]
        stopped = self.run_tool("founder_work", "orchard", "--add", "--confirm", token, data=work)
        self.assertIn("If nothing is running, delete", stopped.stderr)
        self.assertNotIn("Traceback", stopped.stderr)

    def test_the_coming_week_and_a_two_date_heading_keep_their_must_dos(self):
        self.put("context/decisions.md", "# Decisions\n")
        today = date(2026, 12, 25)
        for heading, shown in (("2026-12-28", True), ("2026-12-21 to 2026-12-27", True), ("2026-12-21", True),
                               ((today + timedelta(days=7)).isoformat(), False), ("2026-12-14", False)):
            with self.subTest(heading=heading):
                self.put("cadence/weekly-commitments.md", f"## Week of {heading}\n\n## Must Do\n- Call today\n")
                out = self.run_tool("brain-snapshot", "--root", self.root, "--today", today.isoformat()).stdout
                self.assertEqual("Call today" in out, shown, out[:400])
                if heading == "2026-12-28":
                    self.assertIn("## Upcoming week of 2026-12-28", out)
                    self.assertNotIn("## This week (must do)\n- Call today", out)

    def test_a_port_in_use_is_reported(self):
        """Windows let a second queue start on the same port and then showed the first one."""
        with HTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler) as busy:
            done = self.run_tool("cockpit_review", "--port", busy.server_port)
        self.assertNotEqual(done.returncode, 0)
        self.assertNotIn("Traceback", done.stderr)


if __name__ == "__main__":
    unittest.main()
