"""Evaluate release evidence locally. No publish or approval operation."""
from datetime import date
from pathlib import Path

from catalog import load_controls
from report_languages import translator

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
ENGLISH = {
    "controls": "Controls", "dependencies": "Dependencies", "quality": "Code quality",
    "tests": "Tests", "documentation": "Documentation", "marketplace": "Marketplace",
    "backup": "Backups", "rollback": "Rollback", "deployment": "Deployment",
}
PLACEHOLDERS = {"dopuniti", "to complete", "nedostaje potvrda", "confirmation missing"}
APPROVER = "Dopuniti ime odobravaoca i uslov odobrenja"
CONFIRMED = "Potvrđeni svi primenljivi uslovi"


def prepare(revision, language="en"):
    tr = translator(language)
    pending = tr("To complete", "Dopuniti")
    return dict(revision=revision, approver=pending, condition=pending,
                areas={key: dict(status="PENDING", owner=pending,
                                 reason=tr("Confirmation missing", "Nedostaje potvrda"),
                                 condition=pending) for key in AREAS})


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
    if any(review[k].strip().casefold() in PLACEHOLDERS for k in ("approver", "condition")):
        reasons.append(APPROVER)
    for key, title in AREAS.items():
        area = review["areas"][key]
        status = area["status"]
        if status == "N/A" and key != "marketplace":
            raise ValueError("Only Marketplace may be excluded")
        if status != "PENDING":
            if not area.get("evidence") or not area.get("observed_on"):
                raise ValueError(f"Missing release evidence for {key}")
            if any(area[field].strip().casefold() in PLACEHOLDERS
                   for field in ("owner", "condition", "reason", "evidence")):
                raise ValueError(f"Incomplete release evidence for {key}")
        if "observed_on" in area and date.fromisoformat(area["observed_on"]) > day:
            raise ValueError("Release evidence after review date")
        if status in ("FAIL", "PENDING"):
            reasons.append(f"{title} / {status} / {area['reason']}")
        if status == "FAIL":
            blocked = True
    decision = "BLOCK" if blocked else "HOLD" if reasons else READY
    return dict(decision=decision, reasons=sorted(reasons) or [CONFIRMED],
                manual_approval_required=True)


def localize(result, language):
    """Translate only generated reasons in the export copy of the pinned assessment."""
    if language == "sr-Latn":
        return
    translations = {APPROVER: "Specify the approver and approval condition",
                    CONFIRMED: "All applicable conditions confirmed"}
    for key, area in result["input"]["release"]["areas"].items():
        suffix = f" / {area['status']} / {area['reason']}"
        translations[AREAS[key] + suffix] = ENGLISH[key] + suffix
    info = result["release_review"]
    info["reasons"] = [translations.get(reason, reason) for reason in info["reasons"]]


def heading(language):
    return translator(language)("## Evidence and responsibilities", "## Dokazi i odgovornosti")


def markdown(result, clean, language="en"):
    tr = translator(language)
    info = result["release_review"]
    review = result["input"]["release"]
    plan = result["plan"]
    lines = [f"# RELEASE_REVIEW · {info['decision']}",
             f"{plan['project']} / {plan['env']} / {plan['revision']} · {result['input']['run_date']}",
             f"CI {result['gate']} · {result['completion']}",
             tr("Manual approval is required. The release has not been published.",
                "Ručno odobrenje je obavezno. Izdanje nije objavljeno."),
             tr("Manual approver", "Za ručno odobrenje odgovara") + f" {clean(review['approver'])} · {clean(review['condition'])}",
             tr("## Reasons", "## Razlozi")]
    lines.extend("- " + clean(reason) for reason in info["reasons"])
    lines.append(heading(language))
    for key, title in AREAS.items():
        area = review["areas"][key]
        lines.extend([f"### {tr(ENGLISH[key], title)} · {area['status']}",
                      tr("Owner — ", "Odgovornost — ") + clean(area["owner"]),
                      tr("Reason — ", "Razlog — ") + clean(area["reason"]),
                      tr("Evidence — ", "Dokaz — ") + clean(area.get("evidence", "—")) + " · " + area.get("observed_on", "—"),
                      tr("Condition — ", "Uslov — ") + clean(area["condition"])])
    return lines
