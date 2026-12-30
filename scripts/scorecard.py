"""Explain a weighted score without replacing the assessment or release decision."""
from collections import Counter
from datetime import date

from mb_engine.assessment import DONE, require


def partial(row, result):
    if row["status"] not in DONE:
        return False
    if (row.get("confidence") in {"Unknown", "Low", "Medium"}
            or row.get("verification") in {"CONDITIONAL", "UNVERIFIED"}
            or row.get("review") in {"REFUTED", "DISPUTED"}):
        return True
    proof = row.get("proof")
    if not proof:
        return False
    return (not proof["mandatory_complete"] or not proof["relevant"] or proof["origin"] != "VERIFIED"
            or proof["revision"] != result["plan"]["revision"]
            or date.fromisoformat(proof["expires"]) <= date.fromisoformat(result["input"]["run_date"]))


def explain(result, threshold, value):
    rows = result["input"]["rows"]
    planned = result["plan"]["controls"]
    required = set(result["plan"].get("required", []))
    ids = {row["id"] for row in rows}
    require(len(planned) == len(rows) == len(ids) and required <= ids == set(planned), "Score scope mismatch")
    counts = Counter(row["status"] for row in rows)
    evaluated = sum(counts[key] for key in DONE)
    applicable = len(rows) - counts["N/A"]
    coverage = round(100 * evaluated / applicable, 2) if applicable else None
    actual = dict(percent=coverage, evaluated=evaluated, planned=len(rows), applicable=applicable)
    require(all(result["coverage"].get(k, v) == v for k, v in actual.items()), "Inconsistent coverage")
    uncertain = {row["id"] for row in rows if partial(row, result)}
    incomplete = {row["id"] for row in rows if row["status"] not in DONE}
    missing = sorted(required & (incomplete | uncertain))
    failed = sorted(row["id"] for row in rows if row["id"] in required and row["status"] == "FAIL"
                    and row["id"] not in result.get("decisions", {}))
    reasons = []
    if value is None:
        reasons.append("NO_SCORE")
    if not applicable or evaluated * 100 < threshold * applicable:
        reasons.append("COVERAGE")
    if result["input"]["stop"] != "NONE":
        reasons.append("STOPPED")
    if missing:
        reasons.append("MANDATORY_EVIDENCE")
    release = result.get("release_review", {}).get("decision")
    hold = bool(reasons or failed or result.get("gate") in ("BLOCK", "REVIEW") or release in ("HOLD", "BLOCK"))
    return dict(status="INCOMPLETE" if reasons else "COMPLETE", missing_required=missing, failed_required=failed,
                partial_evidence=sorted(uncertain), excluded=sorted(r["id"] for r in rows if r["status"] == "N/A"),
                reasons=reasons, release_advice="HOLD" if hold else "OWNER_REVIEW")


def overview(result, policy_gate=None, minimum_coverage=0):
    # Delay the import until the report and risk entry points are initialized.
    from risk import score
    rating = score(result, {"minimum_coverage": max(90, minimum_coverage)})
    keys = ("value", "status", "coverage", "minimum_coverage", "confidence", "missing_required",
            "failed_required", "partial_evidence", "excluded", "reasons", "release_advice")
    card = {key: rating[key] for key in keys}
    card.update(assessment=result["gate"], policy_gate=policy_gate,
                release=result.get("release_review", {}).get("decision"))
    if policy_gate in ("BLOCK", "REVIEW"):
        card["release_advice"] = "HOLD"
    return card


def narrative(card, tr):
    def display(value, suffix=""):
        return "N/A" if value is None else f"{value:g}{suffix}"

    gaps = card["missing_required"]
    return " · ".join([
        tr("Weighted score", "Ponderisana ocena") + " " + display(card["value"], "/100"),
        card["status"], tr("Coverage", "Pokrivenost") + " " + display(card["coverage"], "%"),
        tr("Minimum", "Minimum") + " " + display(card["minimum_coverage"], "%"),
        tr("Finding confidence", "Pouzdanost nalaza") + " " + display(card["confidence"], "%"),
        tr("Missing required evidence", "Nedostajući obavezni dokazi") + f" ({len(gaps)}) " + ", ".join(gaps),
        tr("Open required failures", "Otvorena obavezna odstupanja") + " " + str(len(card["failed_required"])),
        tr("Release advice", "Preporuka za izdanje") + " " + card["release_advice"],
        ", ".join(card["reasons"]) or tr("No score gaps", "Nema praznina u oceni")])
