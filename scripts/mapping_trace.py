"""Offline, version-bound compliance evidence. No decisions about legal conformity."""
from datetime import date
import json
from pathlib import Path

from private_io import read_bytes
from evidence_trust import fingerprint
from specifications import criterion, edition

ROOT = Path(__file__).resolve().parents[1] / "standards"
REVISION = "3.1.6"
PREVIOUS = "3.1.5"
BOOK = "9123897520ca1439692b27d8862bc6a4e06d3dca0d55fbe057ccd39a5120006a"
REVIEW = "11d4825ce24f38efd5c730d73aa075476bb5fabffb787028b01b31852797c7db"
PREVIOUS_REVIEW = "1f3dfc2fbbbd9d2ad2fe44dc1c0ba814b77ca6af7b3cc1ad13ec9bfe66551001"
ARCHIVE = "23b929aaa388bae331743c98517093f87b4885eda17536a6442e484c16199702"


def reconcile(book, review):
    """Reject incomplete, contradictory or stale receipts before deriving evidence."""
    if review["version"] != REVISION or set(book) != set(review["frameworks"]):
        raise ValueError("Unexpected mapping edition or framework set")
    date.fromisoformat(review["reviewed_on"])
    used = set()
    for key, section in book.items():
        scope = review["frameworks"][key]
        if (section["edition"] != scope["edition"] or section["url"] != scope["source"]
                or not scope["applicability"].strip() or not scope["limitations"].strip()):
            raise ValueError(f"Conflicting scope or source for {key}")
        refs = scope["references"]
        ids = [item["id"] for item in section["items"]]
        if len(ids) != len(set(ids)) or set(ids) != set(refs):
            raise ValueError(f"Missing or duplicate reference in {key}")
        for item in section["items"]:
            ref = refs[item["id"]]
            codes = item["controls"]
            if len(set(codes)) != len(codes) or set(codes) != set(ref["links"]):
                raise ValueError(f"Missing or duplicate link in {key}")
            if item["topic"] != ref["topic"]:
                raise ValueError(f"Conflicting topic in {key}")
            for code, link in ref["links"].items():
                if link["role"] not in ("CONTEXT", "SUPPORTING") or not link["rationale"].strip():
                    raise ValueError(f"Invalid mapping rationale for {code}")
                used.add(code)
    if used != set(review["controls"]):
        raise ValueError("Missing or obsolete mapped control")
    for code, pin in review["controls"].items():
        row = edition(code)
        if row["review_required"] or pin != dict(version=row["version"], criterion_sha256=criterion(row)):
            raise ValueError(f"Obsolete mapping for {code}")
    if fingerprint(book) != BOOK or fingerprint(review) != REVIEW:
        raise ValueError("Mapping review does not match the released edition")


def load(version, unique):
    if version not in (PREVIOUS, REVISION):
        book = json.loads(read_bytes(ROOT / "crosswalk-2.5.0.json", root=ROOT), object_pairs_hook=unique)
        if fingerprint(book) != ARCHIVE:
            raise ValueError("Historical mapping changed")
        return book, None
    book = json.loads(read_bytes(ROOT / "crosswalk.json", root=ROOT), object_pairs_hook=unique)
    if version == PREVIOUS:
        saved = read_bytes(ROOT / "mapping-review-3.1.5.json", root=ROOT)
        review = json.loads(saved, object_pairs_hook=unique)
        if fingerprint(book) != BOOK or fingerprint(review) != PREVIOUS_REVIEW:
            raise ValueError("Historical mapping review changed")
        return book, review
    review = json.loads(read_bytes(ROOT / "mapping-review.json", root=ROOT), object_pairs_hook=unique)
    try:
        reconcile(book, review)
    except (KeyError, AttributeError, TypeError) as exc:
        raise ValueError("Incomplete mapping record") from exc
    return book, review


def describe(review, frameworks):
    controls, scopes, gaps = {}, {}, {}
    for key, section in frameworks.items():
        scope = review["frameworks"][key]
        refs = {}
        for item in section["items"]:
            ref = item["id"]
            links = scope["references"].get(ref, {}).get("links", {})
            supporting = [k for k, link in links.items() if link["role"] == "SUPPORTING"]
            for code in links:
                if code not in controls:
                    pin = review["controls"][code]
                    row = edition(code, pin["version"])
                    controls[code] = dict(pin, applicability=row["applicability"],
                                          required_proof=row["required_evidence"])
            name = f"{key}:{ref}"
            if not links:
                gaps[name] = "NO_MAPPING"
            elif not supporting:
                gaps[name] = "CONTEXT_ONLY"
            elif item["missing"]:
                gaps[name] = "OUTSIDE_PLAN" if len(item["missing"]) == len(links) else "PARTIAL_SCOPE"
            elif item["status"] not in ("EVIDENCED", "NOT_APPLICABLE"):
                gaps[name] = item["status"]
            refs[ref] = links
        scopes[key] = dict(applicability=scope["applicability"], limitations=scope["limitations"],
                           references=refs)
    return dict(reviewed_on=review["reviewed_on"], review_sha256=fingerprint(review), scopes=scopes,
                controls=controls, gaps=gaps)


def snapshot(matrix):
    """Keep evidence and CI state out of the standard comparison."""
    trace = matrix.get("trace")
    sources = {}
    for key, section in matrix["frameworks"].items():
        scope = trace["scopes"][key] if trace else None
        references = {}
        for item in section["items"]:
            ref = item["id"]
            # A translated topic or revised proof text does not change a relationship.
            roles = {code: "SUPPORTING" for code in item["controls"]}
            if scope:
                roles = {code: link["role"] for code, link in scope["references"][ref].items()}
            references[ref] = fingerprint([item.get("level"), roles])
        sources[key] = dict(edition=section["edition"], references=references)
    return dict(version=matrix["version"], sources=sources)


def compare(previous, current):
    if not previous:
        return {"state": "NO_MAPPING_BASELINE", "changes": {}}
    changes = {}
    before, after = previous["sources"], current["sources"]
    for key in sorted(before.keys() | after.keys()):
        if key not in before or key not in after:
            changes[key] = "SELECTION_ADDED" if key in after else "SELECTION_REMOVED"
            continue
        if before[key]["edition"] != after[key]["edition"]:
            changes[key] = "SOURCE_EDITION_CHANGED"
        left, right = before[key]["references"], after[key]["references"]
        for ref in sorted(left.keys() | right.keys()):
            if left.get(ref) != right.get(ref):
                changes[f"{key}:{ref}"] = "MAPPING_CHANGED"
    changed = bool(changes) or previous["version"] != current["version"]
    return dict(state="CHANGED" if changed else "UNCHANGED", changes=changes,
                previous_version=previous["version"])
