"""One private buyer history per venture. Read by default. Preview an event before saving."""
import argparse
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
KINDS = {"start", "lead", "conversation", "decline", "opt_out", "permission",
         "offer", "accepted", "payment", "refund", "delivered", "reported",
         "classify", "objection", "decision", "observation", "hypothesis", "rejected", "correction"}
ORDER = {"offer", "accepted", "payment", "refund", "delivered"}
CASH = {"payment", "refund"}


def slug(value):
    if (not isinstance(value, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", value)
            or re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", value)):
        raise ValueError("Use lowercase aliases starting with a letter, digits and hyphens only.")
    return value


def record_path(root, business, buyer):
    path = root.resolve() / "user" / "journeys" / slug(business) / (slug(buyer) + ".json")
    if path.resolve() != path:
        raise ValueError("Use a local record without links.")
    return path


def validate(event):
    required = {"id", "kind", "date", "source", "note"}
    if not isinstance(event, dict) or not required <= event.keys():
        raise ValueError("Each entry needs id, kind, date, source and note.")
    slug(event["id"])
    kind = event["kind"]
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("Unknown evidence type.")
    if kind in {"decline", "objection"} and "reason" in event:
        required.add("reason")
        if event["reason"] not in ("price", "timing", "authority", "fit", "trust", "unknown"):
            raise ValueError("Use the buyer's stated reason or unknown.")
    if kind == "classify" or (kind == "offer" and "purchase" in event):
        required.add("purchase")
        slug(event.get("purchase"))
    if kind in ORDER or kind == "classify":
        required.add("order")
        slug(event.get("order"))
    if kind in CASH:
        required.update({"minor", "currency", "verified"})
        if (event.get("verified") is not True or type(event.get("minor")) is not int
                or event["minor"] <= 0 or not isinstance(event.get("currency"), str)
                or not re.fullmatch("[A-Z]{3}", event["currency"])):
            raise ValueError("Use a checked receipt, positive minor units and currency. Otherwise use reported.")
    if kind in {"correction", "rejected"}:
        required.add("replaces")
        slug(event.get("replaces"))
    if set(event) != required:
        raise ValueError("Unexpected or missing fields for " + kind)
    for key in ("source", "note", "date"):
        value = event[key]
        if (not isinstance(value, str) or not value.strip() or len(value) > 600
                or re.search(r"<\s*/?\s*private\b", value, re.I)):
            raise ValueError("Use short, non-private references and notes.")
    day = date.fromisoformat(event["date"])
    if day.isoformat() != event["date"] or day > date.today():
        raise ValueError("Use the actual evidence date in YYYY-MM-DD.")


def summarize(events):
    by_id, replaced = {}, set()
    for event in events:
        validate(event)
        key, kind = event["id"], event["kind"]
        if key in by_id:
            raise ValueError("Repeated event ID.")
        if kind in {"correction", "rejected"}:
            target = event["replaces"]
            if (target not in by_id or target in replaced or by_id[target]["kind"] == "opt_out"
                    or event["date"] < by_id[target]["date"]):
                raise ValueError("Correct one current entry by ID. An opt-out stays in force.")
            replaced.add(target)
        by_id[key] = event

    current = sorted((e for key, e in by_id.items() if key not in replaced),
                     key=lambda e: e["date"])
    dates, orders, receipts = {}, {}, set()
    accepted, assignments = [], {}
    open_reason = None
    latest_terms = None
    for e in current:
        kind, day = e["kind"], e["date"]
        if kind == "start" and kind in dates:
            raise ValueError("Correct the existing start before changing the baseline.")
        if kind == "offer" and "opt_out" in dates:
            raise ValueError("Respect the decline or opt-out. Do not record a new offer for this contact.")
        if kind == "offer" and "permission" not in dates:
            raise ValueError("Confirm permission first. Keep internal drafts out of offers.")
        if kind in {"objection", "decline"}:
            open_reason = e
        if kind == "classify":
            key = e["order"]
            if key not in orders or key in assignments:
                raise ValueError("Classify an existing unassigned revision once. Correct a prior classification first.")
            assignments[key] = e["purchase"]
        if kind in ORDER:
            key = e["order"]
            if kind == "offer":
                if key in orders:
                    raise ValueError("Use a distinct order alias for each offer revision.")
                orders[key] = {"net_minor": 0, "currency": None, "offered": day}
                if "purchase" in e:
                    assignments[key] = e["purchase"]
                latest_terms = key
            order = orders.get(key)
            if not order or (kind not in {"offer", "accepted"} and "accepted" not in order):
                raise ValueError("Link evidence to the actual offered and accepted revision first.")
            if kind in {"accepted", "delivered"}:
                if kind in order:
                    raise ValueError("Already recorded for this order.")
                order[kind] = day
                if kind == "accepted":
                    accepted.append(key)
                    open_reason = None
            if kind in CASH:
                receipt = e["source"].strip().casefold()
                if receipt in receipts or order["currency"] not in (None, e["currency"]):
                    raise ValueError("Duplicate receipt or conflicting currency.")
                receipts.add(receipt)
                order["currency"] = e["currency"]
                order["net_minor"] += e["minor"] * (1 if kind == "payment" else -1)
                if order["net_minor"] < 0:
                    raise ValueError("Refund exceeds recorded receipts.")
                if order["net_minor"] == 0:
                    order.pop("first_retained", None)
                else:
                    order.setdefault("first_retained", day)
        dates.setdefault(kind, day)

    # A quote revision identifies terms. Only a separate purchase proves repeat business.
    # Keep old ledgers readable. The first acceptance is a baseline, never infer a
    # second purchase just because the next revision has another alias.
    purchases, unclassified = {}, []
    for index, key in enumerate(accepted):
        revision = orders[key]
        purchase = assignments.get(key, key if index == 0 else None)
        revision["purchase"] = purchase
        if purchase is None:
            unclassified.append(key)
            continue
        group = purchases.setdefault(purchase, {"retained": [], "currency": None})
        group["current"] = key
        if revision["currency"]:
            if group["currency"] not in (None, revision["currency"]):
                raise ValueError("Reconcile conflicting currencies within a purchase.")
            group["currency"] = revision["currency"]
        if revision["net_minor"] > 0:
            group["retained"].append(revision["first_retained"])

    payments = sorted(min(g["retained"]) for g in purchases.values() if g["retained"])
    # A checked balance still proves a paying buyer while the order count is unknown.
    retained = [o["first_retained"] for o in orders.values() if o["net_minor"] > 0]
    if retained and not payments:
        payments.append(min(retained))
    delivered = sum("delivered" in orders[g["current"]] for g in purchases.values())
    milestones = dict(first_conversation=dates.get("conversation"), first_offer=dates.get("offer"),
                      first_payment=min(retained, default=None),
                      repeat_payment=payments[1] if len(payments) > 1 else None)
    start = dates.get("start")
    elapsed = {key: (date.fromisoformat(day) - date.fromisoformat(start)).days
               if start and day and day >= start else None for key, day in milestones.items()}
    if "opt_out" in dates or "decline" in dates:
        action = "No follow-up. Respect the contact restriction."
    elif unclassified:
        action = "Check which accepted revisions belong to the same purchase before counting repeat business."
    elif any("delivered" not in orders[g["current"]] for g in purchases.values()):
        action = "Check delivery commitments and receipts against the accepted terms."
    elif latest_terms and "accepted" not in orders[latest_terms]:
        action = "Review the open offer and check objections and what the buyer actually agreed to."
    elif any(not g["retained"] for g in purchases.values()):
        action = "Reconcile actual receipts and refunds before counting a payment."
    elif purchases:
        action = "Review the buyer's result and any evidence of a new need."
    elif "conversation" not in dates:
        action = "Identify a reachable buyer and learn about a recent problem."
    elif "permission" not in dates:
        action = "Review the problem and check permission before a commercial ask."
    else:
        action = "Compare the workaround and constraints before drafting a scope."
    return dict(current=current, superseded=sorted(replaced), orders=orders,
                milestones=milestones, days_from_start=elapsed, retained_orders=len(payments),
                next_check=action, open_reason=open_reason, delivered_orders=delivered,
                unclassified=unclassified)


def read(path):
    if not path.exists():
        return []
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(rows, list):
        raise ValueError("Expected an array of entries.")
    return rows


def preview(root, business, buyer, event=None):
    path = record_path(root, business, buyer)
    rows = read(path)
    existing = summarize(rows)
    changed = False
    if event is not None:
        validate(event)
        if event not in rows:
            # A declined contact can have older imported offers. Keep that history readable.
            if event["kind"] == "offer" and any(
                    r["kind"] in {"opt_out", "decline"} for r in existing["current"]):
                raise ValueError("Contact is closed. Do not add an offer.")
            rows.append(event)
            changed = True
    report = summarize(rows) if changed else existing
    name = path.relative_to(root.resolve()).as_posix()
    token = hashlib.sha256(json.dumps([name, rows], sort_keys=True).encode()).hexdigest()
    return dict(file=name, revision=token, changed=changed, **report), rows


def keep_private(folder):
    """Saves run on their own, and a .gitignore from before 1.59 does not list this folder."""
    folder.mkdir(parents=True, exist_ok=True)
    rule = folder / ".gitignore"
    if not rule.exists():
        rule.write_text("*\n", encoding="utf-8")


def save(root, business, buyer, event, revision):
    path = record_path(root, business, buyer)
    keep_private(root.resolve() / "user" / "journeys")
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_suffix(".lock")
    try:
        with lock.open("x"):
            pass
    except FileExistsError:
        raise ValueError(f"Another save is open, or an earlier one was cut off. If nothing is running, delete {lock}") from None
    try:
        result, rows = preview(root, business, buyer, event)
        if result["revision"] != revision:
            raise ValueError("Different scope, event or history. Preview again.")
        if result["changed"]:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                             delete=False) as f:
                temp = Path(f.name)
                json.dump(rows, f, ensure_ascii=False, indent=2)
                f.write("\n")
            try:
                os.replace(temp, path)
            finally:
                temp.unlink(missing_ok=True)
        if read(path) != rows:
            raise ValueError("Could not verify the saved history.")
        return result
    finally:
        lock.unlink()


def business_summary(root, business):
    """Aggregate one authorized business, withholding names, amounts and note contents."""
    folder = record_path(root, business, "sample").parent
    totals = dict(buyer_records=0, with_conversation=0, with_offer=0,
                  paid_buyers=0, repeat_buyers=0, retained_orders=0, delivered_orders=0, revisions_to_review=0)
    first = dict(first_conversation=None, first_offer=None, first_payment=None, repeat_payment=None)
    receipts = set()
    if folder.exists():
        for record in sorted(folder.iterdir()):
            if record.suffix.lower() != ".json":
                continue
            if record != record_path(root, business, record.stem):
                raise ValueError("Unexpected buyer record name.")
            report = summarize(read(record))
            for entry in report["current"]:
                if entry["kind"] in CASH:
                    receipt = entry["source"].strip().casefold()
                    if receipt in receipts:
                        raise ValueError("Repeated receipt across buyers. Reconcile before counting.")
                    receipts.add(receipt)
            times = report["milestones"]
            totals["buyer_records"] += 1
            totals["with_conversation"] += int(bool(times["first_conversation"]))
            totals["with_offer"] += int(bool(times["first_offer"]))
            totals["paid_buyers"] += int(bool(times["first_payment"]))
            totals["repeat_buyers"] += int(bool(times["repeat_payment"]))
            totals["retained_orders"] += report["retained_orders"]
            totals["delivered_orders"] += report["delivered_orders"]
            totals["revisions_to_review"] += len(report["unclassified"])
            for name, day in times.items():
                if day and (not first[name] or day < first[name]):
                    first[name] = day
    return dict(business=business, counts=totals, earliest=first)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("business")
    parser.add_argument("buyer", nargs="?")
    parser.add_argument("--summary", action="store_true", help="Read aggregate outcomes for one business")
    parser.add_argument("--add", action="store_true", help="Preview one UTF-8 JSON event on stdin")
    parser.add_argument("--confirm", help="Revision of the approved preview")
    args = parser.parse_args()
    try:
        if args.summary:
            if args.buyer or args.add or args.confirm is not None:
                parser.error("A business summary is read-only. Omit the buyer and writes.")
            print(json.dumps(business_summary(ROOT, args.business), indent=2))
            return
        if not args.buyer:
            parser.error("Select a buyer or request a business summary.")
        if args.confirm is not None and (not args.add or not args.confirm):
            parser.error("Confirm requires an event and a revision.")
        event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig")) if args.add else None
        if args.add:
            validate(event)
        params = ROOT, args.business, args.buyer, event
        result = save(*params, args.confirm) if args.confirm else preview(*params)[0]
        print(json.dumps(dict(result, saved=bool(args.confirm)), indent=2))
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
