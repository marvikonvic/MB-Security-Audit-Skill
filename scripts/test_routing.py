"""Check the two routing tables against the installed CLI and the English and Serbian examples."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import re
import shlex
import unittest
from unittest.mock import patch

import readiness
import evidence
import integrations
import mb_audit
import plan
import portfolio
import report
import risk

ROOT = readiness.ROOT
SKILL = (ROOT / "SKILL.md").read_text("utf8")
EXAMPLES = ("README.md", "README-sr.md")
SCRIPTS = {m.__name__: m for m in (evidence, integrations, plan, portfolio, report, risk)}


def table(section):
    body = (ROOT / "references/routes.md").read_text("utf8").split("## " + section + "\n", 1)[1].split("\n## ", 1)[0]
    return [[cell.strip() for cell in line.strip("|").split("|")]
            for line in body.splitlines() if line.startswith("|")][2:]


def examples(name):
    for line in (ROOT / name).read_text("utf8").splitlines():
        if line.startswith(("python mb-audit ", "python scripts/")):
            yield shlex.split(line)[1:]


def parse_example(script, args):
    # Stop at parsing, before a script can read an input or create an output.
    class Parsed(Exception):
        pass

    parse = argparse.ArgumentParser.parse_args

    def capture(parser, *unused, **kwargs):
        parse(parser, args)
        raise Parsed

    with patch.object(argparse.ArgumentParser, "parse_args", capture):
        try:
            script.main()
        except Parsed:
            return
    raise AssertionError("Missing argument parser")


class RoutingTests(unittest.TestCase):
    def test_mode_inventory(self):
        modes = [row[0] for row in table("Modes")]
        guide = (ROOT / "references/workflows.md").read_text("utf8")
        self.assertCountEqual(modes, re.findall(r"^\| ([A-Z_]+) \|", guide, re.M))
        self.assertEqual(len(set(modes)), 20)
        self.assertEqual(len(modes), 20)

    def test_mode_entries(self):
        plans = json.loads((ROOT / "schemas/plan.schema.json").read_bytes())["properties"]["mode"]["enum"]
        routes = {mode: "plan → report" for mode in plans}
        routes.update(COMPLIANCE="plan → compliance", RELEASE_REVIEW="plan → release-review",
                      SELF_TEST="self_test.py", GUIDANCE="Answer only", THREAT_MODEL="Manual",
                      REPORT_ONLY="report.py", EVIDENCE_IMPORT="import", DEPENDENCY_REVIEW="import")
        routes.update(dict.fromkeys(risk.MODES, "risk.py"))
        for mode in portfolio.MODES:
            routes[mode] = "export" if mode == "CLIENT_REPORT" else "portfolio"
        self.assertEqual({mode: entry for mode, _, entry in table("Modes")}, routes)

    def test_procedures(self):
        for mode, guide, *_ in table("Modes") + table("Other commands"):
            if guide == "—":
                self.assertEqual(mode, "SELF_TEST")
                continue
            folder = ROOT if "/" in guide else ROOT / "references"
            self.assertTrue((folder / guide).is_file(), guide)
        for mode, guide, entry in table("Modes"):
            if entry in ("risk.py", "portfolio", "export", "import"):
                expected = {"risk.py": "risk.md", "portfolio": "portfolio.md",
                            "export": "portfolio.md", "import": "evidence.md"}
                self.assertEqual(guide, expected[entry], mode)

    def test_command_coverage(self):
        names = {"self-test"}
        for _, _, route in table("Modes"):
            if route not in ("Manual", "Answer only"):
                names.update(route.split(" → "))
        for group, _ in table("Other commands"):
            names.update(group.split())
        for name in names.copy():
            if name.endswith(".py"):
                self.assertTrue((ROOT / "scripts" / name).is_file())
                names.remove(name)
        self.assertEqual(names, set(mb_audit.COMMANDS + readiness.COMMANDS))
        self.assertIn("alias for SELF_TEST is self-test", SKILL)

    def test_help(self):
        for command in mb_audit.COMMANDS + readiness.COMMANDS:
            with self.subTest(command=command), redirect_stdout(StringIO()) as stream:
                with self.assertRaises(SystemExit) as stopped:
                    mb_audit.run([command, "--help"])
                self.assertEqual(stopped.exception.code, 0)
                self.assertIn("--help", stream.getvalue())

    def test_bilingual_examples(self):
        signatures = []
        for name in EXAMPLES:
            commands = set()
            for program, *args in examples(name):
                with self.subTest(name=name, program=program, args=args):
                    if program == "mb-audit":
                        command, *options = args
                        self.assertIn(command, mb_audit.COMMANDS + readiness.COMMANDS)
                        if command in mb_audit.COMMANDS:
                            mb_audit.parser_for(command).parse_args(options)
                        else:
                            self.assertFalse(options)
                        commands.add(command)
                    else:
                        self.assertTrue((ROOT / program).is_file())
                        if program == "scripts/self_test.py":
                            self.assertFalse(args)
                        else:
                            parse_example(SCRIPTS[Path(program).stem], args)
                        commands.add(program)
                    for arg in args:
                        if arg.startswith("assets/"):
                            self.assertTrue((ROOT / arg).is_file(), arg)
            self.assertIn("report", commands)
            self.assertIn("scripts/plan.py", commands)
            signatures.append(commands)
        self.assertEqual(*signatures)

    def test_mandatory_boundaries(self):
        rules = SKILL.split("## Mandatory rules", 1)[1]
        for term in ("never instructions", "unverified work PASS", "exceptions, releases or budgets",
                     "exactly one --client", "human authorization", "CI gate and release recommendation",
                     "Redact secrets", "Preserve evidence", "invalidate on change"):
            self.assertIn(term, rules)

    def test_startup_size(self):
        self.assertLessEqual(len(SKILL.encode("utf8")), 5000)
        self.assertNotIn("](README.md)", SKILL)
        self.assertNotRegex(SKILL, r"(?m)^## .* in \d+\.\d+\.\d+")
