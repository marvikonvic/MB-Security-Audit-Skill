"""Run narrowly scoped decision mutations only in a disposable offline copy."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
# Each edit has one intended assertion. A crash, skip or unrelated failure is an error.
CASES = {
    "assessment": ("scripts/precision.py", '    result["input"] = data',
                   '    result.update(input=data, gate="ALLOW")', "GoldenTests.test_partial"),
    "policy": ("scripts/brief.py", 'policy_gate=policy,', 'policy_gate=result["gate"],',
               "Invariants.test_policy_override"),
    "score": ("scripts/risk.py", "            value = 100\n", "            value = 90\n",
              "GoldenTests.test_accepted"),
    "coverage": ("scripts/scorecard.py", "evaluated * 100 < threshold * applicable",
                 "evaluated * 100 < 50 * applicable", "GoldenTests.test_partial"),
    "proof_expiry": ("scripts/precision.py", ' > max(day, date.today())', ' >= max(day, date.today())',
                     "GoldenTests.test_expiry"),
    "approval_expiry": ("scripts/precision.py", "accepted=accepted)",
                        'accepted=[dict(x, expires="2099-01-01") for x in accepted])', "GoldenTests.test_lapsed"),
    "exception_revision": ("scripts/precision.py", "accepted=accepted)",
                           'accepted=[dict(x, revision=plan["revision"]) for x in accepted])',
                           "Invariants.test_wrong_approval_revision"),
    "client": ("scripts/portfolio.py", "([client] if client else sorted(clients))", "sorted(clients)",
               "GoldenTests.test_client"),
    "result_access": ("core/records.py", 'previous == anchor and inventory(folder) == records[-1]["event"]["files"]',
                      "previous == anchor", "GoldenTests.test_archive"),
}


def probe(test):
    sys.path.insert(0, str(ROOT / "scripts"))
    suite = unittest.defaultTestLoader.loadTestsFromName("test_regression." + test)
    result = unittest.TestResult()
    suite.run(result)
    if result.errors or result.skipped or result.testsRun != 1:
        raise RuntimeError(f"Invalid mutation probe {test} {result.errors} {result.skipped}")
    print(json.dumps({"assertion_failed": bool(result.failures)}))


def run(root, test):
    process = subprocess.run([sys.executable, "-I", "-B", "ci/mutations.py", "--probe", test],
                             cwd=root, capture_output=True, text=True, timeout=60)
    if process.returncode:
        raise RuntimeError(process.stderr[-1200:])
    return json.loads(process.stdout)["assertion_failed"]


def campaign():
    results = {}
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for folder in ("scripts", "adapters", "core", "assets", "profiles", "policies", "schemas",
                       "standards", "templates", "references", "reporting", "localization"):
            shutil.copytree(ROOT / folder, root / folder, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copyfile(ROOT / "engine.lock.json", root / "engine.lock.json")
        (root / "ci").mkdir()
        shutil.copyfile(__file__, root / "ci/mutations.py")
        for key, (file, old, new, test) in CASES.items():
            path = root / file
            original = path.read_text("utf8")
            try:
                if original.count(old) != 1 or old == new or run(root, test):
                    raise RuntimeError("Baseline or mutation site changed")
                path.write_text(original.replace(old, new), encoding="utf8", newline="\n")
                results[key] = "killed" if run(root, test) else "survived"
            except (RuntimeError, subprocess.TimeoutExpired, ValueError) as error:
                results[key] = "error"
                print(key, error, file=sys.stderr)
            finally:
                path.write_text(original, encoding="utf8", newline="\n")
    survivors = [key for key, state in results.items() if state == "survived"]
    print(json.dumps(dict(results=results, survivors=survivors), sort_keys=True))
    if not results or set(results.values()) != {"killed"}:
        raise SystemExit(1)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--probe" and sys.argv[2] in {row[3] for row in CASES.values()}:
        probe(sys.argv[2])
    elif len(sys.argv) == 1:
        campaign()
    else:
        raise SystemExit("Run python ci/mutations.py")
