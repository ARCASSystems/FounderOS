#!/usr/bin/env python3
"""Build the downloadable Founder OS release.

Why this exists: for fifty-three versions the only download link pointed at
`archive/refs/heads/main.zip`, GitHub's raw branch archive. It extracts to a
folder called `FounderOS-main` and reads to a non-technical founder as exactly
what it is, a developer artifact. This builds the thing they should get
instead: one named file, extracting to one named folder, carrying the icon.

What it produces, into `dist/`:

  FounderOS-<version>.zip          the release asset
  FounderOS-<version>.zip.sha256   the checksum line for the release notes
  FounderOS.zip                    the same bytes under a name that never changes
  FounderOS.zip.sha256             its checksum line
  FounderOS-<version>-Setup.exe    Windows only, when Inno Setup 6 is installed
  FounderOS-Setup.exe              the same bytes under a name that never changes
  FounderOS-<version>.pkg          macOS only, when pkgbuild and productbuild are there
  FounderOS.pkg                    the same bytes under a name that never changes
  (each installer with its .sha256 line, as the ZIP has)

Why the installers: a ZIP asks a stranger to extract it before anything works,
and Explorer even lets them run the Start file from inside it, where it finds
nothing. The installer is one file: double-click, and the folder lands in a
place they own with a shortcut. Its recipe for Windows is
`.github/installer/founder-os.iss`. The Mac package is built here in full.
Each is built on its own system, so a release takes a Windows machine and a
Mac (GitHub's runners do both, see `.github/workflows/installers.yml`).

Why the unversioned copy: GitHub serves
`releases/latest/download/FounderOS.zip` from whichever release is newest,
but only when that release carries an asset with exactly that name. Uploaded
with every release, it is a download link that never has to be edited, so a
version bump can no longer leave the front door pointing at a 404.

Line endings: the archive carries what git holds, which is LF for every text
file. Two files must reach the founder as CRLF - `Start Founder OS.bat` (cmd
misparses labels in an LF batch file) and `desktop.ini` (Explorer reads it
inconsistently otherwise) - and `.gitattributes` says so with eol=crlf. A
checkout applies that; an archive built from blobs did not, so the shipped
.bat was LF. Every path whose `git check-attr eol` is crlf is now converted on
the way into the zip.

What goes in: every file git tracks, read from git's own object store rather
than from the working copy. Anything gitignored is excluded by construction
rather than by a list somebody has to remember - no `.git`, no `__pycache__`,
no `voice/runtime-log.jsonl`, no local state.

Reading blobs rather than files is the part worth keeping. Taking the file list
from git and the CONTENT from disk shipped whatever happened to be in the
working tree: an uncommitted edit, a debugging line, a pasted key. It also
shipped Windows line endings, because `.gitattributes` normalises on checkin
and a Windows checkout is CRLF on disk, so a ZIP built on Windows and a `git
clone` on Linux were not the same tree. Both are closed by asking git for the
bytes. A dirty tree is refused outright anyway, since the version you ship
should be the version you can go back to.

Two details that are easy to get wrong and expensive to miss:

  The exec bit. `Start Founder OS.command` is only double-clickable on a Mac if
  it keeps mode 755 through the archive. The mode comes from git's own index,
  not from the working copy, because a Windows checkout does not carry it.

  The DOS attribute bits. Windows draws the folder icon named in desktop.ini
  only when the folder carries the read-only marker bit, so the root entry is
  written with it, and desktop.ini with hidden and system. Measured on Windows
  11 against Explorer's own extractor: it ignores all three. Tools that read
  them, 7-Zip among them, get a branded folder straight out of the archive;
  everyone else gets it on the first double-click, because `Start Founder OS.bat`
  sets the same three bits itself. The launcher is the mechanism that carries
  the Explorer path, not a fallback for it.

Usage:

  python scripts/build_release.py                 # version from VERSION
  python scripts/build_release.py --version 1.60.0  # check the committed version first
  python scripts/build_release.py --zip-only     # no installer, on any system
  python scripts/build_release.py --allow-dirty  # build anyway, marked in the output
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# The name the folder carries once it is extracted. This is what the founder
# looks at for the next several years, so it is the product name, not a slug.
FOLDER_NAME = "Founder OS"
ASSET_STEM = "FounderOS"

INNO_RECIPE = REPO / ".github" / "installer" / "founder-os.iss"
PKG_ID = "com.arcassystems.founderos"

# MS-DOS attribute bits, as stored in the low byte of external_attr.
DOS_READONLY = 0x01
DOS_HIDDEN = 0x02
DOS_SYSTEM = 0x04
DOS_DIRECTORY = 0x10

# Paths that must never reach a release even if something starts tracking them.
# git already excludes all of these; this is the second lock, not the first.
NEVER_SHIP = (
    "user/",
    "core/",
    "content/video/",
    ".git/",
    "__pycache__/",
    ".pytest_cache/",
    "voice/runtime-log.jsonl",
)


def run(args: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=str(REPO), capture_output=True, text=True, **kw)


def tracked_files() -> list[tuple[str, int]]:
    """Every tracked path with its git file mode. Sorted, so builds repeat."""
    r = run(["git", "ls-files", "-s"])
    if r.returncode != 0:
        raise SystemExit(f"git ls-files failed: {r.stderr.strip()}")
    out: list[tuple[str, int]] = []
    for line in r.stdout.splitlines():
        if not line.strip():
            continue
        meta, path = line.split("\t", 1)
        mode = int(meta.split()[0], 8)
        out.append((path, mode))
    return sorted(out)


def blob_bytes(rel: str) -> bytes:
    """The committed content of one tracked path, straight from git.

    Git rather than `open(path)`: the working copy can carry an uncommitted
    edit and, on Windows, carries CRLF where the repository holds LF. Neither
    belongs in something a stranger downloads.
    """
    return read_blobs([rel])[rel]


def staged_but_uncommitted(rels: list[str]) -> list[str]:
    """Tracked paths that do not exist at HEAD yet.

    `git add` on a new file puts it in `ls-files` while HEAD has never seen it,
    so the blob read dies with a bare "missing" from git. Named here so
    --allow-dirty says what to do instead of crashing.
    """
    r = subprocess.run(["git", "ls-tree", "-r", "--name-only", "HEAD"],
                       cwd=str(REPO), capture_output=True, text=True)
    if r.returncode != 0:
        return []
    at_head = set(r.stdout.splitlines())
    return [rel for rel in rels if rel not in at_head]


def read_blobs(rels: list[str]) -> dict[str, bytes]:
    """Every blob through ONE git process.

    `git show` per file spawned five hundred processes and took over a minute
    on Windows. `cat-file --batch` reads the same objects down one pipe.
    """
    if not rels:
        return {}
    proc = subprocess.Popen(
        ["git", "cat-file", "--batch"], cwd=str(REPO),
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    query = "".join(f"HEAD:{r}\n" for r in rels).encode("utf-8")
    out, err = proc.communicate(query)
    if proc.returncode != 0:
        raise SystemExit(f"git cat-file failed: {err.decode(errors='replace')[:200]}")

    result: dict[str, bytes] = {}
    pos = 0
    for rel in rels:
        nl = out.find(b"\n", pos)
        if nl == -1:
            raise SystemExit(f"git cat-file returned nothing for {rel}")
        header = out[pos:nl].decode("utf-8", "replace")
        if header.endswith(("missing", "ambiguous")):
            raise SystemExit(f"git could not read HEAD:{rel} - {header}")
        size = int(header.rsplit(" ", 1)[1])
        start = nl + 1
        result[rel] = out[start:start + size]
        pos = start + size + 1            # skip the trailing newline git adds
    return result


def crlf_paths(rels: list[str]) -> set[str]:
    """The tracked paths .gitattributes marks eol=crlf, asked of git itself so
    the rule has one home. One process, NUL-separated, so a space in a name
    (Start Founder OS.bat) cannot split a record."""
    if not rels:
        return set()
    r = subprocess.run(
        ["git", "check-attr", "-z", "--stdin", "eol"],
        cwd=str(REPO), input=("\0".join(rels) + "\0").encode("utf-8"),
        capture_output=True,
    )
    if r.returncode != 0:
        # Failing open here ships an LF .bat, the exact defect this exists to
        # stop, so a broken attribute lookup stops the build instead.
        raise SystemExit("git check-attr failed, so line endings cannot be set: "
                         + r.stderr.decode("utf-8", "replace").strip()[:200])
    fields = r.stdout.decode("utf-8", "replace").split("\0")
    out: set[str] = set()
    for i in range(0, len(fields) - 2, 3):
        path, _attr, value = fields[i], fields[i + 1], fields[i + 2]
        if value == "crlf":
            out.add(path)
    return out


def to_crlf(data: bytes) -> bytes:
    """LF to CRLF without doubling a CR that is already there."""
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def dirty_paths() -> list[str]:
    """Tracked files that differ from HEAD. An untracked file is not a problem:
    it cannot reach the archive, because the archive is built from the index."""
    r = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"],
                       cwd=str(REPO), capture_output=True, text=True)
    if r.returncode != 0:
        # A gate that cannot check must not wave things through. Failing open
        # here means a broken git call silently ships whatever is on disk.
        raise SystemExit(
            "git status failed, so the working tree cannot be checked:\n  "
            + (r.stderr or "").strip()[:200]
            + "\nRefusing to build rather than guessing the tree is clean."
        )
    return [ln[3:].strip() for ln in r.stdout.splitlines() if ln.strip()]


def refuse_excluded(paths: list[str]) -> None:
    bad = [p for p in paths if p.replace("\\", "/").casefold().startswith(NEVER_SHIP)]
    if bad:
        raise SystemExit(
            "These paths are tracked but must never ship:\n  "
            + "\n  ".join(bad)
            + "\nUntrack them before building a release."
        )


def read_version(explicit: str | None) -> str:
    # The committed VERSION, the same bytes the ZIP carries, so the asset's name
    # can never disagree with the VERSION file inside it (release review T-13).
    try:
        committed = blob_bytes("VERSION")
    except (Exception, SystemExit):
        raise SystemExit("No committed VERSION file. Check the release checkout.")
    version = committed.decode("utf-8").strip().lstrip("v")
    if explicit is not None and explicit.strip().lstrip("v") != version:
        raise SystemExit(f"Build label disagrees with committed VERSION ({version}). Build the matching checkout.")
    return version


def build_zip(version: str, out_dir: Path, allow_dirty: bool = False) -> Path:
    entries = tracked_files()
    refuse_excluded([p for p, _ in entries])

    dirty = dirty_paths()
    if dirty and not allow_dirty:
        raise SystemExit(
            "The working tree has uncommitted changes, so the release would not "
            "match any commit:\n  " + "\n  ".join(dirty[:20])
            + ("\n  ..." if len(dirty) > 20 else "")
            + "\nCommit them, or pass --allow-dirty if you mean it. Either way the "
              "archive carries the COMMITTED bytes, never the working copy."
        )

    new_files = staged_but_uncommitted([rel for rel, _ in entries])
    if new_files:
        raise SystemExit(
            "These files are staged but not committed, so HEAD has no bytes for "
            "them:\n  " + "\n  ".join(new_files[:20])
            + ("\n  ..." if len(new_files) > 20 else "")
            + "\nCommit them or unstage them. --allow-dirty cannot help here: the "
              "archive is built from HEAD and HEAD does not have these files."
        )

    zip_path = out_dir / f"{ASSET_STEM}-{version}.zip"
    if zip_path.exists():
        zip_path.unlink()

    # One timestamp for every entry, taken from the commit, so two builds of the
    # same commit produce the same archive.
    r = subprocess.run(["git", "show", "-s", "--format=%ct", "HEAD"],
                       cwd=str(REPO), capture_output=True, text=True)
    import datetime as _dt
    when = (_dt.datetime.fromtimestamp(int(r.stdout.strip()))
            if r.returncode == 0 and r.stdout.strip().isdigit() else _dt.datetime.now())
    stamp = (when.year, when.month, when.day, when.hour, when.minute, when.second)

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        # The root folder entry, carrying the read-only marker that tells
        # Windows to read desktop.ini at all.
        root = zipfile.ZipInfo(f"{FOLDER_NAME}/", date_time=stamp)
        root.create_system = 3  # unix, so the exec bit below survives
        root.external_attr = (
            (stat.S_IFDIR | 0o755) << 16
        ) | DOS_DIRECTORY | DOS_READONLY
        z.writestr(root, b"")

        blobs = read_blobs([rel for rel, _ in entries])
        crlf = crlf_paths([rel for rel, _ in entries])
        for rel, mode in entries:
            data = blobs[rel]
            if rel in crlf:
                data = to_crlf(data)
            info = zipfile.ZipInfo(f"{FOLDER_NAME}/{rel}", date_time=stamp)
            info.create_system = 3
            unix_mode = 0o755 if mode == 0o100755 else 0o644
            dos = 0
            if Path(rel).name == "desktop.ini":
                dos = DOS_HIDDEN | DOS_SYSTEM
            info.external_attr = ((stat.S_IFREG | unix_mode) << 16) | dos
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)

    return zip_path


def write_checksum(zip_path: Path) -> Path:
    digest = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    sidecar = zip_path.with_suffix(zip_path.suffix + ".sha256")
    # newline="\n": on Windows, text mode would write \r\n, and `sha256sum -c`
    # on a Mac or Linux then reads the \r as part of the file name and fails.
    sidecar.write_text(f"{digest}  {zip_path.name}\n", encoding="utf-8", newline="\n")
    return sidecar


def write_stable_copy(zip_path: Path, stable_name: str | None = None) -> tuple[Path, Path]:
    """dist/FounderOS.zip: the same bytes as the versioned asset, under the one
    name `releases/latest/download/FounderOS.zip` resolves to. Its own
    checksum line names the file it sits next to. The installers pass their own
    stable name (FounderOS-Setup.exe, FounderOS.pkg) for the same reason."""
    stable = zip_path.with_name(stable_name or f"{ASSET_STEM}.zip")
    if stable.exists():
        stable.unlink()
    shutil.copyfile(zip_path, stable)
    return stable, write_checksum(stable)


def _shown(p: Path) -> str:
    try:
        return p.relative_to(REPO).as_posix()
    except ValueError:
        return str(p)


def upload_lines(version: str, groups: list[list[Path]]) -> list[str]:
    """One `gh release upload` line per asset and its checksum. Printed, never
    run: publishing is the maintainer's decision, made with eyes open."""
    return [
        f"gh release upload v{version} "
        + " ".join(f'"{_shown(p)}"' for p in group)
        + " --clobber"
        for group in groups if group
    ]


def stage_tree(work: Path) -> Path:
    """Write the committed tree to `work/Founder OS/`, as the ZIP carries it:
    the bytes at HEAD, CRLF where .gitattributes says, the exec bit from git's
    index. Both installers are built from this, so all three downloads hold the
    same files. Returns the `Founder OS` folder."""
    if work.exists():
        shutil.rmtree(work)
    tree = work / FOLDER_NAME
    tree.mkdir(parents=True)
    entries = tracked_files()
    refuse_excluded([rel for rel, _ in entries])
    blobs = read_blobs([rel for rel, _ in entries])
    crlf = crlf_paths([rel for rel, _ in entries])
    for rel, mode in entries:
        target = tree / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        data = blobs[rel]
        target.write_bytes(to_crlf(data) if rel in crlf else data)
        if mode == 0o100755:
            target.chmod(0o755)
    return tree


def find_iscc() -> str | None:
    """Inno Setup's compiler: on PATH, or where its installer puts it (per user
    first, then for all users)."""
    found = shutil.which("iscc")
    if found:
        return found
    candidates: list[Path] = []
    if os.environ.get("LOCALAPPDATA"):
        candidates.append(Path(os.environ["LOCALAPPDATA"]) / "Programs" / "Inno Setup 6" / "ISCC.exe")
    for var in ("ProgramFiles(x86)", "ProgramFiles"):
        if os.environ.get(var):
            candidates.append(Path(os.environ[var]) / "Inno Setup 6" / "ISCC.exe")
    for c in candidates:
        if c.is_file():
            return str(c)
    return None


class InstallerFailed(Exception):
    """The tool was there and the build still failed. Never a skip: a release
    built on the right system must not quietly ship without its installer."""


def tool_sizes(tree: Path) -> list[str]:
    """What the installer's tick boxes say about size, from the one tools list."""
    listed = json.loads((tree / "scripts" / "tools.json").read_text(encoding="utf-8"))
    sizes = {"PythonMB": "python_windows_bytes", "FfmpegMB": "ffmpeg_windows_bytes",
             "WordsMB": "words_windows_bytes", "ModelMB": "words_model_bytes"}
    rounded = [f"/D{name}={round(listed[key] / 1_000_000)}" for name, key in sizes.items()]
    # Round the selection once. Adding the rounded labels can lose a megabyte.
    return rounded + [f"/D{name[:-2]}Bytes={listed[key]}" for name, key in sizes.items() if name != "ModelMB"]


def build_exe(version: str, out_dir: Path) -> Path | None:
    """The Windows installer. None, with a reason, when this is not Windows or
    Inno Setup 6 is not installed."""
    if sys.platform != "win32":
        print("  exe: skipped, not running on Windows")
        return None
    iscc = find_iscc()
    if iscc is None:
        print("  exe: skipped, Inno Setup 6 not found (free: https://jrsoftware.org/isdl.php)")
        return None

    work = out_dir / "_exe"
    tree = stage_tree(work)
    base = f"{ASSET_STEM}-{version}-Setup"
    exe_path = out_dir / f"{base}.exe"
    if exe_path.exists():
        exe_path.unlink()
    r = subprocess.run(
        [iscc, "/Q", f"/DAppVersion={version}", f"/DSourceDir={tree}",
         f"/DOutputDir={out_dir}", f"/DOutputBase={base}", *tool_sizes(tree), str(INNO_RECIPE)],
        capture_output=True, text=True,
    )
    shutil.rmtree(work, ignore_errors=True)
    if r.returncode != 0 or not exe_path.is_file():
        raise InstallerFailed("Inno Setup failed:\n" + ((r.stdout or "") + (r.stderr or "")).strip()[-1500:])
    return exe_path


# The Mac package installs into the person's own home folder ("Install for me
# only" is the only choice offered), so macOS asks for no administrator
# password and the files belong to them. The check refuses a home that already
# has a Founder OS folder, whatever is in it, so an install never overwrites
# what they wrote: a second install, or a folder of their own by that name.
PKG_DISTRIBUTION = """<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
    <title>Founder OS</title>
    <domains enable_anywhere="false" enable_currentUserHome="true" enable_localSystem="false"/>
    <options customize="never" require-scripts="false" hostArchitectures="x86_64,arm64"/>
    <conclusion file="conclusion.html" mime-type="text/html"/>
    <installation-check script="noFounderOSYet()"/>
    <script><![CDATA[
function noFounderOSYet() {
    var home = system.env.HOME;
    if (home && system.files.fileExistsAtPath(home + '/Founder OS')) {
        my.result.title = 'Your home folder already has a Founder OS folder';
        my.result.message = 'Installing into it could overwrite your own files, so this installer will not. If it is your Founder OS, open it and say: update Founder OS. If it is a folder of your own, rename it and run this installer again.';
        my.result.type = 'Fatal';
        return false;
    }
    return true;
}
    ]]></script>
    <choices-outline>
        <line choice="founder-os"/>
    </choices-outline>
    <choice id="founder-os" visible="false" title="Founder OS">
        <pkg-ref id="{pkg_id}"/>
    </choice>
    <pkg-ref id="{pkg_id}" version="{version}" onConclusion="none">founder-os-component.pkg</pkg-ref>
</installer-gui-script>
"""

PKG_CONCLUSION = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
body { font-family: -apple-system, Helvetica, sans-serif; font-size: 13px; line-height: 1.5; }
</style></head><body>
<h2>Founder OS is installed</h2>
<p>It is in your home folder, in a folder called <b>Founder OS</b>.</p>
<p>To find it: in Finder, click <b>Go</b> in the menu bar, then <b>Home</b> (or press Shift-Command-H). Open <b>Founder OS</b> and double-click <b>Start Founder OS</b>. A small window asks your name and which AI tool you use. If a free tool Founder OS uses is missing on this Mac, a second window offers to get it.</p>
<p>If macOS says it cannot open Start Founder OS, open System Settings, then <b>Privacy &amp; Security</b>, scroll down, click <b>Open Anyway</b>, and confirm with <b>Open</b>.</p>
<p>Your own notes and plans are saved in that folder too. Removing Founder OS later never deletes them unless you delete the folder yourself.</p>
</body></html>
"""


def build_pkg(version: str, out_dir: Path) -> Path | None:
    """The Mac installer package. None, with a reason, when this is not a Mac
    or Apple's package tools are missing."""
    if sys.platform != "darwin":
        print("  pkg: skipped, not running on macOS")
        return None
    if shutil.which("pkgbuild") is None or shutil.which("productbuild") is None:
        print("  pkg: skipped, pkgbuild or productbuild not found (xcode-select --install)")
        return None

    work = out_dir / "_pkg"
    # A run that stopped part way leaves this behind, and mkdir below would fail on it.
    shutil.rmtree(work, ignore_errors=True)
    tree = stage_tree(work / "payload")
    resources = work / "resources"
    resources.mkdir(parents=True)
    (resources / "conclusion.html").write_text(PKG_CONCLUSION, encoding="utf-8")
    dist_xml = work / "distribution.xml"
    dist_xml.write_text(PKG_DISTRIBUTION.replace("{pkg_id}", PKG_ID).replace("{version}", version),
                        encoding="utf-8")
    component = work / "founder-os-component.pkg"

    # The package's root is the Founder OS folder itself, never the home folder,
    # so installing cannot touch the home folder's own owner or permissions.
    # install-location is read against the home folder, because the only domain
    # the distribution enables is the current user's home.
    r = subprocess.run(
        ["pkgbuild", "--root", str(tree), "--identifier", PKG_ID,
         "--version", version, "--install-location", f"/{FOLDER_NAME}", str(component)],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        shutil.rmtree(work, ignore_errors=True)
        raise InstallerFailed("pkgbuild failed:\n" + (r.stderr or r.stdout).strip()[-1500:])

    pkg_path = out_dir / f"{ASSET_STEM}-{version}.pkg"
    if pkg_path.exists():
        pkg_path.unlink()
    r = subprocess.run(
        ["productbuild", "--distribution", str(dist_xml), "--resources", str(resources),
         "--package-path", str(work), str(pkg_path)],
        capture_output=True, text=True,
    )
    shutil.rmtree(work, ignore_errors=True)
    if r.returncode != 0 or not pkg_path.is_file():
        raise InstallerFailed("productbuild failed:\n" + (r.stderr or r.stdout).strip()[-1500:])
    return pkg_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Build the Founder OS release assets.")
    ap.add_argument("--version", help="Require this version to match the committed VERSION file.")
    ap.add_argument("--out", default="dist", help="Output directory (default: dist).")
    ap.add_argument("--zip-only", action="store_true",
                    help="Build the ZIP only, no installer for this system.")
    ap.add_argument("--allow-dirty", action="store_true",
                    help="Build from HEAD even with uncommitted changes present.")
    args = ap.parse_args()

    version = read_version(args.version)
    out_dir = (REPO / args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Building Founder OS {version}")
    zip_path = build_zip(version, out_dir, allow_dirty=args.allow_dirty)
    sidecar = write_checksum(zip_path)
    stable, stable_sidecar = write_stable_copy(zip_path)

    with zipfile.ZipFile(zip_path) as z:
        names = z.namelist()
    size_mb = zip_path.stat().st_size / 1_000_000
    print(f"  zip: {zip_path.name}  {len(names)} entries, {size_mb:.2f} MB ({zip_path.stat().st_size:,} bytes)")
    print(f"  sha256: {sidecar.read_text(encoding='utf-8').split()[0]}")
    print(f"  stable copy: {stable.name} (same bytes; the latest/download link)")
    print(f"  extracts to: {FOLDER_NAME}/")
    print("  contents: the committed bytes at HEAD, not the working copy")
    if args.allow_dirty and dirty_paths():
        print("  WARNING: --allow-dirty was passed and the tree is dirty. The "
              "archive still holds HEAD, so it does NOT contain your uncommitted work.")

    groups: list[list[Path]] = [[zip_path, sidecar], [stable, stable_sidecar]]
    if not args.zip_only:
        for kind, builder, stable_name in (("exe", build_exe, f"{ASSET_STEM}-Setup.exe"),
                                           ("pkg", build_pkg, f"{ASSET_STEM}.pkg")):
            try:
                built = builder(version, out_dir)
            except InstallerFailed as e:
                print(f"  {kind}: FAILED\n{e}")
                return 1
            if built is None:
                continue
            built_sidecar = write_checksum(built)
            built_stable, built_stable_sidecar = write_stable_copy(built, stable_name)
            print(f"  {kind}: {built.name}  {built.stat().st_size / 1_000_000:.2f} MB ({built.stat().st_size:,} bytes), "
                  f"stable copy {built_stable.name}")
            groups += [[built, built_sidecar], [built_stable, built_stable_sidecar]]

    print()
    print("Release checklist:")
    print("  1. Upload to the release tagged v" + version + " (each versioned asset,")
    print("     then the stable copy every release must also carry):")
    for line in upload_lines(version, groups):
        print("       " + line)
    print("  2. Prove GitHub serves them - the text check alone said 'Current' for")
    print("     v1.56.0 while its asset was a 404:")
    print("       python scripts/check_download_links.py --require-published")
    print("  The README download link must point at that asset;")
    print("  scripts/check_download_links.py fails the suite if it does not.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
