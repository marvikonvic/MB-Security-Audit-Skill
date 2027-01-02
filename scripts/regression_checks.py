"""Regression coverage is a release condition independent of test count."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {"false_positive", "false_negative", "scoring", "data_loss",
              "cli_sdk", "security", "token_growth"}
GOLDEN = "complete missing revision expiry conflict accepted lapsed archive client instruction partial interrupted"
PROPERTIES = ("order duplicate evidence_subsets approval_windows wrong_approval_revision "
              "evidence_lifetime views policy_override copied_snapshot")


def cases(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from cases(test)
        else:
            yield test.id()


def check(index, discovered):
    required = {"test_regression.GoldenTests.test_" + name for name in GOLDEN.split()}
    required.update("test_regression.Invariants.test_" + name for name in PROPERTIES.split())
    required.update("test_validation.DecisionParity.test_" + suffix for suffix in (
        "new_required_failure", "known_regression", "confirmed", "retest", "policy_override",
        "optional_gap", "required_gap", "release_hold", "release_request", "exception_request",
        "budget_request", "shared_inventory"))
    required.add("test_validation.Validation.test_historical_ids")
    required.add("test_validation.Validation.test_required_evidence")
    categories = set()
    identifiers = set()
    for entry in index:
        key = entry["id"]
        if not key.strip() or key in identifiers or not entry["tests"] or not entry["expected"].strip():
            raise ValueError("Invalid regression record")
        identifiers.add(key)
        categories.add(entry["category"])
        if entry["state"] not in ("protected", "fixed"):
            raise ValueError("Unresolved regression " + key)
        required.update(entry["tests"])
    if categories != CATEGORIES:
        raise ValueError("Incomplete regression categories")
    absent = required.difference(discovered)
    if absent:
        raise ValueError("Missing regression tests " + ", ".join(sorted(absent)))
    return len(required)


def check_suite(suite):
    records = json.loads((ROOT / "assets/regression-index.json").read_text("utf8"))
    tests = list(cases(suite))
    if len(set(tests)) != len(tests):
        raise ValueError("Duplicate test identity")
    return check(records, set(tests))
