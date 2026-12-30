"""Redacted fixtures for evidence lifecycle and archive integrity."""
from contextlib import redirect_stdout
from datetime import date
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import mb_audit
from core.records import read_json, verify
from evidence import import_bundle
from evidence_review import assess
from report import ROOT

DATA = ROOT / "assets/evidence"


class EvidenceReview(unittest.TestCase):
    def setUp(self):
        self.plan = read_json(DATA / "demo-plan.json")
        self.batch = read_json(DATA / "import.json")
        self.registry = self.build()
        self.policy = read_json(DATA / "review.json")
        self.approval = self.policy["decisions"][0]
        self.first, self.second = self.registry["records"]

    def build(self, previous=None):
        return import_bundle(self.batch, DATA, self.plan, previous, date(2026, 1, 1))

    def result(self):
        return assess(self.registry, self.policy, "QA")

    def approved_item(self):
        return next(r for r in self.result()["records"] if r["id"] == self.first["id"])

    def test_redacted_fixture(self):
        result = self.result()
        self.assertEqual(["PENDING", "APPROVED"], [r["state"] for r in result["records"]])
        self.assertEqual(6, self.approved_item()["score"])
        self.assertEqual(100, self.approved_item()["quality"]["total"])
        for text in ("Release-team", "QA2", "sample-cyclonedx", "cyclonedx.json", "DEMO-1"):
            self.assertNotIn(text, json.dumps(result))

    def test_warning_boundary(self):
        for day, expected in [("2098-12-01", "CURRENT"), ("2098-12-02", "EXPIRING"),
                              ("2099-01-01", "EXPIRED")]:
            self.policy["as_of"] = day
            self.assertEqual(expected, self.approved_item()["freshness"])
        self.assertEqual("EXPIRED", self.approved_item()["state"])

    def test_hold_overrides_disposition(self):
        self.policy["as_of"] = "2099-04-01"
        self.assertEqual(["HOLD", "DISPOSITION_REVIEW"],
                         [r["versions"][0]["action"] for r in self.result()["records"]])

    def test_approval_separation(self):
        for actor in ("qa", "RELEASE-Team"):
            self.approval["reviewer"] = actor
            with self.assertRaises(ValueError):
                self.result()

    def test_revocation_and_rejection(self):
        for day, action, state in [(6, "REVOKE", "REVOKED"), (7, "REJECT", "REJECTED")]:
            self.policy["decisions"].append(dict(self.approval, action=action, date=f"2026-01-0{day}"))
            self.assertEqual(state, self.approved_item()["state"])

    def test_invalid_transitions(self):
        for change in (dict(action="REVOKE"), dict(date="2099-01-01"),
                       dict(date="2024-12-31"), dict(id="f"*64), dict(date="2026-02-29")):
            self.policy["decisions"] = [dict(self.approval, **change)]
            with self.assertRaises(ValueError):
                self.result()

    def test_replayed_decision(self):
        self.policy["decisions"].append(self.approval)
        with self.assertRaises(ValueError):
            self.result()

    def test_history_and_stale_approval(self):
        self.assertEqual(self.registry, self.build(self.registry))
        self.batch["artifacts"][0]["version"] = "replacement"
        self.registry = self.build(self.registry)
        with self.assertRaises(ValueError):
            self.result()
        self.policy["decisions"] = []
        item = self.approved_item()
        self.assertEqual(("PENDING", 2), (item["state"], len(item["versions"])))

    def test_duplicate_content(self):
        self.second["sha256"] = self.first["sha256"]
        for row in self.result()["records"]:
            self.assertIn("DUPLICATE_CONTENT", row["issues"])
            self.assertEqual("NEEDS_REVIEW", row["state"])

    def test_conflicting_versions(self):
        rows = self.first["observations"]
        rows.append(dict(rows[0], version="other"))
        self.assertIn("CONFLICT", self.approved_item()["issues"])

    def test_instruction_and_empty_source(self):
        self.first.update(instruction_flag=True, observations=[])
        self.assertEqual(4, self.approved_item()["score"])
        self.assertEqual("NEEDS_REVIEW", self.approved_item()["state"])

    def test_dependency_status(self):
        self.batch = read_json(DATA / "dependencies.json")
        self.registry = self.build()
        self.policy.update(holds=[], decisions=[])
        self.assertTrue(any("STALE" in r["issues"] for r in self.result()["records"]))

    def test_untrusted_history(self):
        self.first["history"][0]["sha256"] = "private_value"
        with self.assertRaises(ValueError):
            self.result()

    def test_invalid_policy(self):
        for change in (dict(holds=["0"*64]), dict(retention_days=-1), dict(as_of="2020-02-01"),
                       dict(delete=True), dict(as_of="2099-02-29")):
            with self.assertRaises(ValueError):
                assess(self.registry, dict(self.policy, **change), "QA")

    def test_sealed_archive(self):
        with TemporaryDirectory() as tmp:
            source, out = Path(tmp)/"source", Path(tmp)/"out"
            with redirect_stdout(StringIO()) as log:
                mb_audit.run(["import", "--reviewer", "QA", "--plan", str(DATA/"demo-plan.json"),
                              "--bundle", str(DATA/"import.json"), "--out", str(source)])
                anchor = log.getvalue().split()[-1]
                args = ["evidence-review", "--reviewer", "QA3", "--folder", str(source),
                        "--anchor", anchor, "--review", str(DATA/"review.json"), "--out", str(out)]
                mb_audit.run(args)
                seal = log.getvalue().split()[-1]
            self.assertEqual(anchor, verify(source, anchor))
            self.assertEqual(seal, verify(out, seal))
            (out/"evidence-review.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                verify(out, seal)
            (source/"registry.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                mb_audit.run(args[:-1] + [str(Path(tmp)/"other")])
