"""Shared v1 assessment service and data-only plugins reviewed with the release."""
from collections import Counter
from copy import deepcopy
from datetime import date
from hashlib import sha256
import json
from pathlib import Path

from engine_bundle import installed_engine
from evidence_trust import conflicts, refusal, fingerprint, suspicious
from reliability import VERSION, SUPPORTED_CATALOGS

API = 1
REGISTRY = Path(__file__).with_name("reviewed_plugins.json")
REGISTRY_SHA256 = "072650e31002aa20b8e453e70754faa0f06884dfe95b82eb073861ba3b7d0242"
PERMISSIONS = {"counts.status", "counts.severity", "counts.changes"}


def reviewed():
    if REGISTRY.is_symlink() or not REGISTRY.is_file():
        raise ValueError("Missing plugin registry")
    raw = REGISTRY.read_bytes()
    if sha256(raw).hexdigest() != REGISTRY_SHA256:
        raise ValueError("Unreviewed plugin registry")
    result = {}
    for record in json.loads(raw):
        key = record["id"]
        if (record["api"] != API or key in result or record["permission"] not in PERMISSIONS
                or record["operation"] != "histogram" or not record["review"]):
            raise ValueError("Unsupported plugin contract")
        result[key] = record
    return result


def capabilities():
    return dict(api=API, version=VERSION, engine=installed_engine(),
                catalogs=sorted(SUPPORTED_CATALOGS), plugins=list(reviewed().values()))


def select(plugins):
    registry = reviewed()
    if not isinstance(plugins, (list, tuple)) or len(plugins) > len(registry):
        raise ValueError("Invalid plugin list")
    selected = {}
    for name in plugins:
        if not isinstance(name, str) or name not in registry or name in selected:
            raise ValueError("Unknown or duplicate plugin")
        selected[name] = registry[name]
    return selected


def histogram(permission, report):
    rows = report["input"]["rows"]
    if permission == "counts.status":
        values = (row["status"] for row in rows)
    elif permission == "counts.severity":
        values = (row["severity"] for row in rows if row["status"] in ("FAIL", "WARN"))
    elif permission == "counts.changes":
        values = report["changes"].values()
    else:
        raise ValueError("Unsupported permission")
    return dict(sorted(Counter(values).items()))


def assess(plan, data, *, as_of, preset="default", layers=None, base=None, exceptions=None, plugins=(), approval_request=None,
           review_pin=None, include_precision=False):
    installed_engine()
    selected = select(plugins)
    from core.policy import decide, effective
    from report import evaluate
    today = date.fromisoformat(as_of)
    if today.isoformat() != as_of or (layers is not None and not isinstance(layers, dict)):
        raise ValueError("Invalid context")
    rules = effective(plan, preset, layers or {})
    context = [plan, data, base, exceptions]
    if review_pin is not None and (fingerprint(context) != review_pin or suspicious(context)):
        raise ValueError("Invalid independent review binding")
    details = {}
    report, baseline = evaluate(*deepcopy(context), trusted=review_pin is not None, details=details)
    policy = decide(report, rules, today)
    summaries = {key: dict(version=record["version"], permission=record["permission"],
                           counts=histogram(record["permission"], report))
                 for key, record in selected.items()}
    result = dict(report=report, baseline=baseline, policy=policy, plugins=summaries)
    if (include_precision or details["quality"] or details["false_positives"]
            or details.get("reassessment") or details.get("baseline_unversioned")):
        result["precision"] = details
    warnings = conflicts(plan, data, base, exceptions)
    if warnings:
        result["evidence_conflicts"] = warnings
    if approval_request is not None:
        result["approval"] = refusal(approval_request)
    return result, rules
