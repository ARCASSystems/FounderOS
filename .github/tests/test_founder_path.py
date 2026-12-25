"""Fresh-folder checks with synthetic founders only. No model or live accounts."""
import contextlib
import io
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"


class FounderPath(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.put("core/identity.md", "# Private\nOrchardtoken home only")
        self.tool = self.root / "scripts/buyer_journey.py"
        self.tool.parent.mkdir()
        shutil.copy(ROOT / "templates/scripts/buyer_journey.py", self.tool)
        self.journey = runpy.run_path(str(self.tool))

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(text, encoding="utf-8")
        return path

    @staticmethod
    def event(kind, key, day=1, **kwargs):
        return dict(kind=kind, id=key, date=f"2025-01-{day:02d}",
                    source="ref-" + key, note="synthetic " + key, **kwargs)

    def call(self, business, event=None, confirm=None, error=False):
        cmd = [sys.executable, str(self.tool), business, "shop"]
        if event:
            cmd.append("--add")
        if confirm:
            cmd.extend(["--confirm", confirm])
        proc = subprocess.run(cmd, input=json.dumps(event), capture_output=True, text=True)
        if error:
            self.assertNotEqual(proc.returncode, 0)
            return
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_confirm_retry_resume_correct_and_isolate(self):
        first = self.event("hypothesis", "fear")
        proposed = self.call("orchard", first)
        self.assertFalse((self.root / "user").exists())
        token = proposed["revision"]
        self.call("field", first, token, error=True)
        self.call("orchard", dict(first, note="changed"), token, error=True)
        self.assertTrue(self.call("orchard", first, token)["saved"])
        self.assertFalse(self.call("orchard", first, token)["changed"])
        self.assertEqual(self.call("field")["current"], [])
        fix = self.event("rejected", "wait", 2, replaces="fear")
        self.call("orchard", fix, self.call("orchard", fix)["revision"])
        current = self.call("orchard")
        self.assertEqual(current["current"], [fix])
        self.assertEqual(current["superseded"], ["fear"])
        self.call("../other", error=True)
        self.call("orchard", self.event("observation", "secret", note2="private"), error=True)
        self.call("orchard", dict(first, note="<PRIVATE>hidden</private>"), error=True)

    def test_milestones_cash_and_repeat(self):
        e, report = self.event, self.journey["summarize"]
        events = [e("start", "begin"), e("lead", "intro"), e("conversation", "call", 2),
                  e("reported", "promise", 3), e("objection", "scope", 3)]
        self.assertIsNone(report(events)["milestones"]["first_payment"])
        offer = e("offer", "quote", 4, order="a")
        with self.assertRaises(ValueError):
            report(events + [offer])
        events += [e("permission", "permit", 4), offer, e("accepted", "yes", 5, order="a")]
        cash = dict(order="a", verified=True, minor=4000, currency="USD")
        payment = e("payment", "first", 6, **cash)
        for bad in [dict(payment, verified=False), dict(payment, minor=-1),
                    dict(payment, order="b"), dict(payment, minor=True)]:
            with self.assertRaises(ValueError):
                report(events + [bad])
        events += [payment, e("payment", "balance", 7, **cash), e("delivered", "done", 8, order="a")]
        self.assertEqual(report(events)["retained_orders"], 1)
        for bad in [dict(payment, id="copy"), dict(payment, id="copy", source="b", currency="EUR")]:
            with self.assertRaises(ValueError):
                report(events + [bad])
        events += [e("offer", "again", 9, order="b", purchase="renewal"), e("accepted", "renewal", 10, order="b"),
                   e("payment", "second", 11, **dict(cash, order="b"))]
        self.assertEqual(report(events)["days_from_start"], dict(
            first_conversation=1, first_offer=3, first_payment=5, repeat_payment=10))
        events += [e("refund", "return", 12, **dict(cash, order="b"))]
        self.assertIsNone(report(events)["milestones"]["repeat_payment"])
        events += [e("opt_out", "stop", 13)]
        self.assertIn("No follow-up", report(events)["next_check"])
        with self.assertRaises(ValueError):
            report(events + [e("correction", "erase", 14, replaces="stop")])

    def test_revisions_need_proof_of_a_distinct_purchase(self):
        e, report = self.event, self.journey["summarize"]
        cash = dict(minor=100, currency="USD", verified=True)
        rows = [e("permission", "ok"), e("offer", "first", order="a"),
                e("accepted", "yes", order="a"), e("payment", "one", order="a", **cash)]
        self.assertIn("delivery", report(rows)["next_check"].lower())
        rows += [e("offer", "amend", order="b"), e("accepted", "yes-two", order="b"),
                 e("payment", "two", order="b", **cash)]
        self.assertIsNone(report(rows)["milestones"]["repeat_payment"])
        self.assertTrue(report(rows)["unclassified"])
        tagged = rows + [e("classify", "link", order="b", purchase="a")]
        self.assertEqual(report(tagged)["retained_orders"], 1)
        self.assertFalse(report(tagged)["unclassified"])
        self.assertEqual(report(rows + [e("classify", "distinct", order="b", purchase="new")])["retained_orders"], 2)
        rows[4]["purchase"] = "a"
        rows += [e("delivered", "done", order="b")]
        self.assertIn("result", report(rows)["next_check"])
        self.put("user/journeys/orchard/shop.json", json.dumps(rows))
        totals = self.journey["business_summary"](self.root, "orchard")["counts"]
        self.assertEqual((totals["retained_orders"], totals["repeat_buyers"], totals["delivered_orders"]), (1, 0, 1))
        rows += [e("refund", "back", order="b", **cash)]
        self.assertEqual(report(rows)["retained_orders"], 1)
        rows += [e("refund", "back-two", order="a", **cash)]
        self.assertEqual(report(rows)["retained_orders"], 0)

    def test_open_offer_cannot_hide_unfulfilled_work_or_reopen_a_decline(self):
        e, report = self.event, self.journey["summarize"]
        rows = [e("permission", "ok"), e("offer", "terms", order="first"),
                e("accepted", "yes", order="first"), e("offer", "later", order="second")]
        self.assertIn("delivery", report(rows)["next_check"])
        rows.append(e("decline", "no"))
        self.assertIn("No follow-up", report(rows)["next_check"])
        self.put("user/journeys/orchard/shop.json", json.dumps(rows))
        unwanted = e("offer", "unwanted", order="third")
        self.call("orchard", unwanted, error=True)
        # A previously recorded contact after decline must remain inspectable.
        self.put("user/journeys/orchard/shop.json", json.dumps(rows + [unwanted]))
        self.assertIn("No follow-up", self.call("orchard")["next_check"])

    def test_business_summary_bounds_and_duplicate_receipts(self):
        e = self.event
        events = [e("conversation", "visit"), e("permission", "ok"),
                  e("offer", "terms", order="one"), e("accepted", "yes", order="one"),
                  e("payment", "receipt", order="one", verified=True, minor=20, currency="USD")]
        self.put("user/journeys/orchard/buyer-a.json", json.dumps(events))
        self.put("user/journeys/orchard/buyer-b.json", json.dumps(events[:1]))
        self.put("user/journeys/field/other.json", json.dumps(events))
        cmd = [sys.executable, str(self.tool), "orchard", "--summary"]
        result = subprocess.check_output(cmd, text=True)
        self.assertNotIn("buyer-a", result)
        self.assertNotIn("synthetic", result)
        totals = json.loads(result)["counts"]
        self.assertEqual((totals["with_conversation"], totals["paid_buyers"]), (2, 1))
        self.assertEqual(totals["repeat_buyers"], 0)
        self.put("user/journeys/orchard/buyer-b.json", json.dumps(events))
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)

    def test_query_scope_and_default_ranking(self):
        name = "companies/prospects/orchard.md"
        self.put(name, "# Shop\nOrchardtoken delivery Clientword [[core/identity]]")
        self.put("brain/relations.yaml", "relations: []")
        self.put("brain/rants/old.md", "Orchardtoken brainstorm")
        cmd = [sys.executable, str(SCRIPTS / "query.py"), "--root", str(self.root)]
        def query(*extra):
            return subprocess.check_output(cmd + list(extra), text=True)
        self.assertIn("Recommend reading: " + name, query("Clientword"))
        scoped = query("--only", name, "--", "Orchardtoken")
        self.assertIn("delivery", scoped)
        self.assertNotIn("home only", scoped)
        self.assertNotIn("brainstorm", scoped)
        self.assertIn("Scope unchanged", query("--only", name, "brainstorm"))
        for bad in ["../other.md", "missing.md", str(self.root / name), "brain/relations.yaml"]:
            self.assertNotEqual(subprocess.run(cmd + ["--only", bad, "word"],
                                               capture_output=True).returncode, 0)

    def test_snapshot_stale_and_future(self):
        self.put("context/progress-card.md", "Test: Buyer interview\nTarget: 3 calls\nResult: 1 call\nDecision: pending")
        self.put("context/decisions.md", "## Pending\n### Wait for buyer")
        for day, expected in [("2025-01-01", False), ("2025-01-22", False), ("2025-01-12", True)]:
            self.put("cadence/weekly-commitments.md", f"## Week of {day}\n## Must Do\n- Call today")
            out = subprocess.check_output([sys.executable, str(SCRIPTS / "brain-snapshot.py"),
                                           "--root", str(self.root), "--today", "2025-01-14"], text=True)
            self.assertEqual("Call today" in out, expected)
            self.assertIn("3 calls", out)
            self.assertIn("1 call", out)
            self.assertIn("Pending decisions", out)

    def test_routines_explicit_opt_in_and_stop(self):
        for name in ("wiki-build.py", "_common.py"):
            shutil.copy(SCRIPTS / name, self.tool.parent / name)
        dispatch = runpy.run_path(str(SCRIPTS / "hooks/dispatch.py"))
        run = dispatch["optional_routines"]
        run.__globals__["ROOT"] = self.root
        self.put("core/identity.md", "Read [[orchard]]")
        target = self.put("brain/relations.yaml", "relations: []\n")
        config = "user/routines.json"
        run()
        self.assertNotIn("orchard", target.read_text())
        for bad in ('{"wiki_on_open":"yes"}', '{"wiki_on_open":true,"command":"anything"}', '{'):
            self.put(config, bad)
            run()
            self.assertNotIn("orchard", target.read_text())
        self.put(config, '{"wiki_on_open":true,"buyer_review_on_open":true}')
        with contextlib.redirect_stdout(io.StringIO()) as out:
            run()
        self.assertIn("Buyer review reminder", out.getvalue())
        self.assertIn("orchard", target.read_text())
        self.assertIn("relations: []", target.read_text())
        self.put(config, '{"wiki_on_open":false}')
        self.put("core/identity.md", "Read [[other]]")
        run()
        self.assertNotIn("other", target.read_text())

    def test_voice_private_spans_never_reach_note_or_turn_logs(self):
        runtime = runpy.run_path(str(ROOT / "skills/add-voice/realtime/live_server.py"))
        save, log = runtime["_t_save_to_brain"], runtime["_log_turn"]
        save.__globals__.update(ROOT=self.root, LIVE_LOG=self.root / "turn.md",
                                LIVE_TELEMETRY=self.root / "turn.jsonl")
        for note in ["<private>hidden</private>", "<PRIVATE>unfinished"]:
            save({"text": note})
        path = self.root / "brain/log.md"
        self.assertFalse(path.exists())
        body = "keep <Private>hidden</PRIVATE> <private>hidden</private> visible"
        save({"text": body})
        self.assertIn("visible", path.read_text())
        self.assertNotIn("hidden", path.read_text())
        log(dict(heard=body, said="hidden", ts="demo"))
        log(dict(heard="demo", said=body, ts="demo"))
        self.assertFalse((self.root / "turn.md").exists())
        self.assertFalse((self.root / "turn.jsonl").exists())
        log(dict(heard="demo", said="ok", ts="demo"))
        self.assertIn("demo", (self.root / "turn.jsonl").read_text())

    def test_installed_sources(self):
        for name in ("buyer_journey.py", "brain-snapshot.py", "wiki-build.py", "query.py"):
            self.assertEqual((SCRIPTS / name).read_text(encoding="utf8"),
                             (ROOT / "templates/scripts" / name).read_text(encoding="utf8"))
        for name in ("docs/first-month.md", "skills/content-start/references/first-sample.md",
                     "skills/pipeline-start/references/buyer-evidence.md", "skills/routines/references/on-open.md"):
            self.assertTrue((ROOT / name).is_file(), name)

