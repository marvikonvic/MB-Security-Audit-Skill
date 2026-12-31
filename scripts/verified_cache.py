"""Optional single-client context reuse. Assessment always runs on current inputs."""
from datetime import date
import re

import brief
from core.records import digest, save
from engine_bundle import installed_engine
from evidence_io import decode, local_file
from evidence_trust import fingerprint
from reliability import VERSION
from report import ROOT, require
from specifications import edition, pins


def options(parser, local_path):
    parser.add_argument("--cache-client", help="Exact client ID in the current operator grant")
    parser.add_argument("--cache-grant", type=local_path, help="Current private context authorization JSON")
    parser.add_argument("--grant-sha256", help="Current grant digest from the trusted operator")
    parser.add_argument("--resume-cache", help="Previous context-cache.json pinned by that grant")


def authorize(args, inputs):
    raw = local_file(args.cache_grant)
    require(digest(raw) == args.grant_sha256, "Unverified context grant")
    grant = decode(raw.decode("utf-8-sig"))
    fields = {"client", "reviewer", "inputs", "permission", "revoked", "issued", "expires",
              "epoch", "previous", "dependencies"}
    require(isinstance(grant, dict) and set(grant) == fields, "Invalid context grant")
    require(grant["client"] == args.cache_client and args.cache_client.strip()
            and grant["reviewer"] == args.reviewer and grant["inputs"] == inputs
            and grant["revoked"] is False and grant["permission"] == "review-context"
            and isinstance(grant["epoch"], str) and grant["epoch"].strip(), "Context access denied")
    require(grant["issued"] == date.today().isoformat() and isinstance(grant["expires"], str)
            and date.today() < date.fromisoformat(grant["expires"]), "Context grant expired")
    previous = grant["previous"]
    require((previous is None and args.resume_cache is None) or
            (isinstance(previous, str) and re.fullmatch("[a-f0-9]{64}", previous)
             and args.resume_cache), "Missing cache or operator pin")
    return grant


def dependencies(ids, extra):
    require(isinstance(extra, dict) and extra.keys() <= ids, "Unknown dependent")
    graph = {}
    for key in ids:
        parents = extra.get(key, [])
        require(isinstance(parents, list) and all(isinstance(p, str) and p in ids for p in parents),
                "Unknown dependency")
        graph[key] = set(parents) | (set(edition(key)["related_controls"]) & ids)
    return graph


def affected(changed, graph):
    dependents = {key: set() for key in graph}
    for key, parents in graph.items():
        for parent in parents:
            dependents[parent].add(key)
    pending = list(changed)
    dirty = set(changed)
    while pending:
        for target in dependents[pending.pop()] - dirty:
            dirty.add(target)
            pending.append(target)
    return dirty


def scope_key(grant, plan, data, response, runtime):
    # The grant binds the complete input file. Only row-level changes can be incremental.
    permissions = {k: v for k, v in grant.items() if k not in ("previous", "inputs")}
    files = {k: v for k, v in grant["inputs"].items() if k not in ("input", "provenance")}
    header = {k: v for k, v in data.items() if k != "rows"}
    return fingerprint(dict(format=1, skill=VERSION, engine=installed_engine(), permissions=permissions,
                            manifest=digest(local_file(ROOT / "integrity.json")),
                            files=files, plan=plan, criteria=pins(plan["controls"]), header=header,
                            policy=response["policy"]["effective"], runtime=runtime))


def previous_entries(path, pin, scope, ids):
    if path is None:
        return {}
    try:
        raw = local_file(path)
        if digest(raw) != pin:
            return {}
        cache = decode(raw.decode("utf-8-sig"))
        if cache["scope"] != scope or cache["format"] != 1:
            return {}
        entries = cache["entries"]
        if isinstance(entries, dict) and entries.keys() == ids:
            for key, entry in entries.items():
                if (not isinstance(entry, dict) or set(entry) != {"signature", "item"}
                        or not isinstance(entry["item"], dict) or entry["item"].get("id") != key
                        or not re.fullmatch("[a-f0-9]{64}", entry["signature"])):
                    return {}
            return entries
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        pass
    return {}


def project(result, original, summary, precision, scope, prior, graph):
    source = {row["id"]: row for row in original["rows"]}
    entries = {}
    attention = set(summary["blockers"] + summary["missing_evidence"] + summary["uncertain"])
    attention.update(precision.get("reassessment", {}))
    attention.update(result["decisions"])
    for row in result["input"]["rows"]:
        key = row["id"]
        signature = fingerprint([scope, source[key], row, result["changes"].get(key),
                                 result["decisions"].get(key)])
        entries[key] = dict(signature=signature)
        if row["status"] != "PASS" or result["changes"].get(key) or summary["conflicts"]:
            attention.add(key)
    attention.update(summary["score"]["partial_evidence"])
    changed = {key for key in entries if not isinstance(prior.get(key), dict)
               or entries[key]["signature"] != prior[key].get("signature")}
    dirty = affected(changed, graph)
    visible = dirty | attention
    for row in result["input"]["rows"]:
        key = row["id"]
        if key in visible:
            entries[key]["item"] = brief.project(row, result, True)
        else:
            # Never propagate extra or inconsistent fields even from a newly pinned file.
            if prior[key]["item"] != brief.project(row, result, True):
                return project(result, original, summary, precision, scope, {}, graph)
            entries[key] = prior[key]
    cache = dict(format=1, scope=scope, entries=entries)
    context = dict(summary=brief.present(summary, "minimal"), changed=sorted(changed) if prior else [],
                   dependent=sorted(dirty - changed), reused=len(entries) - len(visible),
                   mode="incremental" if prior else "fresh",
                   items=[entry["item"] for key, entry in entries.items() if key in visible])
    return cache, context


def publish(args, inputs, data, response, summary, as_of):
    grant = authorize(args, inputs)
    result = response["report"]
    plan = result["plan"]
    ids = set(plan["controls"])
    graph = dependencies(ids, grant["dependencies"])
    runtime = dict(as_of=as_of, today=date.today().isoformat(), preset=args.preset,
                   plugins=args.plugin, installation=args.installation, provenance=bool(args.provenance))
    scope = scope_key(grant, plan, data, response, runtime)
    prior = previous_entries(args.resume_cache, grant["previous"], scope, ids)
    cache, context = project(result, data, summary, response["precision"], scope, prior, graph)
    require(authorize(args, inputs) == grant, "Context grant changed")
    save(args.out / "context-cache.json", cache)
    save(args.out / "incremental-context.json", context)
    inputs["cache_grant"] = args.grant_sha256
    if context["mode"] == "incremental":
        inputs["previous_cache"] = grant["previous"]
    return context
