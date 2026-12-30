"""Classify bytes against exact, independently pinned input digests."""
from hashlib import sha256
import re

from evidence_trust import suspicious


def classify(raw, name, expected=None, *, policy=False, parsed=None):
    actual = sha256(raw).hexdigest()
    if expected is not None and expected != actual:
        return "QUARANTINED"
    if suspicious(str(name)) or suspicious(raw.decode("utf8", errors="replace")) or suspicious(parsed):
        return "QUARANTINED"
    if expected is None:
        return "UNTRUSTED_EVIDENCE"
    return "TRUSTED_POLICY" if policy else "VERIFIED_EVIDENCE"


def bindings(raw, pin, plan, decode):
    if sha256(raw).hexdigest() != pin:
        raise ValueError("Input provenance pin mismatch")
    record = decode(raw.decode("utf8"))
    if not isinstance(record, dict) or record.get("plan") != sha256(plan).hexdigest():
        raise ValueError("Input provenance scope mismatch")
    if any(not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value)
           for value in record.values()):
        raise ValueError("Invalid digest binding")
    return record
