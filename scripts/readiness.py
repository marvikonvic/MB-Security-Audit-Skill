"""Offline maintenance commands, available before third-party imports."""
import argparse
import importlib.metadata
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from private_io import write_new
from skill_inventory import digest, inspect_files
from engine_bundle import installed_engine
from reliability import VERSION, CATALOG, SUPPORTED_CATALOGS

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(1, str(ROOT))
COMMANDS = ("version", "doctor", "integrity", "upgrade-check", "engine-check", "sdk-info", "ci")
ERRORS = (OSError, ValueError, KeyError, TypeError, ImportError, RuntimeError, subprocess.SubprocessError)


def dependencies(root):
    problems = {}
    locked = re.findall(r"^([\w.-]+)==([^\s]+)", (root / "requirements.txt").read_text("utf8"), re.M)
    for name, expected in locked:
        try:
            if importlib.metadata.version(name) != expected:
                problems[name] = "version_mismatch"
        except importlib.metadata.PackageNotFoundError:
            problems[name] = "missing"
    if not locked:
        raise ValueError("Empty requirements")
    return problems


def child(args, timeout):
    # Never include test logs or local paths in the public JSON report.
    return subprocess.run([sys.executable, "-B", *args], cwd=ROOT, timeout=timeout,
                          stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL, check=False).returncode == 0


def environment():
    problems = dependencies(ROOT)
    supported = (3, 11) <= sys.version_info[:2] <= (3, 14)
    imports = not problems and child(["-c",
        "import jsonschema, yaml, docx, xlsxwriter, openpyxl, pypdf; from PySide6 import QtGui"], 60)
    return {"ok": supported and imports, "python": sys.version.split()[0],
            "supported": supported, "dependencies": problems, "imports": imports}


def rehearse(source):
    from core.records import convert, restore
    from evidence_io import local_file

    original = local_file(source)
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        kind, checksum = convert(source)
        if checksum != digest(original) or list(folder.iterdir()):
            raise ValueError("Invalid migration preview")
        destination = folder / "converted"
        applied, anchor = convert(source, destination, "Local rehearsal")
        restored = folder / "restored.json"
        restore(destination, anchor, restored)
        if applied != kind or restored.read_bytes() != original or local_file(source) != original:
            raise ValueError("Restore mismatch")
    return {"ok": True, "kind": kind, "source_sha256": checksum, "restored": True}


def upgrades(source):
    if source:
        return rehearse(source)
    samples = ROOT / "assets" / "upgrade"
    cases = {}
    for version in ("1.9.0", "2.0.2"):
        for kind in ("baseline", "final"):
            name = f"{version}-{kind}.json"
            cases[name] = rehearse(samples / name)
    return {"ok": True, "cases": cases}


def run_checks(args, report):
    checks = report["checks"]
    checks["integrity"] = inspect_files(ROOT, args.manifest_sha256)
    if not checks["integrity"]["ok"]:
        report["installation"] = "MODIFIED"
    else:
        report["installation"] = "DEVELOPMENT" if (ROOT / ".git").exists() else "UNVERIFIED"
    if args.release_proof or args.key_sha256:
        from installation import preflight
        report["installation"] = preflight(ROOT, args.release_proof, args.key_sha256, args.manifest_sha256)
    if args.command == "integrity" or not checks["integrity"]["ok"]:
        return
    if args.command in ("sdk-info", "ci"):
        from sdk_runtime import capabilities
        checks["sdk"] = dict(ok=True, **capabilities())
        if args.command == "sdk-info":
            return
    checks["environment"] = environment()
    if not checks["environment"]["ok"]:
        return
    if args.command in ("ci", "engine-check"):
        from engine_parity import check
        checks["parity"] = check()
        if not checks["parity"]["ok"]:
            return
    if args.command in ("ci", "upgrade-check"):
        checks["upgrade"] = upgrades(getattr(args, "source", None))
    if args.command == "ci":
        checks["self_test"] = {"ok": child(["scripts/self_test.py"], 600)}


def main(argv):
    parser = argparse.ArgumentParser(prog="mb-audit " + argv[0])
    parser.add_argument("--out", type=Path, help="New JSON file, never overwritten")
    parser.add_argument("--json", action="store_true", help="JSON is the default output")
    if argv[0] != "version":
        parser.add_argument("--release-proof", type=Path)
        parser.add_argument("--key-sha256")
        parser.add_argument("--manifest-sha256")
    if argv[0] == "upgrade-check":
        parser.add_argument("--source", type=Path)
    args = parser.parse_args(argv[1:])
    for path in (args.out, getattr(args, "source", None)):
        if path is not None and str(path).startswith(("//", "\\\\")):
            parser.error("Use local files only")
    args.command = argv[0]
    report = {"command": args.command, "version": VERSION, "catalog": CATALOG,
              "supported_plans": sorted(SUPPORTED_CATALOGS), "checks": {}}
    try:
        report["engine"] = installed_engine(ROOT)
        if args.command != "version":
            run_checks(args, report)
        report["ok"] = all(item["ok"] for item in report["checks"].values())
    except ERRORS as exc:
        report.update(ok=False, error=type(exc).__name__)
    if args.out:
        try:
            write_new(args.out, json.dumps(report, sort_keys=True).encode())
        except (OSError, ValueError):
            report.update(ok=False, error="OutputUnavailable")
    print(json.dumps(report, sort_keys=True))
    return 0 if report["ok"] else 1
