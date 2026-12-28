"""One venture at a time. Return a plan or preview one owner-approved change."""
import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import sys
import tempfile

import buyer_journey as buyers
import work_profile

ROOT = Path(__file__).resolve().parents[1]
JOBS = {
    "buyers": ("pipeline-start", "founder-next-move"),
    "practice": ("founder-coaching", "meeting-prep"),
    "content": ("content-start", "pre-send-check"),
    "delivery": ("delivery-start", "pre-send-check"),
}
DRILLS = {
    "discovery": "Ask about the last incident and the workaround. Replay one leading question as an open question.",
    "negotiation": "Rehearse clarifying an objection before offering a concession. Name one scope tradeoff.",
    "delivery": "Rehearse explaining what is included and ask how the buyer will check completion.",
    "communication": "Explain the outcome in one sentence. Ask the listener to say it back.",
    "leadership": "Delegate one decision in a rehearsal. Ask the owner to restate limits and evidence of completion.",
    "finance": "Explain why a promise, receipt and refund change cash differently. Check against one example.",
}
MOVES = {
    "access": "Identify one reachable introduction to someone who had the problem recently.",
    "practice": "Rehearse one question aloud. Record where the answer stopped being specific.",
    "knowledge": "Identify one fact that would change the next move and where to verify it.",
    "offer": "Compare the buyer's current workaround with a narrower outcome. Keep terms internal.",
    "time": "Choose one commitment to renegotiate. Do not move its deadline without agreement.",
    "confidence": "Try a private rehearsal of the opening line. Decide whether the next step feels manageable.",
    "delivery": "Check the earliest promise against the buyer's acceptance criteria.",
    "content": "Draft one useful answer to a real buyer question. Keep private details out.",
    "discovery": "Write one question about the buyer's most recent workaround.",
}
LESSONS = {
    "price": "Check what the workaround costs before revising the scope. Recheck internal costs.",
    "timing": "Identify the trigger for the problem. Do not assume a follow-up date.",
    "authority": "Distinguish the person with the problem from the person who decides.",
    "fit": "Compare the job the buyer needs done with the outcome offered. Test a different segment if warranted.",
    "trust": "Find one claim that needs better evidence. Use only cleared proof.",
    "unknown": "The reason is unknown. Do not assume price, confidence or lack of interest.",
}
FIELDS = {
    "capacity": "minutes committed budget priority blocker until",
    "practice": "skill stage evidence change",
    "creative": "format example keep avoid",
    "test": "question target due",
    "result": "test actual",
    "decision": "test choice why",
    "knowledge": "job source lesson why until digest",
    "module": "job enabled",
    "retire": "target",
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def note_digest(business, name):
    path = Path(name)
    if (path.anchor or ":" in name or ".." in path.parts or path.suffix.lower() != ".md"
            or path.parts[:2] != ("companies", business)):
        raise ValueError("Choose a Markdown source inside this venture's companies folder.")
    source = ROOT / path
    if source.resolve() != source or not source.is_file():
        raise ValueError("Source missing or linked.")
    return digest(source.read_bytes())


def check(row):
    kind = row.get("kind") if isinstance(row, dict) else None
    if not isinstance(kind, str) or kind not in FIELDS:
        raise ValueError("Unknown record kind.")
    if set(row) != {"id", "kind", "date", *FIELDS[kind].split()}:
        raise ValueError("Required fields: id kind date " + FIELDS[kind])
    buyers.slug(row["id"])
    for key, value in row.items():
        if key in ("minutes", "committed"):
            if type(value) is not int or not 0 <= value <= 1440:
                raise ValueError("Use whole minutes between zero and one day.")
        elif key == "enabled":
            if type(value) is not bool:
                raise ValueError("Use true or false for enabled.")
        elif (not isinstance(value, str) or not value.strip() or len(value) > 600
              or re.search(r"<\s*/?\s*private\b", value, re.I)):
            raise ValueError("Use short, non-private entries.")
    for field, allowed in (("blocker", MOVES), ("skill", DRILLS), ("stage", ("field", "rehearsal")),
                           ("job", JOBS), ("choice", ("keep", "change", "stop")),
                           ("format", work_profile.FORMATS)):
        if field in row and row[field] not in allowed:
            raise ValueError("Unsupported " + field + ". Choose " + ", ".join(allowed))
    for field in ("date", "until", "due"):
        if field in row and date.fromisoformat(row[field]).isoformat() != row[field]:
            raise ValueError("Use YYYY-MM-DD.")
    if row["date"] > date.today().isoformat() or row.get("until", row["date"]) < row["date"]:
        raise ValueError("Check the observation date and expiry.")


def state(rows):
    active, seen = {}, set()
    test = decision = None
    for row in rows:
        check(row)
        key, kind = row["id"], row["kind"]
        if key in seen:
            raise ValueError("Entry ID already used.")
        seen.add(key)
        if kind == "test":
            if test or row["due"] < row["date"]:
                raise ValueError("Resolve the current test first and check the deadline.")
            test = row.copy()
        elif kind in ("result", "decision"):
            if not test or row["test"] != test["id"] or row["date"] < test["date"]:
                raise ValueError("Identify the current open test.")
            if kind == "result":
                if "actual" in test:
                    raise ValueError("The result is already recorded. Review the original target.")
                test.update(actual=row["actual"], observed=row["date"])
            else:
                if "actual" not in test or row["date"] < test["observed"]:
                    raise ValueError("Record the actual result before the founder's decision.")
                decision = dict(row, original=test)
                test = None
        elif kind == "retire":
            if row["target"] not in active:
                raise ValueError("Only current preferences, lessons and practice entries can be retired.")
            del active[row["target"]]
        else:
            if kind in ("capacity", "creative", "module"):
                for prior, item in list(active.items()):
                    if (item["kind"] == kind and item.get("format") == row.get("format")
                            and item.get("job") == row.get("job")):
                        del active[prior]
            active[key] = row
    return list(active.values()), test, decision


def legacy(business):
    path = ROOT / "context/progress-card.md"
    if not path.exists():
        return None
    if path.resolve() != path:
        raise ValueError("Review the linked progress card manually.")
    parser = runpy.run_path(str(ROOT / "scripts/brain-snapshot.py"))["parse_progress_card"]
    card = parser(path.read_text(encoding="utf-8-sig"))
    if not card or not card["decision_open"]:
        return None
    alias = card["alias"].strip().casefold()
    if not re.fullmatch("[a-z][a-z0-9-]{0,47}", alias):
        return {"unassigned": True}
    if alias == business:
        return dict(question=card["test"], target=card["target"], due=card["deadline"],
                    actual=card["result"], legacy=True)
    return None


def dependencies(names):
    return [n for n in names if not (ROOT / "skills" / n / "SKILL.md").is_file()]


def prepare(business, path, entry):
    rows = buyers.read(path)
    old = legacy(business)
    if not isinstance(entry, dict):
        raise ValueError("Send a single event.")
    if entry.get("kind") == "knowledge":
        if not isinstance(entry.get("source"), str):
            raise ValueError("Name a source file.")
        entry["digest"] = note_digest(business, entry["source"])
    check(entry)
    if old and entry["kind"] in ("test", "result", "decision"):
        raise ValueError("Resolve the existing progress card first.")
    if entry["kind"] == "module" and entry["enabled"] and dependencies(JOBS[entry["job"]]):
        raise ValueError("Missing bundled skill. Restore the named job from the same release first.")
    changed = entry not in rows
    if changed:
        rows.append(entry)
    name = path.relative_to(ROOT).as_posix()
    token = digest(json.dumps([name, rows, entry], sort_keys=True).encode())
    before = state(rows[:-1])[0] if changed else []
    current = {r["id"] for r in state(rows)[0]}
    return rows, dict(file=name, revision=token, changed=changed, entry=entry,
                      replaces=[r for r in before if r["id"] not in current])


def record(business, path, event, confirm):
    rows, info = prepare(business, path, event)
    if confirm is None:
        return dict(info, saved=False)
    if info["revision"] != confirm:
        raise ValueError("The scope, source or history changed. Preview again.")
    buyers.keep_private(path.parent)
    lock = path.with_suffix(".lock")
    try:
        with lock.open("x"):
            pass
    except FileExistsError:
        raise ValueError(f"Another save is open, or an earlier one was cut off. If nothing is running, delete {lock}") from None
    try:
        rows, info = prepare(business, path, event)
        if info["revision"] != confirm:
            raise ValueError("Preview again before saving.")
        if info["changed"]:
            tmp = None
            try:
                with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf8", delete=False) as f:
                    tmp = Path(f.name)
                    json.dump(rows, f, ensure_ascii=False, indent=2)
                    f.write("\n")
                os.replace(tmp, path)
            finally:
                if tmp:
                    tmp.unlink(missing_ok=True)
        if buyers.read(path) != rows:
            raise ValueError("Read-back failed.")
        return dict(info, saved=True)
    finally:
        lock.unlink(missing_ok=True)


def learn(business, active, job, today):
    valid, stale = [], []
    for row in active:
        if row["kind"] != "knowledge" or row["job"] != job:
            continue
        try:
            usable = row["until"] >= today and row["digest"] == note_digest(business, row["source"])
        except (OSError, ValueError, RuntimeError):
            usable = False
        if usable:
            valid.append({k: row[k] for k in ("id", "source", "date", "lesson", "why")})
        else:
            stale.append(row["source"])
    return valid, stale


# The assistant asks these in the host's choice control. No new setup state.
CHOICES = {
    "buyers": "Learn about a buyer's last problem",
    "practice": "Rehearse a difficult conversation",
    "content": "Prepare a post, carousel or video",
    "delivery": "Check a promise to an existing buyer",
}
EVIDENCE = {
    "buyers": "A dated buyer conversation and actual workaround. A draft alone earns no milestone.",
    "practice": "Compare two attempts against one correction. Record field evidence separately.",
    "content": "Review one draft. Count a qualified response separately if one arrives.",
    "delivery": "Compare what the buyer received with the agreed acceptance criteria.",
}


def guide(result):
    """One next choice, derived from existing approved records on every read."""
    result.update(choices=CHOICES, saved=False)
    step = result["step"]
    if step == "ask-capacity":
        result["prompt"] = dict(field="priority", ask="Who are you helping and what would help them today?")
        result["remaining"] = [
            dict(field="minutes", ask="How many minutes do you have today?", options=[10, 15, 30, 60]),
            dict(field="committed", ask="How many are already promised elsewhere?"),
            dict(field="budget", ask="What spending limit should we respect?", options=["No spend", "Set a limit"]),
            dict(field="blocker", ask="What is in the way?", options=list(MOVES)),
        ]
    elif step == "decide":
        result["prompt"] = dict(field="choice", ask=result["action"], options=["keep", "change", "stop"])
    elif step == "choose-job":
        result["prompt"] = dict(field="job", ask=result["action"], options=list(CHOICES))
    elif step == "discovery":
        result["starter"] = "Can you walk me through the last time this happened? What did you do next?"
    elif step == "access":
        result["starter"] = "Who already sees this problem and could introduce you to someone affected?"
    elif step == "sample":
        result["prompt"] = dict(field="lines", ask="Which real question or incident can we share publicly?")
    if step == "review-buyer":
        result["evidence"] = "Check the dated source for this step. " + result["action"]
    elif step in MOVES or step == "sample":
        result["evidence"] = EVIDENCE[result["job"]]
    return result


def sample(fmt, brief, preferences):
    """Assemble approved copy in memory. Keep private direction outside public copy."""
    if (not isinstance(brief, dict) or set(brief) != {"lines", "cleared"}
            or brief["cleared"] is not True or not isinstance(brief["lines"], list)
            or not 2 <= len(brief["lines"]) <= 12):
        raise ValueError("Use 2 to 12 reviewed lines and confirm clearance for this draft.")
    lines = brief["lines"]
    if any(not isinstance(line, str) or not line.strip() or len(line) > 600
           or re.search(r"<\s*/?\s*private\b", line, re.I) for line in lines):
        raise ValueError("Use only short, public lines.")
    result = dict(copy="\n\n".join(lines), published=False, format=fmt,
                  review="Check claims, rights and the intended audience before any separate publication.")
    if fmt == "post":
        return result
    if fmt not in {"video", "carousel"}:
        raise ValueError("Choose post, carousel or video for a portable sample.")
    frames = []
    for number, line in enumerate(lines, 1):
        if number == 1:
            visual = "Open with the question or scene in the first line."
        elif number == len(lines):
            visual = "Return to the speaker or close with a text card."
        else:
            visual = "Demonstrate this step with a cleared example or use a plain text card."
        if fmt == "carousel":
            frames.append(dict(panel=number, copy=line, visual=visual))
        else:
            frames.append(dict(shot=number, spoken=line, caption=line, visual=visual, source_time=None))
    result["panels" if fmt == "carousel" else "shots"] = frames
    result["editor"] = preferences.get("tools", "Portable handoff")
    if fmt == "video":
        result["edit"] = "Record one take per shot. Check timing against the recording and review captions aloud."
        result["rendered"] = False
    return result


def plan(args, path, trial=None):
    active, test, decision = state(buyers.read(path))
    business, today = args.business, date.today().isoformat()
    old = legacy(business)
    def latest(kind, **fields):
        return next((r for r in reversed(active) if r["kind"] == kind and
                     all(r.get(k) == v for k, v in fields.items())), None)

    modules = {r["job"]: r["enabled"] for r in active if r["kind"] == "module"}
    enabled = [j for j, on in modules.items() if on and not dependencies(JOBS[j])]
    out = dict(business=business, enabled=enabled, test=test, last_decision=decision,
               priority=None, limits=None, minutes=None, knowledge=[], needs_review=[])

    def answer(step, action, skills=()):
        missing = dependencies(skills)
        if missing:
            step, action = "manual", "Use the first-month handoff. Restore missing skills before automating."
        return dict(out, step=step, action=action, skills=list(skills), missing=missing)

    if old and (old.get("unassigned") or test):
        return answer("resolve-scope", "Identify the legacy test's venture and resolve any duplicate before advising.")
    test = old or test
    out["test"] = test
    if test and test.get("actual"):
        return answer("decide", "Compare the recorded result with the original target. Ask keep, change or stop and wait.")
    if test and test.get("due") and test["due"] <= today:
        return answer("ask-result", "Ask what actually happened against the original target. Leave the decision open.")

    if decision and decision["choice"] == "stop" and not test and not args.job and not args.buyer:
        return answer("paused", "This venture was stopped. Ask before proposing another experiment.")
    capacity = trial or latest("capacity")
    if capacity and capacity["until"] >= today:
        available = max(0, capacity["minutes"] - capacity["committed"])
        out.update(priority=capacity["priority"], limits=capacity["budget"], minutes=min(15, available))
    else:
        capacity = None
    blocker = capacity["blocker"] if capacity else None
    job = args.job or ("buyers" if args.buyer else
                       "practice" if blocker in ("practice", "confidence") else
                       blocker if blocker in ("content", "delivery") else "buyers")
    out["job"] = job
    if args.buyer and job != "buyers":
        raise ValueError("Use a single buyer only for the buyers job.")
    report = None
    if args.buyer:
        report, _ = buyers.preview(ROOT, business, args.buyer)
        current = report["current"]
        reason = report["open_reason"] or {}
        out["revisions_to_review"] = report["unclassified"]
        category = reason.get("reason", "unknown")
        out["lesson"] = dict(reason=category, source=reason.get("source"), experiment=LESSONS[category])
        if reason:
            out["lesson"]["next_test"] = ("Check " + category + " with a different eligible buyer. "
                                           + LESSONS[category]) if category != "unknown" else LESSONS["unknown"]
        if any(r["kind"] in ("decline", "opt_out") for r in current):
            return answer("closed", "No follow-up. Review only the evidence already supplied.")
    if capacity and out["minutes"] < 5:
        return answer("defer", "No five-minute window remains. Protect existing commitments and revisit availability.")
    if not capacity and (args.start or not args.job) and not test and not args.buyer:
        return answer("ask-capacity", "What time remains after commitments, what is the spending limit and what is blocked?")
    if test:
        return answer("continue-test", "Work only on the agreed test. Keep the original target and ask for the result.",
                      ("founder-next-move",))
    if decision and decision["choice"] == "stop" and not args.job:
        return answer("paused", "This venture was stopped. Ask before proposing another experiment.")
    if not args.job and modules.get(job) is False:
        return answer("choose-job", "This regular job is off. Choose another action or ask for a one-time trial.")
    out["knowledge"], out["needs_review"] = learn(business, active, job, today)
    skills = JOBS[job]
    if job == "practice":
        history = [r for r in active if r["kind"] == "practice" and r["skill"] == args.skill]
        last = history[-1] if history else None
        out["practice"] = dict(skill=args.skill, last=last, field_attempts=sum(
            r["stage"] == "field" for r in history), exercise=DRILLS[args.skill])
        action = DRILLS[args.skill]
        if last:
            action = "Try this change: " + last["change"] + ". Compare the next attempt with the previous evidence."
        return answer("practice", action, skills)
    if job == "content":
        out["direction"] = latest("creative", format=args.format)
        out["preferences"] = work_profile.preview(ROOT, business, args.format)["effective"]
        action = MOVES["content"]
        if args.format == "video":
            if args.local_kit:
                try:
                    import content_kit
                    facts = content_kit.system_facts(ROOT)
                except (ImportError, OSError, RuntimeError):
                    facts = dict(level=0, level_name="handoff", next_steps=[],
                                 notes=["Local kit unavailable. Use a script or an editor handoff."])
                out["kit"] = {k: facts[k] for k in ("level", "level_name", "next_steps", "notes")}
                if facts["level"] >= 1:
                    skills += ("video-edit",)
                    action = "Verify source rights and inspect the recording before preparing one local cut."
                else:
                    action = "Prepare the script and a shot list. Local cutting is unavailable."
            else:
                action = "Prepare a shot list for the chosen editor. Verify access before promising an export."
        return answer("sample", action, skills)
    if job == "delivery":
        return answer("delivery", MOVES["delivery"], skills)
    if report:
        if category == "price":
            skills += ("unit-economics",)
        out["milestones"] = report["milestones"]
        return answer("review-buyer", report["next_check"], skills)
    move = blocker if blocker in {"access", "knowledge", "offer", "time", "discovery"} else "discovery"
    return answer(move, MOVES[move], skills)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("business")
    parser.add_argument("--job", choices=JOBS)
    parser.add_argument("--buyer")
    parser.add_argument("--start", action="store_true", help="Read the next setup question or action")
    parser.add_argument("--trial", action="store_true", help="Use session-only capacity JSON on stdin with --start")
    parser.add_argument("--sample", action="store_true", help="Assemble reviewed content from JSON on stdin")
    parser.add_argument("--format", choices=work_profile.FORMATS, default="post")
    parser.add_argument("--skill", choices=DRILLS, default="discovery")
    parser.add_argument("--local-kit", action="store_true")
    parser.add_argument("--add", action="store_true", help="Preview one approved fact from JSON on stdin")
    parser.add_argument("--confirm")
    args = parser.parse_args()
    try:
        path = ROOT / "user" / "work" / (buyers.slug(args.business) + ".json")
        if path.resolve() != path:
            raise ValueError("Use a workspace without linked data files.")
        if args.confirm is not None and not args.add:
            parser.error("Confirm requires --add.")
        if args.add:
            if args.job or args.buyer or args.local_kit or args.start or args.trial or args.sample:
                parser.error("Use a separate command to read a plan.")
            event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
            result = record(args.business, path, event, args.confirm)
        else:
            if args.sample and args.job != "content":
                parser.error("Use --sample with --job content.")
            trial = None
            if args.trial:
                if not args.start:
                    parser.error("A trial requires --start.")
                limits = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
                if args.sample:
                    if not isinstance(limits, dict) or set(limits) != {"capacity", "brief"}:
                        parser.error("Use capacity and brief together for a trial draft.")
                    limits, brief = limits["capacity"], limits["brief"]
                if isinstance(limits, dict):
                    limits.setdefault("until", date.today().isoformat())
                if not isinstance(limits, dict) or set(limits) != set(FIELDS["capacity"].split()):
                    parser.error("Trial requires " + FIELDS["capacity"])
                trial = dict(kind="capacity", id="trial", date=date.today().isoformat(), **limits)
                check(trial)
            result = plan(args, path, trial)
            if args.start:
                guide(result)
            if args.sample and result["step"] == "sample":
                if not args.trial:
                    brief = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
                result["sample"] = sample(args.format, brief, result["preferences"])
                result.pop("prompt", None)
                result["action"] = "Review the draft and flag one change to keep or discard."
                result["saved"] = False
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

