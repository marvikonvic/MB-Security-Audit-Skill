"""Stable public API, opt-in aggregate plugins and portable install boundaries."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import readiness
import install_portable
import sdk_runtime
import mb_sdk
from skill_inventory import digest

ROOT = readiness.ROOT
DAY = "2026-12-28"


def load(name):
    return json.loads((ROOT / name).read_bytes())


class SDKTests(unittest.TestCase):
    def setUp(self):
        self.plan = load("assets/plan.json")
        self.data = load("assets/input.json")
        self.pin = digest((ROOT / "integrity.json").read_bytes())
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "new skill"

    def evaluate(self, **options):
        return sdk_runtime.assess(self.plan, self.data, as_of=DAY, **options)[0]

    def cli(self, *args):
        return subprocess.run([sys.executable, "-B", "mb-audit", "report", "--reviewer", "QA",
                               "--plan", "assets/plan.json", "--input", "assets/input.json",
                               "--out", str(self.out), *args], cwd=ROOT, capture_output=True, timeout=80)

    def test_capabilities(self):
        public = mb_sdk.capabilities(manifest_sha256=self.pin)
        self.assertEqual(public, sdk_runtime.capabilities())
        self.assertEqual(public["api"], mb_sdk.API_VERSION)
        self.assertEqual({p["permission"] for p in public["plugins"]}, sdk_runtime.PERMISSIONS)

    def test_reject_pin(self):
        self.assertRaises(mb_sdk.AuditError, mb_sdk.capabilities, manifest_sha256="0"*64)

    def test_incompatible_client(self):
        with patch.object(mb_sdk, "API_VERSION", 2):
            self.assertRaises(mb_sdk.AuditError, mb_sdk.capabilities)

    def test_public_reference_case(self):
        case = load("assets/engine/decisions.json")[4]
        original = deepcopy(case)
        response = mb_sdk.assess(**case["inputs"], as_of=case["as_of"], preset=case["preset"],
                                 layers=case["layers"], manifest_sha256=self.pin)
        self.assertEqual(response, dict(case["expected"], plugins={}))
        self.assertEqual(original, case)

    def test_invalid_context_is_private(self):
        self.data["project"] = "PRIVATE_PROJECT"
        with self.assertRaises(mb_sdk.AuditError) as caught:
            mb_sdk.assess(self.plan, self.data, as_of=DAY)
        self.assertNotIn("PRIVATE_PROJECT", str(caught.exception))

    def test_request_limit(self):
        with patch.object(mb_sdk.subprocess, "run") as run:
            self.assertRaises(mb_sdk.AuditError, mb_sdk.assess, {}, {"x": "x"*(8*1024*1024)}, as_of=DAY)
            run.assert_not_called()

    def test_nonfinite_rejected(self):
        self.assertRaises(mb_sdk.AuditError, mb_sdk.assess, {}, {"x": float("nan")}, as_of=DAY)

    def test_explicit_date(self):
        for day in ("20261228", "2026-02-29", "today"):
            self.assertRaises(ValueError, sdk_runtime.assess, self.plan, self.data, as_of=day)

    def test_no_mutation(self):
        original = deepcopy((self.plan, self.data))
        result = self.evaluate()
        result["report"]["input"]["rows"].clear()
        self.assertEqual(original, (self.plan, self.data))

    def test_disabled_by_default(self):
        self.assertEqual(self.evaluate()["plugins"], {})

    def test_histograms(self):
        outputs = self.evaluate(plugins=list(sdk_runtime.reviewed()))["plugins"]
        self.assertEqual(outputs["severity-summary"]["counts"], {"High": 1})
        self.assertEqual(outputs["changes-summary"]["counts"], {"NEW": 1})
        self.assertEqual(outputs["status-summary"]["counts"], {"PASS": 1, "MANUAL": 1, "FAIL": 1})

    def test_permission_minimization(self):
        self.data["rows"][0]["evidence"] = "PRIVATE_EVIDENCE"
        output = self.evaluate(plugins=["status-summary"])["plugins"]
        self.assertEqual(set(output), {"status-summary"})
        self.assertNotRegex(json.dumps(output), "PRIVATE|BACKUP|demo|severity")

    def test_no_plugin_override(self):
        original = self.evaluate()
        enabled = self.evaluate(plugins=list(sdk_runtime.reviewed()))
        for field in ("policy", "report", "baseline"):
            self.assertEqual(original[field], enabled[field])

    def test_selection_rejection(self):
        for selection in ("status-summary", ["../data"], ["https://example.invalid"], [None],
                          ["status-summary"]*2, ["external.py"], ["*"]):
            self.assertRaises(ValueError, self.evaluate, plugins=selection)

    def test_unreviewed_registry(self):
        self.out.write_bytes(sdk_runtime.REGISTRY.read_bytes()+b" ")
        with patch.object(sdk_runtime, "REGISTRY", self.out):
            self.assertRaises(ValueError, self.evaluate, plugins=["status-summary"])

    def test_no_permission_escalation(self):
        self.assertRaises(ValueError, sdk_runtime.histogram, "file.read", self.evaluate()["report"])

    def test_cli_sdk_equivalence(self):
        result = self.cli("--as-of", DAY, "--plugin", "changes-summary")
        self.assertEqual(result.returncode, 0, result.stderr)
        sdk = mb_sdk.assess(self.plan, self.data, as_of=DAY, plugins=["changes-summary"])
        for field, name in (("policy", "policy"), ("baseline", "baseline"), ("plugins", "plugins")):
            self.assertEqual(json.loads((self.out/(name+".json")).read_bytes()), sdk[field])
        self.assertEqual(json.loads((self.out/"final.json").read_bytes())["gate"], sdk["report"]["gate"])
        self.assertIn("plugins.json", (self.out/"trail.json").read_text("utf8"))

    def test_unknown_plugin_leaves_no_output(self):
        self.assertEqual(self.cli("--plugin", "unknown").returncode, 3)
        self.assertFalse(self.out.exists())

    def test_ci_rejects_date_override(self):
        self.assertEqual(self.cli("--as-of", DAY, "--ci").returncode, 3)
        self.assertFalse(self.out.exists())

    def test_install_existing(self):
        self.out.mkdir()
        self.assertRaises(FileExistsError, install_portable.install, self.out, self.pin)

    def test_install_pin(self):
        self.assertRaises(ValueError, install_portable.install, self.out, "0"*64)
        self.assertFalse(self.out.exists())

    def test_install_nested(self):
        self.assertRaises(ValueError, install_portable.install, ROOT / "nested-install", self.pin)

    def test_install_preflight_failure(self):
        with patch.object(install_portable.subprocess, "run", side_effect=subprocess.TimeoutExpired("check", 1)):
            self.assertRaises(subprocess.TimeoutExpired, install_portable.install, self.out, self.pin)
        self.assertFalse(list(self.out.parent.iterdir()))
