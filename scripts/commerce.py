"""Read-only Magento package identity, target evidence and Marketplace handoff."""
from datetime import date, datetime, timezone
from io import BytesIO
from pathlib import PurePosixPath
import re
import stat
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED, ZIP_STORED
import zlib

from core.records import digest, encoded
from evidence_io import decode
from plan import expand_profiles
from reliability import redact
from report import ROOT, evaluate, require, validate

CHECKS = ("composer", "install", "upgrade", "functional", "uninstall")
TOOLS = {"phpcs", "skylos", "lint", "composer", "xml", "javascript", "eslint", "phpmd", "phpstan", "marketplace"}


def package_identity(path, passport):
    require(not str(path).startswith(("//", "\\\\")) and not path.is_symlink()
            and path.is_file(), "Use a local regular package")
    limit = 64 * 1024 * 1024
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit and digest(raw) == passport["sha256"], "Package mismatch")
    try:
        with ZipFile(BytesIO(raw)) as archive:
            names = set()
            for entry in archive.infolist():
                name = entry.filename
                require(name == entry.orig_filename and name.casefold() not in names and
                        not stat.S_ISLNK(entry.external_attr >> 16) and not entry.flag_bits & 1 and
                        not PurePosixPath(name).is_absolute() and "\\" not in name and ":" not in name and
                        all(part and part not in {".", ".."} for part in name.rstrip("/").split("/")),
                        "Ambiguous archive member")
                names.add(name.casefold())
            metadata = []
            for member in ("composer.json", "etc/module.xml"):
                info = archive.getinfo(member)
                require(info.file_size <= 262144 and info.compress_type in {ZIP_STORED, ZIP_DEFLATED},
                        "Unsupported metadata")
                metadata.append(archive.read(info).decode("utf-8-sig"))
        composer = decode(metadata[0])
        require(composer["type"] == "magento2-module" and composer["name"] == passport["package"]
                and composer["version"] == passport["version"], "Composer identity mismatch")
        require(not re.search(r"<!\s*(DOCTYPE|ENTITY)", metadata[1], re.I), "Unsupported XML")
        modules = ElementTree.fromstring(metadata[1]).findall("module")
        require(len(modules) == 1 and modules[0].get("name") == passport["module"], "Module mismatch")
    except (BadZipFile, ElementTree.ParseError, RuntimeError, EOFError, zlib.error, KeyError) as error:
        raise ValueError("Invalid module archive") from error


def passport_review(passport, archive):
    validate("passport", passport)
    require(redact(passport) == passport, "Use redacted identifiers")
    package_identity(archive, passport)
    targets = {row["id"]: row for row in passport["targets"]}
    combinations = {tuple(row[k] for k in ("edition", "magento", "php", "theme", "checkout"))
                    for row in targets.values()}
    require(len(targets) == len(passport["targets"]) == len(combinations), "Duplicate target")
    evidence = {}
    outcomes = {}
    for test in passport["tests"]:
        key = (test["target"], test["check"])
        require(key[0] in targets and key not in outcomes, "Unknown or duplicate test")
        require(test["binding"] == binding(passport, targets[key[0]]), "Stale compatibility evidence")
        outcomes[key] = test["status"]
        evidence.setdefault(test["evidence"], []).append(dict(target=key[0], check=key[1]))
    matrix = []
    for name, target in targets.items():
        checks = {check: outcomes.get((name, check), "MISSING") for check in CHECKS}
        results = set(checks.values())
        state = "BLOCK" if "FAIL" in results else "TESTED" if results == {"PASS"} else "HOLD"
        matrix.append(dict(target, binding=binding(passport, target), checks=checks, state=state))
    states = {row["state"] for row in matrix}
    status = "BLOCK" if "BLOCK" in states else "TESTED" if states == {"TESTED"} else "HOLD"
    identity = {key: value for key, value in passport.items() if key not in {"targets", "tests"}}
    return dict(identity, compatibility=status, targets=matrix, evidence=evidence, advisory=True)


def binding(passport, target):
    return digest(encoded([passport["sha256"], passport["commit"], target]))


def authorize(exchange, passport, reviewer, inputs):
    validate("marketplace-exchange", exchange)
    today = datetime.now(timezone.utc).date()
    require(exchange["approved"] is True and exchange["approver"].casefold() != reviewer.strip().casefold()
            and date.fromisoformat(exchange["approved_on"]) <= today < date.fromisoformat(exchange["expires"]),
            "Independent, current exchange approval required")
    require(all(exchange[key] == passport[key] for key in ("project", "env", "revision", "commit", "sha256"))
            and exchange["passport_sha256"] == inputs["passport"], "Exchange scope mismatch")


def marketplace(passport, summary, plan, data, reviews):
    require(all(passport[k] == summary[k] for k in ("module", "version", "commit")), "Wrong summary")
    codes = summary["codes"]
    require(set(codes) == TOOLS and all(type(n) is int and 0 <= n < 125 for n in codes.values()),
            "Incomplete tool run")
    require(isinstance(summary["marketplace"], list) and
            (summary["assets"] is None or isinstance(summary["assets"], list)), "Invalid audit summary")
    require(plan["mode"] == "RELEASE_REVIEW" and plan.get("expected_commit") == passport["commit"]
            and all(plan[k] == passport[k] for k in ("project", "env", "revision")), "Wrong release plan")
    profiles = {p.stem: p for p in (ROOT / "profiles").glob("*.md")}
    required = set(expand_profiles(["M2-MARKET"], profiles))
    require(required <= set(plan["controls"]), "Incomplete Marketplace scope")
    result, _ = evaluate(plan, data)
    flags = [key.upper() + "_" + value["status"] for key, value in reviews.items()
             if value["status"] != "PASS"]
    if not isinstance(summary.get("skylos"), str) or not summary["skylos"].strip():
        flags.append("MISSING_SKYLOS_RESULT")
    if summary["marketplace"] or summary["assets"]:
        flags.append("PACKAGE_OR_ASSET_ERRORS")
    if summary["assets"] is None:
        flags.append("ASSETS_NOT_CHECKED")
    if any(codes.values()):
        flags.append("TOOL_REVIEW")
    if any(row["status"] != "PASS" for row in data["rows"] if row["id"] in required):
        flags.append("CONTROL_REVIEW")
    area = data["release"]["areas"]["marketplace"]
    if area["status"] != "PASS" or passport["sha256"] not in area.get("evidence", "").split():
        flags.append("PACKAGE_EVIDENCE_REQUIRED")
    if passport["compatibility"] != "TESTED":
        flags.append("COMPATIBILITY_" + passport["compatibility"])
    release = result["release_review"]["decision"]
    if release != "READY_FOR_MANUAL_APPROVAL":
        flags.append("RELEASE_REVIEW")
    blocked = release == "BLOCK" or passport["compatibility"] == "BLOCK" or "PACKAGE_OR_ASSET_ERRORS" in flags
    blocked = blocked or any(value["status"] == "FAIL" for value in reviews.values())
    decision = "BLOCK" if blocked else "HOLD" if flags else "READY_FOR_MANUAL_APPROVAL"
    return dict(contract=1, sha256=passport["sha256"], gate=result["gate"], release=release,
                marketplace=decision, reviews=reviews, flags=flags, codes=codes, manual_approval_required=True)
