"""Deterministic, advisory review of a sealed evidence import."""
from collections import defaultdict
from datetime import date, timedelta
import re
import unicodedata

from core.records import digest, encoded, read_json, verify
from evidence import fingerprint, history
from evidence_io import decode, local_file, safe_label
from report import require, validate
from precision import quality


def load_import(folder, anchor):
    trail = read_json(folder / "trail.json")
    verify(folder, anchor)
    # Bind the bytes actually consumed to the externally supplied anchor.
    require(digest(encoded(trail[-1])) == anchor and
            trail[0]["event"]["action"] == "import" and
            trail[1]["previous"] == digest(encoded(trail[0])) and len(trail) == 2,
            "Expected sealed import")
    raw = local_file(folder / "registry.json")
    require(digest(raw) == trail[-1]["event"]["files"]["registry.json"], "Changed registry")
    return decode(raw.decode("utf8")), trail[0]["reviewer"]


def identity(value):
    return unicodedata.normalize("NFKC", value).strip().casefold()


def decisions(policy, records, importer, today):
    result = defaultdict(list)
    for event in policy["decisions"]:
        key = event["id"]
        require(key in records, "Unknown evidence")
        record = records[key]
        require(event["snapshot"] == record["history"][-1]["snapshot"], "Different snapshot")
        actor = identity(event["reviewer"])
        require(actor not in {identity(record["owner"]), identity(importer)}
                and safe_label(event["reviewer"]) == event["reviewer"], "Independent reviewer required")
        when = date.fromisoformat(event["date"])
        require(date.fromisoformat(record["created"]) <= when <= today, "Invalid decision date")
        previous = result[key]
        if previous:
            require(previous[-1]["date"] < event["date"] and
                    previous[-1]["action"] != event["action"], "Ambiguous transitions")
        if event["action"] == "REVOKE":
            require(previous and previous[-1]["action"] == "APPROVE", "No approval to revoke")
        if event["action"] == "APPROVE":
            require(when < date.fromisoformat(record["expires"]) and record["validation"] == "VALID",
                    "Expired approval")
        previous.append(dict(date=event["date"], action=event["action"], reviewer_id=fingerprint(actor)))
    return result


def reconcile(registry, records):
    issues = defaultdict(set)
    copies = defaultdict(set)
    observations = defaultdict(lambda: defaultdict(set))
    statuses = defaultdict(set)
    for key, record in records.items():
        copies[record["sha256"]].add(key)
        for row in record.get("observations", []):
            subject = (record["source"], row["item"])
            observations[subject][(row["outcome"], row.get("version"))].add(key)
        if record.get("duplicates"):
            issues[key].add("REPEATED_OBSERVATION")
    for keys in copies.values():
        if len(keys) > 1:
            for key in keys:
                issues[key].add("DUPLICATE_CONTENT")
    for variants in observations.values():
        if len(variants) > 1:
            for keys in variants.values():
                for key in keys:
                    issues[key].add("CONFLICT")
    for package in registry.get("packages", []):
        for keys in package["evidence_ids"].values():
            for key in keys:
                require(key in records, "Unknown package evidence")
                statuses[key].add(package["status"])
                if package["status"] in {"UNVERIFIED", "CONFLICT", "STALE"}:
                    issues[key].add(package["status"])
    return issues, statuses


def retention(event, today, days, held):
    require(all(re.fullmatch("[0-9a-f]{64}", event[field]) for field in ("snapshot", "sha256")),
            "Invalid archive fingerprint")
    try:
        due = date.fromisoformat(event["expires"]) + timedelta(days=days)
    except OverflowError as error:
        raise ValueError("Retention date out of range") from error
    action = "HOLD" if held else "DISPOSITION_REVIEW" if today >= due else "KEEP"
    return dict(snapshot=event["snapshot"], sha256=event["sha256"], expires=event["expires"],
                due=due.isoformat(), action=action)


def assess(registry, policy, importer):
    validate("evidence-review", policy)
    require(isinstance(policy["retention_days"], int), "Integer retention required")
    today = date.fromisoformat(policy["as_of"])
    history(registry, registry["context"])
    records = {row["id"]: row for row in registry["records"]}
    require(records and set(policy["holds"]) <= records.keys(), "Missing evidence")
    actions = decisions(policy, records, importer, today)
    issues, statuses = reconcile(registry, records)
    results = []
    for key, row in sorted(records.items()):
        remaining = (date.fromisoformat(row["expires"]) - today).days
        require(date.fromisoformat(row["created"]) <= today, "Future evidence")
        expired = remaining <= 0 or row["validation"] == "EXPIRED"
        freshness = "EXPIRED" if expired else "EXPIRING" if remaining <= policy["warn_days"] else "CURRENT"
        factors = dict(current=not expired, scoped=bool(row["controls"]),
                       provenance=row["commit"] == registry["commit"] and row["revision"] == registry["revision"],
                       observed=bool(row.get("observations") or statuses[key]),
                       instruction_free=not row["instruction_flag"], reconciled=not issues[key])
        log = actions[key]
        decision = log[-1]["action"] if log else "PENDING"
        if expired:
            state = "EXPIRED"
        elif decision in {"REJECT", "REVOKE"}:
            state = {"REJECT": "REJECTED", "REVOKE": "REVOKED"}[decision]
        elif not all(factors.values()):
            state = "NEEDS_REVIEW"
        else:
            state = "APPROVED" if decision == "APPROVE" else "PENDING"
        versions = [retention(entry, today, policy["retention_days"], key in policy["holds"])
                    for entry in row["history"]]
        weighted = quality(relevance=factors["scoped"], freshness=not expired,
                           provenance_integrity=factors["provenance"] and factors["instruction_free"]
                           and row["validation"] == "VALID" and decision not in ("REJECT", "REVOKE"),
                           completeness=factors["observed"] and factors["reconciled"],
                           independent_confirmation=decision == "APPROVE")
        results.append(dict(id=key, source=row["source"], owner_id=fingerprint(identity(row["owner"])),
                            snapshot=versions[-1]["snapshot"], versions=versions, decisions=log,
                            state=state, freshness=freshness, days_remaining=remaining, factors=factors,
                            score=sum(factors.values()), quality=weighted, issues=sorted(issues[key]),
                            dependency_statuses=sorted(statuses[key])))
    return dict(contract=1, advisory=True, as_of=policy["as_of"], warn_days=policy["warn_days"],
                retention_days=policy["retention_days"], context_id=fingerprint(registry["context"]),
                revision_id=fingerprint([registry["revision"], registry["commit"]]),
                importer_id=fingerprint(identity(importer)), omitted_ids=registry["omitted_previous_ids"],
                duplicate_dependencies=registry.get("duplicates", 0), records=results)
