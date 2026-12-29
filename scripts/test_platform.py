"""Synthetic platform contracts, integration boundaries and rollback tests."""
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import yaml
import mb_audit
from adapters.shared import RESOURCES, review
from catalog import SPECIALIZED, load_controls
from compliance import KEYS, LEGACY, prepare, registry
from core.policy import decide, effective, load_policy
from core.records import compare, convert, digest, read_json, restore, save, seal, upgrade, verify
from adapters.drafts import DESTINATIONS, approval, deliver, draft
from reliability import select_profiles
from report import ROOT, evaluate, read

ASSETS = ROOT/"assets"
PRESETS = read_json(ROOT/"policies/presets.json")
MODULES = "core adapters profiles policies standards evidence risk reporting dashboard integrations localization schemas templates scripts tests docs licenses".split()
ENDPOINTS = dict(github="https://api.github.com/repos/test/demo/issues",
                 gitlab="https://gitlab.com/api/v4/projects/1/issues",
                 jira="https://example.atlassian.net/rest/api/3/issue",
                 slack="https://hooks.slack.com/services/example",
                 teams="https://example.environment.api.powerplatform.com/powerautomate/automations/direct/workflows/fixture")


class PlatformTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.out = self.root/"run"
        self.plan = read("plan", ASSETS/"plan.json")
        self.data = read("input", ASSETS/"input.json")
        self.result, self.base = evaluate(self.plan, self.data)
        self.shared = read_json(ASSETS/"shared-vps.json")

    def cli(self, *args, status=0):
        stream = StringIO()
        with redirect_stdout(stream):
            self.assertEqual(mb_audit.run(list(map(str, args))), status)
        return stream.getvalue().strip().split()[-1]

    def test_precedence(self):
        layer = dict(version="2.0.1", policy=dict(minimum_coverage=70))
        project = dict(layer, project="demo", policy=dict(minimum_score=83))
        env = dict(project, environment="staging", policy=dict(minimum_score=84))
        result = effective(self.plan, "development", dict(environment=env, company=layer, project=project))
        self.assertEqual(result["values"]["minimum_score"], 84)
        self.assertEqual(result["values"]["minimum_coverage"], 70)
        self.assertEqual(result["sources"]["minimum_score"], "environment@2.0.1")

    def test_wrong_scope(self):
        self.assertRaises(ValueError, effective, self.plan, "default",
                          dict(environment=read_json(ROOT/"policies/example-commerce.json")))

    def test_policy_duplicate(self):
        self.assertRaises(ValueError, load_policy, b"version: 2.0.0\nversion: 1.0.0")

    def test_yaml_alias(self):
        self.assertRaises(ValueError, load_policy, b"version: &version 1.0.0\nproject: *version")

    def test_unknown_policy(self):
        self.assertRaises(ValueError, load_policy, b"version: 2.0.0\npolicy:\n  max_hig: 1")

    def test_policy_age_missing(self):
        decision = decide(self.result, effective(self.plan, "staging", {}))
        self.assertFalse(next(c["passed"] for c in decision["checks"] if c["rule"] == "max_age_days"))

    def test_policy_commit_missing(self):
        decision = decide(self.result, effective(self.plan, "staging", {}))
        self.assertFalse(next(c["passed"] for c in decision["checks"] if c["rule"] == "require_commit_match"))

    def test_release_hold(self):
        result, _ = evaluate(read("plan", ASSETS/"release-plan.json"), read("input", ASSETS/"release-input.json"))
        decision = decide(result, effective(result["plan"], "default", {}))
        self.assertEqual((decision["assessment"], decision["policy_gate"]), ("ALLOW", "REVIEW"))

    def test_ci_policy(self):
        anchor = self.cli("report", "--plan", ASSETS/"plan.json", "--input", ASSETS/"input.json",
                          "--reviewer", "QA", "--ci", "--out", self.out, status=1)
        self.assertEqual(verify(self.out, anchor), anchor)
        self.assertEqual(read_json(self.out/"policy.json")["policy_gate"], "BLOCK")
        self.assertEqual({p.suffix for p in (self.out/"distribution").iterdir()}, {".md", ".html", ".json"})

    def test_legacy_compliance(self):
        self.plan.update(mode="COMPLIANCE", standard="NIST")
        prepare(self.plan, self.data["rows"], [])
        self.plan["mapping_version"] = "1.3.0"
        self.assertEqual(evaluate(self.plan, self.data)[0]["compliance"]["version"], "1.3.0")
        self.plan["standard"] = ",".join(LEGACY)
        prepare(self.plan, self.data["rows"], [])
        self.plan.update(mapping_version="1.3.0", standard="ALL")
        self.assertEqual(len(evaluate(self.plan, self.data)[0]["compliance"]["frameworks"]), 9)

    def test_changed_report(self):
        save(self.root/"report.json", self.result)
        anchor = seal(self.root, "QA", "report", {})
        (self.root/"report.json").write_text("{}")
        self.assertRaises(ValueError, verify, self.root, anchor)

    def test_changed_trail(self):
        anchor = seal(self.root, "QA", "report", {})
        path = self.root/"trail.json"
        path.write_text(path.read_text().replace("QA", "Other"))
        self.assertRaises(ValueError, verify, self.root, anchor)

    def test_wrong_anchor(self):
        seal(self.root, "QA", "report", {})
        self.assertRaises(ValueError, verify, self.root, "0"*64)

    def test_export_trail(self):
        self.out.mkdir()
        anchor = seal(self.out, "QA", "report", {})
        target = self.root/"copy.json"
        verify(self.out, anchor, target)
        self.assertEqual(read_json(target), read_json(self.out/"trail.json"))

    def test_record(self):
        self.out.mkdir()
        anchor = seal(self.out, "QA", "report", {})
        dest = self.root/"event"
        next_id = self.cli("record", "--reviewer", "Owner", "--action", "release-approved", "--subject",
                           "release-2", "--reference", "CAB-2", "--folder", self.out, "--anchor", anchor, "--out", dest)
        verify(dest, next_id)
        self.assertEqual(read_json(dest/"trail.json")[0]["event"]["inputs"]["prior"], anchor)
        self.assertEqual(read_json(dest/"trail.json")[1]["reviewer"], "Owner")

    def test_dry_run(self):
        source = self.root/"legacy.json"
        save(source, self.result)
        data = source.read_bytes()
        self.assertEqual(convert(source), ("report", digest(data)))
        self.assertEqual(list(self.root.iterdir()), [source])
        self.assertEqual(data, source.read_bytes())

    def test_baseline_rollback(self):
        source = self.root/"legacy.json"
        self.base["catalog"] = "1.2"
        save(source, self.base)
        kind, anchor = convert(source, self.out, "QA")
        self.assertEqual(kind, "baseline")
        current = read("baseline", self.out/"baseline.json")
        self.assertEqual(current["records"], self.base["records"])
        self.assertEqual(current["catalog"], "2.0")
        restored = self.root/"rolled-back.json"
        restore(self.out, anchor, restored)
        self.assertEqual(restored.read_bytes(), source.read_bytes())
        self.assertRaises(FileExistsError, restore, self.out, anchor, source)

    def test_report_migration(self):
        source = self.root/"old.json"
        save(source, self.result)
        kind, anchor = convert(source, self.out, "QA")
        self.assertEqual(kind, "report")
        self.assertEqual(read("report", self.out/"report.json")["input"], self.result["input"])
        (self.out/"original.json").write_bytes(b"{}")
        self.assertRaises(ValueError, restore, self.out, anchor, self.root/"copy")

    def test_unknown_control(self):
        self.base["records"][0]["id"] = "FAKE.01"
        self.assertRaises(ValueError, upgrade, json.dumps(self.base).encode())

    def test_comparison(self):
        after = deepcopy(self.result)
        after["input"]["rows"].pop()
        self.assertEqual(compare(self.result, after)[0]["after"], "OUT_OF_SCOPE")

    def test_cross_scope(self):
        other = deepcopy(self.result)
        other["plan"]["project"] = "different"
        self.assertRaises(ValueError, compare, self.result, other)

    def test_dependency_drift(self):
        self.assertEqual(review(self.shared)["dependencies"][0]["status"], "DRIFT")

    def test_shared_missing(self):
        del self.shared["applications"][0]["administrator"]
        self.assertEqual(review(self.shared)["issues"][0]["status"], "MISSING")

    def test_draft_only(self):
        with patch("adapters.drafts.HTTPSConnection") as connection:
            self.cli("draft", "--provider", "github", "--source", ASSETS/"portfolio/Atlas/sample-1.json",
                     "--reviewer", "QA", "--out", self.out)
            connection.assert_not_called()

    def test_destination_rejected(self):
        self.assertRaises(ValueError, approval, "github", "https://example.org/repos/a/b/issues", {})

    def test_confirmation_required(self):
        with patch("adapters.drafts.HTTPSConnection") as connection:
            self.assertRaises(ValueError, deliver, "slack", ENDPOINTS["slack"], {}, "")
            connection.assert_not_called()

    def test_wrong_mode(self):
        self.assertRaises(ValueError, self.cli, "release-review", "--reviewer", "QA", "--plan",
                          ASSETS/"plan.json", "--input", ASSETS/"input.json", "--out", self.out)


def profile_test(code):
    def test(self):
        base, extra = SPECIALIZED[code]
        available = {p.stem for p in (ROOT/"profiles").glob("*.md")}
        selected = select_profiles({"platform": code}, available)
        self.assertTrue({base, extra} <= set(selected))
        ids = list(load_controls(ROOT/"profiles"/(extra+".md")))
        self.assertEqual(ids, [f"{extra}.{n:02}" for n in range(1, 8)])
        self.plan.update(controls=ids, required=[ids[0]], catalog="2.0")
        self.data["rows"] = [dict(self.data["rows"][0], id=key, evidence="Reviewed "+key) for key in ids]
        self.assertEqual(evaluate(self.plan, self.data)[0]["gate"], "ALLOW")
    return test


def framework_test(key):
    def test(self):
        self.plan.update(mode="COMPLIANCE", standard=key)
        prepare(self.plan, self.data["rows"], [])
        matrix = evaluate(self.plan, self.data)[0]["compliance"]
        section = matrix["frameworks"][key]
        self.assertEqual(section["edition"], registry()[key]["edition"])
        self.assertTrue(any(item["missing"] for item in section["items"]))
        self.assertEqual(len(section["items"]), 3)
    return test


def provider_test(key):
    def test(self):
        payload = draft(key, self.result, "DEMO")
        self.assertIn("BACKUP.03", str(payload))
        self.assertNotIn(self.data["rows"][-1]["evidence"], str(payload))
        url = ENDPOINTS[key]
        token = approval(key, url, payload)
        with patch("adapters.drafts.HTTPSConnection") as connection, patch.dict("os.environ", MB_AUTHORIZATION="fixture"):
            self.assertRaises(ValueError, deliver, key, url, {}, token)
            connection.assert_not_called()
            connection.return_value.getresponse.return_value.status = 201
            self.assertEqual(deliver(key, url, payload, token), 201)
            connection.return_value.request.assert_called_once()
    return test


def module_test(name):
    def test(self):
        record = read_json(ROOT/name/"contract.json")
        self.assertEqual((name, 1, "2.7.0"), (record["module"], record["interface"], record["release"]))
        self.assertTrue((ROOT/record["entry"]).is_file())
        self.assertIn("2.0", record["compatible"])
    return test


def preset_test(name):
    def test(self):
        rules = effective(self.plan, name, {})
        self.assertEqual(rules["values"]["minimum_score"], PRESETS[name]["policy"]["minimum_score"])
        self.assertEqual(decide(self.result, rules)["policy_gate"], "BLOCK")
    return test


def resource_test(field):
    def test(self):
        self.shared["applications"][1][field] = self.shared["applications"][0][field].upper()
        self.assertIn(field, [issue["field"] for issue in review(self.shared)["issues"]])
    return test


def pipeline_test(name):
    def test(self):
        source = (ROOT/"integrations"/name).read_text()
        if name.endswith("yml"):
            self.assertIsInstance(yaml.safe_load(source), dict)
        self.assertIn("--company", source)
        self.assertIn("--ci", source)
        self.assertIn("MB_REVIEWER", source)
    return test


for factory, keys in [(profile_test, list(SPECIALIZED)[-20:]), (framework_test, set(KEYS)-set(LEGACY)),
                      (provider_test, DESTINATIONS), (module_test, MODULES), (preset_test, PRESETS),
                      (resource_test, RESOURCES), (pipeline_test, ("github.yml", "gitlab.yml", "bitbucket.yml", "azure.yml", "Jenkinsfile"))]:
    for key in keys:
        setattr(PlatformTests, "test_"+factory.__name__+"_"+key.replace(".", "_"), factory(key))
