"""Crosswalk replay and synthetic processing, ROPA and DPIA register tests."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import mb_audit
from compliance import V2, prepare, registry, select
from core.records import read_json, verify
from privacy import review
from report import ROOT, evaluate


class PrivacyTests(unittest.TestCase):
    def setUp(self):
        self.register = read_json(ROOT / "assets/privacy.json")
        self.plan = read_json(ROOT / "assets/plan.json")
        self.data = read_json(ROOT / "assets/input.json")
        self.plan.update(mode="COMPLIANCE", standard="GDPR,ZZPL,ISO42001")
        prepare(self.plan, self.data["rows"], [])
        self.result = evaluate(self.plan, self.data)[0]
        for activity in self.register["processing"]:
            activity.update(controls=["BACKUP.03"], frameworks=["ZZPL"])
        self.record = self.register["ropa"][0]

    def run_review(self):
        return review(self.result, self.register)

    def test_prior_mapping(self):
        self.plan["standard"] = ",".join(V2)
        prepare(self.plan, self.data["rows"], [])
        self.plan.update(standard="ALL", mapping_version="2.0.0")
        matrix = evaluate(self.plan, self.data)[0]["compliance"]
        self.assertEqual(list(matrix["frameworks"]), list(V2))
        self.assertEqual(193, sum(len(s["items"]) for s in matrix["frameworks"].values()))
        self.assertIn("2.0.0", matrix["notice"])

    def test_revision_isolation(self):
        for revision in ("1.3.0", "2.0.0", "9.0"):
            with self.assertRaises(ValueError):
                select("ZZPL", revision)

    def test_gap_register(self):
        ledger = read_json(ROOT / "standards/gap-review.json")
        self.assertEqual(194, len(ledger))
        self.assertEqual(142, sum(not links for links in ledger.values()))
        for key, entries in registry().items():
            for item in entries["items"]:
                for code in item["controls"]:
                    if key in V2:
                        self.assertNotIn(code, ledger)
                    elif code in ledger:
                        self.assertIn(key + ":" + item["id"], ledger[code])

    def test_expiry(self):
        self.record["expires"] = self.register["as_of"]
        self.assertIn("ROPA_EXPIRED", self.run_review()["activities"][0]["gaps"])

    def test_missing_evidence(self):
        self.record["evidence"] = []
        self.assertIn("ROPA_NO_EVIDENCE", self.run_review()["activities"][0]["gaps"])

    def test_pending_and_missing(self):
        response = self.run_review()
        self.assertEqual("BLOCK", response["gate"])
        for gap in ("ROPA_MISSING", "DPIA_PENDING", "HIGH_RISK_REVIEW", "RESIDUAL_REVIEW"):
            self.assertIn(gap, response["activities"][1]["gaps"])

    def test_high_risk_exclusion(self):
        self.register["processing"][0]["high_risk"] = True
        self.assertIn("HIGH_RISK_REVIEW", self.run_review()["activities"][0]["gaps"])

    def test_unmapped(self):
        self.register["processing"][0]["frameworks"] = ["ISO42001"]
        self.assertIn("MAPPING_GAP", self.run_review()["activities"][0]["gaps"])

    def test_orphan_duplicate(self):
        for group in ("processing", "ropa", "dpia"):
            original = self.register[group]
            self.register[group] = original * 2
            with self.assertRaises(ValueError):
                self.run_review()
            self.register[group] = original
        self.record["activity"] = "orphan"
        with self.assertRaises(ValueError):
            self.run_review()

    def test_scope(self):
        for update in (dict(controls=["PRIV.01"]), dict(frameworks=["SLSA"]), dict(owner="person@example.org")):
            other = deepcopy(self.register)
            other["processing"][0].update(update)
            with self.assertRaises(ValueError):
                review(self.result, other)
        self.register["revision"] = "other"
        with self.assertRaises(ValueError):
            self.run_review()

    def test_dates(self):
        for value in ("2026-02-29", "2028-01-01", "2026-12-28"):
            self.record["reviewed"] = value
            with self.assertRaises(ValueError):
                self.run_review()

    def test_missing_measures(self):
        self.register["dpia"][1]["measures"] = []
        self.assertIn("MISSING_MEASURES", self.run_review()["activities"][1]["gaps"])

    def test_privacy_summary(self):
        before = deepcopy(self.result)
        self.assertNotIn("fulfilment", str(self.run_review()))
        self.assertEqual(before, self.result)

    def test_cli(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as log:
            plan, out = Path(tmp)/"plan", Path(tmp)/"out"
            mb_audit.run(["plan", "--mode", "COMPLIANCE", "--project", "demo", "--env", "staging",
                          "--revision", "release-2", "--scope", "privacy", "--profiles", "PRIV", "RET",
                          "--standard", "GDPR,NISTPF,ZZPL", "--reviewer", "QA", "--out", str(plan)])
            mb_audit.run(["privacy-review", "--reviewer", "QA", "--plan", str(plan/"plan.json"),
                          "--input", str(plan/"input.json"), "--register", str(ROOT/"assets/privacy.json"),
                          "--out", str(out)])
            anchor = log.getvalue().split()[-1]
            self.assertEqual(anchor, verify(out, anchor))
            for name in ("processing", "ropa", "dpia"):
                self.assertEqual(read_json(out/(name+".json")), read_json(ROOT/"assets/privacy.json")[name])
