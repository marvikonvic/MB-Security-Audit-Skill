from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from reliability import CATALOG, group_issues, migrate, redact, select_profiles
from report import ROOT, evaluate, read, validate, write_reports
from resume import resume
from self_test import check_catalog, check_docs, check_schemas


class ReliabilityTests(unittest.TestCase):
    def setUp(self):
        self.plan = read("plan",ROOT/"assets/plan.json")
        self.data = read("input",ROOT/"assets/input.json")
        self.data["run_date"] = date.today().isoformat()
        self.row = self.data["rows"][0]
        self.plan["catalog"] = CATALOG
        self.profiles = {p.stem for p in (ROOT/"profiles").glob("*.md")}
        self.base = dict(version=1,project="demo",env="staging",revision="prev",
                         records=[dict(id="BACKUP.03",state="OPEN",severity="Medium",revision="prev")])
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dest = Path(self.tmp.name)/"result"

    def assess(self):
        return evaluate(self.plan,self.data)

    def test_sensitive_fields(self):
        for key in ("apiKey", "session_id", "phpSESSID", "oauthToken", "connection_string",
                    "user_id", "username", "password", "credentials", "email", "phone", "private_key"):
            with self.subTest(key=key):
                self.assertEqual(redact({key: ["PRIVATE_CANARY"]})[key], "[REDACTED]")

    def test_sensitive_text(self):
        for value in (r"C:\Users\PRIVATE_CANARY\report", "/Users/PRIVATE_CANARY/data",
                      "/home/PRIVATE_CANARY/report", "PRIVATE_CANARY@example.test",
                      "postgresql://account:PRIVATE_CANARY@database",
                      "Server=host;UID=PRIVATE_CANARY;PWD=PRIVATE_CANARY",
                      "-----BEGIN PRIVATE KEY-----\nPRIVATE_CANARY\n-----END PRIVATE KEY-----",
                      "Basic PRIVATE_CANARY", "Bearer PRIVATE_CANARY", "session_id=PRIVATE_CANARY",
                      "userId: PRIVATE_CANARY", "oauth_token=PRIVATE_CANARY", "api-key=PRIVATE_CANARY"):
            self.assertNotIn("PRIVATE_CANARY", redact(value))

    def test_contact_numbers(self):
        for number in ("+381 64 123 4567", "(555) 123-4567", "064/123-4567", "+14155550123"):
            self.assertEqual(redact(number), "[REDACTED]")

    def test_network_scope(self):
        for address in ("192.168.1.12", "10.20.30.40", "172.31.1.4", "::1", "fd01::12",
                        "fe80::2", "foo.svc.cluster.local", "host.internal", "localhost"):
            self.assertEqual(redact(address), address)
            self.assertEqual(redact(address, "client"), "[REDACTED]")
            self.assertEqual(redact(address, "strict"), "[REDACTED]")

    def test_public_references(self):
        value = ["2026-12-28", "3.1.10", "APP.29", "172.32.1.3", "https://example.org", "a1"*32]
        self.assertEqual(redact(value, "strict"), value)

    def test_collision_rejected(self):
        self.assertRaises(ValueError, redact, {"one@example.org": 1, "two@example.org": 2})

    def test_invalid_level_rejected(self):
        self.assertRaises(ValueError, redact, {}, "none")

    def test_private_outputs_and_dashboard(self):
        result, baseline = self.assess()
        result["input"]["limits"] = "Only staging checked. PRIVATE_CANARY@example.test 10.10.23.42"
        write_reports(self.dest, result, baseline, {}, redaction="strict",
                      organization="PRIVATE_CANARY@example.test", language="sr-Latn")
        for path in self.dest.iterdir():
            self.assertNotRegex(path.read_text("utf8"), r"PRIVATE_CANARY|10\.10\.23\.42")
        clean = read("report", self.dest/"final.json")
        self.assertIn("Only staging checked.", clean["input"]["limits"])
        for key in ("coverage", "gate", "decisions", "completion"):
            self.assertEqual(clean[key], result[key])
        self.assertIn("PRIVATE_CANARY", result["input"]["limits"])

    def age(self,days):
        self.plan["max_age_days"] = {"BACKUP.01":30}
        self.row["observed_on"] = str(date.today()-timedelta(days=days))

    def interrupted(self):
        self.data["stop"] = "INTERRUPTED"
        return self.assess()[0]

    def test_magento_module(self):
        selected = select_profiles({"platform":"magento2-extension"},self.profiles)
        self.assertIn("MEX",selected)
        self.assertNotIn("MAG",selected)

    def test_magento_store(self):
        selected = select_profiles({"platform":"magento2","deployed":True},self.profiles)
        self.assertTrue({"WEB","MAG","MEX","EC"} <= set(selected))

    def test_wp_plugin(self):
        selected = select_profiles({"platform":"wordpress-plugin"},self.profiles)
        self.assertIn("WPL",selected)
        self.assertNotIn("WP",selected)

    def test_woo(self):
        self.assertIn("EC",select_profiles({"platform":"woocommerce"},self.profiles))

    def test_laravel(self):
        self.assertIn("LAR",select_profiles({"platform":"laravel"},self.profiles))

    def test_service_once(self):
        selected = select_profiles({"platform":"php","services":["DB","DB"]},self.profiles)
        self.assertEqual(selected.count("DB"),1)

    def test_invalid_service(self):
        with self.assertRaises(ValueError):
            select_profiles({"platform":"php","services":["missing"]},self.profiles)

    def test_invalid_platform(self):
        with self.assertRaises(ValueError):
            select_profiles({"platform":"unknown"},self.profiles)

    def test_wrong_metadata_type(self):
        with self.assertRaises(ValueError):
            select_profiles({"platform":"php","deployed":"false"},self.profiles)

    def test_age_boundary(self):
        self.age(30)
        self.assertEqual(self.assess()[0]["coverage"]["evaluated"],2)

    def test_age_expired(self):
        self.age(31)
        with self.assertRaises(ValueError):
            self.assess()

    def test_age_future(self):
        self.age(-1)
        with self.assertRaises(ValueError):
            self.assess()

    def test_age_missing(self):
        self.plan["max_age_days"] = {"BACKUP.01":1}
        with self.assertRaises(ValueError):
            self.assess()

    def test_age_missing_manual(self):
        self.plan["max_age_days"] = {"BACKUP.01":1}
        self.row.update(status="MANUAL",verification="UNVERIFIED")
        self.assertEqual(self.assess()[0]["gate"],"BLOCK")

    def test_age_outside_plan(self):
        self.plan["max_age_days"] = {"OTHER":10}
        with self.assertRaises(ValueError):
            self.assess()

    def test_deployment_match(self):
        self.plan["expected_commit"]="a"*40
        self.data["deployed_commit"]="A"*40
        self.assertEqual(self.assess()[0]["completion"],"PARTIAL")

    def test_deployment_mismatch(self):
        self.plan["expected_commit"]="a"*40
        self.data["deployed_commit"]="b"*40
        with self.assertRaises(ValueError):
            self.assess()

    def test_deployment_missing(self):
        self.plan["expected_commit"]="a"*40
        with self.assertRaises(ValueError):
            self.assess()

    def test_short_hash(self):
        self.plan["expected_commit"]="ab12345"
        with self.assertRaises(ValueError):
            self.assess()

    def test_group(self):
        row=self.data["rows"][-1]
        result=group_issues([dict(row,issue_ref="same"),dict(row,id="OTHER",issue_ref="same")],{})
        self.assertEqual(result[0]["controls"],["BACKUP.03","OTHER"])
        self.assertEqual(len(result),1)

    def test_separate_decisions(self):
        row=dict(self.data["rows"][-1],issue_ref="same")
        self.assertEqual(len(group_issues([row,dict(row,id="OTHER")],{"OTHER":"ACCEPTED"})),2)

    def test_no_implicit_group(self):
        row=self.data["rows"][-1]
        self.assertEqual(len(group_issues([row,dict(row,id="OTHER")],{})),2)

    def test_migration(self):
        migrated=migrate(self.base)
        validate("baseline",migrated)
        self.assertEqual(migrated["version"],2)
        self.assertNotIn("history",self.base["records"][0])

    def test_history(self):
        self.plan["base_ref"]="prev"
        result,snapshot=evaluate(self.plan,self.data,self.base)
        self.assertEqual(result["changes"]["BACKUP.03"],"WORSENED")
        self.assertEqual([e["severity"] for e in snapshot["records"][0]["history"]],["Medium","High"])

    def test_history_mismatch(self):
        migrated=migrate(self.base)
        migrated["records"][0]["state"]="FIXED"
        with self.assertRaises(ValueError):
            migrate(migrated)

    def test_unknown_catalog(self):
        migrated=migrate(self.base)
        migrated["catalog"]="new"
        with self.assertRaises(ValueError):
            migrate(migrated)

    def test_resume(self):
        self.assertEqual(resume(self.plan,self.interrupted(),self.dest),1)
        self.assertEqual(read("input",self.dest/"input.json")["stop"],"INTERRUPTED")
        self.assertEqual(json.loads((self.dest/"pending.json").read_text("utf8")),["BACKUP.02"])

    def test_resume_changed_plan(self):
        with self.assertRaises(ValueError):
            resume(dict(self.plan,scope="different"),self.interrupted(),self.dest)

    def test_resume_completed(self):
        with self.assertRaises(ValueError):
            resume(self.plan,self.assess()[0],self.dest)

    def test_resume_existing_dir(self):
        self.dest.mkdir()
        with self.assertRaises(FileExistsError):
            resume(self.plan,self.interrupted(),self.dest)

    def test_mask_headers(self):
        self.assertNotIn("exampleXYZ",redact("Authorization: Bearer exampleXYZ"))

    def test_mask_cookie(self):
        self.assertNotIn("demoXYZ",redact("Cookie: foo=demoXYZ"))

    def test_mask_email(self):
        self.assertNotIn("@",redact("test@example.invalid"))

    def test_mask_key(self):
        self.assertNotIn("demoXYZ",redact("api_key=demoXYZ"))

    def test_output_redaction(self):
        self.data["rows"][-1]["title"]="password=syntheticXYZ"
        self.data["tools"]="demo@example.invalid"
        write_reports(self.dest,*self.assess(),{})
        for path in self.dest.iterdir():
            body=path.read_text("utf8")
            self.assertNotIn("syntheticXYZ",body)
            self.assertNotIn("demo@example.invalid",body)

    def test_catalog(self):
        self.assertIn("BACKUP.03",check_catalog(ROOT))

    def test_documentation(self):
        check_docs(ROOT)

    def test_schemas(self):
        check_schemas(ROOT)
