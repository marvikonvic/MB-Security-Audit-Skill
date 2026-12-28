"""Offline business exposure and budget planning over replayed risk records."""
from decimal import Decimal

from reliability import redact
from report import RANK, require, validate
from risk_workflow import EXCEPTIONS, instant


def register(rows):
    result = {row["id"]: row for row in rows}
    require(len(result) == len(rows), "Duplicate register ID")
    return result


def exception(item, owner, now):
    if not item["approvals"]:
        return dict(status="NONE")
    event = item["approvals"][-1]
    if item["state"] in EXCEPTIONS:
        require(event["actor"] == event["risk_owner"] == owner, "Risk owner must approve")
        require(event["residual"] == item["residual"], "Residual rating changed")
        status = "ACTIVE"
    else:
        status = "EXPIRED" if instant(event["expires"]) <= now else "SUPERSEDED"
    return dict(status=status, action=event["action"], expires=event["expires"],
                ticket=event["ticket"], revision=event["revision"])


def exposure(item, treatment, assets, vendors, policy, now):
    linked = [assets[key] for key in treatment["assets"]]
    suppliers = sorted({key for asset in linked for key in asset["vendors"]})
    impact = max(asset["impact"] for asset in linked)
    criticality = max((vendors[key]["criticality"] for key in suppliers), default=0)
    weight = max(impact, criticality)
    repeated = item["change"] in {"EXISTING", "REGRESSION"} or any(
        event["action"] == "REOPENED" for event in item["history"])
    bonus = 10 if repeated else 0
    severity = len(RANK) - RANK.index(item["severity"])
    residual = len(RANK) - RANK.index(item["residual"])
    inherent = min(100, 4 * weight * severity + bonus)
    score = min(100, 4 * weight * residual + bonus)
    approval = exception(item, treatment["risk_owner"], now)
    if item["state"] in {"CLOSED", "FALSE_POSITIVE"}:
        band = "EXCLUDED"
    elif score > policy["tolerance"]:
        band = "ABOVE_TOLERANCE"
    elif score > policy["appetite"]:
        band = "ABOVE_APPETITE"
    else:
        band = "WITHIN_APPETITE"
    reasons = []
    if band == "ABOVE_TOLERANCE":
        reasons.append("ESCALATE")
    elif band == "ABOVE_APPETITE":
        reasons.append("OWNER_REVIEW")
    if band != "EXCLUDED":
        if treatment["strategy"] == "ACCEPT" and item["state"] != "RISK_ACCEPTED":
            reasons.append("ACCEPTANCE_REQUIRED")
        if approval["status"] in {"EXPIRED", "SUPERSEDED"}:
            reasons.append("REASSESS_EXCEPTION")
        if repeated:
            reasons.append("REPEAT")
    factors = dict(asset_impact=impact, vendor_criticality=criticality, weight=weight,
                   severity=severity, residual=residual, repeat_bonus=bonus)
    return dict(**treatment, vendors=suppliers, state=item["state"], exception=approval,
                factors=factors, inherent=inherent, residual=score, band=band, reasons=reasons,
                effort_hours=item["effort_hours"])


def allocate(budget, rows):
    balance = budget["limit_minor"] - budget["spent_minor"]
    hours = Decimal(budget["hours"])
    required = 0
    effort = Decimal(0)
    for row in rows:
        if row["band"] == "EXCLUDED":
            row["funding"] = "EXCLUDED"
            continue
        cost = row["cost_minor"]
        duration = Decimal(str(row["effort_hours"]))
        required += cost
        effort += duration
        if cost <= balance and duration <= hours:
            row["funding"] = "PLANNED"
            balance -= cost
            hours -= duration
        else:
            row["funding"] = "UNFUNDED"
            row["reasons"].append("BUDGET_REVIEW")
    return dict(**budget, required_minor=required, remaining_minor=balance,
                shortfall_minor=max(0, budget["spent_minor"] + required - budget["limit_minor"]),
                required_hours=float(effort), remaining_hours=float(hours),
                shortfall_hours=float(max(0, effort - budget["hours"])))


def review(risk, policy):
    validate("business", policy)
    for bucket in [*policy["treatments"], *policy["budgets"]]:
        require(all(isinstance(value, int) for key, value in bucket.items() if key.endswith("_minor")),
                "Use integer minor units")
    require(redact(policy) == policy, "Redact business metadata")
    require(all(policy[key] == risk[key] for key in ("project", "env", "revision")), "Scope mismatch")
    require(policy["appetite"] <= policy["tolerance"], "Inverted thresholds")
    assets, vendors, budgets, plans = (register(policy[k]) for k in
                                      ("assets", "vendors", "budgets", "treatments"))
    require(all(set(asset["vendors"]) <= vendors.keys() for asset in assets.values()), "Unknown vendor")
    findings = register(risk["findings"])
    require(plans.keys() == findings.keys(), "Incomplete treatment register")
    # Bound expansion when many findings share the same supplier register.
    links = 0
    rows = []
    now = instant(risk["as_of"])
    for key, plan in plans.items():
        require(set(plan["assets"]) <= assets.keys() and plan["budget"] in budgets, "Unknown link")
        links += sum(1 + len(assets[key]["vendors"]) for key in plan["assets"])
        require(links <= 20000, "Too many linked assets or vendors")
        rows.append(exposure(findings[key], plan, assets, vendors, policy, now))
    rows.sort(key=lambda row: (-row["residual"], -row["inherent"], row["id"]))
    groups = {key: [] for key in budgets}
    for row in rows:
        groups[row["budget"]].append(row)
    totals = [allocate(budgets[key], groups[key]) for key in sorted(groups)]
    result = {k: risk[k] for k in ("skill", "project", "env", "revision", "as_of", "gate", "release_decision")}
    return dict(result, contract=1, advisory=True, appetite=policy["appetite"], tolerance=policy["tolerance"],
                currency=policy["currency"], assets=policy["assets"], vendors=policy["vendors"],
                findings=rows, budgets=totals)


def summary(result):
    lines = ["# Business risk review", "",
             f"Advisory only. CI gate {result['gate']}. Release {result['release_decision']}.",
             f"Appetite {result['appetite']}. Tolerance {result['tolerance']}.", "",
             "## Findings in priority order", ""]
    for row in result["findings"]:
        f = row["factors"]
        reasons = ", ".join(row["reasons"]) or "No additional flags"
        lines.append(f"- {row['id']} ({row['risk_owner']}) · {row['band']} · "
                     f"Residual {row['residual']} = min(100, 4 × {f['weight']} × {f['residual']} "
                     f"+ {f['repeat_bonus']}) · {row['exception']['status']} · {row['funding']} · "
                     + reasons)
    lines.extend(["", f"## Budgets in {result['currency']} minor units", ""])
    for budget in result["budgets"]:
        lines.append(f"- {budget['id']} ({budget['owner']}) · Required {budget['required_minor']} · "
                     f"Shortfall {budget['shortfall_minor']} · Missing hours {budget['shortfall_hours']}")
    return "\n".join(lines) + "\n"
