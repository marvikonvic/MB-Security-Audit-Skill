"""Reconcile approved, structured excerpts without modifying policy evidence."""
import argparse
from report_languages import language_option, translator
from datetime import date
import json
from pathlib import Path
import sys

from catalog import load_controls
from reliability import VERSION, redact
from report import ROOT, read, require, validate

# Source-specific labels in the MB exchange contract, not executable plugins.
ADAPTERS = {
    "mage-review": {"finding": "WARN", "blocker": "FAIL", "verified": "PASS"},
    "mb-magento-marketplace-audit": {"errors": "FAIL", "review": "WARN", "excluded": "UNKNOWN"},
    "magento2-performance-audit": {"met": "PASS", "missed": "FAIL", "skipped": "UNKNOWN"},
    "magento2-linter": {"error": "FAIL", "warning": "WARN", "clean": "PASS"},
    "hyva-module-compatibility": {"compatible": "PASS", "partial": "WARN", "incompatible": "FAIL"},
    "php-testing": {"passed": "PASS", "failed": "FAIL", "error": "FAIL", "skipped": "UNKNOWN"},
    "wp-security-review": {"CRITICAL": "FAIL", "WARNING": "WARN", "INFO": "UNKNOWN"},
    "devops-warden": {"ok": "PASS", "warning": "WARN", "failed": "FAIL", "unchecked": "UNKNOWN"},
}
CONTEXT = ("project", "env", "revision")


def reconcile(plan, reports):
    validate("plan", plan)
    known = {key for path in (ROOT / "profiles").glob("*.md") for key in load_controls(path)}
    require(set(plan["controls"]) <= known, "Unknown plan control")
    context = {key: plan[key] for key in CONTEXT}
    groups = {}
    total = 0
    for report in reports:
        validate("integration", report)
        require(all(report[key] == value for key, value in context.items()), "Different audit context")
        require(date.fromisoformat(report["date"]) <= date.today(), "Future report")
        source = report["source"]
        labels = ADAPTERS[source]
        origin = {key: report[key] for key in ("source", "version", "date", "limits")}
        for row in report["items"]:
            total += 1
            require(total <= 5000, "Too many observations")
            require(row["control"] in plan["controls"], "Control outside plan")
            require(row["label"] in labels, "Unexpected source label")
            key = (row["control"], row["subject"])
            record = dict(origin, label=row["label"], status=labels[row["label"]],
                          reference=row["reference"], evidence=row["evidence"])
            groups.setdefault(key, {})[json.dumps(record, sort_keys=True)] = record

    require(total, "No observations")
    result = dict(context, version=VERSION, observations=total, agreements=[], conflicts=[], unresolved=[])
    for (control, subject), records in sorted(groups.items()):
        entries = [records[key] for key in sorted(records)]
        statuses = {item["status"] for item in entries}
        if len(statuses - {"UNKNOWN"}) > 1:
            section = "conflicts"
        elif "UNKNOWN" in statuses:
            section = "unresolved"
        else:
            section = "agreements"
        result[section].append(dict(control=control, subject=subject, records=entries))
    return redact(result)


def export(plan, paths, out, language="en"):
    tr = translator(language)
    require(1 <= len(paths) <= 64, "Expected 1-64 files")
    require(sum(path.stat().st_size for path in paths) <= 8_388_608, "Input exceeds 8 MiB")
    result = reconcile(read("plan", plan), (read("integration", path) for path in paths))
    payload = json.dumps(result, ensure_ascii=False, indent=2).encode("utf8")
    out.mkdir(parents=True, exist_ok=False)
    (out / "integrations.json").write_bytes(payload)
    lines = ["MB " + VERSION + tr(" | Source review without a CI decision", " | Pregled izvora bez CI odluke"),
             " / ".join(result[key] for key in CONTEXT)]
    sections = (("conflicts", tr("Disagreements", "Neslaganja")),
                ("unresolved", tr("Incomplete evidence", "Nepotpuni dokazi")),
                ("agreements", tr("Agreements", "Bez neslaganja")))
    template = ("  {source} {version} ({date}) | {label} -> {status} | {reference}"
                + tr("\n    Evidence — {evidence}\n    Limits — {limits}",
                     "\n    Dokaz — {evidence}\n    Ograničenja — {limits}"))
    for key, title in sections:
        lines.append(f"\n{title} ({len(result[key])})")
        for group in result[key]:
            lines.append(f"{group['control']} / {group['subject']}")
            lines.extend(template.format(**item) for item in group["records"])
    (out / "REVIEW.txt").write_text("\n".join(lines) + "\n", encoding="utf8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("reports", type=Path, nargs="+")
    language_option(parser)
    args = parser.parse_args()
    try:
        export(args.plan, args.reports, args.out, args.language)
    except (OSError, ValueError, RecursionError) as error:
        sys.exit(f"Import failed ({type(error).__name__}). Check plan, contract and output directory.")


if __name__ == "__main__":
    main()
