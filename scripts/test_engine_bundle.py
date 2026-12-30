"""Offline bundle boundaries and compatibility with legacy entry points."""
from copy import deepcopy
from io import StringIO
from contextlib import redirect_stdout
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import engine_bundle
import engine_parity
import readiness
import report
from mb_engine import assessment
from skill_inventory import inventory


class EngineTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.files = {p: (report.ROOT / p).read_bytes() for p in (
            engine_bundle.LOCK, *engine_bundle.ARTIFACTS, "scripts/reliability.py")}
        self.cases = json.loads(self.files["assets/engine/decisions.json"])

    def test_separate_version(self):
        pin = engine_bundle.installed_engine()
        self.assertEqual(pin["version"], "2.1.0")
        self.assertEqual(pin["catalog"], report.CATALOG)
        self.assertNotEqual(pin["version"], report.VERSION)

    def test_lock_mismatch(self):
        self.files[engine_bundle.LOCK] += b" "
        self.assertRaises(ValueError, engine_bundle.verified_engine, self.files.__getitem__)

    def test_all_artifacts_pinned(self):
        for name in engine_bundle.ARTIFACTS:
            with self.subTest(name=name):
                bad = dict(self.files)
                bad[name] += b" "
                self.assertRaises(ValueError, inventory, bad)

    def test_missing_bundle_file(self):
        del self.files["scripts/mb_engine/assessment.py"]
        self.assertRaises(KeyError, inventory, self.files)

    def test_catalog_mismatch(self):
        self.files["scripts/reliability.py"] = b'VERSION = "2.2.0"\nCATALOG = "9.0"\n'
        self.assertRaises(ValueError, inventory, self.files)

    def test_independent_digests(self):
        manifest = inventory(self.files)
        self.assertNotEqual(manifest["runtime_sha256"], manifest["engine"]["sha256"])
        self.assertEqual(manifest["engine"], engine_bundle.installed_engine())

    def test_legacy_imports(self):
        import precision
        self.assertIs(report.evaluate, precision.evaluate)
        self.assertIs(precision.engine_evaluate, assessment.evaluate)
        self.assertIs(report.validate, assessment.validate)
        self.assertEqual(report.ROOT, readiness.ROOT)

    def test_reference_decisions(self):
        original = deepcopy(self.cases)
        self.assertEqual(engine_parity.check(), {"ok": True, "cases": 8, "mismatches": []})
        self.assertTrue(engine_parity.compare(self.cases)["ok"])
        self.assertEqual(self.cases, original)

    def test_empty_reference_is_rejected(self):
        self.assertRaises(ValueError, engine_parity.compare, [])

    def test_independent_decision_drift(self):
        for section in ("report", "baseline", "policy"):
            with self.subTest(section=section):
                sample = deepcopy(self.cases[0])
                sample["expected"][section] = {}
                result = engine_parity.compare([sample])
                self.assertFalse(result["ok"])
                self.assertEqual(result["mismatches"], [sample["name"]])

    def test_ci_stops_on_drift(self):
        with patch.object(readiness, "environment", return_value={"ok": True}), \
                patch.object(engine_parity, "check", return_value={"ok": False}), \
                patch.object(readiness, "child") as child, redirect_stdout(StringIO()):
            self.assertEqual(readiness.main(["ci"]), 1)
            child.assert_not_called()

    def test_legacy_ci_exit_codes(self):
        for name, code in (("all-confirmed", 0), ("partial-optional", 2), ("new-required-failure", 1)):
            with self.subTest(name=name):
                case = next(row for row in self.cases if row["name"] == name)
                for key in ("plan", "data"):
                    (self.folder / key).write_text(json.dumps(case["inputs"][key]), "utf8")
                result = subprocess.run(
                    [sys.executable, "-B", str(report.ROOT / "scripts/report.py"), "--ci",
                     "--plan", "plan", "--input", "data", "--out", name],
                    cwd=self.folder, capture_output=True, timeout=60)
                self.assertEqual(result.returncode, code, result.stderr)
                actual = json.loads((self.folder / name / "final.json").read_bytes())
                self.assertEqual(actual["gate"], case["expected"]["report"]["gate"])
