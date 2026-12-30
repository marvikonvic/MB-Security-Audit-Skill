"""Deterministic assessment snapshots shared by comparison and browser tests."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from report import ROOT, evaluate, read, write_reports
from risk import score
from scorecard import overview


def gap_fixture(evaluated=21, required=8):
    plan = read("plan", ROOT / "assets/plan.json")
    data = read("input", ROOT / "assets/input.json")
    ids = [f"APP.{n:02}" for n in range(1, 31)] + [f"AUTH.{n:02}" for n in range(1, 21)]
    plan.update(controls=ids, required=ids[evaluated:evaluated + required], scope="Synthetic coverage")
    data.update(run_date="2026-01-01", rows=[
        dict(id=key, status="PASS" if i < evaluated else "MANUAL", review="NOT_REVIEWED",
             verification="TEST_VERIFIED" if i < evaluated else "UNVERIFIED",
             evidence="Reviewed record" if i < evaluated else "Waiting for owner evidence")
        for i, key in enumerate(ids)])
    return plan, data


def reviewed_cases():
    yield "low coverage", evaluate(*gap_fixture())[0]
    yield "mandatory gap", evaluate(*gap_fixture(49, 1))[0]
    yield "optional gap", evaluate(*gap_fixture(49, 0))[0]
    for count in (0, 1):
        plan, data = gap_fixture(49, count)
        data["rows"][-1].update(status="N/A", evidence="Excluded by approved scope")
        yield "required exclusion" if count else "optional exclusion", evaluate(plan, data)[0]
    plan, data = gap_fixture(50)
    plan["required"] = ["APP.01"]
    issue = read("input", ROOT / "assets/input.json")["rows"][-1]
    data["rows"][0] = dict(issue, id="APP.01", confidence="Medium", issue_ref="shared")
    yield "partial proof", evaluate(plan, data)[0]
    data = deepcopy(data)
    data["rows"][0]["confidence"] = "High"
    data["rows"][1] = dict(issue, id="APP.02", issue_ref="shared")
    yield "shared finding", evaluate(plan, data)[0]
    plan, data = deepcopy((plan, data))
    plan["base_ref"] = "release-1"
    base = dict(version=1, project="demo", env="staging", revision="release-1",
                records=[dict(id="APP.01", state="OPEN", severity="High", revision="release-1")])
    data["rows"][1] = dict(gap_fixture(50)[1]["rows"][1])
    item = dict(id="APP.01", revision=plan["revision"], owner="QA", ticket="T-1", reason="Synthetic",
                approved="2025-01-01", expires="2025-02-01", compensation="Review")
    ledger = dict(project="demo", env="staging", accepted=[item], false_positives=[])
    yield "expired exception", evaluate(plan, data, base, ledger)[0]


class ScoringTests(unittest.TestCase):
    def test_frozen_comparison(self):
        baseline = json.loads((ROOT / "assets/scoring.json").read_bytes())
        seen = set()
        for name, result in reviewed_cases():
            seen.add(name)
            with self.subTest(name=name):
                old = baseline[name]
                rating = score(result, {})
                self.assertEqual(old["value"], rating["value"])
                self.assertEqual(old["coverage"], rating["coverage"])
                self.assertEqual(old["gate"], result["gate"])
                self.assertEqual(old["current"], rating["status"])
                self.assertEqual(old["previous"] != rating["status"], bool(rating["missing_required"])
                                 and old["previous"] == "COMPLETE")
                if name == "expired exception":
                    self.assertFalse(result["decisions"])
        self.assertEqual(seen, set(baseline))

    def test_gap_report(self):
        result, snapshot = evaluate(*gap_fixture())
        with TemporaryDirectory() as tmp:
            folder = Path(tmp) / "report"
            write_reports(folder, result, snapshot, {})
            summary = json.loads((folder / "summary.json").read_bytes())
            self.assertEqual(summary["gate"], "BLOCK")
            card = summary["score"]
            self.assertEqual((card["value"], card["coverage"], card["status"]), (100, 42, "INCOMPLETE"))
            self.assertEqual(card["release_advice"], "HOLD")
            self.assertEqual(card["missing_required"], result["plan"]["required"])
            self.assertCountEqual(card["reasons"], ["COVERAGE", "MANDATORY_EVIDENCE"])
            self.assertIsNone(card["confidence"])
            for name in ("FINAL-REPORT.md", "EXECUTIVE-SUMMARY.md"):
                text = (folder / name).read_text("utf8")
                for term in ("42%", "100", "INCOMPLETE", "HOLD", "APP.29"):
                    self.assertIn(term, text)

    def test_no_duplicate_credit(self):
        result = evaluate(*gap_fixture())[0]
        rows = result["input"]["rows"]
        rows.append(deepcopy(rows[0]))
        self.assertRaises(ValueError, score, result, {})

    def test_repeated_plan(self):
        result = evaluate(*gap_fixture())[0]
        result["plan"]["controls"].append("APP.01")
        self.assertRaises(ValueError, score, result, {})

    def test_omitted_gap(self):
        result = evaluate(*gap_fixture())[0]
        result["input"]["rows"].pop()
        self.assertRaises(ValueError, score, result, {})

    def test_inflated_coverage(self):
        result = evaluate(*gap_fixture())[0]
        result["coverage"]["percent"] = 100
        self.assertRaises(ValueError, score, result, {})

    def test_low_threshold_cannot_clear_required(self):
        result = evaluate(*gap_fixture())[0]
        rating = score(result, {"minimum_coverage": 20})
        self.assertEqual(rating["reasons"], ["MANDATORY_EVIDENCE"])
        self.assertEqual(rating["status"], "INCOMPLETE")

    def test_threshold_boundary(self):
        result = evaluate(*gap_fixture(45, 0))[0]
        self.assertEqual(score(result, {})["status"], "COMPLETE")
        self.assertEqual(score(result, {"minimum_coverage": 91})["status"], "INCOMPLETE")

    def test_score_and_gate_independent(self):
        result = evaluate(*gap_fixture(49, 0))[0]
        rating = score(result, {})
        self.assertEqual(rating["status"], "COMPLETE")
        self.assertEqual(result["gate"], "REVIEW")
        self.assertEqual(rating["release_advice"], "HOLD")

    def test_no_automatic_release(self):
        result = evaluate(*gap_fixture(50))[0]
        self.assertEqual(result["gate"], "ALLOW")
        self.assertEqual(score(result, {})["release_advice"], "OWNER_REVIEW")

    def test_zero_weight(self):
        result = evaluate(*gap_fixture(50))[0]
        self.assertRaises(ValueError, score, result, dict(weights=dict(identity=0, application=0, recovery=40)))

    def test_no_evaluations(self):
        result = evaluate(*gap_fixture(0))[0]
        rating = score(result, {})
        self.assertIsNone(rating["value"])
        self.assertIn("NO_SCORE", rating["reasons"])

    def test_strict_policy(self):
        result = evaluate(*gap_fixture(49, 0))[0]
        card = overview(result, "BLOCK", 100)
        self.assertEqual(card["status"], "INCOMPLETE")
        self.assertEqual(card["policy_gate"], "BLOCK")
        self.assertEqual(card["assessment"], "REVIEW")

    def test_required_failure_with_allow(self):
        plan, data = gap_fixture(50)
        plan["required"] = ["APP.01"]
        row = read("input", ROOT / "assets/input.json")["rows"][-1]
        data["rows"][0] = dict(row, id="APP.01", severity="Low")
        result = evaluate(plan, data)[0]
        card = overview(result)
        self.assertEqual(card["assessment"], "ALLOW")
        self.assertEqual(card["release_advice"], "HOLD")
        self.assertEqual(card["failed_required"], ["APP.01"])

    def test_partial_confidence(self):
        result = dict(reviewed_cases())["partial proof"]
        rating = score(result, {})
        self.assertEqual(rating["confidence"], 70)
        self.assertEqual(rating["partial_evidence"], ["APP.01"])

    def test_row_order(self):
        result = evaluate(*gap_fixture())[0]
        rating = score(result, {})
        result["input"]["rows"].reverse()
        self.assertEqual(score(result, {}), rating)
