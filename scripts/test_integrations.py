import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from integrations import ADAPTERS, ROOT, export, reconcile
from report import read

ASSETS = ROOT / "assets"
PLAN = ASSETS / "integrations-plan.json"
SAMPLES = sorted((ASSETS / "integrations").glob("*.json"))


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.plan = read("plan", PLAN)
        self.reports = [read("integration", path) for path in SAMPLES]

    def test_contracts(self):
        expected = {"mage-review": "FAIL", "mb-magento-marketplace-audit": "FAIL",
                    "magento2-performance-audit": "UNKNOWN", "magento2-linter": "WARN",
                    "hyva-module-compatibility": "WARN", "php-testing": "PASS",
                    "wp-security-review": "WARN", "devops-warden": "UNKNOWN"}
        self.assertEqual(set(expected), set(ADAPTERS))
        self.assertEqual(sorted(expected), [r["source"] for r in self.reports])
        for report in self.reports:
            with self.subTest(source=report["source"]):
                result = reconcile(self.plan, [report])
                group, = result["agreements"] + result["unresolved"]
                entry, = group["records"]
                self.assertEqual(entry["status"], expected[report["source"]])
                for field in ("version", "limits", "source", "date"):
                    self.assertEqual(entry[field], report[field])

    def test_conflicts_and_duplicates(self):
        result = reconcile(self.plan, self.reports * 2)
        conflict, = result["conflicts"]
        self.assertEqual(len(conflict["records"]), 3)
        self.assertEqual({r["status"] for r in conflict["records"]}, {"FAIL", "PASS"})
        self.assertEqual(len(result["agreements"]), 2)
        self.assertEqual(len(result["unresolved"]), 2)
        self.assertEqual(result, reconcile(self.plan, reversed(self.reports * 2)))

    def test_skipped_never_confirms(self):
        self.reports[0]["items"][0]["subject"] = "archive"
        result = reconcile(self.plan, [self.reports[0], self.reports[-2]])
        self.assertEqual(len(result["unresolved"]), 1)
        self.assertFalse(result["agreements"])

    def test_reject_invalid_origin(self):
        for field, value in (("version", ""), ("limits", " "), ("source", "unknown"),
                             ("project", "other"), ("env", "prod"), ("revision", "v2"),
                             ("date", "2025-02-30"), ("date", "9999-12-31"), ("contract", 2)):
            with self.subTest(field=field), self.assertRaises(ValueError):
                reconcile(self.plan, [{**self.reports[0], field: value}])

    def test_reject_invalid_row(self):
        report = self.reports[0]
        for key, value in (("control", "AUTH.01"), ("label", "CRITICAL"),
                           ("evidence", "A\nB"), ("subject", ""), ("extra", "test")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                reconcile(self.plan, [dict(report, items=[{**report["items"][0], key: value}])])

    def test_export(self):
        with TemporaryDirectory() as folder:
            out = Path(folder) / "review"
            sample = Path(folder) / "sample.json"
            sample.write_text(json.dumps(dict(self.reports[0], limits="token=EXAMPLE")), "utf8")
            export(PLAN, [sample, *SAMPLES], out)
            for name in ("integrations.json", "REVIEW.txt"):
                text = (out / name).read_text("utf8")
                self.assertIn("[REDACTED]", text)
                self.assertNotIn("EXAMPLE", text)
            self.assertIn("Disagreements (1)", text)
            with self.assertRaises(FileExistsError):
                export(PLAN, SAMPLES, out)

    def test_reject_duplicate_json(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            path.write_text('{"source":"a","source":"b"}', "utf8")
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                export(PLAN, [path], Path(folder) / "out")
            self.assertFalse((Path(folder) / "out").exists())
