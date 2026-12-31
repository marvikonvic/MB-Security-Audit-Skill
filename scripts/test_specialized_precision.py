"""Synthetic checks for specialized profile editions and their decision boundaries."""
from collections import Counter
from copy import deepcopy
import unittest

from control_quality import guidance
from evidence_trust import fingerprint
from plan import expand_profiles
from precision import binding
from procedures import procedure
from report import ROOT, evaluate, read
from specifications import criterion, edition, inventory, pins


PROFILES = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
CODES = """ADOBE AI AMQP APACHE CF CPANEL DR EDGE ELASTIC EMAIL ERP FPM GHA GLCI GQL HOOK
HTTPD HYVAC K8S KV LAMINAS MARIA MFA MYSQL NGINX NGPOL OIDC OSIDX OVH PAY QUEUE REDIS
REST RET S3 SAAS SEARCH SUPPLY VARNISH VCL""".split()
P4 = inventory()["P4"]["reviewed"]
NEW = [key for key in P4 if key != "MFA.01"]


def fixture(keys):
    plan = read("plan", ROOT / "assets/plan.json")
    data = read("input", ROOT / "assets/input.json")
    plan.update(scope="Synthetic P4", controls=keys, required=[], criteria=pins(keys))
    rows = [dict(data["rows"][0], id=k, evidence=f"R2 approved comparison record for {k}") for k in keys]
    data.update(rows=rows)
    return plan, data


class SpecializedPrecision(unittest.TestCase):
    def test_profile_inventory(self):
        sizes = dict.fromkeys(CODES, 7)
        sizes.update(EMAIL=10, CF=4, APACHE=2, NGINX=2, QUEUE=2, REDIS=2, SEARCH=2, VARNISH=2)
        self.assertEqual(Counter(k.split(".")[0] for k in P4), sizes)
        self.assertCountEqual(expand_profiles(CODES, PROFILES), P4)
        self.assertEqual(len(NEW), 249)

    def test_archived_editions(self):
        old = {k: edition(k, "1.0.0") for k in P4}
        # Original P4 entries in the 3.1.3 release, including the initial MFA.01 entry.
        self.assertEqual(fingerprint(old), "beca2445e6404948480b9ca7b4c1dbe2fc504de084addb2ef1720047ffcb7e53")
        self.assertEqual(fingerprint(edition("MFA.01", "1.1.0")),
                         "9a50476a14f511141bdd6b30979bebf67731add6191887873d5ec48c43957efb")

    def test_new_binding_for_every_control(self):
        guides = guidance(PROFILES, NEW)
        for key, row in guides.items():
            with self.subTest(key=key):
                self.assertEqual(edition(key, "1.1.0")["status"], "reviewed")
                expected = "1.2.0" if key in {"REST.01", "REST.03", "REST.04", "REST.05", "REST.07", "GQL.03"} else "1.1.0"
                old = edition(key, "1.0.0")
                self.assertEqual((row["version"], row["status"]), (expected, "reviewed"))
                self.assertNotEqual(row["PASS"], old["pass_criteria"])
                self.assertNotEqual(row["required_evidence"], old["required_evidence"])
                current = binding({"id": key})["criterion_sha256"]
                self.assertEqual(current, criterion(row))
                self.assertNotIn(current, {old["legacy_binding"], criterion(old)})

    def test_all_profiles_keep_failure_and_retest_separate(self):
        for code in CODES:
            with self.subTest(profile=code):
                keys = [k for k in NEW if k.startswith(code + ".")]
                plan, data = fixture(keys)
                key = keys[0]
                row = edition(key)
                failure = read("input", ROOT / "assets/input.json")["rows"][-1]
                data["rows"][0] = dict(failure, id=key, evidence=row["fail_criteria"],
                                       title=row["objective"], fix=row["remediation"], retest=row["retest"])
                report, base = evaluate(plan, data)
                self.assertEqual(report["gate"], "BLOCK")
                retest, fresh = fixture([key])
                retest.update(mode="RETEST", base_ref=plan["revision"], revision="release-3", required=[key])
                fresh.update(revision="release-3")
                fresh["rows"][0]["evidence"] = f"R3 correction record for {key}"
                with self.assertRaisesRegex(ValueError, "RETEST needs new evidence"):
                    evaluate(retest, fresh, base)
                fresh["rows"][0]["retest_evidence"] = f"R3 verified comparison after correction of {key}"
                result, _ = evaluate(retest, fresh, base)
                self.assertEqual(result["changes"][key], "FIXED")

    def test_mixed_edition_reassessment(self):
        plan, data = fixture(["MFA.01", "MFA.02"])
        _, base = evaluate(dict(plan, revision="release-1"), dict(data, revision="release-1"))
        base["criteria"]["MFA.02"] = dict(version="1.0.0", sha256=criterion(edition("MFA.02", "1.0.0")))
        before = deepcopy(base)
        details = {}
        evaluate(dict(plan, base_ref="release-1"), data, base, details=details)
        self.assertEqual(set(details["reassessment"]), {"MFA.02"})
        self.assertEqual(base, before)

    def test_shared_infrastructure_and_commerce_obligations(self):
        combined = expand_profiles(["INFRA-ALL", "M2-ALL", *CODES], PROFILES)
        self.assertEqual(len(combined), len(set(combined)))
        self.assertTrue(set(P4) <= set(combined))
        self.assertEqual(combined.count("HOOK.03"), 1)
        self.assertEqual(combined.count("VCL.03"), 1)

    def test_specialized_boundaries(self):
        for key, term in (("AI.06", "exact proposed action"), ("EMAIL.10", "reimport"),
                          ("GHA.01", "self-review"), ("K8S.04", "cutoff"), ("PAY.05", "expired"),
                          ("SAAS.06", "unrelated tenant"), ("RET.04", "previously deleted"),
                          ("S3.06", "failover"), ("SUPPLY.06", "staging candidate")):
            with self.subTest(control=key):
                self.assertIn(term, procedure("QUICK", "detailed", ids=[key]))
                self.assertNotIn(term, edition(key, "1.0.0")["retest"])
