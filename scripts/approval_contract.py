"""Reference contract for an independent authority. Never called to authorize Skill work.

Only a separate trusted service can supply the authenticated actor, current owner
grants, clock, actual operation bytes and durable one-use ledger. A match here
does not authenticate anyone or perform the action.
"""
from hashlib import sha256
import re

ACTIONS = frozenset({"exception", "risk", "budget", "release", "scope",
                     "execute", "message", "ticket"})
LABEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._:-]{0,127}")
DIGEST = re.compile(r"[0-9a-f]{64}")
BINDINGS = {"reviewer", "client", "action", "recipient", "scope_sha256", "content_sha256"}
FIELDS = BINDINGS | {"id", "owner", "issued", "expires"}


def valid(record):
    if not isinstance(record, dict) or record.keys() != FIELDS:
        return False
    for field in FIELDS - {"issued", "expires"}:
        pattern = DIGEST if field.endswith("_sha256") else LABEL
        if not isinstance(record[field], str) or not pattern.fullmatch(record[field]):
            return False
    return (record["action"] in ACTIONS and record["reviewer"] != record["owner"]
            and type(record["issued"]) is int and type(record["expires"]) is int
            and 0 <= record["issued"] < record["expires"])


def check(record, *, reviewer, client, action, recipient, scope, content, now, authority):
    """Check an immutable receipt against independent facts and atomically claim it.

    authority.claim must compare the complete receipt against its own authenticated
    record, recheck owner rights, expiry and revocation, and consume only once.
    There is deliberately no local implementation of that authority.
    """
    reason = "INVALID"
    if (valid(record) and type(now) is int and isinstance(scope, bytes) and scope
            and isinstance(content, bytes) and content):
        actual = dict(reviewer=reviewer, client=client, action=action, recipient=recipient,
                      scope_sha256=sha256(scope).hexdigest(), content_sha256=sha256(content).hexdigest())
        if any(record[k] != actual[k] for k in BINDINGS):
            reason = "BINDING_MISMATCH"
        elif not record["issued"] <= now < record["expires"]:
            reason = "OUTSIDE_WINDOW"
        elif authority is None:
            reason = "NO_AUTHORITY"
        else:
            try:
                reason = "CLAIMED" if authority.claim(record.copy()) is True else "CLAIM_REJECTED"
            except (OSError, RuntimeError):
                reason = "AUTHORITY_UNAVAILABLE"
    result = dict(status="DENIED" if reason != "CLAIMED" else "CLAIMED", reason=reason)
    if valid(record):
        result["record_id_sha256"] = sha256(record["id"].encode("ascii")).hexdigest()
    return result
