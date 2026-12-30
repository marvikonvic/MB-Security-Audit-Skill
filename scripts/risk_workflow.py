"""Replay approved remediation actions in UTC without changing control decisions."""
from datetime import datetime, timedelta, timezone

from report import require
from precision import binding, invalidation, invalid_proof
from evidence_trust import suspicious

SLA = {"Critical": 24, "High": 168, "Medium": 720, "Low": 2160, "Informational": None}
EXCEPTIONS = {"RISK_ACCEPTED", "FALSE_POSITIVE"}
PAUSES = {"BLOCKED", "DEFERRED"}
ACTIVE = {"OPEN", "ASSIGNED", "IN_PROGRESS", "FIX_IMPLEMENTED", "PENDING_RETEST", "REOPENED"}
NEXT = {
    "OPEN": {"ASSIGNED"},
    "ASSIGNED": {"IN_PROGRESS"},
    "IN_PROGRESS": {"FIX_IMPLEMENTED"},
    "FIX_IMPLEMENTED": {"PENDING_RETEST"},
    "PENDING_RETEST": {"VERIFIED", "REOPENED"},
    "VERIFIED": {"CLOSED", "REOPENED"},
    "CLOSED": {"REOPENED"},
    "REOPENED": {"ASSIGNED", "IN_PROGRESS"},
    "DEFERRED": {"REOPENED", "IN_PROGRESS"},
    "BLOCKED": {"REOPENED", "IN_PROGRESS"},
    "RISK_ACCEPTED": {"REOPENED"},
    "FALSE_POSITIVE": {"REOPENED"},
}


def instant(value):
    stamp = datetime.fromisoformat(value)
    require(stamp.tzinfo is not None, "UTC offset required")
    return stamp.astimezone(timezone.utc)


def iso(stamp):
    return stamp.isoformat().replace("+00:00", "Z")


def hours(start, end):
    return round((end - start).total_seconds() / 3600, 2)


def check_transition(state, action):
    if state in ACTIVE and action in PAUSES | EXCEPTIONS:
        return
    require(action in NEXT[state], "Invalid remediation transition")


def replay(item, row, revision, now, policy):
    opened = instant(item["opened"])
    require(opened <= now, "Future opening")
    limit = policy[item["severity"]]
    due = opened + timedelta(hours=limit) if limit is not None else None
    original = due
    state, last = "OPEN", opened
    trail = []
    expiry = verified = closed = approval = None
    for action in item["events"]:
        when = instant(action["at"])
        require(last <= when <= now, "Events must be chronological and not in the future")
        last = when
        if (expiry and when < expiry and approval["revision"] != revision
                and action.get("revision") == revision and action["action"] != "REOPENED"):
            trail.append(dict(action="REOPENED", at=iso(when), reason="Revision changed", actor="policy"))
            state, expiry = "REOPENED", None
        if expiry and when >= expiry and action["action"] != "REOPENED":
            trail.append(dict(action="REOPENED", at=iso(expiry), reason="Exception expired", actor="policy"))
            state, expiry = "REOPENED", None
        kind = action["action"]
        event = dict(action)
        if kind in {"EXTENDED", "CASE_DEADLINE", "ESCALATED"}:
            require(state not in {"CLOSED", "VERIFIED"} | EXCEPTIONS, "Inactive SLA")
            if kind != "ESCALATED":
                require((kind == "CASE_DEADLINE") == (due is None), "Invalid deadline change")
                new_due = instant(action["due"])
                require(new_due > when and (due is None or new_due > due), "Deadline must advance")
                event["previous_due"] = iso(due) if due else None
                if due is None:
                    original = new_due
                due = new_due
            else:
                require(action.get("to"), "Escalation needs recipient")
        else:
            check_transition(state, kind)
            if kind in EXCEPTIONS:
                expiry = instant(action["expires"])
                require(expiry > when, "Approval expiry must follow approval")
                for field in ("risk_owner", "compensation", "residual", "ticket", "revision"):
                    require(action.get(field), "Incomplete approval")
                approval = action
            if kind == "VERIFIED":
                require(action.get("retest") and action.get("revision"), "Retest evidence required")
                verified = action
            if kind == "CLOSED":
                require(verified and verified["retest"], "Missing verification")
                closed = when
            if kind == "REOPENED":
                expiry = verified = closed = None
            state = kind
        trail.append(event)

    if expiry and (expiry <= now or approval["revision"] != revision):
        expired = expiry <= now
        trail.append(dict(action="REOPENED", at=iso(expiry if expired else now), actor="policy",
                          reason="Exception expired" if expired else "Revision changed"))
        state = "REOPENED"
    if state == "FALSE_POSITIVE":
        reason = invalidation(approval, binding(row), approval["risk_owner"])
        if invalid_proof(row, revision, now.date()) or suspicious(row):
            reason = "INVALID_PROOF"
        if reason:
            trail.append(dict(action="REOPENED", at=iso(now), actor="policy", reason=reason))
            state = "REOPENED"
    if state in {"VERIFIED", "CLOSED"}:
        require(row["status"] == "PASS" and row.get("retest_evidence") == verified["retest"]
                and verified["revision"] == revision, "Current PASS and matching retest required")
    if state in EXCEPTIONS:
        require(row["status"] in {"FAIL", "WARN"}, "No finding to exempt")
        compliance = "EXEMPT"
    elif due is None:
        compliance = "UNSCHEDULED"
    elif closed:
        compliance = "MET" if closed <= due else "MISSED"
    else:
        compliance = "OVERDUE" if now > due else "ON_TRACK"
    return dict(state=state, history=trail, due=iso(due) if due else None,
                original_due=iso(original) if original else None, sla=compliance,
                escalation_required=compliance == "OVERDUE",
                age_hours=hours(opened, closed or now),
                fix_hours=hours(opened, instant(verified["at"])) if closed else None,
                approvals=[event for event in trail if event["action"] in EXCEPTIONS],
                extensions=[event for event in trail if event["action"] == "EXTENDED"],
                escalations=[event for event in trail if event["action"] == "ESCALATED"])
