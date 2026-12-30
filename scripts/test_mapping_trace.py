"""Synthetic crosswalk integrity, history and scope checks."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

import compliance
from mapping_trace import compare, load, reconcile, REVISION, snapshot
from report import ROOT, evaluate, read, validate, write_reports
from specifications import pins


class MappingTraceTests(unittest.TestCase):
    def setUp(self):
        self.book, self.review = load(REVISION, compliance.unique_fields)
        self.plan = read("plan", ROOT / "assets/plan.json")
        self.data = read("input", ROOT / "assets/input.json")
        self.plan.update(mode="COMPLIANCE", standard="ALL")
        self.first = self.book["ASVS"]["items"][0]

    def matrix(self, standard="ALL", extra=()):
        self.plan["standard"] = standard
        compliance.prepare(self.plan, self.data["rows"], list(extra))
        return evaluate(self.plan, self.data)[0]["compliance"]

    def test_full_inventory(self):
        matrix = self.matrix()
        trace = matrix["trace"]
        scopes = trace["scopes"]
        self.assertEqual(len(scopes), 36)
        refs = [links for s in scopes.values() for links in s["references"].values()]
        self.assertEqual(len(refs), 238)
        self.assertEqual(sum(map(len, refs)), 546)
        self.assertEqual(len(trace["controls"]), 313)
        self.assertEqual(list(trace["gaps"].values()).count("NO_MAPPING"), 9)
        self.assertEqual(sum(link["role"] == "CONTEXT" for r in refs for link in r.values()), 12)
        for key, control in trace["controls"].items():
            self.assertEqual(control["criterion_sha256"], pins([key])[key]["sha256"])
            self.assertTrue(control["required_proof"] and control["applicability"])

    def test_missing_mapping(self):
        self.first["controls"].clear()
        self.assertRaisesRegex(ValueError, "Missing or duplicate link", reconcile, self.book, self.review)

    def test_duplicate_mapping_and_reference(self):
        self.first["controls"].append("APP.01")
        self.assertRaisesRegex(ValueError, "duplicate link", reconcile, self.book, self.review)
        self.book["ASVS"]["items"].append(self.first)
        self.assertRaisesRegex(ValueError, "duplicate reference", reconcile, self.book, self.review)
        self.assertRaises(ValueError, self.matrix, "ASVS", ["ASVS:extra", "ASVS:extra"])

    def test_obsolete_control(self):
        self.review["controls"]["APP.01"]["version"] = "1.0.0"
        self.assertRaisesRegex(ValueError, "Obsolete mapping", reconcile, self.book, self.review)

    def test_contradictory_review(self):
        ref = self.review["frameworks"]["ASVS"]["references"]["V1.2.4"]
        ref["links"]["APP.01"]["role"] = "CONTEXT"
        self.assertRaisesRegex(ValueError, "released edition", reconcile, self.book, self.review)
        self.book["ASVS"]["edition"] = "different"
        self.assertRaisesRegex(ValueError, "Conflicting scope", reconcile, self.book, self.review)

    def test_duplicate_json_field(self):
        with self.assertRaisesRegex(ValueError, "Duplicate mapping field"):
            json.loads('{"role":"CONTEXT","role":"SUPPORTING"}', object_pairs_hook=compliance.unique_fields)

    def test_no_gate_inference(self):
        self.plan.update(controls=["GHA.07"], required=[])
        self.data["rows"] = [dict(self.data["rows"][0], id="GHA.07")]
        matrix = self.matrix("SSDF", ["SSDF:owner"])
        self.assertEqual(evaluate(self.plan, self.data)[0]["gate"], "ALLOW")
        self.assertEqual(matrix["trace"]["gaps"]["SSDF:PS.2"], "CONTEXT_ONLY")
        self.assertEqual(matrix["trace"]["gaps"]["SSDF:owner"], "NO_MAPPING")
        self.assertNotIn("EVIDENCED", matrix["frameworks"]["SSDF"]["counts"])
        self.assertIn("cannot establish compliance", matrix["notice"])

    def test_partial_plan_and_uncovered(self):
        trace = self.matrix("NIST")["trace"]
        self.assertEqual(trace["gaps"]["NIST:PR.AT-01"], "NO_MAPPING")
        self.assertEqual(trace["gaps"]["NIST:PR.DS-11"], "FINDING")
        self.assertEqual(trace["gaps"]["NIST:PR.AA-03"], "OUTSIDE_PLAN")
        self.assertEqual(self.matrix("GDPR")["trace"]["gaps"]["GDPR:32(1)(c)"], "PARTIAL_SCOPE")

    def test_history_unchanged(self):
        self.matrix()
        self.plan["mapping_version"] = "2.5.0"
        result, base = evaluate(self.plan, self.data)
        old = result["compliance"]
        self.assertNotIn("trace", old)
        self.assertEqual(old["frameworks"]["ASVS"]["items"][0]["topic"], "Parametri upita")
        before = deepcopy(base)
        self.plan.update(mapping_version=REVISION, base_ref=self.plan["revision"], revision="next")
        self.data["revision"] = "next"
        current, _ = evaluate(self.plan, self.data, base)
        trace = current["compliance"]["trace"]
        self.assertEqual(trace["comparison"]["state"], "CHANGED")
        self.assertEqual(current["changes"]["BACKUP.03"], "EXISTING")
        self.assertIn("SSDF:PS.2", trace["comparison"]["changes"])
        self.assertNotIn("ASVS:V1.2.4", trace["comparison"]["changes"])
        self.assertEqual(before, base)

    def test_project_change_only(self):
        self.matrix("NIST")
        _, base = evaluate(self.plan, self.data)
        self.plan.update(base_ref=self.plan["revision"], revision="next")
        self.data["revision"] = "next"
        self.data["rows"][-1].update(status="PASS", retest_evidence="R3 isolated drill")
        result, _ = evaluate(self.plan, self.data, base)
        self.assertEqual(result["compliance"]["trace"]["comparison"]["state"], "UNCHANGED")
        self.assertEqual(result["changes"]["BACKUP.03"], "FIXED")

    def test_distinguish_source_and_selection(self):
        old = snapshot(self.matrix("NIST,SSDF"))
        current = deepcopy(old)
        current["sources"]["NIST"]["edition"] = "next"
        del current["sources"]["SSDF"]
        self.assertEqual(compare(old, current)["changes"],
                         {"NIST": "SOURCE_EDITION_CHANGED", "SSDF": "SELECTION_REMOVED"})
        self.assertEqual(compare(None, current)["state"], "NO_MAPPING_BASELINE")

    def test_output_roundtrip(self):
        self.matrix("PCI")
        result, base = evaluate(self.plan, self.data)
        with TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            write_reports(out, result, base, {})
            matrix = read("compliance", out / "compliance.json")
            self.assertEqual(matrix["trace"], read("report", out / "final.json")["compliance"]["trace"])
            self.assertIn("PCI:8.4.2 · NO_MAPPING", (out / "COMPLIANCE.md").read_text("utf8"))
            del matrix["trace"]
            self.assertRaises(ValueError, validate, "compliance", matrix)
