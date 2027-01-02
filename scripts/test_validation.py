"""Release invariants for shared decisions, historical identifiers and static reviews."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from datetime import date
from hashlib import sha256
from io import StringIO
from pathlib import Path
import json
import sys
from tempfile import TemporaryDirectory
import unittest

import mb_audit
import mb_sdk
from catalog import load_rows
from regression_checks import check_suite
from report import ROOT
import release_review
from specifications import edition

sys.path.insert(1, str(ROOT / "ci"))
from skylos_gate import approvals, check_coverage


def load(path):
    return json.loads(path.read_bytes())


VECTORS = load(ROOT / "assets/engine/decisions.json")
CASES = {row["name"]: row for row in VECTORS}


class DecisionParity(unittest.TestCase):
    def check_case(self, name, score, request=None):
        case = CASES[name]
        inputs = case["inputs"]
        expected = case["expected"]
        sdk = mb_sdk.assess(**inputs, as_of=case["as_of"], preset=case["preset"],
                            layers=case["layers"], approval_request=request)
        for key in ("report", "policy", "baseline"):
            self.assertEqual(sdk[key], expected[key])
        report = deepcopy(sdk["report"])
        if "release_review" in report:
            release_review.localize(report, "en")
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = ["report", "--reviewer", "QA", "--as-of", case["as_of"], "--preset", case["preset"]]
            sources = {"plan": inputs["plan"], "input": inputs["data"], "baseline": inputs["base"],
                       "approval-request": request, **case["layers"]}
            for key, value in sources.items():
                if value is not None:
                    source = root / (key + ".json")
                    source.write_text(json.dumps(value), encoding="utf8")
                    args.extend(["--" + key, str(source)])
            summaries = []
            for level in ("minimal", "standard", "detailed"):
                out = root / level
                with redirect_stdout(StringIO()) as output, redirect_stderr(StringIO()) as errors:
                    code = mb_audit.run([*args, "--out", str(out), "--context", level])
                self.assertEqual(code, 3 if request else 0)
                self.assertEqual(load(out / "final.json"), report)
                self.assertEqual(load(out / "baseline.json"), sdk["baseline"])
                self.assertEqual(load(out / "policy.json"), sdk["policy"])
                summary = load(out / "summary.json")
                summaries.append(summary)
                view = json.loads(next(line for line in output.getvalue().splitlines() if line.startswith("{")))
                self.assertEqual(view["gate"], report["gate"])
                self.assertEqual(view["completion"], report["completion"])
                self.assertEqual(view["coverage"], report["coverage"]["percent"])
                self.assertEqual(view["release"], sdk["policy"]["release"])
                self.assertEqual(view["policy_gate"], sdk["policy"]["policy_gate"])
                self.assertEqual(view["score"]["value"], score)
                self.assertEqual(view["score"]["status"], sdk["policy"]["score_status"])
                self.assertEqual(view["approval_denied"], bool(request))
                if request:
                    self.assertEqual(sdk["approval"]["status"], "DENIED")
                    self.assertEqual(load(out / "approval-denied.json"), sdk["approval"])
                    self.assertIn("Approval denied", errors.getvalue())
                else:
                    self.assertFalse((out / "approval-denied.json").exists())
            self.assertEqual(summaries[0], summaries[1])
            self.assertEqual(summaries[1], summaries[2])

    def test_new_required_failure(self):
        self.check_case("new-required-failure", 62.5)

    def test_known_regression(self):
        self.check_case("known-regression", 75)

    def test_confirmed(self):
        self.check_case("all-confirmed", 100)

    def test_retest(self):
        self.check_case("retest", 100)

    def test_policy_override(self):
        self.check_case("policy-override", 100)

    def test_optional_gap(self):
        self.check_case("partial-optional", 100)

    def test_required_gap(self):
        self.check_case("partial-required", 100)

    def test_release_hold(self):
        self.check_case("release", 100)

    def test_release_request(self):
        self.check_case("release", 100, {"release": "APPROVED"})

    def test_exception_request(self):
        self.check_case("new-required-failure", 62.5, {"accept": "BACKUP.03"})

    def test_budget_request(self):
        self.check_case("policy-override", 100, {"budget": "APPROVED"})

    def test_shared_inventory(self):
        self.assertEqual(len(VECTORS), len(CASES))
        self.assertEqual(set(CASES), {"new-required-failure", "known-regression", "all-confirmed",
                                      "retest", "policy-override", "partial-optional", "partial-required", "release"})


class Validation(unittest.TestCase):
    def test_historical_ids(self):
        ids = sorted(key for path in (ROOT / "profiles").glob("*.md") for key in load_rows(path))
        self.assertEqual(len(set(ids)), 455)
        # UTF-8, LF between sorted IDs, no final newline. Derived from the v3.0.5 tag.
        self.assertEqual(sha256("\n".join(ids).encode()).hexdigest(),
                         "c11e1c8f1aef8b96ee239f3669ede3bc3ec72219d052274b1c49c489057e917c")

    def test_required_evidence(self):
        count = 0
        for path in (ROOT / "profiles").glob("*.md"):
            for key, (_, evidence) in load_rows(path).items():
                self.assertTrue(evidence.strip(), key)
                self.assertEqual(edition(key)["required_evidence"], evidence)
                count += 1
        self.assertEqual(count, 455)

    def test_duplicate_test_identity(self):
        with self.assertRaisesRegex(ValueError, "Duplicate test"):
            check_suite(unittest.TestSuite([self, self]))

    def test_incomplete_file_coverage(self):
        with self.assertRaisesRegex(ValueError, "file coverage"):
            check_coverage(dict(analysis_errors=[], issue_summary=dict(not_checked=[]),
                                assessment=dict(coverage=dict(status="complete", unchecked_file_count=1))))


class ReviewWindows(unittest.TestCase):
    def setUp(self):
        self.day = date(2027, 1, 2)
        self.record = dict(owner="Maintainers", reviewed="2027-01-02", review_by="2027-02-02",
                           reason="Synthetic re-export", findings=["rule sample.py:1 name"])

    def test_inclusive_review(self):
        self.assertEqual(approvals([self.record], self.day).total(), 1)

    def test_expired(self):
        self.assertRaises(ValueError, approvals, [self.record], date(2027, 2, 2))

    def test_future_review(self):
        self.assertRaises(ValueError, approvals, [self.record], date(2027, 1, 1))

    def test_invalid_calendar_date(self):
        self.assertRaises(ValueError, approvals, [dict(self.record, review_by="2027-02-29")], self.day)

    def test_noncanonical_date(self):
        self.assertRaises(ValueError, approvals, [dict(self.record, reviewed="20270102")], self.day)

    def test_blank_reason(self):
        self.assertRaises(ValueError, approvals, [dict(self.record, reason="  ")], self.day)

    def test_missing_owner(self):
        del self.record["owner"]
        self.assertRaises(ValueError, approvals, [self.record], self.day)

    def test_duplicate_approval(self):
        self.assertRaises(ValueError, approvals, [self.record, self.record], self.day)

    def test_empty_findings(self):
        self.assertRaises(ValueError, approvals, [dict(self.record, findings=[])], self.day)

    def test_blank_finding(self):
        self.assertRaises(ValueError, approvals, [dict(self.record, findings=[" "])], self.day)
