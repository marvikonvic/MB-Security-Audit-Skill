"""Synthetic owner, exposure and funding decisions."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import mb_audit
from business import review, summary
from core.records import read_json, verify
from report import ROOT
from risk import assess

DATA = ROOT / "assets"
RISK = DATA / "risk"


class BusinessReview(unittest.TestCase):
    def setUp(self):
        self.policy = read_json(RISK / "business.json")
        self.plan = self.policy["treatments"][0]
        self.budget = self.policy["budgets"][0]
        self.config = read_json(RISK / "review.json")
        self.risk = self.evaluate()
        self.item = self.risk["findings"][0]

    def evaluate(self):
        return assess("RISK_ASSESSMENT", read_json(DATA / "plan.json"), read_json(DATA / "input.json"),
                      self.config, RISK, now=datetime(2026, 12, 27, tzinfo=timezone.utc))

    def approve(self, **changes):
        event = dict(action="RISK_ACCEPTED", actor="Service owner", risk_owner="Service owner",
                     at="2026-01-01T00:00:00Z", expires="2027-01-01T00:00:00Z", ticket="T-1",
                     reason="Synthetic decision", compensation="Offline copy", residual="Medium",
                     revision="release-2")
        self.config["findings"][0]["events"].append({**event, **changes})
        self.risk = self.evaluate()
        self.plan["strategy"] = "ACCEPT"

    def result(self):
        return review(self.risk, self.policy)

    def row(self):
        return self.result()["findings"][0]

    def test_explanation_and_gate(self):
        before = deepcopy(self.risk)
        row = self.row()
        self.assertEqual((80, 60, "ABOVE_APPETITE"), (row["inherent"], row["residual"], row["band"]))
        self.assertIn("4 × 5 × 3 + 0", summary(self.result()))
        self.assertEqual("BLOCK", self.result()["gate"])
        self.assertEqual(before, self.risk)

    def test_vendor_floor(self):
        self.policy["assets"][0]["impact"] = 1
        self.assertEqual(48, self.row()["residual"])

    def test_thresholds(self):
        self.policy["appetite"] = 60
        self.assertEqual("WITHIN_APPETITE", self.row()["band"])
        self.policy["tolerance"] = 59
        with self.assertRaises(ValueError):
            self.result()

    def test_repeat_and_cap(self):
        self.item.update(change="EXISTING", severity="Critical")
        self.assertEqual((100, 70), (self.row()["inherent"], self.row()["residual"]))
        self.assertIn("ESCALATE", self.row()["reasons"])

    def test_no_implied_acceptance(self):
        self.plan["strategy"] = "ACCEPT"
        self.plan["cost_minor"] = 0
        self.assertIn("ACCEPTANCE_REQUIRED", self.row()["reasons"])

    def test_valid_owner(self):
        self.approve()
        self.assertEqual("ACTIVE", self.row()["exception"]["status"])
        self.assertNotIn("ACCEPTANCE_REQUIRED", self.row()["reasons"])
        self.assertEqual("BLOCK", self.result()["gate"])

    def test_unrelated_actor(self):
        self.approve(actor="Reviewer")
        with self.assertRaises(ValueError):
            self.result()

    def test_changed_residual(self):
        self.approve(residual="Low")
        with self.assertRaises(ValueError):
            self.result()

    def test_expiry_boundary(self):
        self.approve(expires="2026-12-27T00:00:00Z")
        self.assertEqual("EXPIRED", self.row()["exception"]["status"])
        self.assertIn("ACCEPTANCE_REQUIRED", self.row()["reasons"])
        self.assertEqual(10, self.row()["factors"]["repeat_bonus"])

    def test_previous_revision(self):
        self.approve(revision="release-1")
        self.assertEqual("SUPERSEDED", self.row()["exception"]["status"])

    def test_scope_and_integrity(self):
        for name in ("assets", "vendors", "budgets", "treatments"):
            for entries in ([], self.policy[name] * 2):
                with self.assertRaises(ValueError):
                    review(self.risk, {**self.policy, name: entries})
        with self.assertRaises(ValueError):
            review(self.risk, dict(self.policy, revision="other"))

    def test_cost_and_hours(self):
        self.assertEqual(15000, self.result()["budgets"][0]["shortfall_minor"])
        self.budget.update(hours=7, limit_minor=115000)
        self.assertEqual(1, self.result()["budgets"][0]["shortfall_hours"])
        self.assertEqual("UNFUNDED", self.row()["funding"])
        self.budget["hours"] = 8
        self.assertEqual("PLANNED", self.row()["funding"])

    def test_overspent_and_invalid_cost(self):
        self.budget["limit_minor"] = 500
        self.assertEqual(114500, self.result()["budgets"][0]["shortfall_minor"])
        for cost in (-1, 0.25, True):
            self.plan["cost_minor"] = cost
            with self.assertRaises(ValueError):
                self.result()

    def test_multiple_assets_one_cost(self):
        self.policy["assets"].append(dict(self.policy["assets"][0], id="other"))
        self.plan["assets"].append("other")
        self.assertEqual(90000, self.result()["budgets"][0]["required_minor"])

    def test_priority_and_capacity(self):
        self.budget["hours"] = 30
        self.plan["cost_minor"] = 50000
        self.policy["treatments"].append(dict(self.plan, id="B.02"))
        self.risk["findings"].append(dict(self.item, id="B.02", residual="High"))
        rows = self.result()["findings"]
        self.assertEqual(["B.02", "BACKUP.03"], [r["id"] for r in rows])
        self.assertEqual(["PLANNED", "UNFUNDED"], [r["funding"] for r in rows])

    def test_closed_not_billed(self):
        self.item["state"] = "CLOSED"
        self.assertEqual(0, self.result()["budgets"][0]["required_minor"])

    def test_sealed_cli(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as log:
            out = Path(tmp) / "review"
            args = ["business-review", "--reviewer", "QA", "--out", str(out),
                          "--plan", str(DATA/"plan.json"), "--input", str(DATA/"input.json"),
                          "--business", str(RISK/"business.json"), "--risk", str(RISK/"review.json")]
            mb_audit.run(args)
            anchor = log.getvalue().split()[-1]
            self.assertEqual(anchor, verify(out, anchor))
            self.assertTrue(read_json(out/"business.json")["advisory"])
            (out/"BUSINESS-REVIEW.md").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                verify(out, anchor)

            # Simulate another writer creating the destination after mkdir.
            other = Path(tmp) / "other"
            target = other / "BUSINESS-REVIEW.md"

            def reserve(*_):
                other.mkdir()
                with target.open("xb") as stream:
                    stream.write(b"reserved")

            args[4] = str(other)
            with patch.object(mb_audit, "save", side_effect=reserve):
                with self.assertRaises(FileExistsError):
                    mb_audit.run(args)
            self.assertEqual(b"reserved", target.read_bytes())
