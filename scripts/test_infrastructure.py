"""Synthetic inventory drift, SBOM, VEX and lifecycle evidence."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

import mb_audit
from core.records import digest, read_json, verify
from infrastructure import assess
from plan import expand_profiles
from report import ROOT

DATA = ROOT/"assets/infrastructure"
ANCHOR = "c6bef68fa4f6df0dd946fef16c09b73b7b79ffc6a5946c63ec732f0707f54491"
BASE = {p.stem: p for p in (ROOT/"profiles").glob("*.md")}
CLOUD = read_json(ROOT/"standards/infrastructure.json")


class InfrastructureProfiles(unittest.TestCase):
    def test_mixed_plan(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            out = Path(tmp)/"plan"
            mb_audit.run(["plan", "--reviewer", "QA", "--project", "demo", "--revision", "r2",
                          "--env", "test", "--scope", "mixed", "--out", str(out),
                          "--profiles", "INFRA-ALL", "M2-ALL", "INFRA-AWS", "S3"])
            scopes = read_json(out/"infrastructure-scope.json")["profiles"]
            self.assertEqual(20, len(scopes))
            self.assertEqual(15, len(read_json(out/"commerce-scope.json")["profiles"]))
            self.assertEqual(99, len({key for scope in scopes.values() for key in scope["controls"]}))
            controls = read_json(out/"plan.json")["controls"]
            self.assertEqual(len(controls), len(set(controls)))


def profile_case(name):
    def test(self):
        scope = {}
        ids = expand_profiles([name, name], BASE, infrastructure=scope)
        self.assertTrue(ids and scope[name]["evidence"])
        self.assertEqual(ids, scope[name]["controls"])
        self.assertEqual(3, len(set(scope[name]["settings"])))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertIn(name, read_json(ROOT/"schemas/inventory.schema.json")
                      ["properties"]["resources"]["items"]["properties"]["profile"]["enum"])
    return test


for key in CLOUD:
    setattr(InfrastructureProfiles, "test_" + key.replace("-", "_"), profile_case(key))


class InfrastructureReview(unittest.TestCase):
    def setUp(self):
        self.approval = read_json(DATA/"approval.json")
        self.files = {k: read_json(DATA/(k+".json")) for k in self.approval["files"]}
        self.current = self.files["current"]
        self.row = self.current["resources"][0]
        self.component = self.current["components"][0]
        self.statement = self.files["vex"]["statements"][0]
        self.support = self.files["support"]["records"][0]

    def review(self):
        return assess(self.approval, self.files)

    def test_fields_only(self):
        result = self.review()
        self.assertEqual(["log_policy"], result["drift"]["changes"][0]["fields"])
        self.assertNotIn(self.row["settings"]["log_policy"], str(result))

    def test_added_removed(self):
        self.row["id"] = "service-02"
        changes = self.review()["drift"]["changes"]
        self.assertEqual(["REMOVED", "ADDED"], [r["kind"] for r in changes])

    def test_partial_scope(self):
        self.approval["profiles"].append("INFRA-TLS")
        self.row["settings"].pop("service_users")
        drift = self.review()["drift"]
        self.assertEqual(["INFRA-TLS"], drift["missing_profiles"])
        self.assertEqual(["service_users"], drift["gaps"][0]["missing"])

    def test_bad_scope(self):
        self.current["env"] = "other"
        with self.assertRaises(ValueError):
            self.review()

    def test_duplicate_resource(self):
        self.current["resources"].append(self.row)
        with self.assertRaises(ValueError):
            self.review()

    def test_provenance(self):
        for field in ("builder", "artifact_sha256", "sbom_sha256", "commit"):
            files = deepcopy(self.files)
            files["provenance"][field] = "b" * len(files["provenance"][field])
            with self.assertRaises(ValueError):
                assess(self.approval, files)

    def test_invalid_window(self):
        self.approval["expires"] = self.approval["as_of"]
        with self.assertRaises(ValueError):
            self.review()

    def test_spdx(self):
        for version in ("SPDX-2.2", "SPDX-2.3"):
            ref = dict(referenceType="purl", referenceLocator=self.component["product"])
            package = dict(name="demo", versionInfo="1.0", externalRefs=[ref])
            self.files["sbom"] = dict(spdxVersion=version, packages=[package])
            self.assertEqual(1, self.review()["sbom"]["matched"])

    def test_nested_duplicates(self):
        item = self.files["sbom"]["components"][0]
        item["components"] = [dict(item)]
        self.assertEqual(1, self.review()["sbom"]["duplicates"])

    def test_conflicting_product(self):
        self.files["sbom"]["components"][0]["purl"] = "pkg:generic/other@1.0"
        sbom = self.review()["sbom"]
        self.assertEqual((1, [self.component["product"]]), (sbom["unexpected"], sbom["missing"]))

    def test_missing_identity(self):
        self.files["sbom"]["components"][0].pop("purl")
        self.assertIn("SBOM_REVIEW", self.review()["reasons"])

    def test_unsupported_edition(self):
        self.files["sbom"]["specVersion"] = "9.0"
        with self.assertRaises(ValueError):
            self.review()

    def test_eol_thresholds(self):
        for end, state in [("2026-12-27", "EOL"), ("2027-01-26", "ENDING_SOON"),
                           ("2027-01-27", "SUPPORTED"), (None, "UNKNOWN")]:
            self.support["eol"] = end
            self.assertEqual(state, self.review()["lifecycle"][0]["status"])

    def test_stale_or_missing_support(self):
        self.support["refresh"] = self.approval["as_of"]
        self.assertTrue(self.review()["lifecycle"][0]["stale"])
        self.files["support"]["records"] = []
        self.assertEqual("UNKNOWN", self.review()["lifecycle"][0]["status"])

    def test_vex_requires_reason(self):
        for state in ("affected", "not_affected"):
            self.statement["status"] = state
            with self.assertRaises(ValueError):
                self.review()

    def test_vex_conflict(self):
        self.files["vex"]["statements"].append(dict(self.statement, status="fixed"))
        with self.assertRaises(ValueError):
            self.review()

    def test_vex_scope(self):
        self.statement["products"][0]["@id"] = "pkg:generic/demo@2.0"
        with self.assertRaises(ValueError):
            self.review()

    def test_no_flags(self):
        self.files["baseline"]["resources"] = deepcopy(self.current["resources"])
        self.support["eol"] = "2028-01-01"
        self.statement.update(status="not_affected", impact_statement="Synthetic rationale")
        self.assertEqual("NO_FLAGS", self.review()["status"])
        self.files["vex"]["statements"] = []
        self.assertIn("VEX_REVIEW", self.review()["reasons"])

    def test_pinned_bundle(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as log:
            bundle = Path(tmp)/"demo"
            shutil.copytree(DATA, bundle)
            out = Path(tmp)/"out"
            args = ["infrastructure-review", "--reviewer", "QA", "--bundle", str(bundle/"approval.json"),
                    "--anchor", ANCHOR, "--out", str(out)]
            self.assertEqual(ANCHOR, digest((bundle/"approval.json").read_bytes()))
            self.assertEqual(1, mb_audit.run(args + ["--ci"]))
            verify(out, log.getvalue().split()[-1])
            result = read_json(out/"infrastructure.json")
            if datetime.now(timezone.utc).date().isoformat() != result["as_of"]:
                self.assertIn("NOT_CURRENT_UTC_DAY", result["reasons"])
            args[-1] = str(Path(tmp)/"second")
            for i, value in [(2, "demoowner"), (6, "0"*64)]:
                changed = args.copy()
                changed[i] = value
                with self.assertRaises(ValueError):
                    mb_audit.run(changed)
            (bundle/"current.json").write_bytes(b"{}")
            with self.assertRaises(ValueError):
                mb_audit.run(args)
            self.assertFalse(Path(args[-1]).exists())
