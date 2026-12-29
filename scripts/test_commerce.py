"""Offline package, compatibility and independent Marketplace review tests."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

import mb_audit
from commerce import marketplace, passport_review
from commerce_demo import create
from core.records import digest, read_json, verify
from plan import expand_profiles
from report import ROOT

PROFILES = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
COMMERCE = read_json(ROOT/"standards/commerce.json")


class CommerceProfiles(unittest.TestCase):
    def test_all(self):
        scopes = {}
        ids = expand_profiles(["M2-ALL"], PROFILES, scopes)
        self.assertEqual(set(scopes), set(COMMERCE))
        self.assertEqual(set(ids), {code for scope in scopes.values() for code in scope["controls"]})
        self.assertEqual(15, len(COMMERCE))
        self.assertEqual(177, len(set(ids)))
        self.assertEqual(ids, expand_profiles([*COMMERCE, "MEX", "M2-ALL"], PROFILES))

    def test_unknown(self):
        with self.assertRaises(ValueError):
            expand_profiles(["M2-INVENTED"], PROFILES)


def profile_case(name):
    def test(self):
        selected = expand_profiles([name], PROFILES)
        self.assertTrue(selected and COMMERCE[name]["evidence"])
        self.assertEqual(len(set(selected)), len(selected))
        self.assertEqual(selected, expand_profiles([name, name], PROFILES))
        self.assertTrue(set(selected) <= set(expand_profiles(["M2-ALL"], PROFILES)))
    return test


for key in COMMERCE:
    setattr(CommerceProfiles, "test_" + key.replace("-", "_"), profile_case(key))


class CommerceTest(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)/"demo"
        create(self.folder)
        self.archive = self.folder/"module.zip"
        self.passport = read_json(self.folder/"passport.json")
        self.plan = read_json(self.folder/"plan.json")
        self.data = read_json(self.folder/"input.json")
        self.summary = read_json(self.folder/"summary.json")
        self.exchange = read_json(self.folder/"exchange.json")

    def matrix(self):
        return passport_review(self.passport, self.archive)

    def result(self):
        return marketplace(self.matrix(), self.summary, self.plan, self.data, self.exchange["reviews"])

    def cli(self, command="marketplace-review", reviewer="QA"):
        args = [command, "--reviewer", reviewer, "--out", str(self.folder/"out"),
                "--archive", str(self.archive), "--passport", str(self.folder/"passport.json")]
        if command == "marketplace-review":
            for key in ("exchange", "summary", "plan", "input"):
                args.extend(["--"+key, str(self.folder/(key+".json"))])
        with redirect_stdout(StringIO()) as log:
            mb_audit.run(args)
        anchor = log.getvalue().split()[-1]
        self.assertEqual(anchor, verify(self.folder/"out", anchor))

    def test_passport_cli(self):
        self.cli("extension-passport")
        self.assertEqual("TESTED", read_json(self.folder/"out/extension-passport.json")["compatibility"])

    def test_exchange_cli(self):
        self.cli()
        result = read_json(self.folder/"out/marketplace-review.json")
        self.assertEqual(result["marketplace"], "READY_FOR_MANUAL_APPROVAL")
        self.assertTrue(result["manual_approval_required"])
        self.assertNotIn("Synthetic result", str(result))

    def test_dedup(self):
        result = self.matrix()
        self.assertEqual(1, len(result["evidence"]))
        self.assertEqual(5, len(next(iter(result["evidence"].values()))))

    def test_bad_hash(self):
        self.archive.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.matrix()

    def test_wrong_identity(self):
        for key in ("version", "module", "package"):
            old = self.passport[key]
            self.passport[key] += "2"
            with self.assertRaises(ValueError):
                self.matrix()
            self.passport[key] = old

    def test_archive_collision(self):
        with ZipFile(self.archive, "a") as archive:
            archive.writestr("Composer.json", "{}")
        self.passport["sha256"] = digest(self.archive.read_bytes())
        with self.assertRaises(ValueError):
            self.matrix()

    def test_target_drift(self):
        self.passport["targets"][0]["php"] = "8.4"
        with self.assertRaises(ValueError):
            self.matrix()

    def test_duplicate_test(self):
        self.passport["tests"].append(self.passport["tests"][0])
        with self.assertRaises(ValueError):
            self.matrix()

    def test_missing_and_failed(self):
        self.passport["tests"].pop()
        self.assertEqual("HOLD", self.result()["marketplace"])
        self.passport["tests"][0]["status"] = "FAIL"
        self.assertEqual("BLOCK", self.result()["marketplace"])

    def test_summary_tamper(self):
        (self.folder/"summary.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            self.cli()
        self.assertFalse((self.folder/"out").exists())

    def test_expired_approval(self):
        path = self.folder/"exchange.json"
        path.write_text(path.read_text("utf8").replace("2099-01-01", "2025-01-02"), encoding="utf8")
        with self.assertRaises(ValueError):
            self.cli()

    def test_self_approval(self):
        with self.assertRaises(ValueError):
            self.cli(reviewer="demoowner")

    def test_tool_failure(self):
        self.summary["codes"]["phpcs"] = 1
        self.assertIn("TOOL_REVIEW", self.result()["flags"])
        self.summary["codes"].pop("phpcs")
        with self.assertRaises(ValueError):
            self.result()

    def test_summary_drift(self):
        self.summary["commit"] = "b"*40
        with self.assertRaises(ValueError):
            self.result()

    def test_assets_and_listing(self):
        self.summary["assets"] = None
        self.assertEqual("HOLD", self.result()["marketplace"])
        self.exchange["reviews"]["marketing"]["status"] = "FAIL"
        self.assertEqual("BLOCK", self.result()["marketplace"])

    def test_release_independent(self):
        self.data["release"]["areas"]["rollback"]["status"] = "FAIL"
        result = self.result()
        self.assertEqual("BLOCK", result["release"])
        self.assertEqual("BLOCK", result["marketplace"])

    def test_release_scope(self):
        self.plan["controls"].pop()
        with self.assertRaises(ValueError):
            self.result()

    def test_package_evidence(self):
        self.data["release"]["areas"]["marketplace"]["evidence"] = "another-package"
        result = self.result()
        self.assertEqual("READY_FOR_MANUAL_APPROVAL", result["release"])
        self.assertEqual("HOLD", result["marketplace"])
