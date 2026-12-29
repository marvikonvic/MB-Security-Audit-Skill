"""Reconcile a bounded SPDX or CycloneDX projection with approved product identities."""
from datetime import date, datetime, timezone
import re

from evidence_formats import inventory
from report import require, validate


def component_index(snapshot):
    components = {}
    for item in snapshot["components"]:
        product = item["product"]
        require(product not in components and product.endswith("@" + item["version"]),
                "Duplicate component or inconsistent product version")
        components[product] = (item["name"], item["version"])
    return components


def package_ids(source, document):
    if source == "spdx":
        for item in document["packages"]:
            refs = [ref["referenceLocator"] for ref in item.get("externalRefs", [])
                    if ref["referenceType"] == "purl"]
            require(len(refs) <= 1, "Ambiguous package identifier")
            yield refs[0] if refs else None
    else:
        for item in document["components"]:
            yield item.get("purl")
            yield from package_ids(source, {"components": item.get("components", [])})


def reconcile(document, expected):
    source = "cyclonedx" if "bomFormat" in document else "spdx"
    require(not ("bomFormat" in document and ("spdxVersion" in document or "sbom" in document)),
            "Ambiguous SBOM")
    doc = document.get("sbom", document) if source == "spdx" else document
    records = list(inventory(source, document))
    require(0 < len(records) <= 10000, "Empty or oversized component list")
    identities = {}
    for product, pair in expected.items():
        identities.setdefault(pair, []).append(product)
    matched = set()
    duplicates = unknown = unbound = 0
    for pair, product in zip(records, package_ids(source, doc), strict=True):
        if product is None:
            unbound += 1
            options = identities.get(pair, [])
            product = options[0] if len(options) == 1 else None
        if expected.get(product) != pair:
            unknown += 1
        elif product in matched:
            duplicates += 1
        else:
            matched.add(product)
    return dict(format=source, edition=doc.get("specVersion") if source == "cyclonedx" else doc["spdxVersion"],
                matched=len(matched), missing=sorted(expected.keys() - matched), unexpected=unknown,
                duplicates=duplicates, missing_purl=unbound)


def lifecycle(document, products, day, warn_days):
    validate("lifecycle", document)
    records = {row["product"]: row for row in document["records"]}
    require(len(records) == len(document["records"]) and records.keys() <= products.keys(),
            "Duplicate or out-of-scope support record")
    results = []
    for product in sorted(products):
        row = records.get(product)
        if row is None:
            results.append(dict(product=product, status="UNKNOWN", stale=True))
            continue
        start, refresh = (date.fromisoformat(row[field]) for field in ("checked", "refresh"))
        require(start <= day and start < refresh, "Invalid support observation")
        remaining = (date.fromisoformat(row["eol"]) - day).days if row["eol"] else None
        if remaining is None:
            status = "UNKNOWN"
        elif remaining <= 0:
            status = "EOL"
        elif remaining <= warn_days:
            status = "ENDING_SOON"
        else:
            status = "SUPPORTED"
        results.append(dict(row, status=status, days_remaining=remaining, stale=day >= refresh))
    return results


def vex(document, products, day):
    require(document["@context"] == "https://openvex.dev/ns/v0.2.0" and
            type(document["version"]) is int and document["version"] > 0 and
            all(isinstance(document[k], str) and document[k].strip() for k in ("@id", "author"))
            and isinstance(document["statements"], list), "Invalid OpenVEX header")
    stamp = datetime.fromisoformat(document["timestamp"])
    require(stamp.tzinfo and stamp.astimezone(timezone.utc).date() <= day, "Invalid VEX date")
    results = {}
    for statement in document["statements"]:
        if "timestamp" in statement:
            issued = datetime.fromisoformat(statement["timestamp"])
            require(issued.tzinfo and issued <= stamp, "Invalid statement date")
        issue = statement["vulnerability"]["name"]
        status = statement["status"]
        require(re.fullmatch(r"[A-Za-z0-9_.:-]{1,96}", issue) and isinstance(statement["products"], list)
                and statement["products"] and
                status in {"affected", "under_investigation", "fixed", "not_affected"}, "Invalid VEX statement")
        if status == "affected":
            require(isinstance(statement.get("action_statement"), str) and
                    statement["action_statement"].strip(), "Missing action")
        if status == "not_affected":
            reasons = {"component_not_present", "vulnerable_code_not_present", "vulnerable_code_not_in_execute_path",
                       "vulnerable_code_cannot_be_controlled_by_adversary", "inline_mitigations_already_exist"}
            impact = statement.get("impact_statement")
            require(statement.get("justification") in reasons or isinstance(impact, str) and impact.strip(),
                    "Missing rationale")
        for target in statement["products"]:
            product = target["@id"]
            require(product in products and (product, issue) not in results and not target.get("subcomponents"),
                    "Unknown, conflicting or unsupported VEX product")
            results[product, issue] = status
    return [dict(product=p, vulnerability=v, status=status) for (p, v), status in sorted(results.items())]
