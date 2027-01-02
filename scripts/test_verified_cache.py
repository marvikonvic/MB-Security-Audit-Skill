"""Offline context reuse with fresh decisions and separately pinned permissions."""
from contextlib import redirect_stdout
from datetime import date, timedelta
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import mb_audit
import guided
import verified_cache as cache
from core.records import digest, verify
from report import ROOT, read
from test_regression import sample


def load(path):
    return json.loads(path.read_bytes())


def write(path, value):
    path.write_text(json.dumps(value), "utf8")
    return digest(path.read_bytes())


def grant(inputs):
    return dict(inputs=inputs, client="Atlas", reviewer="QA", permission="review-context",
                revoked=False, issued=str(date.today()), expires=str(date.today() + timedelta(days=1)),
                epoch="v1", previous=None, dependencies={})


class AuthorizationTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.inputs = {"plan": "a" * 64, "input": "b" * 64}
        self.args = SimpleNamespace(cache_client="Atlas", reviewer="QA", cache_grant=Path(tmp.name)/"grant",
                                    resume_cache=None)
        self.grant = grant(self.inputs)

    def authorize(self, **changes):
        self.args.grant_sha256 = write(self.args.cache_grant, dict(self.grant, **changes))
        return cache.authorize(self.args, self.inputs)

    def test_granted(self):
        self.assertEqual(self.authorize(), self.grant)

    def test_revoked(self):
        with self.assertRaises(ValueError):
            self.authorize(revoked=True)

    def test_permission(self):
        with self.assertRaises(ValueError):
            self.authorize(permission="view")

    def test_wrong_reviewer(self):
        with self.assertRaises(ValueError):
            self.authorize(reviewer="Other")

    def test_wrong_client(self):
        with self.assertRaises(ValueError):
            self.authorize(client="Boreal")

    def test_expiry(self):
        with self.assertRaises(ValueError):
            self.authorize(expires=str(date.today()))

    def test_current_grant(self):
        with self.assertRaises(ValueError):
            self.authorize(issued=str(date.today() - timedelta(days=1)))

    def test_unbound_input(self):
        with self.assertRaises(ValueError):
            self.authorize(inputs={"plan": self.inputs["plan"]})

    def test_stale_pin(self):
        self.authorize()
        write(self.args.cache_grant, dict(self.grant, epoch="v2"))
        with self.assertRaises(ValueError):
            cache.authorize(self.args, self.inputs)

    def test_unpinned_cache(self):
        self.args.resume_cache = "unapproved"
        with self.assertRaises(ValueError):
            self.authorize()

    def test_extra_fields(self):
        with self.assertRaises(ValueError):
            self.authorize(override=True)


class IncrementalTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan, self.data, _, _ = sample("plain")
        self.ids = set(self.plan["controls"])
        self.inputs = {"plan": "a" * 64, "input": "b" * 64}
        self.grant = grant(self.inputs)
        self.response = dict(policy={"effective": {"version": "p1"}})
        self.path = self.root / "cache.json"

    def key(self):
        return cache.scope_key(self.grant, self.plan, self.data, self.response, {"today": "2026-12-31"})

    def test_scope(self):
        original = self.key()
        for key in ("env", "project", "scope", "revision", "mode", "catalog"):
            with patch.dict(self.plan, {key: "other"}):
                self.assertNotEqual(original, self.key(), key)

    def test_client_boundary(self):
        original = self.key()
        for key in ("client", "epoch", "reviewer", "expires"):
            with patch.dict(self.grant, {key: "other"}):
                self.assertNotEqual(original, self.key(), key)

    def test_skill_version(self):
        original = self.key()
        with patch.object(cache, "VERSION", "other"):
            self.assertNotEqual(original, self.key())

    def test_engine_version(self):
        original = self.key()
        with patch.object(cache, "installed_engine", return_value={"version": "other"}):
            self.assertNotEqual(original, self.key())

    def test_criteria(self):
        original = self.key()
        with patch.object(cache, "pins", return_value={}):
            self.assertNotEqual(original, self.key())

    def test_policy(self):
        original = self.key()
        self.response["policy"]["effective"]["version"] = "p2"
        self.assertNotEqual(original, self.key())

    def test_approval_changes(self):
        original = self.key()
        for key in ("approval_request", "baseline", "exceptions", "company"):
            with patch.dict(self.inputs, {key: "c" * 64}):
                self.assertNotEqual(original, self.key(), key)

    def test_graph(self):
        graph = cache.dependencies(self.ids, {"BACKUP.02": ["BACKUP.01"], "BACKUP.03": ["BACKUP.02"],
                                              "BACKUP.01": ["BACKUP.03"]})
        self.assertEqual(cache.affected({"BACKUP.01"}, graph), self.ids)

    def test_catalog_links(self):
        graph = cache.dependencies({"DEP.08", "CI.07"}, {})
        self.assertEqual(cache.affected({"CI.07"}, graph), {"DEP.08", "CI.07"})

    def test_unknown_dependencies(self):
        for graph in ({"X": []}, {"BACKUP.01": ["X"]}):
            with self.assertRaises(ValueError):
                cache.dependencies(self.ids, graph)

    def test_malformed(self):
        for content in (b"[]", b"{}", b"{", b"\xff", b'{"scope":"A","scope":"B"}'):
            self.path.write_bytes(content)
            self.assertEqual(cache.previous_entries(self.path, digest(content), "A", self.ids), {})

    def test_missing_cache(self):
        self.assertEqual(cache.previous_entries(self.path, "a" * 64, "A", self.ids), {})

    def test_foreign_cache(self):
        pin = write(self.path, dict(format=1, scope=self.key(), entries=dict.fromkeys(self.ids, {})))
        self.grant["client"] = "Boreal"
        self.assertEqual(cache.previous_entries(self.path, pin, self.key(), self.ids), {})

    def test_tampered(self):
        self.path.write_bytes(b"{}")
        with patch.object(cache, "decode", side_effect=AssertionError):
            self.assertEqual(cache.previous_entries(self.path, "a" * 64, "A", self.ids), {})

    def run_cli(self, name, prior=None, client="Atlas", changes=None, pin=None):
        plan = self.root / "plan.json"
        data = self.root / "input.json"
        inputs = {"plan": write(plan, self.plan), "input": write(data, self.data)}
        grant_file = self.root / "grant.json"
        current = grant(inputs)
        current.update(client=client, dependencies=self.grant["dependencies"])
        args = ["report", "--reviewer", "QA", "--plan", plan, "--input", data, "--ci"]
        if prior:
            current["previous"] = pin or digest(prior.read_bytes())
            args.extend(["--resume-cache", prior])
        current.update(changes or {})
        out = self.root / name
        args.extend(["--out", out, "--cache-client", client, "--cache-grant", grant_file,
                     "--grant-sha256", write(grant_file, current)])
        with redirect_stdout(StringIO()) as stream:
            code = mb_audit.run(list(map(str, args)))
        self.anchors = getattr(self, "anchors", {})
        self.anchors[out] = stream.getvalue().split("TRAIL ")[-1].strip()
        verify(out, self.anchors[out])
        return code, out, load(out / "incremental-context.json")

    def test_cold_and_resumed(self):
        self.data = read("input", ROOT / "assets/input.json")
        cold, before, full = self.run_cli("fresh")
        resumed, after, delta = self.run_cli("resumed", before / "context-cache.json")
        self.assertEqual((cold, resumed), (1, 1))
        self.assertEqual((len(full["items"]), delta["mode"], delta["reused"]), (3, "incremental", 1))
        self.assertEqual([item["id"] for item in delta["items"]], ["BACKUP.02", "BACKUP.03"])
        for name in ("final", "policy", "coverage", "summary", "baseline"):
            self.assertEqual((before / (name+".json")).read_bytes(), (after / (name+".json")).read_bytes())

    def test_changed_input(self):
        self.grant["dependencies"] = {"BACKUP.02": ["BACKUP.01"]}
        _, first, _ = self.run_cli("first")
        self.data["rows"][0]["evidence"] = "DISTINCT_PRIVATE_STRING"
        code, folder, view = self.run_cli("changed", first / "context-cache.json")
        self.assertEqual(code, 0)
        self.assertEqual(view["changed"], ["BACKUP.01"])
        self.assertEqual(view["dependent"], ["BACKUP.02"])
        self.assertEqual(view["reused"], 1)
        for name in ("incremental-context", "context-cache"):
            self.assertNotIn("DISTINCT_PRIVATE_STRING", (folder / (name+".json")).read_text("utf8"))

    def test_resume_distinct_clients_in_same_root(self):
        _, old, _ = self.run_cli("old")
        _, new, _ = self.run_cli("new", client="Boreal")
        self.assertNotIn("Boreal", (new / "trail.json").read_text("utf8"))
        with redirect_stdout(StringIO()) as output, self.assertRaisesRegex(guided.WorkflowError, "client bindings"):
            guided.run(SimpleNamespace(command="resume", review=old, current=new,
                                       anchor=self.anchors[old], current_anchor=self.anchors[new]))
        self.assertFalse(output.getvalue())

    def test_resume_same_client(self):
        _, old, _ = self.run_cli("old")
        _, new, _ = self.run_cli("new")
        with redirect_stdout(StringIO()) as output:
            guided.run(SimpleNamespace(command="resume", review=old, current=new,
                                       anchor=self.anchors[old], current_anchor=self.anchors[new]))
        self.assertEqual(json.loads(output.getvalue())["changed"], [])

    def test_cross_client_fallback(self):
        _, first, _ = self.run_cli("first")
        _, _, view = self.run_cli("other", first / "context-cache.json", client="Boreal")
        self.assertEqual((view["mode"], view["reused"]), ("fresh", 0))
        self.assertNotIn("Atlas", str(view))

    def test_modified_cache_fallback(self):
        _, first, _ = self.run_cli("first")
        cached = first / "context-cache.json"
        pin = digest(cached.read_bytes())
        cached.write_bytes(b"changed")
        _, _, view = self.run_cli("again", cached, pin=pin)
        self.assertEqual((view["mode"], view["reused"]), ("fresh", 0))

    def test_revocation_no_output(self):
        _, first, _ = self.run_cli("first")
        with self.assertRaisesRegex(ValueError, "access denied"):
            self.run_cli("denied", first / "context-cache.json", changes={"revoked": True})
        self.assertFalse((self.root / "denied").exists())

    def test_no_stale_pass(self):
        _, first, _ = self.run_cli("first")
        self.data["rows"][0].update(status="MANUAL", verification="UNVERIFIED")
        code, _, delta = self.run_cli("missing", first / "context-cache.json")
        self.assertEqual((code, delta["summary"]["gate"]), (1, "BLOCK"))
        self.assertIn("BACKUP.01", delta["changed"])

    def test_revoked_during_read(self):
        _, first, _ = self.run_cli("first")
        original = cache.previous_entries

        def revoke(*args):
            entries = original(*args)
            path = self.root / "grant.json"
            write(path, dict(load(path), revoked=True))
            return entries

        with patch.object(cache, "previous_entries", side_effect=revoke):
            with self.assertRaisesRegex(ValueError, "Unverified context grant"):
                self.run_cli("race", first / "context-cache.json")
        self.assertFalse((self.root / "race").exists())

    def test_reordered_unchanged(self):
        _, first, _ = self.run_cli("first")
        self.data["rows"].reverse()
        code, _, view = self.run_cli("again", first / "context-cache.json")
        self.assertEqual((code, view["items"], view["reused"]), (0, [], 3))

    def test_changed_epoch(self):
        _, first, _ = self.run_cli("first")
        _, _, view = self.run_cli("again", first / "context-cache.json", changes={"epoch": "v2"})
        self.assertEqual((view["mode"], view["reused"]), ("fresh", 0))

    def test_unexpected_cached_fields(self):
        _, first, _ = self.run_cli("first")
        path = first / "context-cache.json"
        old = load(path)
        old["entries"]["BACKUP.01"]["item"]["internal"] = "NOT_FOR_EXPORT"
        write(path, old)
        _, folder, view = self.run_cli("again", path)
        self.assertEqual(view["mode"], "fresh")
        self.assertNotIn("NOT_FOR_EXPORT", (folder / "context-cache.json").read_text("utf8"))

    def test_expired_evidence_cannot_resume(self):
        _, first, _ = self.run_cli("first")
        self.plan["max_age_days"] = {"BACKUP.01": 1}
        self.data["rows"][0]["observed_on"] = str(date.today() - timedelta(days=5))
        with self.assertRaises(ValueError):
            self.run_cli("old", first / "context-cache.json")
        self.assertFalse((self.root / "old").exists())

    def test_unsupported_cache_format(self):
        pin = write(self.path, dict(format=2, scope=self.key(), entries={}))
        self.assertEqual(cache.previous_entries(self.path, pin, self.key(), self.ids), {})
