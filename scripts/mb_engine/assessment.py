"""Pinned assessment core. Rebuild with ci/bundle_engine.py."""
from collections import Counter
from datetime import date
import json
from pathlib import Path
from jsonschema import Draft202012Validator

import compliance
import release_review
from reliability import CATALOG, check_evidence, migrate, update_history

ROOT = Path(__file__).resolve().parents[2]
RANK = ["Critical", "High", "Medium", "Low", "Informational"]
DONE = {"PASS", "WARN", "FAIL"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def validate(name, data):
    if name == "baseline" and isinstance(data, dict) and data.get("version") == 1:
        name = "baseline-v1"
    schema = json.loads((ROOT / "schemas" / (name + ".schema.json")).read_text("utf-8-sig"))
    error = next(Draft202012Validator(schema).iter_errors(data), None)
    if error:
        raise ValueError(f"Invalid {name} ({error.validator})")
    return data


def read(name, path):
    return validate(name, json.loads(Path(path).read_text("utf-8-sig"), object_pairs_hook=unique))


def index(rows):
    items = {r["id"]: r for r in rows}
    require(len(items) == len(rows), "Duplicate control ID")
    return items


def evaluate(plan, data, base=None, exceptions=None):
    validate("plan", plan)
    validate("input", data)
    if (plan["mode"] == "RELEASE_REVIEW") != ("release" in data):
        raise ValueError("Release evidence must match RELEASE_REVIEW mode")
    check_evidence(plan, data)
    required = set(plan["required"])
    rows = index(data["rows"])
    require(required <= set(rows) == set(plan["controls"]), "Plan and rows differ")
    day = date.fromisoformat(data["run_date"])
    if plan["mode"] in {"DIFF", "PR_REVIEW", "INCREMENTAL", "RETEST"}:
        require(plan.get("base_ref"), "Missing base_ref")
    if plan["mode"] == "PR_REVIEW":
        require(plan["revision"] != plan["base_ref"], "PR base must differ from head")
        require(required and plan.get("pr"), "PR needs required controls and PR ID")
    if "mapping_version" in plan:
        require(plan["mode"] == "COMPLIANCE", "Invalid mapping mode")
    if plan["mode"] == "COMPLIANCE":
        require(plan.get("standard") and all("standard" in r for r in rows.values()), "Missing mapping")
    if plan["mode"] in {"INCREMENTAL", "RETEST"}:
        require(base, "Approved baseline required")
    if base is not None:
        validate("baseline", base)
        base = migrate(base)
        require(plan.get("base_ref") == base["revision"], "Wrong baseline revision")
    if exceptions is not None:
        validate("exceptions", exceptions)
    for other in (data, base, exceptions):
        if other is not None:
            require(all(plan[k] == other[k] for k in ("project", "env")), "Scope mismatch")
    require(data["revision"] == plan["revision"], "Revision mismatch")
    records = index(base["records"]) if base else {}
    old_records = records.copy()
    previous = Counter(r["severity"] for r in records.values() if r["state"] == "OPEN")
    decisions = {}
    if exceptions:
        seen = set()
        for group, label in (("accepted", "ACCEPTED"), ("false_positives", "FALSE_POSITIVE")):
            for item in exceptions[group]:
                if item["revision"] != plan["revision"]:
                    continue
                key = item["id"]
                require(key not in seen, "Conflicting decisions")
                seen.add(key)
                start, end = map(date.fromisoformat, (item["approved"], item["expires"]))
                require(start < end, "Decision dates")
                if key in rows and start <= day < end and start <= date.today() < end:
                    decisions[key] = label

    changes = {k: "UNVERIFIED" for k in records if k not in rows}
    block = data["stop"] != "NONE"
    review = False
    for key, row in rows.items():
        status = row["status"]
        prior = records.get(key)
        if status == "PASS" and plan["mode"] == "RETEST":
            require(row.get("retest_evidence"), "RETEST needs new evidence")
        if row["review"] != "NOT_REVIEWED":
            require("review_note" in row, "Review needs a record")
        if row["review"] in {"DISPUTED", "REFUTED"} or row["verification"] == "CONDITIONAL":
            require(status == "MANUAL", "Unresolved decision requires MANUAL")
        if row["verification"] == "CONDITIONAL":
            require("condition" in row, "Missing condition")
        if status in DONE:
            require(row["verification"] != "UNVERIFIED", "Missing evidence classification")
        if status in {"FAIL", "WARN"}:
            require(all(k in row for k in ("severity", "confidence", "title", "impact", "fix", "retest", "owner", "effort")), "Incomplete finding")
            require(row["review"] != "REFUTED", "Resolve refuted finding first")
        if status == "WARN":
            require(row["severity"] not in RANK[:2], "High impact cannot be WARN")
        if key in required and status not in DONE:
            block = True
        if status == "FAIL":
            severity = row["severity"]
            change = "NEW"
            if prior:
                if prior["state"] == "FIXED":
                    change = "REGRESSION"
                elif RANK.index(severity) < RANK.index(prior["severity"]):
                    change = "WORSENED"
                else:
                    change = "EXISTING"
            changes[key] = change
            records[key] = dict(id=key, severity=severity, revision=plan["revision"], state="OPEN")
            if change != "EXISTING":
                decisions.pop(key, None)
            if key not in decisions:
                if severity in RANK[:2] and change != "EXISTING":
                    block = True
                elif severity in RANK[:3] or row["confidence"] == "Low":
                    review = True
        else:
            decisions.pop(key, None)
            if status in {"MANUAL", "BLOCKED", "SKIPPED"} or (status == "WARN" and row["severity"] == "Medium"):
                review = True
            if prior and prior["state"] == "OPEN":
                require(status != "PASS" or row.get("retest_evidence"), "Prior issue requires retest evidence or MANUAL")
                if status == "PASS":
                    records[key] = dict(prior, state="FIXED", revision=plan["revision"])
                    changes[key] = "FIXED"
                else:
                    changes[key] = "UNVERIFIED"
                    review = True
                    if key in required:
                        block = True
    counts = Counter(r["status"] for r in rows.values())
    applicable = len(rows) - counts["N/A"]
    complete = sum(counts[k] for k in DONE)
    coverage = validate("coverage", dict(planned=len(rows), evaluated=complete, applicable=applicable,
                         percent=round(complete * 100 / applicable, 2) if applicable else None, counts=dict(counts)))
    state = data["stop"]
    if state == "NONE":
        state = "COMPLETE" if applicable == complete else "PARTIAL"
        if applicable and counts["BLOCKED"] == applicable:
            state = "BLOCKED"
    gate = "BLOCK" if block else "REVIEW" if review or not applicable else "ALLOW"
    current = Counter(r["severity"] for r in records.values() if r["state"] == "OPEN")
    trend = {level: {"before": previous[level] if base else None, "after": current[level],
                     "delta": current[level] - previous[level] if base else None} for level in RANK}
    result = dict(trend=trend, plan=plan, input=data, coverage=coverage, completion=state,
                  gate=gate, changes=changes, decisions=decisions)
    if "mapping_version" in plan:
        result["compliance"] = compliance.assess(plan, rows, decisions)
    if plan["mode"] == "RELEASE_REVIEW":
        result["release_review"] = release_review.assess(result, records)
    validate("report", result)
    update_history(records, old_records)
    snapshot = validate("baseline", dict(project=plan["project"], env=plan["env"], revision=plan["revision"],
                                        version=2, catalog=CATALOG, records=list(records.values())))
    return result, snapshot
