"""Preview and save preferences for one business and one kind of work."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("goal", "audience", "voice", "look", "sound", "avoid", "examples",
          "tools", "budget", "review", "channel", "evidence")
FORMATS = ("general", "post", "carousel", "cover", "poster", "video", "motion",
           "outreach", "offer", "delivery", "deck", "document", "finance",
           "strategy", "product", "operations", "research", "meeting", "email")


def location(root, business, kind):
    if (not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", business)
            or re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", business)
            or kind not in FORMATS):
        raise ValueError("Use a lowercase business slug and a supported format.")
    base = root.resolve()
    target = base / "user" / "preferences" / business / (kind + ".json")
    if target.resolve() != target:
        raise ValueError("Choose a profile inside the workspace without links.")
    return target


def checked(values, patch=False):
    if not isinstance(values, dict):
        raise ValueError("Expected a JSON object.")
    for key, value in values.items():
        if key not in FIELDS:
            raise ValueError("Unknown field. Choose from " + ", ".join(FIELDS))
        if value is None and patch:
            continue
        if not isinstance(value, str) or not value.strip() or len(value) > 1500:
            raise ValueError("Use 1 to 1500 characters per field.")
    return values


def read(path):
    try:
        return checked(json.loads(path.read_text(encoding="utf-8-sig")))
    except FileNotFoundError:
        return {}


def preview(root, business, kind, changes=None, reset=False):
    path = location(root, business, kind)
    base = read(location(root, business, "general")) if kind != "general" else {}
    before = read(path)
    after = {} if reset else before.copy()
    for key, value in checked({} if changes is None else changes, patch=True).items():
        if value is None:
            after.pop(key, None)
        else:
            after[key] = value.strip()
    result = dict(file=path.relative_to(root.resolve()).as_posix(), inherited=base,
                  before=before, after=after, effective=base | after)
    result["revision"] = hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()
    return result


def keep_private(folder):
    """Saves run on their own, and a .gitignore from before 1.59 does not list this folder."""
    folder.mkdir(parents=True, exist_ok=True)
    rule = folder / ".gitignore"
    if not rule.exists():
        rule.write_text("*\n", encoding="utf-8")


def save(root, business, kind, changes, reset, revision):
    path = location(root, business, kind)
    keep_private(root.resolve() / "user" / "preferences")
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.parent / ".editing"
    try:
        with lock.open("x"):
            pass
    except FileExistsError:
        raise ValueError(f"Another save is open, or an earlier one was cut off. If nothing is running, delete {lock}") from None
    try:
        proposed = preview(root, business, kind, changes, reset)
        if proposed["revision"] != revision:
            raise ValueError("The proposal changed. Preview it again before saving.")
        if proposed["after"] != proposed["before"]:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                             delete=False) as temp:
                tmp = Path(temp.name)
                json.dump(proposed["after"], temp, ensure_ascii=False, indent=2)
                temp.write("\n")
            try:
                os.replace(tmp, path)
            finally:
                tmp.unlink(missing_ok=True)
        return proposed
    finally:
        lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("business")
    parser.add_argument("format", choices=FORMATS)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--patch", type=Path, help="UTF-8 JSON, null clears one override")
    group.add_argument("--reset", action="store_true", help="clear just this format")
    parser.add_argument("--confirm", help="exact revision from the approved preview")
    args = parser.parse_args()
    try:
        changes = json.loads(args.patch.read_text(encoding="utf-8-sig")) if args.patch else {}
        checked(changes, patch=True)
        params = ROOT, args.business, args.format, changes, args.reset
        if args.confirm:
            if not args.patch and not args.reset:
                parser.error("Choose a patch or reset first.")
            result = save(*params, args.confirm)
        else:
            result = preview(*params)
        print(json.dumps(dict(result, saved=bool(args.confirm)), indent=2))
    except (ValueError, OSError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
