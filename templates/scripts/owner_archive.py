"""Preview a private data export, or verify and recover it into a new folder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
AREAS = {"core", "brain", "cadence", "context", "companies", "capture", "roles", "network",
         "clients", "projects", "drafts", "content", "user", "knowledge", "brands", "system", "memory"}
# Software and machine state. Anything else at the top level is named as skipped, so
# a folder the founder made is never left out in silence.
NOT_DATA = {"skills", "scripts", "templates", "docs", "updates", "assets", "notion-package", "state",
            "voice", "connectors", "agents.md", "gemini.md", "readme.md", "changelog.md", "contributing.md",
            "security.md", "license", "llms.txt", "version", "desktop.ini", "install.sh", "uninstall.sh",
            "start founder os.bat", "start founder os.command"}
FORMATS = set(("md txt json jsonl yaml yml csv tsv pdf docx pptx xlsx png jpg jpeg gif svg "
               "webp heic wav m4a mp3 mp4 mov mkv webm vtt srt").split())
MANIFEST = "owner-manifest.json"
LIMIT = 32 * 1024**3
DATABASE = "user/review/reviews.sqlite3"


def allowed(name):
    parts = name.split("/")
    if name == "MEMORY.md":
        return True
    if len(parts) < 2 or parts[0] not in AREAS:
        return False
    for part in parts:
        if (not part or part.startswith(".") or part.endswith((".", " "))
                or re.search(r'[<>:"\\|?*\x00-\x1f]', part)
                or re.fullmatch(r"con|prn|aux|nul|com\d|lpt\d", part.split(".")[0], re.I)):
            return False
    if name == DATABASE:
        return True
    if parts[0] == "user" and parts[1] not in {"preferences", "review", "work", "journeys",
                                              "routines.json", "routines.disabled.json"}:
        return False
    if parts[-1].lower() in {"agents.md", "claude.md", "gemini.md", "credentials.json",
                            "secrets.json", "tokens.json", "token.json"}:
        return False
    return Path(name).suffix.lower().lstrip(".") in FORMATS


def signature(stream, output=None):
    h = hashlib.sha256()
    size = 0
    while chunk := stream.read(1024 * 1024):
        h.update(chunk)
        size += len(chunk)
        if output:
            output.write(chunk)
    return {"bytes": size, "sha256": h.hexdigest()}


def inventory():
    files, omitted = {}, []
    names = set()
    for p in sorted(ROOT.iterdir()):
        if p.name == "MEMORY.md" and p.is_file() and p.resolve() == p:
            with p.open("rb") as stream:
                files[p.name] = signature(stream)
        elif p.name not in AREAS and p.name.lower() not in NOT_DATA and not p.name.startswith("."):
            omitted.append(p.name + ("/" if p.is_dir() else ""))
    for area in sorted(AREAS):
        folder = ROOT / area
        if folder.resolve() != folder:
            raise ValueError(f"{area}/ is a linked folder. Back up its source separately.")
        if not folder.is_dir():
            continue
        for p in sorted(folder.rglob("*")):
            name = p.relative_to(ROOT).as_posix()
            if p.is_symlink() or p.resolve() != p:
                raise ValueError(f"{name} is a link. Back up its source separately, then move the link out "
                                 "of this folder and export again.")
            if p.is_dir():
                continue
            if name.startswith(DATABASE + "-") or (area == "user" and p.suffix == ".lock"):
                raise ValueError(f"Close the review queue and any open save, then try again. Still in use: {name}")
            if area == "user" and p.name == ".gitignore":
                continue  # written by the OS, holds no data
            if not p.is_file() or not allowed(name):
                omitted.append(name)
                continue
            if name.casefold() in names:
                raise ValueError("Resolve filenames that differ only in case.")
            names.add(name.casefold())
            with p.open("rb") as stream:
                files[name] = signature(stream)
    if not files:
        raise ValueError("No supported owner records found.")
    if sum(f["bytes"] for f in files.values()) > LIMIT:
        raise ValueError("Archive exceeds 32 GiB. Back up large media separately.")
    if "user/routines.json" in files and "user/routines.disabled.json" in files:
        raise ValueError("Review existing disabled routines before exporting both versions.")
    return {"version": 1, "files": files}, omitted


def inspect(z):
    items = z.infolist()
    if (len(items) > 50000 or len({i.filename.casefold() for i in items}) != len(items)
            or sum(i.file_size for i in items) > LIMIT + 16 * 1024**2):
        raise ValueError("Archive exceeds limits or repeats a file.")
    if MANIFEST not in z.namelist() or z.getinfo(MANIFEST).file_size > 16 * 1024**2:
        raise ValueError("Expected a Founder OS owner manifest.")
    manifest = json.loads(z.read(MANIFEST))
    if not isinstance(manifest, dict) or manifest.get("version") != 1:
        raise ValueError("Unsupported backup format.")
    files = manifest.get("files")
    if not isinstance(files, dict) or not files or set(files) != set(z.namelist()) - {MANIFEST}:
        raise ValueError("Manifest and archive disagree.")
    for item in items:
        if item.filename == MANIFEST:
            continue
        if not allowed(item.filename) or stat.S_ISLNK(item.external_attr >> 16):
            raise ValueError("Unexpected path or file type.")
        with z.open(item) as stream:
            if signature(stream) != files[item.filename]:
                raise ValueError("File contents differ from the manifest.")
    return manifest


def summary(omitted):
    """A long list hides the one entry that matters, so past 40 it is counted by folder."""
    if len(omitted) <= 40:
        return omitted
    counts = {}
    for name in omitted:
        parts = name.split("/")
        key = name if len(parts) < 3 else "/".join(parts[:min(3, len(parts) - 1)]) + "/"
        counts[key] = counts.get(key, 0) + 1
    return [f"{key} ({n} files)" if n > 1 else key for key, n in counts.items()]


def preview(action, archive, target, manifest, omitted):
    info = dict(action=action, archive=str(archive), destination=str(target), manifest=manifest,
                skipped=summary(omitted), unencrypted=True)
    info["revision"] = hashlib.sha256(json.dumps(info, sort_keys=True).encode()).hexdigest()
    return info


def approved(info, token):
    if token is None:
        return False
    if token != info["revision"]:
        raise ValueError("Selection or contents changed. Preview again.")
    return True


def export_data(archive, token):
    if archive.exists() or archive.suffix.lower() != ".zip" or archive.is_relative_to(ROOT):
        raise ValueError("Select a new private ZIP outside the install.")
    manifest, omitted = inventory()
    info = preview("export", archive, archive, manifest, omitted)
    if not approved(info, token):
        return info
    with tempfile.TemporaryDirectory(dir=archive.parent) as tmp:
        stage = Path(tmp) / "copy.zip"
        with zipfile.ZipFile(stage, "x", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
            for name in manifest["files"]:
                z.write(ROOT / name, name)
            z.writestr(MANIFEST, json.dumps(manifest, sort_keys=True))
        with zipfile.ZipFile(stage) as z:
            inspect(z)
        if inventory() != (manifest, omitted):
            raise ValueError("Workspace changed during export.")
        # An exclusive destination also protects against a second concurrent export.
        with archive.open("xb") as output:
            try:
                with stage.open("rb") as src:
                    shutil.copyfileobj(src, output)
            except Exception:
                output.close()
                archive.unlink(missing_ok=True)
                raise
    return dict(info, saved=True)


def restore_data(archive, dest, token):
    if dest.exists() or dest.is_relative_to(ROOT):
        raise ValueError("Restore into a new folder outside the active install.")
    with zipfile.ZipFile(archive) as z:
        manifest = inspect(z)
        info = preview("restore", archive, dest, manifest, [])
        if not approved(info, token):
            return info
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            folder = Path(tmp) / "records"
            folder.mkdir()
            for name, expected in manifest["files"].items():
                safe = "user/routines.disabled.json" if name == "user/routines.json" else name
                path = folder / safe
                if not path.resolve().is_relative_to(folder):
                    raise ValueError("Unexpected destination.")
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(name) as source, path.open("xb") as target:
                    signature(source, target)
                with path.open("rb") as test:
                    if signature(test) != expected:
                        raise ValueError("Restore verification failed.")
            if dest.exists():
                raise ValueError("Destination now exists.")
            folder.rename(dest)
    return dict(info, saved=True, routines="disabled")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("export", "restore"))
    p.add_argument("archive", type=Path)
    p.add_argument("destination", type=Path, nargs="?")
    p.add_argument("--confirm")
    args = p.parse_args()
    try:
        # abspath folds "..", which Path.absolute() keeps, so ../records.zip is a direct path.
        archive = Path(os.path.abspath(args.archive))
        if archive.resolve() != archive:
            raise ValueError("Use a direct archive path.")
        if args.action == "export":
            if args.destination:
                p.error("Export takes only the archive path.")
            result = export_data(archive, args.confirm)
        else:
            if not args.destination or args.destination.resolve() != Path(os.path.abspath(args.destination)):
                p.error("Choose a direct recovery folder.")
            result = restore_data(archive, args.destination.resolve(), args.confirm)
        print(json.dumps(result, indent=2))
    except (OSError, RuntimeError, ValueError, zipfile.BadZipFile) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()

