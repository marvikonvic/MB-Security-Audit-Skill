"""Unified offline command line for MB Security Audit Platform."""
import argparse
import csv
from datetime import date, datetime, timezone
from pathlib import Path
import sys
import subprocess
import yaml
import readiness
import brief
import procedures
from installation import preflight, isolate
from private_io import checked_path, private_dir, staging
from provenance import classify, bindings
from evidence_trust import fingerprint

sys.path.insert(1, str(Path(__file__).resolve().parents[1]))
from adapters.shared import review
from core.policy import LAYERS, load_policy
from sdk_runtime import assess as sdk_assess
from core.records import compare, convert, digest, encoded, read_json, restore, save, seal, verify
from evidence_io import artifact, decode, local_file, safe_label
from adapters.drafts import DESTINATIONS, draft
import plan
import verified_cache
import guided
from reliability import VERSION, ReportParser, redact, redaction_option
from report import ROOT, evaluate, require, validate, write_reports
from reporting.package import distribution
from report_languages import NARRATIVE, language_option

ASSESS = ("report", "compliance", "release-review")
VIEWS = ("summary", "findings", "control", "evidence", "changes", "exceptions")
COMMANDS = (*guided.COMMANDS, "context", *VIEWS, *ASSESS, "self-test", "init", "plan", "import", "evidence-review", "business-review",
            "privacy-review", "continuous-review", "infrastructure-review", "extension-passport", "marketplace-review",
            "validate", "compare", "portfolio",
            "export", "shared", "record", "verify", "migrate", "rollback", "draft", "send")


def draft_path(value):
    normalized = value.replace("\\", "/")
    if not value.strip() or normalized.startswith("//") or "://" in normalized:
        raise ValueError("Use local draft paths")
    return Path(value)


def parser_for(command):
    reporting = command in (*ASSESS, "portfolio", "export")
    parser_class = ReportParser if reporting else argparse.ArgumentParser
    parser = parser_class(prog="mb-audit "+command, allow_abbrev=False)
    if reporting:
        redaction_option(parser)
    if command in guided.COMMANDS:
        guided.options(parser, command, draft_path)
        return parser
    if command in (*ASSESS, *VIEWS, "context"):
        parser.add_argument("--context", choices=procedures.LEVELS, default="standard")
    if command == "context":
        parser.add_argument("mode", choices=procedures.ROUTES)
        parser.add_argument("--control", action="append", default=[])
        parser.add_argument("--standard", action="append", default=[])
        parser.add_argument("--control-version")
        parser.add_argument("--examples", action="store_true")
        return parser
    if command in VIEWS:
        parser.add_argument("--folder", required=True, type=draft_path)
        parser.add_argument("--anchor", required=True)
        if command == "findings":
            parser.add_argument("--severity", choices=brief.RANK)
        if command == "control":
            parser.add_argument("id")
        if command == "evidence":
            parser.add_argument("--missing", action="store_true")
        if command == "changes":
            parser.add_argument("--new", action="store_true")
        if command == "exceptions":
            parser.add_argument("--expiring", action="store_true")
            parser.add_argument("--as-of")
        return parser
    if command == "send":
        parser.description = "Deprecated. External delivery is disabled. Use draft --preview or draft --out."
        return parser

    def paths(*names, optional=False):
        for key in names:
            parser.add_argument("--"+key, required=not optional, type=Path)
    if command not in ("self-test", "validate", "verify", "rollback", "migrate"):
        parser.add_argument("--reviewer", required=True)
    if command not in ("self-test", "validate", "verify", "draft", "migrate", "plan"):
        paths("out")
    if command in ASSESS:
        verified_cache.options(parser, draft_path)
        parser.add_argument("--offline-strict", action="store_true",
                            help="Require signed proof, verified inputs and kernel isolation on Linux with python -I")
        parser.add_argument("--release-proof", type=draft_path)
        parser.add_argument("--key-sha256")
        parser.add_argument("--provenance", type=draft_path)
        parser.add_argument("--provenance-sha256")
        paths("plan", "input")
        parser.add_argument("--approval-request", type=draft_path, help="Record a denied local request from a JSON file")
        paths("exceptions", "baseline", *LAYERS, optional=True)
        parser.add_argument("--preset", default="default")
        language_option(parser, portfolio=True, default=None)
        language_option(parser, dashboard=True, default=None)
        parser.add_argument("--as-of", help="Policy evaluation date YYYY-MM-DD")
        parser.add_argument("--plugin", action="append", default=[], help="Reviewed aggregate plugin ID")
        parser.add_argument("--ci", action="store_true")
    if command in ("validate", "migrate", "shared"):
        paths("source")
    if command == "validate":
        parser.add_argument("--schema", choices=[p.name.split(".")[0] for p in (ROOT/"schemas").glob("*.schema.json")], required=True)
    if command == "migrate":
        paths("out", optional=True)
        parser.add_argument("--reviewer")
        parser.add_argument("--apply", action="store_true")
    if command in ("verify", "rollback", "record"):
        paths("folder")
        parser.add_argument("--anchor", required=True)
    if command == "verify":
        paths("out", optional=True)
    if command == "record":
        parser.add_argument("--action", choices=("status-change", "risk-accepted", "release-approved"), required=True)
        parser.add_argument("--subject", required=True)
        parser.add_argument("--reference", required=True)
    if command == "compare":
        paths("before", "after")
    if command == "continuous-review":
        paths("schedule")
        paths("previous", optional=True)
        parser.add_argument("--anchor")
        parser.add_argument("--as-of")
        parser.add_argument("--run-due", action="store_true")
    if command == "infrastructure-review":
        paths("bundle")
        parser.add_argument("--anchor", required=True)
        parser.add_argument("--ci", action="store_true")
    if command in ("extension-passport", "marketplace-review"):
        paths("passport", "archive")
    if command == "marketplace-review":
        paths("plan", "input", "exchange", "summary")
    if command == "privacy-review":
        paths("plan", "input", "register")
        paths("baseline", "exceptions", optional=True)
    if command == "business-review":
        paths("plan", "input", "risk", "business")
        paths("baseline", "exceptions", optional=True)
    if command == "evidence-review":
        paths("folder", "review")
        parser.add_argument("--anchor", required=True)
    if command == "import":
        paths("plan", "bundle")
        paths("previous", optional=True)
    if command in ("portfolio", "export"):
        paths("manifest")
        parser.add_argument("--mode", default="PORTFOLIO_REVIEW" if command == "portfolio" else "CLIENT_REPORT")
        language_option(parser, portfolio=True)
        for key in ("client", "type"):
            parser.add_argument("--"+key)
    if command == "draft":
        parser.add_argument("--source", required=True)
        output = parser.add_mutually_exclusive_group(required=True)
        output.add_argument("--out", help="New private directory for draft.json and trail")
        output.add_argument("--preview", action="store_true", help="Show provider, gate and count only")
        parser.add_argument("--provider", choices=DESTINATIONS, required=True)
        parser.add_argument("--jira-key")
    return parser


def assessment(args, read, inputs):
    scope = read("plan", "plan")
    expected = {"compliance": "COMPLIANCE", "release-review": "RELEASE_REVIEW"}.get(args.command)
    require(not expected or scope["mode"] == expected, "Wrong plan mode")
    layers = {key: read(key, "policy") for key in LAYERS if getattr(args, key)}
    data = read("input", "input")
    base = read("baseline", "baseline") if args.baseline else None
    exceptions = read("exceptions", "exceptions") if args.exceptions else None
    require(not args.ci or args.as_of is None, "CI requires the current date")
    as_of = date.today().isoformat() if args.as_of is None else args.as_of
    request = read("approval_request") if args.approval_request else None
    require(not args.approval_request or isinstance(request, dict), "Expected a request object")
    # read() verified every bound input byte against the independent provenance pin.
    pin = fingerprint([scope, data, base, exceptions]) if args.provenance else None
    response, rules = sdk_assess(scope, data, base=base, exceptions=exceptions, preset=args.preset,
                                 review_pin=pin, include_precision=True,
                                 layers=layers, as_of=as_of, plugins=args.plugin, approval_request=request)
    result, snapshot, decision = response["report"], response["baseline"], response["policy"]
    settings = rules["values"].copy()
    if args.language:
        settings["language"] = args.language
    language = settings["language"]
    dashboard_language = args.dashboard_language or settings.get("dashboard_language", "en")
    summary = write_reports(args.out, result, snapshot, exceptions or {},
                            redaction=args.redaction, precision=response["precision"], policy_gate=decision["policy_gate"],
                            minimum_coverage=settings["minimum_coverage"],
                            denied="approval" in response,
                            warnings=response.get("evidence_conflicts", []),
                            language=language if language in NARRATIVE else "en", dashboard_language=dashboard_language)
    save(args.out/"policy.json", redact(decision, args.redaction))
    if response["precision"].get("reassessment"):
        print("Criteria changed. Reassess affected decisions in precision.json.", file=sys.stderr)
    result = redact(result, args.redaction)
    distribution(args.out, result, settings, safe_label(args.reviewer) if args.redaction == "standard" else "[REDACTED]")
    if response["plugins"]:
        save(args.out/"plugins.json", redact(response["plugins"], args.redaction))
    events = [dict(action="policy", decision=decision, as_of=as_of, plugins=args.plugin,
                   language=language, dashboard_language=dashboard_language),
              dict(action="assessment", project=scope["project"], env=scope["env"],
                   revision=scope["revision"], mode=scope["mode"])]
    if "evidence_conflicts" in response:
        events.append(dict(action="evidence-review-required", count=len(response["evidence_conflicts"])))
        print("Evidence requires human review. See evidence-conflicts.json", file=sys.stderr)
    if "approval" in response:
        save(args.out/"approval-denied.json", response["approval"])
        events.append(dict(action="approval-denied", **response["approval"]))
    for key, status in result["changes"].items():
        events.append(dict(action="assessment-status", id=key, status=status))
    for item in (exceptions or {}).get("accepted", []):
        if result["decisions"].get(item["id"]) == "ACCEPTED" and item["revision"] == scope["revision"]:
            events.append(dict(action="risk-accepted", id=item["id"], owner=safe_label(item["owner"]),
                               approved=item["approved"], reference=safe_label(item["ticket"])))
    if any(value is not None for value in (args.cache_client, args.cache_grant, args.grant_sha256, args.resume_cache)):
        require(args.cache_client and args.cache_grant and args.grant_sha256, "Incomplete cache authorization")
        context = verified_cache.publish(args, inputs, data, response, summary, as_of)
        events.append(dict(action="context", mode=context["mode"], reused=context["reused"],
                           client_scope=fingerprint(["resume-client", args.cache_client])))
        print("Context", context["mode"], "reused", context["reused"], "incremental-context.json")
    gate = decision["policy_gate"]
    print("Assessment", result["gate"], "Policy", gate)
    brief.display(brief.present(summary, args.context))
    if args.context == "detailed":
        brief.display([brief.project(row, result, True) for row in brief.findings(result)])
    if "approval" in response:
        print("Approval denied. Independent authority required.", file=sys.stderr)
        return events, 3
    return events, {"ALLOW": 0, "REVIEW": 2, "BLOCK": 1}[gate] if args.ci else 0


def run(argv):
    if argv and argv[0] in readiness.COMMANDS:
        return readiness.main(argv)
    if not argv or argv[0] not in COMMANDS:
        print("mb-audit", VERSION, "|", " ".join((*COMMANDS, *readiness.COMMANDS)))
        return 0 if argv in (["--help"], ["-h"]) else 3
    command = argv[0]
    # Reject legacy invocations before parsing user-supplied values or touching any source.
    if command == "send" and argv[1:] not in (["--help"], ["-h"]):
        print("send is disabled. Use draft --preview or draft --out locally.", file=sys.stderr)
        return 3
    if command == "draft" and any(arg.split("=", 1)[0] == "--approve" for arg in argv[1:]):
        print("Drafts do not accept approval tokens.", file=sys.stderr)
        return 3
    parser = parser_for(command)
    if command == "plan":
        if "--help" in argv or "-h" in argv:
            print("Also required: --reviewer NAME")
            plan.main(["--help"])
        args, rest = parser.parse_known_args(argv[1:])
    else:
        args = parser.parse_args(argv[1:])
    args.command = command
    proof, key = getattr(args, "release_proof", None), getattr(args, "key_sha256", None)
    if getattr(args, "offline_strict", False):
        isolate()
        require(proof and key and args.provenance, "Strict mode requires signed proof and input bindings")
    if command != "self-test":
        args.installation = preflight(ROOT, proof, key)
    for path in vars(args).values():
        if isinstance(path, Path):
            checked_path(path)
    if command in guided.COMMANDS:
        guided.run(args)
        return 0
    if command == "context":
        print(procedures.procedure(args.mode, args.context, args.control, args.standard, args.examples, args.control_version))
        return 0
    if command in VIEWS:
        verify(args.folder, args.anchor)
        records = read_json(args.folder / "trail.json")
        require(digest(encoded(records[-1])) == args.anchor, "Changed trail")
        files = records[-1]["event"]["files"]

        def read_view(key):
            name = key + ".json"
            if name == "precision.json" and name not in files:
                return {}
            raw = artifact(args.folder, name)
            require(digest(raw) == files[name], "Changed report")
            return decode(raw)

        brief.display(brief.select(args, read_view))
        return 0
    if command == "plan":
        output = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
        output.add_argument("--out", type=Path, required=True)
        dest, rest = output.parse_known_args(rest)
        with staging(dest.out) as pending:
            return execute(args, [*rest, "--out", str(pending)])
    if getattr(args, "out", None) and command not in ("migrate", "rollback", "verify"):
        if command == "draft":
            args.out = draft_path(args.out)
        with staging(args.out) as pending:
            args.out = pending
            return execute(args)
    return execute(args)


def execute(args, rest=None):
    command = args.command
    started = datetime.now(timezone.utc).isoformat()
    if hasattr(args, "reviewer") and args.reviewer is not None:
        require(args.reviewer.strip() and len(args.reviewer) <= 100, "Invalid reviewer")
    inputs, events, code = {}, [], 0
    trust, expected = {}, {}
    if command in ASSESS:
        require(bool(args.provenance) == bool(args.provenance_sha256), "Incomplete input provenance")
        if args.provenance:
            raw = local_file(args.provenance)
            expected = bindings(raw, args.provenance_sha256, local_file(args.plan), decode)
            fields = ("plan", "input", "baseline", "exceptions", "approval_request", *LAYERS)
            require(set(expected) == {field for field in fields if getattr(args, field)},
                    "Missing or extra bound inputs")
            inputs["provenance"] = digest(raw)

    def read(key, schema=None):
        path = getattr(args, key)
        raw = local_file(path)
        if expected and expected.get(key) != digest(raw):
            raise ValueError("Input not bound to approved plan")
        trust[key] = classify(raw, path.name, expected.get(key), policy=schema == "policy")
        if expected and trust[key] == "QUARANTINED":
            raise ValueError("Independent input review required")
        inputs[key] = digest(raw)
        if schema == "policy":
            try:
                value = load_policy(raw)
                trust[key] = classify(raw, path.name, expected.get(key), policy=True, parsed=value)
                if expected and trust[key] == "QUARANTINED":
                    raise ValueError("Review required")
                return value
            except ValueError:
                if b"language" in raw and b"sr" in raw:
                    print("For Serbian use sr-Latn in reporting settings. English is en.", file=sys.stderr)
                raise
        value = decode(raw.decode("utf-8-sig"))
        trust[key] = classify(raw, path.name, expected.get(key), parsed=value)
        if expected and trust[key] == "QUARANTINED":
            raise ValueError("Independent input review required")
        return validate(schema, value) if schema else value

    if command == "self-test":
        import self_test
        self_test.main()
        return 0
    if command == "validate":
        read("source", args.schema)
        print("VALID", args.schema)
        return 0
    if command == "migrate":
        require(args.apply == bool(args.out) and (not args.apply or args.reviewer), "Explicit apply required")
        print(*convert(args.source, args.out, args.reviewer))
        return 0
    if command == "rollback":
        restore(args.folder, args.anchor, args.out)
        return 0
    if command == "verify":
        print("VERIFIED", verify(args.folder, args.anchor, args.out))
        return 0
    if command == "init":
        private_dir(args.out)
        save(args.out/"company.json", read_json(ROOT/"policies/presets.json")["default"])
    elif command == "plan":
        args.out = plan.main(rest)
    elif command == "import":
        import evidence
        for key in ("plan", "bundle", "previous"):
            if getattr(args, key):
                read(key)
        registry = evidence.export(args.bundle, args.plan, args.out, args.previous)
        for row in registry["records"]:
            trust[row["id"]] = ("QUARANTINED" if row["instruction_flag"] or row["validation"] != "VALID"
                                else "UNTRUSTED_EVIDENCE")
    elif command == "continuous-review":
        import continuous_review
        return continuous_review.run(args, started)
    elif command == "infrastructure-review":
        import infrastructure
        return infrastructure.run(args, started)
    elif command in ("extension-passport", "marketplace-review"):
        import commerce
        passport = commerce.passport_review(read("passport"), args.archive)
        inputs["archive"] = passport["sha256"]
        if command == "marketplace-review":
            exchange = read("exchange")
            commerce.authorize(exchange, passport, args.reviewer, inputs)
            raw = local_file(args.summary)
            inputs["summary"] = digest(raw)
            require(inputs["summary"] == exchange["summary_sha256"], "Unapproved summary bytes")
            result = commerce.marketplace(passport, decode(raw.decode("utf-8-sig")),
                                          read("plan", "plan"), read("input", "input"), exchange["reviews"])
        private_dir(args.out)
        save(args.out / "extension-passport.json", passport)
        if command == "marketplace-review":
            save(args.out / "marketplace-review.json", result)
    elif command == "privacy-review":
        import privacy
        assessment_result, _ = evaluate(
            read("plan", "plan"), read("input", "input"),
            read("baseline", "baseline") if args.baseline else None,
            read("exceptions", "exceptions") if args.exceptions else None)
        register = read("register")
        result = privacy.review(assessment_result, register)
        private_dir(args.out)
        save(args.out / "privacy-review.json", result)
        for name in ("processing", "ropa", "dpia"):
            save(args.out / (name + ".json"), register[name])
    elif command == "business-review":
        import business
        import risk
        assessment_result = risk.assess(
            "RISK_ASSESSMENT", read("plan", "plan"), read("input", "input"), read("risk"), args.risk.parent,
            read("baseline", "baseline") if args.baseline else None,
            read("exceptions", "exceptions") if args.exceptions else None)
        result = business.review(assessment_result, read("business"))
        require(len(encoded(result)) < 4194304, "Business report exceeds 4 MiB")
        private_dir(args.out)
        save(args.out / "business.json", result)
        with (args.out / "BUSINESS-REVIEW.md").open("xb") as stream:
            stream.write(business.summary(result).encode("utf8"))
    elif command == "evidence-review":
        import evidence_review
        require(not args.out.resolve().is_relative_to(args.folder.resolve()), "Separate destination required")
        registry, importer = evidence_review.load_import(args.folder, args.anchor)
        result = evidence_review.assess(registry, read("review"), importer)
        inputs["import"] = args.anchor
        result["inputs"] = inputs
        private_dir(args.out)
        save(args.out / "evidence-review.json", result)
    elif command in ASSESS:
        events, code = assessment(args, read, inputs)
    elif command == "compare":
        changes = compare(read("before", "report"), read("after", "report"))
        private_dir(args.out)
        save(args.out/"changes.json", changes)
    elif command == "shared":
        result = review(read("source"))
        private_dir(args.out)
        save(args.out/"shared.json", redact(result))
    elif command == "record":
        inputs["prior"] = verify(args.folder, args.anchor)
        require(args.subject.strip() and args.reference.strip(), "Missing record details")
        events.append(dict(action=args.action, subject=safe_label(args.subject), reference=safe_label(args.reference)))
        require(not args.out.resolve().is_relative_to(args.folder.resolve()), "Use a separate event directory")
        private_dir(args.out)
        save(args.out/"event.json", events[0])
    elif command in ("portfolio", "export"):
        from portfolio import build, export
        require(args.mode != "CLIENT_REPORT" or args.client, "Client ID required")
        require(command != "export" or args.mode == "CLIENT_REPORT", "Client export required")
        if args.mode == "CLIENT_REPORT":
            args.redaction = "client"
        manifest = read("manifest", "portfolio")
        for name, account in manifest["clients"].items():
            if args.client and args.client != name:
                continue
            for item in account["snapshots"]:
                for key in ("file", "risk"):
                    if key in item:
                        path = name + "/" + item[key]
                        inputs[f"{key}-{len(inputs):04}"] = digest(artifact(args.manifest.parent, path))
        model, images = build(args.manifest, args.mode, args.client, args.type, args.language or "en",
                              args.redaction, manifest=manifest)
        export(args.out, model, images)
    elif command == "draft":
        args.source = draft_path(args.source)
        report = read("source", "report")
        payload = draft(args.provider, report, args.jira_key)
        if args.preview:
            count = sum(row["status"] in ("FAIL", "WARN") for row in report["input"]["rows"])
            print("Local preview", args.provider, report["gate"], count, "open")
            return 0
        private_dir(args.out)
        save(args.out/"draft.json", payload)
    if trust and command == "import":
        save(args.out / "input-provenance.json", trust)
    elif trust:
        events.append(dict(action="input-provenance", installation=args.installation, sources=trust))
    reviewer = args.reviewer
    if hasattr(args, "redaction"):
        events = redact(events, args.redaction)
        if args.redaction != "standard":
            reviewer = "[REDACTED]"
    anchor = seal(args.out, reviewer, command, inputs, events, started)
    print("TRAIL", anchor)
    return code


def main():
    try:
        return run(sys.argv[1:])
    except guided.WorkflowError as error:
        print(str(error), file=sys.stderr)
        return 3
    except (ValueError, OSError, csv.Error, IndexError, OverflowError, KeyError, AttributeError,
            TypeError, RecursionError, subprocess.SubprocessError, yaml.YAMLError) as error:
        print("Command rejected. Check scope, input contract and destination.", type(error).__name__, file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
