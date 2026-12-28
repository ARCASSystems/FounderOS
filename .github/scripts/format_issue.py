"""
Formats audit_findings.json into a GitHub issue body.
No Claude. No API key. Fixed categories and counts only.
Piped into `gh issue create --body-file -` by the audit workflow.
"""
import json
import re
import os
import tempfile
from pathlib import Path


def findings_path() -> Path:
    """Mirror of the helper in audit.py so both scripts agree on the path
    and so local Windows runs do not break on a hardcoded /tmp/."""
    configured = os.environ.get("AUDIT_FINDINGS_PATH")
    if configured:
        return Path(configured)
    if os.name == "nt":
        return Path(tempfile.gettempdir()) / "audit_findings.json"
    return Path("/tmp/audit_findings.json")

SEVERITY = {
    "pii_names": "CRITICAL",
    "internal_ids": "CRITICAL",
    "internal_codenames": "HIGH",
    "old_namespace": "MEDIUM",
    "stale_version": "MEDIUM",
}

HINT = {
    "pii_names": "Personal names / private event names in a public repo. Remove or replace with generic placeholders.",
    "internal_ids": "Private Notion collection IDs or internal UUIDs. Delete the line entirely - do not replace.",
    "internal_codenames": "Internal codenames leaking publicly. Replace with `FounderOS`.",
    "old_namespace": "Deprecated `/personal-os:` namespace. Replace with `/founder-os:`.",
    "stale_version": "Stale `1.0.1` version string or `15 skills` count. Update to match VERSION file.",
}


def count(value):
    return value if type(value) is int and value >= 0 else 0


def main() -> None:
    findings = json.loads(findings_path().read_text())
    window = findings.get("scan_window")
    lines = ["## FounderOS Integrity Audit", ""]
    if window:
        period = "7 days ago" if window.get("since") == "7 days ago" else "selected window"
        lines.append(f"> Weekly digest from {period}, {count(window.get('commits_scanned'))} commit(s) scanned")
    else:
        sha = str(findings.get("commit"))
        short = sha[:8] if re.fullmatch("[0-9a-f]{40}", sha) else "unknown"
        actor = " by actor **ARCASSystems**" if findings.get("actor") == "ARCASSystems" else ""
        lines.append(f"> Commit {short}{actor}")
    lines += ["", "Review the run privately using .github/scripts/fix-audit.md."]
    totals = {}
    for finding in findings.get("leakage_findings", []):
        key = finding.get("check")
        category = key if isinstance(key, str) and key in SEVERITY else "private_check"
        totals[category] = totals.get(category, 0) + count(finding.get("count"))
    if totals:
        lines += ["", "## Findings"]
        for key, number in sorted(totals.items()):
            lines.append(f"- {key} ({SEVERITY.get(key, 'HIGH')}) - {number} match(es). "
                         + HINT.get(key, "Review privately and remove sensitive content."))
    touched = findings.get("touched_high_impact", [])
    for path in (".claude-plugin/", "LICENSE", "README.md"):
        if path in touched:
            lines.append(f"- [ ] Confirm the change to {path} was intentional.")
    lines += ["", "Confirm the scan has no unresolved matches. Explain intentional changes without posting evidence."]
    print("\n".join(lines))


if __name__ == "__main__":
    main()
