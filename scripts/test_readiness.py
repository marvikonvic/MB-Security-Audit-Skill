"""Synthetic installation and compatibility checks."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import readiness
from engine_bundle import ARTIFACTS, LOCK
from skill_inventory import MANIFEST, digest, encoded, inspect_files, inventory, safe_path


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.sample = self.root / "scripts/reliability.py"
        self.sample.parent.mkdir()
        self.sample.write_bytes(b'VERSION = "2.1.0"\nCATALOG = "2.0"\n')
        self.record = self.root / MANIFEST
        files = {"scripts/reliability.py": self.sample.read_bytes()}
        for name in (LOCK, *ARTIFACTS):
            path = self.root / name
            path.parent.mkdir(exist_ok=True, parents=True)
            files[name] = (readiness.ROOT / name).read_bytes()
            path.write_bytes(files[name])
        self.record.write_bytes(encoded(inventory(files)))

    def invoke(self, *args):
        stream = StringIO()
        with redirect_stdout(stream):
            status = readiness.main(list(args))
        report = json.loads(stream.getvalue())
        self.assertEqual(status, 0 if report["ok"] else 1)
        return report

    def test_verified_installation(self):
        pin = digest(self.record.read_bytes())
        result = inspect_files(self.root, pin)
        self.assertTrue(result["ok"] and result["pinned"])

    def test_wrong_pin(self):
        self.assertRaises(ValueError, inspect_files, self.root, "0" * 64)

    def test_changed_bytes(self):
        self.sample.write_bytes(b"modified")
        self.assertEqual(inspect_files(self.root)["changed"], ["scripts/reliability.py"])

    def test_missing_entry(self):
        self.sample.unlink()
        self.assertEqual(inspect_files(self.root)["missing"], ["scripts/reliability.py"])

    def test_extra_module(self):
        (self.sample.parent / "other.py").write_bytes(b"")
        (self.root / "extra.py").write_bytes(b"")
        self.assertEqual(inspect_files(self.root)["unexpected_python_files"], 2)
        self.assertFalse(inspect_files(self.root)["ok"])

    def test_unsafe_names(self):
        for name in ("../old", "a//b", "C:/root", "/abs", "x\\y", "a/./b"):
            self.assertRaises(ValueError, safe_path, self.root, name)

    def test_corrupt_inventory(self):
        self.record.write_bytes(b"invalid")
        with patch.object(readiness, "ROOT", self.root):
            self.assertFalse(self.invoke("integrity")["ok"])

    def test_version_without_dependencies(self):
        proc = subprocess.run([sys.executable, "-S", "-B", str(readiness.ROOT / "mb-audit"),
                               "version"], cwd=self.root, capture_output=True, check=True)
        self.assertEqual(json.loads(proc.stdout)["version"], readiness.VERSION)

    def test_missing_dependency(self):
        (self.root / "requirements.txt").write_text("example-never-installed==1.0\n", "utf8")
        self.assertEqual(readiness.dependencies(self.root), {"example-never-installed": "missing"})

    def test_wrong_version(self):
        (self.root / "requirements.txt").write_text("jsonschema==0.0\n", "utf8")
        self.assertEqual(readiness.dependencies(self.root), {"jsonschema": "version_mismatch"})

    def test_output_is_exclusive(self):
        target = self.root / "check.json"
        good = self.invoke("version", "--out", str(target))
        self.assertFalse(self.invoke("version", "--out", str(target))["ok"])
        self.assertEqual(json.loads(target.read_text()), good)

    def test_no_tests_after_integrity_failure(self):
        self.sample.unlink()
        with patch.object(readiness, "ROOT", self.root), patch.object(readiness, "child") as child:
            self.assertFalse(self.invoke("ci")["ok"])
            child.assert_not_called()

    def test_environment_blocks_ci(self):
        with patch.object(readiness, "ROOT", self.root), patch.object(readiness, "environment", return_value={"ok": False}):
            result = self.invoke("ci")
            self.assertFalse(result["ok"])
            self.assertNotIn("self_test", result["checks"])

    def test_failed_self_test(self):
        with patch.object(readiness, "environment", return_value={"ok": True}), \
                patch.object(readiness, "upgrades", return_value={"ok": True}), \
                patch.object(readiness, "child", return_value=False):
            self.assertFalse(self.invoke("ci")["ok"])

    def test_archived_upgrades(self):
        cases = readiness.upgrades(None)["cases"]
        self.assertEqual(len(cases), 4)
        self.assertTrue(all(case["restored"] for case in cases.values()))

    def test_invalid_source_stays_intact(self):
        source = self.root / "bad.json"
        source.write_bytes(b"{}")
        with patch.object(readiness, "environment", return_value={"ok": True}):
            result = self.invoke("upgrade-check", "--source", str(source))
        self.assertFalse(result["ok"])
        self.assertEqual(source.read_bytes(), b"{}")
        self.assertNotIn(str(source), json.dumps(result))

    def test_inventory_matches_release(self):
        self.assertTrue(inspect_files(readiness.ROOT)["ok"])

    def test_catalog_and_pin(self):
        record = json.loads((readiness.ROOT / MANIFEST).read_bytes())
        self.assertEqual(record["version"], readiness.VERSION)
        self.assertEqual(record["catalog"], readiness.CATALOG)
        self.assertEqual(set(record["supported_plans"]), readiness.SUPPORTED_CATALOGS)
        self.assertTrue(record["schemas"])
        for name, entry in record["files"].items():
            self.assertEqual(entry, {"sha256": digest((readiness.ROOT / name).read_bytes())})
        self.assertEqual(len(record["engine"]["sha256"]), 64)
