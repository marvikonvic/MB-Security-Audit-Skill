"""Offline control editions. Only load the profile shards requested by the caller."""
from datetime import date
from functools import lru_cache
import json
from pathlib import Path
import re

from evidence_trust import fingerprint
from private_io import read_bytes

ROOT = Path(__file__).resolve().parents[1] / "standards" / "controls"
GROUPS = {
    "P0": "AUTH APP SEC DEP PRIV CI".split(),
    "P1": "MAG MEX HYVA MARKET EC".split(),
    "P2": "WP WPL WOO LAR SYMFONY".split(),
    "P3": "LINUX DOCKER DB WEB BACKUP".split(),
}
RULES = ("objective", "applicability", "pass_criteria", "fail_criteria", "warn_criteria",
         "required_evidence", "insufficient_evidence", "verification", "MANUAL", "BLOCKED", "SKIPPED",
         "N/A", "false_positive_conditions")
REVIEW = (*RULES, "remediation", "retest", "evidence_example")
ALIASES = {"PASS": "pass_criteria", "FAIL": "fail_criteria", "WARN": "warn_criteria"}


def cohort(key):
    return next((group for group, codes in GROUPS.items() if key.partition(".")[0] in codes), "P4")


def criterion(row):
    return fingerprint([row["id"], {field: row[field] for field in RULES}])


def review_digest(row):
    return fingerprint([row["id"], row["version"], {field: row[field] for field in REVIEW}])


def validate(row, key):
    mandatory = {"id", "version", "cohort", "status", "last_reviewed", "review_required",
                 "references", "related_controls", *REVIEW}
    if not mandatory <= row.keys():
        raise ValueError(f"Missing specification fields for {key}")
    if (row["id"] != key or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", row["version"])
            or row["cohort"] != cohort(key) or row["status"] not in ("reviewed", "provisional")
            or not row["references"] or not isinstance(row["related_controls"], list)
            or any(not isinstance(row.get(k), str) or not row[k].strip() for k in REVIEW)):
        raise ValueError(f"Incomplete specification for {key}")
    reviewed = row["status"] == "reviewed"
    if type(row["review_required"]) is not bool or row["review_required"] == reviewed:
        raise ValueError(f"Conflicting review status for {key}")
    if reviewed:
        if not isinstance(row["last_reviewed"], str):
            raise ValueError(f"Missing review date for {key}")
        date.fromisoformat(row["last_reviewed"])
        if row.get("review_digest") != review_digest(row):
            raise ValueError(f"Review is stale for {key}")
    elif row["last_reviewed"] is not None or "review_digest" in row:
        raise ValueError(f"Unexpected review record for {key}")


@lru_cache(maxsize=64)
def _profile(code):
    if not re.fullmatch("[A-Z][A-Z0-9]*", code):
        raise KeyError("Invalid control profile")
    for path in ROOT.glob("*.json"):
        if path.stem == code:
            return json.loads(read_bytes(path, limit=512 * 1024, root=ROOT))
    raise KeyError(code)


def edition(key, version=None):
    history = _profile(key.partition(".")[0])[key]
    row = history[-1] if version is None else next((r for r in history if r["version"] == version), None)
    if row is None:
        raise ValueError(f"Unknown version for {key}")
    validate(row, key)
    return dict(row, references=list(row["references"]), related_controls=list(row["related_controls"]))


def pins(ids):
    result = {}
    for key in ids:
        row = edition(key)
        result[key] = dict(version=row["version"], sha256=criterion(row))
    return result


def inventory():
    groups = {group: {"reviewed": [], "pending": []} for group in (*GROUPS, "P4")}
    for path in sorted(ROOT.glob("*.json")):
        for key in _profile(path.stem):
            row = edition(key)
            groups[row["cohort"]]["pending" if row["review_required"] else "reviewed"].append(key)
    return groups
