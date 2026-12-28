# How much will I download?

Open [the latest public release](https://github.com/ARCASSystems/FounderOS/releases/latest) to see the actual files. Choose one installer or the ZIP. On an existing installation ask "check for updates without installing" or run `python scripts/release_check.py check`. Use `python3` on Mac. If this helper is missing, use the release page and the update instructions already in your folder.

The check compares your VERSION with the published release. It shows each full file and its change from your version when both sizes are available. A 50 KB increase on a 3 MB installer still means downloading the whole 3 MB. A Git transfer or branch archive can differ. Allow extra space for extraction, backups, recordings and output.

## Choose what you need

You can start with a buyer conversation and a written draft. Skip video if you use your own editor. You can ask for clips later. The scripts require Python. If you need it, the download adds about 33 MB on Windows or 75 MB on Mac. On Windows, adding both video tools costs about 207 MB. On an Apple silicon Mac the caption tool adds about 57 MB plus a variable Homebrew download for ffmpeg if needed. The first use of captions can fetch about 486 MB more. Confirm before starting on a metered connection.

These estimates include everything you select, even if already installed. Choose only the missing tools, using the current list in `scripts/tools.json`. These commands install nothing.

```text
python scripts/release_check.py tools --system windows --select ffmpeg words
python3 scripts/release_check.py tools --system mac --select python ffmpeg words
```

## Hear about changes

Automatic checks start off. To turn them on, run `python scripts/release_check.py enable`. To stop, run `python scripts/release_check.py disable`. Both write `state/release-notices.json` in this installation. No account or background service is needed.

On the next double-click launch or Claude Code session start with Python, and at most once per day after that, the helper requests public release and main metadata from GitHub. GitHub sees normal connection information and may see your version for the size comparison. No founder files are sent. The file keeps your choice, last check time, release number and main revision. Offline checks stay quiet. Use the manual check to retry immediately. Other clients can run `python scripts/release_check.py on-open`.

The first check establishes the main baseline and reports a newer release if available. Later checks report a changed main revision or a newer release once. Several commits can produce one notice. A notice never installs anything. A change on main with the same VERSION can be reviewed in [history](https://github.com/ARCASSystems/FounderOS/commits/main/) while waiting for a release.

## Review before updating

Ask for a review from your version through the target. The update procedure tracks main and can include unreleased changes. Read all skipped release notes and update packs, then check the install guide, setup, commands, skills, tool list, permissions, backups and rollback against your choices. Ask for the impact on your files, transfer size and any missing evidence before approving. Keep a separate backup. Never run a fresh installer into your existing folder.

## Review a local candidate from the beginning

Run `python scripts/release_check.py review` in the copy you are evaluating. It lists the recorded versions in order, CHANGELOG line numbers, matching packs and cross-checks. With no starting version, include the early history under "Earlier versions" in CHANGELOG too. Read the Unreleased section separately. A missing entry needs investigation. This list cannot prove a migration works.

For example, `python scripts/release_check.py review --since 1.59.0 --target 1.60.0` lists the v1.60.0 packs only. Do this on the review copy. Never execute code from an unreviewed download. Record what changes for a new founder and an existing founder, what stays private, which tools become optional, and how a failed upgrade is reversed. Compare actual archive sizes and the site links before publishing.

## Before rolling back

Keep a separate copy of your folder. Ask your assistant to compare the matching backup and manifests first. For updates with a manifest pair, run `python scripts/release_check.py rollback-plan --stamp <ts>` using the folder name under `state/.update-manifests/`. It only reads files. The restore and remove lists cover unchanged incoming files. The review list includes protected files and later edits. Resolve differences first. Verify your backup and native skills separately. A plan alone does not restore anything.
