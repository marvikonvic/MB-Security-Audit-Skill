"""Replay synthetic store assessments independently of a live commerce system."""
from copy import deepcopy
import json
import unittest

from control_quality import guidance
from plan import expand_profiles
from report import ROOT, evaluate, read
from risk import score
from specifications import criterion, edition, inventory, pins

PROFILES = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
SCOPES = json.loads((ROOT / "standards/commerce.json").read_bytes())
# Independently selected applicable control and unrelated control for each scope.
CASES = {
    "M2-ADMIN": ("MAG.03", "EC.01"),
    "M2-CUSTOMERS": ("EC.09", "MAG.05"),
    "M2-CHECKOUT": ("EC.01", "MEX.03"),
    "M2-PAYMENTS": ("EC.06", "EC.01"),
    "M2-API": ("MEX.05", "MAG.02"),
    "M2-STORES": ("MEX.06", "EC.10"),
    "M2-B2B": ("EC.10", "MEX.08"),
    "M2-TRANSFER": ("MEX.08", "MAG.03"),
    "M2-JOBS": ("APP.24", "EC.07"),
    "M2-ERP": ("MEX.08", "MEX.03"),
    "M2-HYVA": ("HYVA.03", "EC.01"),
    "M2-HYVAC": ("HYVA.04", "HYVA.01"),
    "M2-MARKET": ("MARKET.02", "MAG.01"),
    "M2-PRIVACY": ("MEX.07", "EC.06"),
    "M2-CONTINUITY": ("MAG.02", "EC.01"),
}


def fixture(names, target, project="store-a-gateway-1"):
    plan = read("plan", ROOT / "assets/plan.json")
    data = read("input", ROOT / "assets/input.json")
    ids = expand_profiles(names, PROFILES)
    plan.update(project=project, controls=ids, required=[target], criteria=pins(ids), scope="Commerce")
    passed, _, failed = data["rows"]
    rows = [dict(failed if key == target else passed, id=key,
                 evidence=f"{project} release-2 record for {key}") for key in ids]
    data.update(project=project, rows=rows)
    return plan, data


class CommercePrecision(unittest.TestCase):
    def test_all_editions(self):
        cohort = inventory()["P1"]
        self.assertEqual(len(cohort["reviewed"]), 49)
        self.assertFalse(cohort["pending"])
        for key in cohort["reviewed"]:
            old, current = edition(key, "1.0.0"), edition(key)
            self.assertEqual((old["status"], current["version"]), ("provisional", "1.1.0"))
            self.assertNotEqual(criterion(old), criterion(current))
            self.assertIn(current["applicability"].split()[0], {"Provider", "Operator", "Extension"})

    def test_scope_replays(self):
        self.assertEqual(set(CASES), set(SCOPES))
        for name, (target, absent) in CASES.items():
            with self.subTest(scope=name):
                plan, data = fixture([name], target)
                self.assertIn(target, plan["controls"])
                self.assertNotIn(absent, plan["controls"])
                guidance(PROFILES, plan["controls"])
                result, _ = evaluate(plan, data)
                card = score(result, {})
                self.assertEqual(sum(card["severity"].values()), 1)
                self.assertEqual(card["coverage"], 100)
                self.assertEqual(result["gate"], "BLOCK")

    def test_independent_store_and_integration(self):
        plan, data = fixture(["M2-PAYMENTS"], "EC.05")
        for other in ("store-b-gateway-1", "store-a-gateway-2"):
            alternate, fresh = fixture(["M2-PAYMENTS"], "EC.05", other)
            with self.assertRaisesRegex(ValueError, "Scope mismatch"):
                evaluate(alternate, data)
            result, _ = evaluate(alternate, fresh)
            self.assertEqual(result["plan"]["project"], other)
            self.assertEqual(evaluate(plan, data)[0]["plan"]["project"], plan["project"])

    def test_shared_evidence_preserves_distinct_decisions(self):
        plan, data = fixture(["M2-HYVA"], "HYVA.04")
        rows = {r["id"]: r for r in data["rows"]}
        guides = guidance(PROFILES, plan["controls"])
        self.assertIn("HYVA.04", guides["MAG.05"]["shared_evidence"])
        rows["MAG.05"]["evidence"] = rows["HYVA.04"]["evidence"] = "R7 header and component record"
        result, _ = evaluate(plan, data)
        observed = {r["id"]: r["status"] for r in result["input"]["rows"]}
        self.assertEqual((observed["MAG.05"], observed["HYVA.04"]), ("PASS", "FAIL"))

    def test_composite_overlap(self):
        plan, data = fixture(["M2-ALL"], "EC.07")
        more, repeated = fixture(["M2-ALL", *CASES, "EC", "M2-PAYMENTS"], "EC.07")
        self.assertEqual(len(more["controls"]), len(set(plan["controls"])))
        single = score(evaluate(plan, data)[0], {})
        self.assertEqual(single, score(evaluate(more, repeated)[0], {}))
        self.assertEqual(sum(single["severity"].values()), 1)

    def test_required_exclusion(self):
        plan, data = fixture(["M2-CHECKOUT"], "EC.01")
        excluded = deepcopy(data)
        row = next(r for r in excluded["rows"] if r["id"] == "EC.01")
        row.clear()
        row.update(id="EC.01", status="N/A", verification="UNVERIFIED", review="NOT_REVIEWED",
                   evidence="Approved inventory excludes placement")
        result, _ = evaluate(plan, excluded)
        self.assertIn("EC.01", score(result, {})["missing_required"])
