"""Exercise the shipped templates with synthetic data and isolated workspaces."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import artifact_review
import build_release
from cockpit_review import Workspace, queue_items
import work_profile


class SetupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.launcher = self.root / "scripts" / "work_profile.py"
        self.launcher.parent.mkdir()
        shutil.copy(ROOT / "templates/scripts/work_profile.py", self.launcher)

    def profile(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(self.launcher), *args], cwd=self.root,
                                capture_output=True, encoding="utf-8")
        if not ok:
            self.assertNotEqual(result.returncode, 0)
            return result.stderr
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def apply(self, business, kind, **fields):
        args = [business, kind]
        if fields:
            (self.root / "patch.json").write_text(json.dumps(fields), encoding="utf-8")
            args += ["--patch", "patch.json"]
        else:
            args.append("--reset")
        proposal = self.profile(*args)
        self.assertFalse(proposal["saved"])
        self.profile(*args, "--confirm", proposal["revision"])

    def test_business_scope_format_correction_and_reset(self):
        self.assertEqual(self.profile("shop", "video")["effective"], {})
        self.assertFalse((self.root / "user").exists())
        self.apply("shop", "general", voice="quiet", audience="bakers")
        self.apply("studio", "video", voice="مرحبا")
        self.apply("shop", "video", voice="direct", sound="no music")
        self.assertEqual(self.profile("shop", "post")["effective"]["voice"], "quiet")
        self.assertEqual(self.profile("shop", "video")["effective"]["voice"], "direct")
        self.apply("shop", "video", voice=None)
        self.assertEqual(self.profile("shop", "video")["effective"],
                         {"voice": "quiet", "sound": "no music", "audience": "bakers"})
        self.apply("shop", "video")
        self.assertEqual(self.profile("shop", "video")["before"], {})
        self.assertEqual(self.profile("studio", "video")["effective"], {"voice": "مرحبا"})

    def test_change_editor_without_resetting_style_or_other_business(self):
        self.apply("shop", "general", audience="managers")
        self.apply("shop", "video", tools="Local editor", look="Still captions")
        self.apply("studio", "video", tools="Another editor")
        self.apply("shop", "video", tools="Premiere Pro")
        self.assertEqual(self.profile("shop", "video")["effective"],
                         dict(tools="Premiere Pro", look="Still captions", audience="managers"))
        self.assertEqual(self.profile("studio", "video")["effective"], dict(tools="Another editor"))
        self.assertEqual(self.profile("shop", "post")["effective"], dict(audience="managers"))

    def test_new_defaults_require_new_preview(self):
        self.apply("shop", "video", look="large captions")
        old = self.profile("shop", "video", "--reset")
        self.apply("shop", "general", audience="visitors")
        error = self.profile("shop", "video", "--reset", "--confirm", old["revision"], ok=False)
        self.assertIn("changed", error)
        self.assertEqual(self.profile("shop", "video")["before"]["look"], "large captions")

    def test_invalid_input_leaves_preferences_intact(self):
        for value in ("../shop", "con", "lpt1", "A/B", ""):
            with self.assertRaises(ValueError):
                work_profile.preview(self.root, value, "post")
        for bad in ({"publish": True}, {"tools": ["x"]}, {"look": ""}):
            with self.assertRaises(ValueError):
                work_profile.preview(self.root, "shop", "post", bad)
        self.apply("shop", "post", look="blue")
        target = self.root / "user/preferences/shop/post.json"
        target.write_text("{broken", encoding="utf-8")
        self.profile("shop", "post", "--reset", "--confirm", "wrong", ok=False)
        self.assertEqual(target.read_text(), "{broken")

    def test_reinstall_preserves_records_and_templates_match(self):
        self.apply("shop", "post", avoid="jargon")
        workspace = Workspace(self.root / "user/review")
        workspace.capture("retry", "Draft")
        for name in ("work_profile", "cockpit_review", "artifact_review", "review_page", "query", "where"):
            source = ROOT / "templates/scripts" / (name + ".py")
            self.assertEqual(source.read_bytes(), (ROOT / "scripts" / source.name).read_bytes())
            shutil.copy(source, self.launcher.parent)
        self.assertEqual(self.profile("shop", "post")["effective"], {"avoid": "jargon"})
        self.assertEqual(Workspace(workspace.root).drafts(), {"retry": "Draft"})

    def test_caption_destination_and_related_file(self):
        work = Workspace(self.root)
        (work.media / "poster.png").write_bytes(b"synthetic")
        copy = work.media / "caption.txt"
        copy.write_text("Draft 1", encoding="utf-8")
        item = work.add("Poster", "media/poster.png", "launch", None, "Feed", "media/caption.txt")
        other = work.add("Cover", "media/poster.png", "launch", None)

        def request():
            data = artifact_review.describe(work.cards()[0], self.root, [work.media])
            return dict(id=item, revision=data["revision"], action="approve", sequence=data["sequence"])

        stale = request()
        copy.write_text("Draft 2", encoding="utf-8")
        with self.assertRaises(ValueError):
            work.decide(stale)
        receipt = work.decide(request())
        self.assertEqual((receipt["destination"], receipt["next"]), ("Feed", other))
        copy.unlink()
        self.assertFalse(any(c["id"] == item and active for c, _, active in queue_items(work)))
        with self.assertRaises(ValueError):
            work.decide(stale)

    def test_git_excludes_review_data_and_preferences(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        shutil.copy(ROOT / "templates/operator.gitignore", self.root / ".gitignore")
        for target in ("user/preferences/shop/post.json", "user/review/media/film.mp4",
                       "user/journeys/shop/buyer.json", "user/routines.json", "user/work/shop.json",
                       "user/review/reviews.sqlite3", "user/review/reviews.sqlite3-journal"):
            subprocess.run(["git", "check-ignore", "-q", target], cwd=self.root, check=True)
            with self.assertRaises(SystemExit):
                build_release.refuse_excluded([target])
        for target in ("User/Review/file.txt", "core/story-bank.md", "content/video/a.mp4"):
            with self.assertRaises(SystemExit):
                build_release.refuse_excluded([target])

    def test_literal_queries_are_data(self):
        (self.root / "brain").mkdir()
        (self.root / "brain" / "log.md").write_text("# Founder notes\n", encoding="utf-8")
        text = "founder's $(echo x) --root / مرحبا"
        (self.root / "input.txt").write_text(text, encoding="utf-8-sig")
        for name, flag in (("where", "--query-file"), ("query", "--question-file")):
            tool = [sys.executable, str(ROOT / "scripts" / (name + ".py")), "--root", str(self.root)]
            literal = subprocess.run(tool + ["--", text], capture_output=True, cwd=self.root)
            file = subprocess.run(tool + [flag, "input.txt"], capture_output=True, cwd=self.root)
            self.assertEqual(file.returncode, 0, file.stderr)
            self.assertEqual(file.stdout, literal.stdout)
            self.assertEqual(file.returncode, literal.returncode)

    def test_skills_have_runtime_and_resolvable_tool_paths(self):
        for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
            with self.subTest(skill=path.parent.name):
                body = path.read_text(encoding="utf-8")
                self.assertRegex(body, r"(?m)^Runs on: (reasoning|local-writes|local-exec)\b")
                self.assertNotIn("<<", body)
                for ref in re.findall(r"(?<![\w/-])(?:scripts|templates|skills|rules)/[a-zA-Z0-9/_-]+\.(?:py|md|sh|ps1|yaml|json)\b", body):
                    self.assertTrue((ROOT / ref).is_file() or (ROOT / "templates" / ref).is_file(), ref)
