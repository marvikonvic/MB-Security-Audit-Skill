"""Apply evidence safeguards before invoking the unchanged bundled assessment engine."""
from collections import Counter
from datetime import date
from unicodedata import normalize

import mapping_trace
from specifications import criterion, edition, pins
from evidence_trust import fingerprint, suspicious
from mb_engine.assessment import evaluate as engine_evaluate, index, require, validate

CONFIDENCE = {"Confirmed": 100, "High": 85, "Medium": 70, "Low": 40, "Unknown": 0}
WEIGHTS = {"relevance": 25, "provenance_integrity": 20, "freshness": 20,
           "completeness": 20, "independent_confirmation": 15}


def quality(*, relevance, provenance_integrity, freshness, completeness, independent_confirmation):
    factors = dict(relevance=relevance, provenance_integrity=provenance_integrity,
                   freshness=freshness, completeness=completeness,
                   independent_confirmation=independent_confirmation)
    points = {key: weight if factors[key] else 0 for key, weight in WEIGHTS.items()}
    return dict(contributions=points, total=sum(points.values()), advisory=True)


def proof_quality(row, plan, day, trusted):
    proof = row["proof"]
    current = date.fromisoformat(proof["expires"]) > max(day, date.today())
    correct = proof["revision"] == plan["revision"]
    intact = trusted and proof["origin"] == "VERIFIED" and not suspicious(row)
    complete = proof["mandatory_complete"] and row["verification"] not in ("UNVERIFIED", "CONDITIONAL")
    relevant = proof["relevant"] and correct
    if row["status"] == "PASS":
        require(relevant and intact and current and complete, "Review missing or untrusted proof")
    return quality(relevance=relevant, provenance_integrity=intact, freshness=current,
                   completeness=complete, independent_confirmation=row["review"] == "CONFIRMED")


def binding(row):
    spec = edition(row["id"])
    return dict(evidence_sha256=fingerprint(row),
                criterion_sha256=spec.get("legacy_binding") or criterion(spec))


def compare_criteria(plan, base):
    previous = (base or {}).get("criteria", {})
    if not previous and "criteria" not in plan:
        return {}, {}
    current = pins(plan["controls"])
    if "criteria" in plan:
        require(current == plan["criteria"], "Control edition changed. Prepare a fresh plan.")
    changes = {}
    for key, pin in current.items():
        prior = previous.get(key)
        if prior and prior["sha256"] != pin["sha256"]:
            changes[key] = dict(reason="CRITERION_CHANGED", previous=prior, current=pin)
    return {**previous, **current}, changes


def identity(value):
    return " ".join(normalize("NFKC", value).replace("\u200b", "").casefold().split())


def invalidation(item, hashes, owner):
    reviewer = identity(item.get("reviewer", ""))
    if (item.get("owner_confirmed") is not True or not reviewer or reviewer == identity(owner) or not identity(owner)
            or not item.get("reason", "").strip() or suspicious(item)):
        return "REVIEW_REQUIRED"
    if item.get("criterion_sha256") != hashes["criterion_sha256"]:
        return "CRITERION_CHANGED"
    if item.get("evidence_sha256") != hashes["evidence_sha256"]:
        return "EVIDENCE_CHANGED"
    return None


def invalid_proof(row, revision, day):
    proof = row.get("proof")
    return bool(proof and (proof["origin"] != "VERIFIED" or proof["revision"] != revision
                           or not proof["mandatory_complete"] or not proof["relevant"]
                           or date.fromisoformat(proof["expires"]) <= day))


def exception_state(item, row, hashes, revision, day, trusted):
    start, end = (date.fromisoformat(item[field]) for field in ("approved", "expires"))
    require(start < end, "Decision dates")
    if item["revision"] != revision:
        return "REVISION_CHANGED"
    if day < start or date.today() < start:
        return "NOT_YET_ACTIVE"
    if max(day, date.today()) >= end:
        return "EXPIRED"
    if not row or row["status"] != "FAIL":
        return "NO_CURRENT_FAILURE"
    reason = invalidation(item, hashes, item["owner"])
    if reason:
        return reason
    if invalid_proof(row, revision, max(day, date.today())):
        return "INVALID_PROOF"
    if not trusted or suspicious(row):
        return "REVIEW_REQUIRED"
    return "ELIGIBLE"


def rates(findings, decisions, profile=False):
    total, confirmed = Counter(), Counter()
    for key in findings:
        group = key.partition(".")[0] if profile else key
        total[group] += 1
        confirmed[group] += int(decisions.get(key) == "FALSE_POSITIVE")
    return {key: dict(findings=n, confirmed=confirmed[key], percent=round(100 * confirmed[key] / n, 2))
            for key, n in sorted(total.items())}


def inspect_rows(plan, data, trusted):
    day = date.fromisoformat(data["run_date"])
    scores, hashes = {}, {}
    for row in data["rows"]:
        key, confidence = row["id"], row.get("confidence")
        if confidence == "Confirmed":
            require(row["verification"] not in ("UNVERIFIED", "CONDITIONAL")
                    and row["status"] in ("PASS", "FAIL", "WARN"), "Direct verification required")
        if row["status"] == "PASS":
            require(confidence not in ("Unknown", "Low", "Medium") and not suspicious(row),
                    "Insufficient or disputed evidence")
        if "proof" in row:
            scores[key] = proof_quality(row, plan, day, trusted)
            if confidence == "Confirmed":
                require(all(scores[key]["contributions"][name]
                        for name in ("relevance", "provenance_integrity", "freshness", "completeness")),
                        "Unconfirmed proof")
        if row["status"] in ("FAIL", "WARN"):
            hashes[key] = binding(row)
    return scores, hashes


def evaluate(plan, data, base=None, exceptions=None, *, trusted=False, details=None):
    validate("plan", plan)
    validate("input", data)
    if any(r["status"] == "PASS" and suspicious(r) for r in data["rows"]):
        data = dict(data, rows=[dict(r, status="MANUAL", verification="UNVERIFIED")
                                if r["status"] == "PASS" and suspicious(r) else r for r in data["rows"]])
    rows = index(data["rows"])
    if base is not None:
        validate("baseline", base)
    versions, changed = compare_criteria(plan, base)
    scores, hashes = inspect_rows(plan, data, trusted)
    states = {}
    ledger = exceptions
    if exceptions is not None:
        validate("exceptions", exceptions)
        approved = []
        for item in exceptions["false_positives"]:
            key = item["id"]
            state = exception_state(item, rows.get(key), hashes.get(key), plan["revision"],
                                    date.fromisoformat(data["run_date"]), trusted)
            if key in changed:
                state = "CRITERION_CHANGED"
            if item["revision"] == plan["revision"]:
                require(key not in states or states[key] == "REVISION_CHANGED", "Duplicate decision")
                states[key] = state
            else:
                states.setdefault(key, state)
            if state == "ELIGIBLE":
                approved.append(item)
        accepted = [x for x in exceptions["accepted"] if x["id"] not in changed]
        ledger = dict(exceptions, false_positives=approved, accepted=accepted)
    # The pinned engine uses Low for its weakest confidence review boundary.
    compatible = dict(data, rows=[dict(row, confidence="Low") if row.get("confidence") == "Unknown" else row
                                  for row in data["rows"]])
    result, snapshot = engine_evaluate(plan, compatible, base, ledger)
    result["input"] = data
    if versions:
        snapshot["criteria"] = versions
    previous = (base or {}).get("mapping")
    if "compliance" in result:
        matrix = result["compliance"]
        snapshot["mapping"] = mapping_trace.snapshot(matrix)
        if "trace" in matrix:
            matrix["trace"]["comparison"] = mapping_trace.compare(previous, snapshot["mapping"])
    elif previous:
        snapshot["mapping"] = previous
    if versions or "mapping" in snapshot:
        validate("baseline", snapshot)
    for key, event in changed.items():
        event["comparison"] = result["changes"].get(key)
        if rows[key]["status"] == "FAIL":
            result["changes"][key] = "CRITERION_CHANGED"
    if details is not None and versions:
        details["reassessment"] = changed
        if base and not base.get("criteria"):
            details["baseline_unversioned"] = True
    for key, state in states.items():
        if state == "ELIGIBLE":
            states[key] = "CONFIRMED" if result["decisions"].get(key) == "FALSE_POSITIVE" else "REOPENED"
    if details is not None:
        details.update(quality=scores, bindings=hashes, false_positives=states,
                       by_control=rates(hashes, result["decisions"]),
                       by_profile=rates(hashes, result["decisions"], profile=True))
    return result, snapshot
