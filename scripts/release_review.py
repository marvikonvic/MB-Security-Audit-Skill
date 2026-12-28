"""Evaluate release evidence locally. No publish or approval operation."""
from datetime import date
from pathlib import Path

from catalog import load_controls

AREAS = {
    "controls": "Kontrole",
    "dependencies": "Zavisnosti",
    "quality": "Kvalitet koda",
    "tests": "Testovi",
    "documentation": "Dokumentacija",
    "marketplace": "Marketplace",
    "backup": "Rezervne kopije",
    "rollback": "Povratak na prethodnu verziju",
    "deployment": "Deployment",
}
READY = "READY_FOR_MANUAL_APPROVAL"
PENDING = "Dopuniti"


def prepare(revision):
    return dict(revision=revision, approver=PENDING, condition=PENDING,
                areas={key: dict(status="PENDING", owner=PENDING, reason="Nedostaje potvrda",
                                 condition=PENDING) for key in AREAS})


def assess(result, records):
    plan, data = result["plan"], result["input"]
    profiles = Path(__file__).resolve().parents[1] / "profiles"
    known = {key for path in profiles.glob("*.md") for key in load_controls(path)}
    if not set(plan["controls"]) <= known:
        raise ValueError("Unknown release control")
    review = data["release"]
    day = date.fromisoformat(data["run_date"])
    if review["revision"] != plan["revision"] or day > date.today():
        raise ValueError("Invalid release revision or assessment date")
    reasons = []
    blocked = result["gate"] == "BLOCK"
    if result["gate"] != "ALLOW" or result["completion"] != "COMPLETE":
        reasons.append(f"CI {result['gate']} / {result['completion']}")
    for row in data["rows"]:
        if row["status"] not in ("PASS", "N/A"):
            reasons.append(f"{row['id']} / {row['status']}")
            if row["status"] == "FAIL" and row["id"] in plan["required"]:
                blocked = True
    for key in (set(result["changes"]) - set(plan["controls"])):
        if records[key]["state"] == "OPEN":
            reasons.append(f"{key} / UNVERIFIED")
    if any(review[k].strip().casefold() == PENDING.casefold() for k in ("approver", "condition")):
        reasons.append("Dopuniti ime odobravaoca i uslov odobrenja")
    for key, title in AREAS.items():
        area = review["areas"][key]
        status = area["status"]
        if status == "N/A" and key != "marketplace":
            raise ValueError("Only Marketplace may be excluded")
        if status != "PENDING":
            if not area.get("evidence") or not area.get("observed_on"):
                raise ValueError(f"Missing release evidence for {key}")
            if any(area[field].strip().casefold() in ("dopuniti", "nedostaje potvrda")
                   for field in ("owner", "condition", "reason", "evidence")):
                raise ValueError(f"Incomplete release evidence for {key}")
        if "observed_on" in area and date.fromisoformat(area["observed_on"]) > day:
            raise ValueError("Release evidence after review date")
        if status in ("FAIL", "PENDING"):
            reasons.append(f"{title} / {status} / {area['reason']}")
        if status == "FAIL":
            blocked = True
    decision = "BLOCK" if blocked else "HOLD" if reasons else READY
    return dict(decision=decision, reasons=sorted(reasons) or ["Potvrđeni svi primenljivi uslovi"],
                manual_approval_required=True)


def markdown(result, clean):
    info = result["release_review"]
    review = result["input"]["release"]
    plan = result["plan"]
    lines = [f"# RELEASE_REVIEW · {info['decision']}",
             f"{plan['project']} / {plan['env']} / {plan['revision']} · {result['input']['run_date']}",
             f"CI {result['gate']} · {result['completion']}",
             "Ručno odobrenje je obavezno. Izdanje nije objavljeno.",
             f"Za ručno odobrenje odgovara {clean(review['approver'])} · {clean(review['condition'])}",
             "## Razlozi"]
    lines.extend("- " + clean(reason) for reason in info["reasons"])
    lines.append("## Dokazi i odgovornosti")
    for key, title in AREAS.items():
        area = review["areas"][key]
        lines.extend([f"### {title} · {area['status']}",
                      "Odgovornost — " + clean(area["owner"]),
                      "Razlog — " + clean(area["reason"]),
                      "Dokaz — " + clean(area.get("evidence", "—")) + " · " + area.get("observed_on", "—"),
                      "Uslov — " + clean(area["condition"])])
    return lines
