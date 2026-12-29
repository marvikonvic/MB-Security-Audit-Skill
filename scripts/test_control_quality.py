"""Control review and score compatibility with the 3.0.3 release."""
from datetime import date
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import control_quality as quality
from catalog import load_rows
from evidence import import_bundle
from plan import expand_profiles, main
from reliability import group_issues
from report import ROOT
from risk import score


PROFILES = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
IDS = [key for p in PROFILES.values() for key in load_rows(p)]


def assessment(pair, state="FAIL"):
    rows = [dict(id=pair[0], status="PASS"),
            dict(id=pair[1], status=state, severity="Medium", confidence="High")]
    return dict(plan=dict(controls=pair), input=dict(rows=rows, stop="NONE"),
                coverage=dict(percent=50 if state == "MANUAL" else 100))


class QualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guides = quality.guidance(PROFILES, IDS)

    def test_complete(self):
        self.assertEqual((61, 455), (len(PROFILES), len(self.guides)))
        for key, row in self.guides.items():
            self.assertEqual(key, row["canonical_control"])
            self.assertFalse(row["deprecated"] or row["supersedes"])
            self.assertEqual(set(row["related_controls"]), set(row["shared_evidence"]))
            for target in row["related_controls"]:
                self.assertIn(key, self.guides[target]["related_controls"])

    def test_missing_fields(self):
        for field in self.guides["APP.29"]:
            row = self.guides["APP.29"].copy()
            del row[field]
            with self.subTest(field=field), self.assertRaises(ValueError):
                quality.validate_guides({"APP.29": row})

    def test_vague(self):
        row = dict(self.guides["APP.29"], PASS="Sensitive data has the required protection at rest")
        with self.assertRaises(ValueError):
            quality.validate_guides({"APP.29": row})

    def test_storage_boundaries(self):
        row = self.guides["APP.29"]
        for term in ("snapshot", "backup", "export", "encryption at rest", "key use"):
            self.assertIn(term, row["PASS"])

    def test_unknown_link(self):
        with patch.object(quality, "LINKS", [("DEP.08 BAD.01", "Test report")]):
            with self.assertRaises(ValueError):
                quality.guidance(PROFILES, ["DEP.08"])

    def test_replacement_validation(self):
        for edges in ({"A": ["A"]}, {"A": ["B"], "B": ["A"]},
                      {"A": ["B"], "C": ["B"]}, {"A": ["D"]}):
            with self.subTest(edges=edges), self.assertRaises(ValueError):
                quality.replacements(edges, {"A", "B", "C"})

    def test_replacement_chain(self):
        edges = {"DEP.08": ["DEP.07"], "DEP.07": ["DEP.06"]}
        with patch.object(quality, "SUPERSEDES", edges):
            old = quality.guidance(PROFILES, ["DEP.06"])["DEP.06"]
            self.assertTrue(old["deprecated"])
            self.assertEqual("DEP.08", old["canonical_control"])
            with self.assertRaises(ValueError):
                score(assessment(["DEP.06", "DEP.08"]), {})

    def test_overlapping_profiles(self):
        ids = expand_profiles(["AUTH", "MFA", "AUTH"], PROFILES)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({"MFA.01", "AUTH.15"} <= set(ids))

    def test_duplicate_weight(self):
        with self.assertRaises(ValueError):
            score(assessment(["CI.07", "CI.07"]), {})

    def test_duplicate_findings(self):
        row = dict(id="DEP.08", status="FAIL", issue_ref="D1")
        with self.assertRaises(ValueError):
            group_issues([row, row], {})
        other = dict(row, id="CI.07")
        groups = group_issues([row, other], {})
        self.assertEqual([["DEP.08", "CI.07"]], [g["controls"] for g in groups])
        self.assertEqual(2, len(group_issues([row, other], {"DEP.08": "ACCEPTED"})))

    def test_score_parity(self):
        # Values measured with the same inputs against the packaged v3.0.3 scorer.
        for left, right, fail, warn in (("DEP.08", "CI.07", 80, 90),
                                        ("AUTH.15", "MFA.01", 75, 87.5),
                                        ("APP.29", "BACKUP.02", 87.5, 93.75)):
            for state, expected in (("FAIL", fail), ("WARN", warn), ("MANUAL", 100), ("N/A", 100)):
                result = score(assessment([left, right], state), {})
                self.assertEqual(expected, result["value"])
                self.assertEqual(state == "MANUAL", result["status"] == "INCOMPLETE")

    def test_shared_artifact(self):
        root = ROOT / "assets/evidence"
        scope = json.loads((root / "demo-plan.json").read_bytes())
        bundle = json.loads((root / "import.json").read_bytes())
        scope.update(controls=["DEP.08", "CI.07"], required=[])
        bundle["artifacts"] = [dict(bundle["artifacts"][0], controls=scope["controls"])]
        records = import_bundle(bundle, root, scope, None, date(2026, 1, 1))["records"]
        self.assertEqual([scope["controls"]], [r["controls"] for r in records])
        self.assertNotIn("status", records[0])

    def test_scoped_guidance(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "out"
            main(["--project", "demo", "--env", "test", "--revision", "r1", "--scope", "demo",
                  "--profiles", "DEP", "--guidance", "--out", str(dest)])
            guide = json.loads((dest / "control-guidance.json").read_bytes())
            self.assertEqual(list(guide), json.loads((dest / "plan.json").read_bytes())["controls"])
            self.assertIn("CI.07", guide["DEP.08"]["related_controls"])
            self.assertNotIn("CI.07", guide)
