"""Offline comparison of independently pinned, redacted infrastructure snapshots."""
from datetime import date, datetime, timezone

from core.records import digest, encoded, read_json, save, seal
from evidence_io import artifact, decode, local_file
from infrastructure_sbom import component_index, lifecycle, reconcile, vex
from reliability import redact
from report import ROOT, require, validate


def resources(snapshot, profiles):
    result = {}
    for row in snapshot["resources"]:
        require(row["profile"] in profiles and row["id"] not in result,
                "Duplicate or out-of-scope resource")
        result[row["id"]] = row
    return result


def drift(before, after, profiles):
    catalog = read_json(ROOT/"standards/infrastructure.json")
    old, new = (resources(snapshot, profiles) for snapshot in (before, after))
    expected = {key: set(catalog[key]["settings"]) for key in profiles}
    changes = []
    gaps = []
    for key in sorted(old.keys() | new.keys()):
        left, right = old.get(key), new.get(key)
        if not left or not right:
            changes.append(dict(id=key, kind="ADDED" if right else "REMOVED",
                                profile=(right or left)["profile"]))
        else:
            require(left["profile"] == right["profile"], "Reused resource identity")
            a, b = left["settings"], right["settings"]
            names = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
            if names:
                changes.append(dict(id=key, kind="CHANGED", profile=right["profile"], fields=names))
        for label, row in (("baseline", left), ("current", right)):
            if row:
                missing = sorted(expected[row["profile"]] - row["settings"].keys())
                if missing:
                    gaps.append(dict(snapshot=label, id=key, missing=missing))
    return dict(changes=changes, gaps=gaps,
                missing_profiles=sorted(set(profiles) - {row["profile"] for row in new.values()}))


def assess(approval, files):
    before, after = files["baseline"], files["current"]
    day = date.fromisoformat(approval["as_of"])
    require(date.fromisoformat(approval["approved_on"]) <= day < date.fromisoformat(approval["expires"]),
            "Outside approval window")
    for snapshot, revision in ((before, approval["baseline"]), (after, approval["revision"])):
        validate("inventory", snapshot)
        require(snapshot["revision"] == revision and redact(snapshot) == snapshot and
                all(snapshot[k] == approval[k] for k in ("project", "env")), "Inventory scope mismatch")
    captured = date.fromisoformat(after["captured"])
    require(date.fromisoformat(before["captured"]) <= captured <= date.fromisoformat(approval["approved_on"]),
            "Invalid snapshot order")
    provenance = validate("infra-provenance", files["provenance"])
    require(all(provenance[k] == approval[k] for k in
                ("project", "env", "revision", "builder", "commit", "artifact_sha256"))
            and provenance["sbom_sha256"] == approval["files"]["sbom"]
            and date.fromisoformat(provenance["built"]) <= captured, "Provenance mismatch")
    config = drift(before, after, approval["profiles"])
    previous, current = component_index(before), component_index(after)
    require(all(previous[k] == current[k] for k in previous.keys() & current.keys()), "Changed product identity")
    config.update(added_products=sorted(current.keys() - previous.keys()),
                  removed_products=sorted(previous.keys() - current.keys()))
    sbom = reconcile(files["sbom"], current)
    support = lifecycle(files["support"], current, day, approval["warn_days"])
    statements = vex(files["vex"], current, day)
    reasons = []
    if any(config.values()):
        reasons.append("DRIFT_OR_GAPS")
    if any(sbom[key] for key in ("missing", "unexpected", "duplicates", "missing_purl")):
        reasons.append("SBOM_REVIEW")
    if any(row["status"] != "SUPPORTED" or row["stale"] for row in support):
        reasons.append("LIFECYCLE_REVIEW")
    uncovered = sorted(current.keys() - {row["product"] for row in statements})
    if uncovered or not statements or any(row["status"] in {"affected", "under_investigation"} for row in statements):
        reasons.append("VEX_REVIEW")
    return dict(contract=1, advisory=True, as_of=day.isoformat(), profiles=approval["profiles"],
                project=approval["project"], env=approval["env"], revision=approval["revision"],
                baseline=approval["baseline"], vex_uncovered=uncovered,
                status="REVIEW" if reasons else "NO_FLAGS", reasons=reasons,
                provenance="MATCHED", drift=config, sbom=sbom, lifecycle=support, vex=statements)


def run(args, started):
    raw = local_file(args.bundle)
    require(digest(raw) == args.anchor, "Untrusted approval")
    approval = validate("infrastructure", decode(raw.decode("utf-8-sig")))
    require(approval["approved"] is True and redact(approval) == approval and
            approval["approver"].casefold() != args.reviewer.strip().casefold(), "Separate approval required")
    files = {}
    total = 0
    for name, expected in approval["files"].items():
        raw = artifact(args.bundle.parent, name + ".json")
        total += len(raw)
        require(total <= 16 * 1024 * 1024 and digest(raw) == expected, "Invalid evidence bundle")
        files[name] = decode(raw.decode("utf-8-sig"))
    result = assess(approval, files)
    require(redact(result) == result, "Redact report identifiers")
    if args.ci and approval["as_of"] != datetime.now(timezone.utc).date().isoformat():
        result["reasons"].append("NOT_CURRENT_UTC_DAY")
        result["status"] = "REVIEW"
    require(len(encoded(result)) < 4194304, "Oversized infrastructure report")
    args.out.mkdir(parents=True)
    save(args.out/"infrastructure.json", result)
    anchor = seal(args.out, args.reviewer, args.command, dict(approval=args.anchor, **approval["files"]),
                  started=started)
    print(result["status"])
    print("TRAIL", anchor)
    return 1 if args.ci and result["reasons"] else 0
