"""Advisory, date-specific review of pseudonymous privacy evidence registers."""
from datetime import date

from reliability import redact
from report import require, validate


def indexed(rows, key):
    result = {row[key]: row for row in rows}
    require(len(result) == len(rows), "Duplicate register entry")
    return result


def evidence(record, day):
    if record is None:
        return "MISSING"
    start, end = (date.fromisoformat(record[k]) for k in ("reviewed", "expires"))
    require(start <= day and start < end, "Invalid review period")
    if end <= day:
        return "EXPIRED"
    if record["decision"] == "PENDING":
        return "PENDING"
    if not record["evidence"]:
        return "NO_EVIDENCE"
    return record["decision"]


def review(result, register):
    validate("privacy", register)
    require(redact(register) == register, "Redact the register before review")
    plan = result["plan"]
    require(plan["mode"] == "COMPLIANCE" and "compliance" in result, "Managed compliance plan required")
    require(all(register[k] == plan[k] for k in ("project", "env", "revision")), "Register scope mismatch")
    day = date.fromisoformat(register["as_of"])
    activities = indexed(register["processing"], "id")
    ropa = indexed(register["ropa"], "activity")
    dpia = indexed(register["dpia"], "activity")
    require(ropa.keys() | dpia.keys() <= activities.keys(), "Orphan privacy record")
    matrix = result["compliance"]
    frameworks = matrix["frameworks"]
    links = {key: {code for item in section["items"] for code in item["controls"]}
             for key, section in frameworks.items()}
    rows = indexed(result["input"]["rows"], "id")
    results = []
    for key, activity in sorted(activities.items()):
        controls = set(activity["controls"])
        require(controls <= rows.keys() and set(activity["frameworks"]) <= frameworks.keys(),
                "Out-of-scope reference")
        gaps = []
        states = {}
        for name, source in (("ropa", ropa), ("dpia", dpia)):
            state = evidence(source.get(key), day)
            states[name] = state
            if state not in {"DOCUMENTED", "NOT_REQUIRED"}:
                gaps.append(name.upper() + "_" + state)
        assessment = dpia.get(key)
        if activity["high_risk"] and states["dpia"] != "DOCUMENTED":
            gaps.append("HIGH_RISK_REVIEW")
        if assessment and states["dpia"] != "NOT_REQUIRED":
            if assessment["residual"] in {"HIGH", "UNKNOWN"}:
                gaps.append("RESIDUAL_REVIEW")
            if not assessment["measures"]:
                gaps.append("MISSING_MEASURES")
        unmapped = sorted(group for group in activity["frameworks"] if not controls & links[group])
        unresolved = sorted(code for code in controls if rows[code]["status"] != "PASS")
        if unmapped:
            gaps.append("MAPPING_GAP")
        if unresolved:
            gaps.append("CONTROL_REVIEW")
        results.append(dict(id=key, owner=activity["owner"], **states, gaps=gaps,
                            unresolved=unresolved, unmapped=unmapped))
    return dict(contract=1, advisory=True, as_of=register["as_of"], run_date=result["input"]["run_date"],
                mapping_version=matrix["version"], gate=result["gate"], activities=results,
                editions={k: v["edition"] for k, v in frameworks.items()},
                needs_review=sum(bool(row["gaps"]) for row in results))
