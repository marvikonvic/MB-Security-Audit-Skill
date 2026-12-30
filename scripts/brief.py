"""Private projections of existing assessment decisions. Never score or authorize."""
from datetime import date
import json

from mb_engine.assessment import DONE, RANK, require


def findings(result):
    return sorted((row for row in result["input"]["rows"] if row["status"] in ("FAIL", "WARN")),
                  key=lambda row: RANK.index(row["severity"]))


def summarize(result, warnings, policy=None, denied=False):
    plan = result["plan"]
    coverage = result["coverage"]
    issues = findings(result)
    missing = [row["id"] for row in result["input"]["rows"]
               if row["status"] in ("MANUAL", "SKIPPED", "BLOCKED")]
    required = set(plan["required"])
    blockers = [row["id"] for row in result["input"]["rows"]
                if (row["id"] in required and row["status"] not in DONE)
                or (row["status"] == "FAIL" and row["severity"] in RANK[:2]
                    and result["changes"].get(row["id"]) != "EXISTING")]
    priorities = dict.fromkeys(blockers + [r["id"] for r in issues if r["id"] not in result["decisions"]] + missing)
    return dict(mode=plan["mode"], completion=result["completion"], gate=result["gate"],
                policy_gate=policy, release=result.get("release_review", {}).get("decision"),
                evaluated=coverage["evaluated"], total=coverage["planned"], coverage=coverage["percent"],
                severity={level: sum(row["severity"] == level for row in issues) for level in RANK},
                missing_evidence=missing, priority_ids=list(priorities)[:3], blockers=blockers,
                stop=result["input"]["stop"], conflicts=len(warnings or []), approval_denied=denied,
                uncertain=[row["id"] for row in issues if row["confidence"] in ("Low", "Unknown")],
                report="final.json")


def present(summary, level):
    view = summary.copy()
    if level == "minimal":
        for key in ("missing_evidence", "uncertain"):
            view[key] = len(view[key])
    if level != "detailed" and "score" in view:
        card = view["score"].copy()
        for field in ("partial_evidence", "excluded"):
            card[field] = len(card[field])
        view["score"] = card
    if view["conflicts"]:
        view["review"] = "evidence-conflicts.json"
    if view["uncertain"] or view["missing_evidence"]:
        view["gaps"] = "Review final.json and request independent evidence"
    return view


def project(row, result, detailed):
    key = row["id"]
    item = {field: row[field] for field in ("id", "status", "severity", "confidence") if field in row}
    if detailed or row.get("confidence") in ("Low", "Unknown") or row["status"] not in DONE:
        item.update(change=result["changes"].get(key), decision=result["decisions"].get(key),
                    required=key in result["plan"]["required"], reference="final.json#/input/rows")
    return item


def select(args, read):
    summary = read("summary")
    output = {"summary": present(summary, args.context)}
    command = args.command
    if command == "summary" and args.context != "detailed":
        return output
    result = read("final")
    rows = result["input"]["rows"]
    if command == "findings":
        rows = [r for r in findings(result) if not args.severity or r["severity"] == args.severity]
    elif command == "control":
        rows = [r for r in rows if r["id"] == args.id]
        require(len(rows) == 1, "Unknown control")
        detail = read("precision")
        output["precision"] = {name: records[args.id] for name, records in detail.items()
                               if name != "by_profile" and isinstance(records, dict) and args.id in records}
    elif command == "evidence" and args.missing:
        rows = [r for r in rows if r["id"] in summary["missing_evidence"]]
    elif command == "changes":
        rows = [r for r in rows if result["changes"].get(r["id"]) == "NEW"
                or (not args.new and r["id"] in result["changes"])]
    elif command == "exceptions":
        today = date.fromisoformat(args.as_of or result["input"]["run_date"])
        output["exceptions"] = [
            dict(id=r["id"], kind=name, expires=r["expires"], expired=date.fromisoformat(r["expires"]) <= today)
            for name in ("accepted-risks", "false-positives") for r in read(name)
            if not args.expiring or (date.fromisoformat(r["expires"]) - today).days <= 30]
        return output
    elif command == "summary":
        rows = [r for r in rows if r["id"] in summary["priority_ids"]]
    detailed = args.context == "detailed" or command in ("control", "changes") or summary["conflicts"]
    output["items"] = [project(row, result, detailed) for row in rows]
    return output


def display(data):
    print(json.dumps(data, separators=(",", ":")))
