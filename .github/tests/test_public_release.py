"""No network, real records or downloads."""
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class PublicRelease(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "VERSION").write_text("1.9.0\n")

    def test_no_private_text_in_issue_or_log(self):
        token = "PRIVATE_CANARY"
        path = self.root / "report.json"
        env = dict(os.environ, GITHUB_ACTIONS="true", GITHUB_OUTPUT=str(self.root/"outputs"), AUDIT_FINDINGS_PATH=str(path), FOUNDEROS_PRIVATE_AUDIT_PATTERNS=json.dumps(
            [dict(label=token, pattern="DUMMY_MATCH")]))
        (self.root / "example.md").write_text("DUMMY_MATCH")
        def run(script):
            return subprocess.check_output([sys.executable, str(ROOT / ".github/scripts" / script)],
                cwd=self.root, text=True, stderr=subprocess.STDOUT, env=env)
        log = run("audit.py")
        report = json.loads(path.read_text())
        self.assertTrue(report["leakage_findings"])
        self.assertNotIn(token, path.read_text())
        self.assertNotIn("DUMMY_MATCH", path.read_text())
        report.update(commit=token, ref=token, actor=token, touched_high_impact=["README.md",token])
        report["leakage_findings"].append(dict(check="pii_names", pattern=token, matches=[token], count=2))
        for window in (None, dict(since=token, commits_scanned=2)):
            path.write_text(json.dumps(dict(report, scan_window=window)))
            body = run("format_issue.py")
            self.assertNotIn(token, body + log)
            self.assertNotIn("DUMMY_MATCH", body + log)
            self.assertIn("pii_names", body)
            self.assertIn("README.md", body)
            self.assertIn("2 match", body)

    def checker(self):
        path = ROOT / "scripts/release_check.py"
        self.assertTrue(path.exists())
        self.assertEqual(path.read_bytes(), (ROOT/"templates/scripts/release_check.py").read_bytes())
        return runpy.run_path(str(path))

    @staticmethod
    def release(v, size):
        return dict(tag_name="v"+v, assets=[dict(name="FounderOS-"+v+".zip", size=size, state="uploaded")])

    def test_sizes_and_difference(self):
        api = self.checker()
        def fetch(path):
            return self.release("1.10.0", 1500250) if path.endswith("latest") else self.release("1.9.0", 1500000)
        result = api["check"](self.root, fetch)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["files"]["zip"]["change_bytes"], 250)
        self.assertIn("250 B", result["message"])
        self.assertFalse((self.root/"state").exists())
        self.assertEqual(api["size"](2500), "2.5 KB")
        plan = api["tools"]("windows", ["ffmpeg","words"])
        self.assertEqual(plan["download_bytes"], 206721231)
        self.assertEqual(plan["later_bytes"], 486212372)
        self.assertTrue(api["tools"]("mac", ["ffmpeg"])["unknown"])
        self.assertEqual(api["host_system"](), {"win32": "windows", "darwin": "mac"}.get(sys.platform, "linux"))

    def test_bad_or_unpublished_release(self):
        api = self.checker()
        for fields in [dict(draft=True), dict(prerelease=True), dict(tag_name="v1.11.0-rc1"), dict(assets=[])]:
            with self.assertRaises(ValueError):
                api["check"](self.root, lambda _: dict(self.release("1.10.0",800), **fields))
        self.assertEqual(api["check"](self.root,lambda _:self.release("1.8.0",800))["status"], "ahead")
        (self.root/"VERSION").unlink()
        self.assertEqual(api["check"](self.root,lambda _:self.release("1.10.0",800))["status"], "unknown")

    def test_opt_in_daily_main_and_release(self):
        api = self.checker()
        calls = []
        tip, version = "a"*40, "1.9.0"
        def fetch(path):
            calls.append(path)
            if path == "commits/main":
                return dict(sha=tip)
            return self.release(version,1700000) if path.endswith("latest") else self.release("1.9.0",1500000)
        notice = api["notice"]
        self.assertEqual(notice(self.root,fetch,100000), "")
        self.assertFalse(calls)
        api["configure"](self.root, True)
        self.assertEqual(notice(self.root,fetch,100000), "")
        before = len(calls)
        self.assertEqual(notice(self.root,fetch,100001), "")
        self.assertEqual(len(calls), before)
        tip = "b"*40
        self.assertIn("main",notice(self.root,fetch,200000))
        version = "1.10.0"
        self.assertIn("1.10.0",notice(self.root,fetch,300000))
        self.assertEqual(notice(self.root,fetch,400000), "")
        def offline(_):
            raise OSError
        self.assertEqual(notice(self.root,offline,500000), "")
        def interrupted(_):
            raise api["HTTPException"]("interrupted")
        self.assertEqual(notice(self.root, interrupted, 599999), "")
        api["configure"](self.root, False)
        before = len(calls)
        self.assertEqual(notice(self.root,fetch,700000), "")
        self.assertEqual(len(calls), before)
        self.assertEqual((self.root/"VERSION").read_text().strip(),"1.9.0")

    def test_install_and_open_paths(self):
        for name in ("Start Founder OS.bat", "Start Founder OS.command", "scripts/hooks/dispatch.py"):
            src = (ROOT/name).read_text(encoding="utf8")
            self.assertIn("release-notices.json", src)
            self.assertIn("release_check.py", src)
            self.assertIn("on-open", src)
        for name in ("skills/founder-os-setup/references/root-structure.md",
                     ".claude/commands/uninstall.md", "uninstall.sh", ".claude/commands/update.md"):
            self.assertIn("release_check.py", (ROOT/name).read_text(encoding="utf8"))

    def test_missing_size_and_invalid_release(self):
        api = self.checker()
        for bad in [dict(prerelease=True), dict(draft=True), dict(tag_name="../bad"), dict(assets=[])]:
            with self.assertRaises(ValueError):
                api["assets"]({**self.release("1.10.0", 999), **bad})
        self.assertEqual(api["size"](950), "950 B")
        self.assertEqual(api["size"](2500), "2.5 KB")
        def unavailable(path):
            if path.endswith("latest"):
                return self.release("1.10.0", 850)
            raise OSError
        report = api["check"](self.root, unavailable)
        self.assertIsNone(report["files"]["zip"]["change_bytes"])

    def test_review_covers_skipped_versions_and_excludes_future_packs(self):
        review = self.checker()["review"]
        (self.root / "CHANGELOG.md").write_text("## v1.11.0\n## v1.9.0\n## v1.8.0")
        packs = self.root / "updates"
        packs.mkdir()
        for v in ["1.11.0", "1.10.0", "1.8.0"]:
            (packs / (v + "-tools.md")).touch()
        rows = review(self.root, "1.8.0", "1.10.0")["releases"]
        self.assertEqual([r["version"] for r in rows], ["1.9.0", "1.10.0"])
        self.assertEqual(rows[1]["packs"], ["updates/1.10.0-tools.md"])
        self.assertEqual(rows[0]["changelog_lines"], [2])
        for name in review(ROOT)["also_review"]:
            self.assertTrue((ROOT / name).is_file(), name)
        with self.assertRaises(ValueError):
            review(self.root, "1.10.0", "1.8.0")
