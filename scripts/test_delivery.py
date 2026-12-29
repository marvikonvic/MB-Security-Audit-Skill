"""Regression coverage for the local-only delivery boundary. No real provider calls."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import mb_audit
from adapters import drafts
from core.records import digest, encoded, verify
from report import ROOT

SOURCE = ROOT / "assets/portfolio/Atlas/sample-1.json"
PROVIDERS = ("github", "gitlab", "jira", "slack", "teams")


class DraftBoundary(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.source = json.loads(SOURCE.read_bytes())
        for target in ("http.client.HTTPSConnection", "http.client.HTTPConnection",
                       "socket.create_connection", "socket.getaddrinfo", "socket.socket.connect"):
            mock = patch(target, side_effect=AssertionError("Unexpected transport"))
            transport = mock.start()
            self.addCleanup(mock.stop)
            self.addCleanup(transport.assert_not_called)

    def run_cli(self, *args, status=0):
        output = StringIO()
        with redirect_stderr(output), redirect_stdout(output):
            self.assertEqual(mb_audit.run(list(map(str, args))), status)
        return output.getvalue()

    def args(self, provider):
        return ["draft", "--provider", provider, "--reviewer", "QA", "--source", SOURCE,
                *(["--jira-key", "DEMO"] if provider == "jira" else [])]

    def test_all_providers_offline(self):
        self.assertEqual(set(drafts.DESTINATIONS), set(PROVIDERS))
        for provider in PROVIDERS:
            output = self.folder / provider
            text = self.run_cli(*self.args(provider), "--out", output)
            payload = json.loads((output / "draft.json").read_bytes())
            self.assertEqual(payload, drafts.draft(provider, self.source, "DEMO"))
            self.assertNotIn("BACKUP.03", text)
            anchor = text.split()[-1]
            self.assertEqual(verify(output, anchor), anchor)

    def test_preview_no_artifacts(self):
        for provider in PROVIDERS:
            with patch.object(mb_audit, "save") as save, patch.object(mb_audit, "seal") as seal:
                result = self.run_cli(*self.args(provider), "--preview")
                self.assertEqual(result.strip(), f"Local preview {provider} BLOCK 1 open")
                save.assert_not_called()
                seal.assert_not_called()

    def test_disabled_send_before_source(self):
        with patch.object(mb_audit, "local_file") as read:
            for provider in PROVIDERS:
                for extra in ([], ["--approve", "PRIVATE"], ["--approve=PRIVATE"]):
                    text = self.run_cli("send", "--source", "PRIVATE", "--provider", provider, *extra, status=3)
                    self.assertIn("disabled", text)
                    self.assertNotIn("PRIVATE", text)
            read.assert_not_called()

    def test_environment_cannot_enable_delivery(self):
        with patch.dict("os.environ", MB_ENDPOINT="https://example.invalid/PRIVATE",
                        MB_AUTHORIZATION="PRIVATE"):
            self.assertNotIn("PRIVATE", self.run_cli("send", status=3))
            self.run_cli(*self.args("github"), "--out", self.folder / "safe")
        for path in self.folder.rglob("*.json"):
            self.assertNotIn("PRIVATE", path.read_text("utf8"))

    def test_legacy_digest_only_identifies_content(self):
        url = "https://api.github.com/repos/example/demo/issues"
        payload = drafts.draft("github", self.source)
        token = drafts.destination_digest("github", url, payload)
        self.assertEqual(token, digest(encoded(["github", url, payload])))
        self.assertEqual(drafts.approval("github", url, payload), token)
        for destination, body in ((url, payload), (url.replace("demo", "other"), payload), (url, {})):
            current = drafts.destination_digest("github", destination, body)
            if body != payload or destination != url:
                self.assertNotEqual(current, token)
            for supplied in (None, token, current):
                with self.assertRaisesRegex(ValueError, "disabled"):
                    drafts.deliver("github", destination, body, supplied)

    def test_no_draft_approval_option(self):
        for args in (["--approve", ""], ["--approve=PRIVATE"], ["--approve", "PRIVATE"]):
            text = self.run_cli(*self.args("github"), "--out", self.folder / "bad", *args, status=3)
            self.assertNotIn("PRIVATE", text)
        self.assertFalse(list(self.folder.iterdir()))

    def test_output_is_required_and_exclusive(self):
        for args in ([], ["--out", self.folder / "bad", "--preview"]):
            with self.assertRaises(SystemExit) as caught:
                self.run_cli(*self.args("teams"), *args)
            self.assertEqual(caught.exception.code, 2)
        self.assertFalse(list(self.folder.iterdir()))

    def test_draft_rejects_remote_paths(self):
        with patch.object(mb_audit, "local_file") as read:
            for path in ("https://example.invalid/x", "//example.invalid/path", r"\\server\share"):
                with self.assertRaises(ValueError):
                    self.run_cli(*self.args("teams"), "--out", path)
                with self.assertRaises(ValueError):
                    self.run_cli("draft", "--preview", "--source", path, "--provider", "slack", "--reviewer", "QA")
            read.assert_not_called()

    def test_existing_draft_unchanged(self):
        output = self.folder / "existing"
        self.run_cli(*self.args("github"), "--out", output)
        original = (output / "draft.json").read_bytes()
        with self.assertRaises(FileExistsError):
            self.run_cli(*self.args("teams"), "--out", output)
        self.assertEqual(original, (output / "draft.json").read_bytes())

    def test_tampering_breaks_trail(self):
        output = self.folder / "export"
        anchor = self.run_cli(*self.args("slack"), "--out", output).split()[-1]
        (output / "draft.json").write_bytes(b"{}")
        self.assertRaises(ValueError, verify, output, anchor)

    def test_send_process_exit(self):
        result = subprocess.run([sys.executable, "-B", "mb-audit", "send", "--approve", "PRIVATE"],
                                cwd=ROOT, capture_output=True, timeout=60)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"disabled", result.stderr)
        self.assertNotIn(b"PRIVATE", result.stderr)

    def test_pipeline_templates(self):
        files = [ROOT / "ci/github-actions.yml", *(ROOT / "integrations").glob("*.yml"),
                 ROOT / "integrations/Jenkinsfile"]
        self.assertEqual(len(files), 6)
        for path in files:
            text = path.read_text("utf8")
            self.assertNotRegex(text, r"(?i)MB_ENDPOINT|MB_AUTHORIZATION|--approve|\b(send|curl|wget)\b")
            self.assertIn("--ci", text)
