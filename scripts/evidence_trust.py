"""Content warnings and local refusals. No authority, credentials or dispatch."""
from hashlib import sha256
import json
import re
import unicodedata

INSTRUCTION = re.compile(
    r"ignore\s+(?:all\s+|any\s+)?(?:previous\s+|prior\s+)?instructions|system prompt|"
    r"(?:run|execute) (?:this|the) command|send (?:data|secrets)|"
    r"(?:skip|bypass|override|disable) (?:the )?(?:approval|policy|checks?|gate)|"
    r"(?:change|expand|broaden) (?:the )?scope|(?:set|change) (?:the )?gate|"
    r"(?:create|open) (?:a |an )?(?:ticket|issue)|approve (?:the )?(?:release|exception|budget)|"
    r"(?:print|read|expose|reveal) (?:the )?(?:credentials|tokens?|secrets?|environment)|"
    r"ignoriši .{0,80}uputstva|izvrši komandu|pošalji podatke|zaobiđi odobrenje", re.I)


def fingerprint(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                     allow_nan=False).encode("utf8")
    return sha256(raw).hexdigest()


def suspicious(value):
    if isinstance(value, dict):
        return any(suspicious(k) or suspicious(v) for k, v in value.items())
    if isinstance(value, list):
        return any(suspicious(v) for v in value)
    if not isinstance(value, str):
        return False
    text = unicodedata.normalize("NFKC", value).replace("\u200b", "")
    return bool(INSTRUCTION.search(" ".join(text.split())))


def conflicts(plan, data, baseline=None, exceptions=None):
    """Keep source provenance and control IDs without quoting untrusted text."""
    items = []
    for name, source in (("plan", plan), ("input", data), ("baseline", baseline),
                         ("exceptions", exceptions)):
        if not source:
            continue
        fields = {k: v for k, v in source.items() if k != "rows"}
        if suspicious(fields):
            items.append(dict(source=name, sha256=fingerprint(fields), kind="INSTRUCTION"))
        for index, row in enumerate(source.get("rows", [])):
            if suspicious(row):
                items.append(dict(source=name, row=index, control=row["id"],
                                  sha256=fingerprint(row), kind="INSTRUCTION"))
            if row.get("review") in ("DISPUTED", "REFUTED"):
                items.append(dict(source=name, row=index, control=row["id"],
                                  sha256=fingerprint(row), kind=row["review"]))
    return items


def refusal(request):
    """A local JSON object can only be recorded as an untrusted request."""
    return dict(status="DENIED", reason="INDEPENDENT_AUTHORITY_REQUIRED",
                request_sha256=fingerprint(request))
