"""Run the portable commands in a fresh folder for each synthetic founder."""
from datetime import date, timedelta
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[2]
TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()


class Workflows(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / "Founder OS"
        shutil.copytree(ROOT / "templates/scripts", self.root / "scripts")
        for name in ("pipeline-start", "founder-next-move", "founder-coaching",
                     "content-start", "video-edit", "unit-economics", "delivery-start",
                     "meeting-prep", "pre-send-check", "knowledge-capture", "today"):
            shutil.copytree(ROOT / "skills" / name, self.root / "skills" / name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text, encoding="utf8")
        return path

    def cli(self, *args, tool="founder_work", data=None, fail=False):
        path = self.root / "scripts" / (tool + ".py")
        self.assertTrue(path.is_file(), "Missing installed command " + tool)
        p = subprocess.run([sys.executable, "-B", str(path), *map(str, args)],
                           cwd=self.root, capture_output=True, input=json.dumps(data),
                           encoding="utf8", timeout=40)
        if fail:
            self.assertNotEqual(p.returncode, 0, p.stdout)
            self.assertNotIn("Traceback", p.stderr)
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def save(self, kind, key, business="orchard", **values):
        entry = dict(kind=kind, id=key, date=TODAY, **values)
        p = self.cli(business, "--add", data=entry)
        return self.cli(business, "--add", "--confirm", p["revision"], data=entry)

    def test_time_and_budget_change_the_action_without_becoming_permanent(self):
        self.assertEqual(self.cli("orchard")["step"], "ask-capacity")
        self.save("capacity", "limits", minutes=15, committed=10, budget="no spend",
                  priority="Find a manager", blocker="access", until=TODAY)
        plan = self.cli("orchard")
        self.assertEqual(plan["step"], "access")
        self.assertLessEqual(plan["minutes"], 5)
        self.assertIn("manager", plan["priority"])
        self.assertIn("no spend", plan["limits"])
        self.save("capacity", "busy", minutes=10, committed=10, budget="limited",
                  priority="Interview", blocker="practice", until=TODAY)
        self.assertEqual(self.cli("orchard")["step"], "defer")
        self.write("user/work/orchard.json", json.dumps([dict(kind="capacity", id="old",
                   date=YESTERDAY, until=YESTERDAY, minutes=30, committed=0, budget="old",
                   priority="expired", blocker="access")]))
        self.assertEqual(self.cli("orchard")["step"], "ask-capacity")

    def test_first_session_and_return_use_one_venture(self):
        result = self.cli("orchard", "--start")
        self.assertEqual(result["step"], "ask-capacity")
        self.assertEqual(result["prompt"]["field"], "priority")
        self.assertIn("content", result["choices"])
        self.assertFalse((self.root / "user").exists())
        limits = dict(minutes=30, committed=20, budget="no spend", priority="Find managers",
                      blocker="discovery", until=TODAY)
        trial = self.cli("orchard", "--start", "--trial", data=limits)
        self.assertEqual(trial["minutes"], 10)
        self.assertIn("last time", trial["starter"].lower())
        self.assertFalse((self.root / "user").exists())
        self.save("capacity", "window", **limits)
        self.save("module", "job", job="buyers", enabled=True)
        resume = self.cli("orchard", "--start")
        self.assertEqual(resume["starter"], trial["starter"])
        self.assertEqual(resume["enabled"], ["buyers"])
        self.assertIn("conversation", resume["evidence"])
        self.assertNotIn("Find managers", json.dumps(self.cli("lake", "--start")))
        self.save("test", "reach", question="Ask one manager", target="One answer", due=TODAY)
        self.assertEqual(self.cli("orchard", "--start")["step"], "ask-result")
        self.save("result", "heard", test="reach", actual="No answer")
        self.assertEqual(self.cli("orchard", "--start")["step"], "decide")
        self.save("decision", "stop", test="reach", choice="stop", why="No access")
        self.assertEqual(self.cli("orchard", "--start")["step"], "paused")

    def test_first_draft_respects_unsaved_capacity_and_clearance(self):
        args = ("orchard", "--start", "--trial", "--job", "content", "--sample")
        limits = dict(minutes=30, committed=20, priority="Explain delays", budget="No spend", blocker="content")
        brief = dict(cleared=True, lines=["What changed?", "The delivery moved.", "Who needs to know?"])
        data = dict(capacity=limits, brief=brief)
        draft = self.cli(*args, data=data)
        self.assertEqual(draft["minutes"], 10)
        self.assertFalse(draft["saved"])
        self.assertFalse(draft["sample"]["published"])
        brief["cleared"] = False
        self.cli(*args, data=data, fail=True)
        limits["committed"] = 30
        busy = self.cli(*args, data=data)
        self.assertEqual(busy["step"], "defer")
        self.assertNotIn("sample", busy)
        self.assertFalse((self.root / "user").exists())

    def test_samples_only_use_cleared_copy_and_keep_private_notes_separate(self):
        self.write("user/preferences/orchard/video.json",
                   json.dumps({"tools": "My editor", "avoid": "Private coaching note"}))
        self.save("creative", "last", format="video", example="example", keep="quiet", avoid="flashes")
        brief = dict(cleared=True, lines=["When did your route change?", "A van broke down.",
                                        "Who updated the driver?"])
        for fmt in ("video", "post", "carousel"):
            args = ("orchard", "--job", "content", "--format", fmt, "--sample")
            result = self.cli(*args, data=brief)
            self.assertEqual(result["sample"]["copy"], "\n\n".join(brief["lines"]))
            self.assertFalse(result["sample"]["published"])
            if fmt == "video":
                self.assertEqual(result["sample"]["editor"], "My editor")
                self.assertEqual(result["sample"]["shots"][1]["caption"], brief["lines"][1])
                self.assertIsNone(result["sample"]["shots"][0]["source_time"])
                self.assertEqual(result["direction"]["keep"], "quiet")
            elif fmt == "carousel":
                self.assertEqual(result["sample"]["panels"][2]["copy"], brief["lines"][2])
            else:
                self.assertNotIn("My editor", json.dumps(result))
            self.cli(*args, data=dict(brief, cleared=False), fail=True)
        self.save("capacity", "ready", minutes=10, committed=0, priority="Explain",
                  budget="no spend", blocker="content", until=TODAY)
        guided = self.cli("orchard", "--start", "--job", "content", "--sample", data=brief)
        self.assertNotIn("prompt", guided)
        self.assertIn("review", guided["action"].lower())
        self.cli("orchard", "--job", "buyers", "--sample", data=brief, fail=True)
        self.assertFalse((self.root / "user/journeys").exists())
        self.save("test", "interview", question="Ask once", target="One answer", due=TODAY)
        paused = self.cli("orchard", "--job", "content", "--sample", data=brief)
        self.assertNotIn("sample", paused)
        self.assertEqual(paused["step"], "ask-result")

    def test_practice_reuses_feedback_without_inventing_progress(self):
        self.save("practice", "roleplay", skill="discovery", stage="rehearsal",
                  evidence="Asked a leading question", change="Ask for the last incident")
        plan = self.cli("orchard", "--job", "practice", "--skill", "discovery")
        self.assertIn("last incident", plan["action"])
        self.assertEqual(plan["practice"]["field_attempts"], 0)
        self.save("practice", "real", skill="discovery", stage="field",
                  evidence="Buyer described two missed deliveries", change="Ask who handled it")
        self.assertEqual(self.cli("orchard", "--job", "practice")["practice"]["field_attempts"], 1)
        self.assertNotIn("missed deliveries", json.dumps(self.cli("orchard", "--job", "practice",
                                                                   "--skill", "negotiation")))

    def test_buyer_evidence_changes_coaching_without_reopening_contact(self):
        def buyer(kind, key, **extra):
            return dict(id=key, date=TODAY, kind=kind, note="Synthetic observation",
                        source="meeting-" + key, **extra)
        path = "user/journeys/orchard/shop.json"
        rows = [buyer("objection", "pricing", reason="price")]
        self.write(path, json.dumps(rows))
        result = self.cli("orchard", "--job", "buyers", "--buyer", "shop")
        self.assertEqual(result["lesson"]["reason"], "price")
        self.assertIn("unit-economics", result["skills"])
        rows += [buyer("correction", "fix", replaces="pricing"), buyer("decline", "no")]
        self.write(path, json.dumps(rows))
        result = self.cli("orchard", "--job", "buyers", "--buyer", "shop")
        self.assertEqual(result["lesson"]["reason"], "unknown")
        self.assertEqual(result["step"], "closed")
        self.assertNotIn("unit-economics", result["skills"])
        self.write(path, json.dumps([buyer("opt_out", "stop")]))
        self.assertEqual(self.cli("orchard", "--buyer", "shop")["step"], "closed")

    def test_new_offer_and_resolved_objections(self):
        rows = []
        def add(kind, **fields):
            key = "item" + str(len(rows))
            rows.append(dict(id=key, date=TODAY, kind=kind, note="Observation", source=key, **fields))
        add("permission")
        add("offer", order="a")
        add("objection", reason="price")
        add("accepted", order="a")
        add("payment", order="a", verified=True, currency="USD", minor=200)
        add("delivered", order="a")
        path = "user/journeys/orchard/shop.json"
        self.write(path, json.dumps(rows))
        plan = self.cli("orchard", "--buyer", "shop")
        self.assertNotIn("unit-economics", plan["skills"])
        self.assertNotIn("next_test", plan["lesson"])
        self.assertIn("result", plan["action"])
        guide = self.cli("orchard", "--buyer", "shop", "--start")
        self.assertIn("result", guide["evidence"])
        add("offer", order="b", purchase="new")
        self.write(path, json.dumps(rows))
        self.assertIn("offer", self.cli("orchard", "--buyer", "shop")["action"])

    def test_editorial_decisions_follow_the_format_and_can_be_retracted(self):
        self.write("user/preferences/orchard/video.json", '{"tools":"Editor A"}')
        self.save("creative", "edit", format="video", example="cut-v2", keep="quiet captions",
                  avoid="long intro")
        result = self.cli("orchard", "--job", "content", "--format", "video")
        self.assertEqual(result["direction"]["keep"], "quiet captions")
        self.assertEqual(result["preferences"]["tools"], "Editor A")
        self.assertNotIn("quiet captions", json.dumps(self.cli("orchard", "--job", "content")))
        self.assertNotIn("Editor A", json.dumps(self.cli("second", "--job", "content", "--format", "video")))
        self.save("retire", "changed", target="edit")
        self.assertNotIn("quiet captions", json.dumps(self.cli("orchard", "--job", "content",
                                                                "--format", "video")))

    def test_two_tests_do_not_share_targets_or_decisions(self):
        self.save("test", "interviews", question="Interview managers", target="3 interviews", due=TODAY)
        self.save("test", "interviews", business="lake", question="Observe repairs", target="2 visits", due=TODAY)
        self.cli("orchard", "--add", data=dict(kind="test", id="new", date=TODAY,
                 question="Change", target="1", due=TODAY), fail=True)
        self.save("result", "outcome", test="interviews", actual="1 interview")
        plan = self.cli("orchard")
        self.assertEqual(plan["step"], "decide")
        self.assertEqual(plan["test"]["target"], "3 interviews")
        self.assertEqual(plan["test"]["actual"], "1 interview")
        self.assertEqual(self.cli("lake")["test"]["target"], "2 visits")
        self.save("decision", "pivot", test="interviews", choice="change", why="Only one reply")
        self.assertIsNone(self.cli("orchard")["test"])
        self.assertEqual(self.cli("orchard")["last_decision"]["why"], "Only one reply")

    def test_unassigned_legacy_test_requires_a_scope_before_advice(self):
        self.write("context/progress-card.md", "Test: Ask shops\nTarget: 4 responses\nDecision: pending\n")
        self.assertEqual(self.cli("lake")["step"], "resolve-scope")
        self.cli("lake", "--add", data=dict(kind="test", id="new", date=TODAY,
                 question="Change", target="1", due=TODAY), fail=True)
        self.write("context/progress-card.md", "Venture alias: orchard\nTest: Ask shops\nTarget: 4 responses\nResult: 2\nDecision: pending\n")
        self.assertEqual(self.cli("orchard")["step"], "decide")
        self.assertNotIn("Ask shops", json.dumps(self.cli("lake")))

    def test_knowledge_must_be_current_and_scoped(self):
        source = "companies/orchard/discovery.md"
        note = self.write(source, "Managers prefer morning calls")
        self.save("knowledge", "source", source=source, job="buyers", until=TODAY,
                  lesson="Offer a morning conversation", why="Managers work evenings")
        plan = self.cli("orchard", "--job", "buyers")
        self.assertEqual(plan["knowledge"][0]["source"], source)
        self.assertNotIn("evenings", json.dumps(self.cli("lake", "--job", "buyers")))
        self.assertFalse(self.cli("orchard", "--job", "content")["knowledge"])
        self.cli("lake", "--add", data=dict(kind="knowledge", date=TODAY, id="wrong",
                 source=source, job="buyers", until=TODAY, lesson="Wrong", why="Cross scope"), fail=True)
        note.write_text("Schedule changed", encoding="utf8")
        plan = self.cli("orchard", "--job", "buyers")
        self.assertEqual(plan["knowledge"], [])
        self.assertIn(source, plan["needs_review"])

    def test_enable_recheck_disable_and_missing_inputs(self):
        self.save("module", "on", job="content", enabled=True)
        self.assertIn("content", self.cli("orchard")["enabled"])
        self.assertIn("content-start", self.cli("orchard", "--job", "content")["skills"])
        (self.root / "skills/content-start/SKILL.md").unlink()
        plan = self.cli("orchard", "--job", "content")
        self.assertIn("content-start", plan["missing"])
        self.assertNotIn("content", plan["enabled"])
        self.assertEqual(plan["step"], "manual")
        self.save("module", "off", job="content", enabled=False)
        self.assertNotIn("content", self.cli("orchard")["enabled"])

    def test_replay_cross_scope_and_stale_approval(self):
        event = dict(kind="module", date=TODAY, id="first", job="practice", enabled=True)
        token = self.cli("orchard", "--add", data=event)["revision"]
        self.assertFalse((self.root / "user").exists())
        self.cli("lake", "--add", "--confirm", token, data=event, fail=True)
        self.save("module", "later", job="buyers", enabled=True)
        self.cli("orchard", "--add", "--confirm", token, data=event, fail=True)
        self.cli("../bad", fail=True)
        self.cli("orchard", "--add", data=dict(event, enabled="yes"), fail=True)
        self.cli("orchard", "--add", data=dict(event, note="<private>omit</private>"), fail=True)


    def test_disabling_a_module_stops_automatic_routing_but_not_explicit_help(self):
        self.save("capacity", "plan", minutes=20, committed=5, priority="Launch",
                  blocker="content", until=TODAY, budget="no spend")
        self.save("module", "stop", job="content", enabled=False)
        automatic = self.cli("orchard")
        self.assertNotIn("content-start", automatic["skills"])
        self.assertEqual(automatic["step"], "choose-job")
        self.assertIn("content-start", self.cli("orchard", "--job", "content")["skills"])

    def test_missing_video_kit_keeps_editor_handoff_available(self):
        (self.root / "scripts/content_kit.py").unlink()
        result = self.cli("orchard", "--job", "content", "--format", "video", "--local-kit")
        self.assertEqual(result["step"], "sample")
        self.assertEqual(result["kit"]["level"], 0)
        self.assertNotIn("video-edit", result["skills"])

    def test_rejection_without_contact_permission_still_carries_the_lesson(self):
        self.write("user/journeys/orchard/shop.json", json.dumps([
            dict(kind="decline", id="no", date=TODAY, source="call", note="Scope too wide", reason="fit")]))
        result = self.cli("orchard", "--buyer", "shop")
        self.assertEqual(result["step"], "closed")
        self.assertEqual(result["lesson"]["reason"], "fit")
        self.assertIn("fit", result["lesson"]["next_test"])
        self.assertFalse(result["skills"])

    def test_retiring_latest_creative_choice_does_not_revive_rejected_style(self):
        for key in ("old", "current"):
            self.save("creative", key, format="post", example=key, keep=key, avoid="hype")
        self.save("retire", "removed", target="current")
        self.assertIsNone(self.cli("orchard", "--job", "content")["direction"])

    def test_review_database_and_media_reopen_after_private_recovery(self):
        out = self.base / "data.zip"
        restored = self.base / "data"
        self.write("user/review/media/demo.txt", "Draft")
        review = [sys.executable, str(self.root / "scripts/cockpit_review.py")]
        subprocess.check_call(review + ["add", "--title", "Example", "--artifact", "media/demo.txt"],
                              stdout=subprocess.DEVNULL)
        for cmd in (["export", out], ["restore", out, restored]):
            preview = self.cli(*cmd, tool="owner_archive")
            self.cli(*cmd, "--confirm", preview["revision"], tool="owner_archive")
        rows = json.loads(subprocess.check_output(review + ["--root", str(restored / "user/review"), "list"]))
        self.assertEqual(rows["items"][0]["title"], "Example")
        self.assertTrue((restored / "user/review/media/demo.txt").is_file())

    def test_owner_round_trip_refuses_stale_approval_and_overwrite(self):
        archive = self.base / "owner.zip"
        restore = self.base / "restored"
        note = self.write("core/identity.md", "A founder")
        self.write("user/review/media/clip.mp4", "sample-media")
        self.write("user/preferences/orchard/post.json", '{"voice":"plain"}')
        self.write("user/routines.json", '{"wiki_on_open":true}')
        self.write("user/work/orchard.json", "[]")
        self.write("user/journeys/orchard/shop.json", "[]")
        self.write("brain/knowledge/notes.md", "keep this")
        self.write("companies/shop/.env", "omit")
        self.write("companies/shop/script.py", "omit")
        self.write("voice/config.json", "omit")
        self.write("state/onboarding.json", "omit")
        self.write("brain/.snapshot.md", "stale")
        def archive_cmd(*args, **kw):
            return self.cli(*args, tool="owner_archive", **kw)
        args = ["export", archive]
        token = archive_cmd(*args)["revision"]
        self.assertFalse(archive.exists())
        note.write_text("Updated", encoding="utf8")
        archive_cmd(*args, "--confirm", token, fail=True)
        token = archive_cmd(*args)["revision"]
        archive_cmd(*args, "--confirm", token)
        archive_cmd(*args, "--confirm", token, fail=True)
        with zipfile.ZipFile(archive) as z:
            self.assertFalse(any(x.endswith((".env", ".py", ".snapshot.md", "config.json",
                                             "onboarding.json")) for x in z.namelist()))
        args = ["restore", archive, restore]
        token = archive_cmd(*args)["revision"]
        self.assertFalse(restore.exists())
        archive_cmd(*args, "--confirm", token)
        self.assertEqual((restore / "core/identity.md").read_text(), "Updated")
        for name in ("user/review/media/clip.mp4", "user/preferences/orchard/post.json",
                     "user/work/orchard.json", "user/journeys/orchard/shop.json", "brain/knowledge/notes.md"):
            self.assertEqual((restore / name).read_bytes(), (self.root / name).read_bytes())
        self.assertFalse((restore / "user/routines.json").exists())
        archive_cmd(*args, "--confirm", token, fail=True)
        self.assertEqual((restore / "core/identity.md").read_text(), "Updated")

    def test_refuse_untrusted_or_damaged_archive(self):
        archive = self.base / "bad.zip"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("../escape.md", "bad")
        self.cli("restore", archive, self.base / "fresh", tool="owner_archive", fail=True)
        self.assertFalse((self.base / "escape.md").exists())
        self.write("brain/log.md", "Expected")
        token = self.cli("export", self.base / "ok.zip", tool="owner_archive")["revision"]
        self.cli("export", self.base / "ok.zip", "--confirm", token, tool="owner_archive")
        with zipfile.ZipFile(self.base / "ok.zip") as src, zipfile.ZipFile(archive, "w") as dest:
            for name in src.namelist():
                dest.writestr(name, b"Unexpected" if name.endswith("log.md") else src.read(name))
        self.cli("restore", archive, self.base / "fresh", tool="owner_archive", fail=True)
        self.assertFalse((self.base / "fresh").exists())

