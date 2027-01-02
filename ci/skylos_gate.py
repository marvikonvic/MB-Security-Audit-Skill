"""Compare a pinned Skylos JSON-CI scan with individually reviewed findings."""
from collections import Counter
from datetime import date, datetime, timezone
import json
from pathlib import Path
import sys


def check_coverage(report):
    summary = report["issue_summary"]
    if report["analysis_errors"] or set(summary["not_checked"]) - {"dependencies"}:
        raise ValueError("Skylos did not complete source analysis")
    coverage = report["assessment"]["coverage"]
    if coverage["status"] != "complete":
        print("::warning::Partial Skylos coverage", coverage["incomplete_checks"])
        if set(coverage["incomplete_checks"]) - {"dependencies", "ai_defects"}:
            raise ValueError("Unreviewed coverage gap")
    if coverage["unchecked_file_count"]:
        raise ValueError("Incomplete file coverage")


def findings(report):
    check_coverage(report)
    summary = report["issue_summary"]
    results = []
    for category in ("danger", "ai_defects", "quality", "dependency_vulnerabilities",
                     "unused_functions", "unused_classes", "unused_variables", "unused_parameters",
                     "unused_files", "unused_imports"):
        if category == "dependency_vulnerabilities" and "dependencies" in summary["not_checked"]:
            continue
        for row in report[category]:
            if row.get("listing", {}).get("listed") is False:
                continue
            rule = row.get("rule_id", category)
            path = row["file"].removeprefix("/work/")
            name = row.get("name", row.get("symbol", ""))
            results.append(f"{rule} {path}:{row['line']} {name}".strip())
    if len(results) != summary["total"]:
        raise ValueError("Unclassified findings in Skylos report")
    return Counter(results)


def review_date(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError("Use canonical ISO dates")
    return day


def validate_review(item, today):
    """Windows start on the review date and expire on the next review date."""
    if not isinstance(item, dict):
        raise ValueError("Expected a triage record")
    for key in ("owner", "reviewed", "review_by", "reason"):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError("Incomplete triage record")
    if not review_date(item["reviewed"]) <= today < review_date(item["review_by"]):
        raise ValueError("Static analysis review required")


def approvals(baseline, today):
    approved = Counter()
    for item in baseline:
        validate_review(item, today)
        names = item.get("findings")
        if not isinstance(names, list) or not names:
            raise ValueError("Missing findings")
        for name in names:
            if not isinstance(name, str) or not name.strip() or name != name.strip() or name in approved:
                raise ValueError("Invalid or duplicate finding")
            approved[name] = 1
    return approved


def main(path):
    actual = findings(json.loads(Path(path).read_bytes()))
    baseline = json.loads(Path(__file__).with_name("skylos_review.json").read_bytes())
    approved = approvals(baseline, datetime.now(timezone.utc).date())
    if actual - approved:
        for key in sorted(actual - approved):
            print("Untriaged finding", key)
        raise SystemExit(1)
    print("Reviewed findings", actual.total(), "retired", (approved - actual).total())


if __name__ == "__main__":
    main(sys.argv[1])
