"""Offline MB policy report. Input is already reviewed, redacted evidence."""
import argparse
from collections import Counter
from datetime import date
from html import escape
import json
from pathlib import Path
import sys
from jsonschema import Draft202012Validator

import compliance
import dashboard
import release_review
from reliability import (VERSION, CATALOG, check_evidence, group_issues, migrate,
                         redact, update_history)

ROOT = Path(__file__).resolve().parents[1]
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


def clean(value):
    return escape(" ".join(str(value).split()), quote=False).replace("|", "&#124;").replace("[", "&#91;")


def write_reports(out, result, snapshot, exceptions, **preferences):
    result, snapshot, exceptions = redact([result, snapshot, exceptions])
    validate("report", result)
    validate("baseline", snapshot)
    plan, data, cov = result["plan"], result["input"], result["coverage"]
    rows = data["rows"]
    issues = sorted((r for r in rows if r["status"] in {"FAIL","WARN"}), key=lambda r: RANK.index(r["severity"]))
    issues = group_issues(issues, result["decisions"])
    summary = [f"# MB Security Audit · {plan['project']} / {plan['env']} / {plan['revision']}",
               f"{data['run_date']} · {plan['mode']} · {result['completion']} · CI {result['gate']}",
               clean(plan["scope"]), clean(data["limits"]),
               f"Obuhvat {cov['evaluated']}/{cov['applicable']} ({cov['percent']}%)" if cov["applicable"] else "Obuhvat N/A",
               " · ".join(f"{k} {v}" for k,v in cov["counts"].items()), "## Prioriteti"]
    for r in [r for r in issues if r["id"] not in result["decisions"]][:3]:
        summary.append(f"- {r['id']} · {r['severity']} · {clean(r['title'])}")
    gaps = [f"- {r['id']} · {clean(r['evidence'])}" for r in rows if r["status"] not in DONE | {"N/A"}]
    changes = ["# Promene"] + [f"- {k} · {v}" for k,v in result["changes"].items()]
    changes.append("## Otvoreni zapisi po ozbiljnosti (uključujući prenete)")
    for level, values in result["trend"].items():
        if values["before"] is None:
            changes.append(f"- {level} · {values['after']} (bez prethodne osnove)")
        else:
            changes.append(f"- {level} · {values['before']} → {values['after']} ({values['delta']:+d})")
    changes += ["## Odluke"] + [f"- {k} · {v}" for k,v in result["decisions"].items()]
    fixes, tests, details = ["# Plan ispravki"], ["# Ponovna potvrda"], ["## Nalazi"]
    for r in issues:
        key = r["id"]
        details.append("### " + key + " · " + clean(r["title"]))
        details.extend(f"- {k} — {clean(v)}" for k,v in r.items() if k not in ("title","id"))
        if key not in result["decisions"]:
            fixes.append(f"- {key} · {r['severity']} · {clean(r['owner'])} · {clean(r['fix'])} · {clean(r['effort'])} · {clean(r.get('deadline','—'))}")
            tests.append(f"- {key} · {clean(r['retest'])}")
    tests += [f"- {r['id']} · {clean(r['retest_evidence'])}" for r in rows if "retest_evidence" in r]
    table = ["## Registar", "| ID | Status | Dokaz | Potvrda | Druga ocena |", "|---|---|---|---|---|"]
    for r in rows:
        table.append("| " + " | ".join(clean(r[k]) for k in ("id","status","evidence","verification","review")) + " |")
    changes.append("## Istorija po reviziji")
    for record in snapshot["records"]:
        trail = " → ".join(f"{e['revision']} {e['severity']} {e['state']}" for e in record["history"])
        changes.append(f"- {record['id']} · {trail}")
    if not gaps:
        gaps.append("Nema otvorenih pitanja u izabranom obimu.")
    if summary[-1] == "## Prioriteti":
        summary.append("Nema rangiranih nalaza u ovom obimu.")
    if len(details) == 1:
        details.append("Nema FAIL ili WARN zapisa.")
    full = summary + ["## Otvorena pitanja"] + gaps + details + changes + ["\n".join(table)]
    full += [f"- {r['id']} · {clean(r['review_note'])}" for r in rows if "review_note" in r]
    full += [f"- {r['id']} · {clean(r[k])}" for r in rows for k in ("condition","standard") if k in r]
    matrix = result.get("compliance")
    appendix = compliance.render(matrix, clean) if matrix else []
    if appendix:
        summary.append(matrix["notice"])
        full.extend(appendix)
    page = dashboard.build(result, snapshot, exceptions, **preferences)
    out.mkdir(parents=True, exist_ok=False)

    def save(name, value):
        (out / name).write_text(value + "\n", encoding="utf-8")

    if "release_review" in result:
        review = release_review.markdown(result, clean)
        summary.extend(review[:review.index("## Dokazi i odgovornosti")])
        full.extend(review)
        save("RELEASE-REVIEW.md", "\n\n".join(review))
        packet = dict(result["release_review"], **data["release"], project=plan["project"],
                      env=plan["env"], run_date=data["run_date"], gate=result["gate"])
        save("release-review.json", json.dumps(packet, ensure_ascii=False, indent=2))
    if matrix:
        save("compliance.json", json.dumps(matrix, ensure_ascii=False, indent=2))
        save("COMPLIANCE.md", "\n\n".join(appendix))
    for name, lines in [("EXECUTIVE-SUMMARY",summary),("FINAL-REPORT",full),("CHANGE-SUMMARY",changes),
                        ("REMEDIATION-PLAN",fixes),("RETEST-REPORT",tests)]:
        save(name + ".md", "\n\n".join(lines))
    sarif = {"version":"2.1.0","runs":[{"tool":{"driver":{"name":"MB Security Audit","version":VERSION}},
             "results":[{"ruleId":r["id"],"level":"error" if r["severity"] in RANK[:2] else "warning",
                         "message":{"text":r["title"]},"properties":{"status":r["status"],"decision":result["decisions"].get(r["id"],"OPEN")}} for r in issues]}]}
    meta = {k:v for k,v in data.items() if k != "rows"}
    meta.update(skill=VERSION, plan=plan, gate=result["gate"], completion=result["completion"])
    for name, value in [("final.json",result),("baseline.json",snapshot),("coverage.json",cov),
                        ("findings.json",issues),("run-metadata.json",meta),("results.sarif",sarif),
                        ("accepted-risks.json",exceptions.get("accepted",[])),("false-positives.json",exceptions.get("false_positives",[]))]:
        save(name,json.dumps(value,ensure_ascii=False,indent=2))
    save("report.html", page)


def main():
    parser = argparse.ArgumentParser()
    for opt in ("plan","input","out","baseline","exceptions"):
        parser.add_argument("--"+opt, required=opt in ("plan","input","out"),type=Path)
    parser.add_argument("--ci",action="store_true")
    parser.add_argument("--history", type=Path, action="append", default=[])
    parser.add_argument("--organization", default="")
    parser.add_argument("--logo", type=Path)
    parser.add_argument("--language", choices=("sr", "en"), default="sr")
    parser.add_argument("--theme", choices=("light", "dark"), default="light")
    args = parser.parse_args()
    plan = read("plan",args.plan)
    data = read("input",args.input)
    base = read("baseline",args.baseline) if args.baseline else None
    exceptions = read("exceptions",args.exceptions) if args.exceptions else None
    result, snapshot = evaluate(plan,data,base,exceptions)
    previous = [read("report", path) for path in args.history]
    write_reports(args.out, result, snapshot, exceptions or {}, history=previous,
                  organization=args.organization, logo=args.logo, language=args.language, theme=args.theme)
    if "release_review" in result:
        decision = result["release_review"]["decision"]
        print(result["completion"], result["gate"], decision)
        return {"BLOCK": 1, "HOLD": 2, release_review.READY: 0}[decision] if args.ci else 0
    print(result["completion"],result["gate"])
    return {"ALLOW":0,"REVIEW":2,"BLOCK":1}[result["gate"]] if args.ci else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError,OSError) as error:
        print(str(error) if type(error) is ValueError else "File or JSON error. Use a new output directory.", file=sys.stderr)
        sys.exit(3)
