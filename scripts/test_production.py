"""Offline production checklist, compatibility and evidence identity."""
import json
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from pathlib import Path

import compliance
import mapping_trace
import plan
from specifications import criterion, edition


PROFILES = {p.stem: p for p in (plan.ROOT / "profiles").glob("*.md")}
EXPECTED = {
    "BUILD.01": ["WEB.11"],
    "BUILD.02": ["CI.06"],
    "BUILD.03": ["WEB.10"],
    "BUILD.04": ["DEP.06"],
    "BUILD.05": ["SEC.03", "APP.07"],
    "BUILD.06": ["APP.07"],
    "BUILD.07": ["WEB.11"],
    "BUILD.08": ["WEB.10"],
    "BUILD.09": ["CI.06"],
    "BUILD.10": ["WEB.11", "WEB.09"],
    "API.01": ["AUTH.01", "APP.23"],
    "API.02": ["AUTH.01"],
    "API.03": ["REST.03"],
    "API.04": ["AUTH.06"],
    "API.05": ["APP.15", "APP.22"],
    "API.06": ["AUTH.03", "REST.04", "GQL.03"],
    "API.07": ["APP.04", "REST.05"],
    "API.08": ["WEB.10"],
    "API.09": ["APP.15"],
    "API.10": ["REST.01", "REST.07"],
}


class ProductionTests(unittest.TestCase):
    def test_individual_checks(self):
        for label, ids in EXPECTED.items():
            with self.subTest(label=label):
                self.assertEqual(plan.expand_profiles([label], PROFILES), ids)

    def test_full_scope(self):
        scope = {}
        selected = plan.expand_profiles(["BUILD", "API"], PROFILES, production=scope)
        self.assertEqual(len(selected), 20)
        self.assertEqual({k: v["controls"] for k, v in scope.items()}, EXPECTED)
        self.assertTrue(set(selected).isdisjoint(scope))

    def test_duplicates_across_groups(self):
        base = plan.expand_profiles(["WEB", "AUTH", "REST"], PROFILES)
        mixed = plan.expand_profiles(["WEB", "AUTH", "REST", "BUILD", "API", "API.02", "BUILD.08"], PROFILES)
        self.assertEqual(mixed, list(dict.fromkeys(base + sum(EXPECTED.values(), []))))

    def test_invalid_selector(self):
        with self.assertRaisesRegex(ValueError, "Unknown profile"):
            plan.expand_profiles(["BUILD.11"], PROFILES)

    def test_empty_or_duplicate_control(self):
        for ids in [[], ["WEB.10", "WEB.10"], ["WEB"]]:
            checks = plan.production_checks()
            checks["BUILD.03"]["include"] = ids
            with patch("plan.json.loads", return_value=checks), self.assertRaises(ValueError):
                plan.production_checks()

    def test_incomplete_catalog(self):
        checks = plan.production_checks()
        del checks["API.02"]
        with patch("plan.json.loads", return_value=checks), self.assertRaises(ValueError):
            plan.production_checks()

    def test_unresolved_control(self):
        checks = plan.production_checks()
        checks["BUILD.09"]["include"] = ["CI.99"]
        with patch("plan.production_checks", return_value=checks), self.assertRaises(ValueError):
            plan.expand_profiles(["BUILD"], PROFILES)

    def test_register(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "draft"
            plan.main(["--project", "sample", "--env", "prod", "--revision", "r1", "--scope", "artifact",
                       "--out", str(out), "--guidance", "--profiles", "API.02", "API.01", "API.02"])
            def read(name):
                return json.loads((out / (name + ".json")).read_text("utf8"))
            self.assertEqual(list(read("production-scope")["checks"]), ["API.02", "API.01"])
            self.assertEqual(read("plan")["controls"], ["AUTH.01", "APP.23"])
            self.assertEqual(list(read("control-guidance")), ["AUTH.01", "APP.23"])
            self.assertEqual(len(read("input")["rows"]), 2)

    def test_criteria_changed(self):
        for code in set(sum(EXPECTED.values(), [])):
            old, new = edition(code, "1.1.0"), edition(code)
            self.assertEqual(new["version"], "1.2.0")
            self.assertNotEqual(criterion(old), criterion(new))
            self.assertTrue(new["pass_criteria"].startswith(old["pass_criteria"].rstrip(".")))

    def test_public_exceptions(self):
        rule = edition("AUTH.01")["pass_criteria"]
        for word in ("by default", "justification", "independent review", "method", "version", "owner"):
            self.assertIn(word, rule)

    def test_private_maps_and_licenses(self):
        self.assertIn("private error tracker", edition("WEB.11")["false_positive_conditions"])
        self.assertIn("inline data maps", edition("WEB.11")["pass_criteria"])
        self.assertIn("license and copyright", edition("CI.06")["pass_criteria"])

    def test_previous_mapping(self):
        previous, review = mapping_trace.load("3.1.5", compliance.unique_fields)
        self.assertEqual(previous, compliance.registry())
        historical = dict(standard="ALL", mapping_version=review["version"], controls=[], required=[])
        trace = compliance.assess(historical, {}, {})["trace"]
        self.assertEqual(trace["review_sha256"], mapping_trace.PREVIOUS_REVIEW)
        self.assertEqual(trace["controls"]["AUTH.01"]["version"], "1.1.0")
        self.assertNotEqual(trace["controls"]["AUTH.01"]["criterion_sha256"], criterion(edition("AUTH.01")))
