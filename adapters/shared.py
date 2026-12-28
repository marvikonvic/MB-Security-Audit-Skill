"""Shared VPS policy review from approved resource assignments."""
from collections import defaultdict
from scripts.evidence_io import safe_label
from scripts.report import require

RESOURCES = ("user", "database", "fpm_pool", "redis_namespace", "opensearch_index", "backup_scope")


def collect(app, name, assignments, dependencies, issues):
    for field in (*RESOURCES, "administrator", "isolation_policy", "backup_evidence"):
        value = app.get(field)
        if not isinstance(value, str) or not value.strip():
            issues.append(dict(apps=[name], field=field, status="MISSING"))
        elif field in RESOURCES:
            assignments[field, value.strip().casefold()].append(name)
    if not app.get("dependencies"):
        issues.append(dict(apps=[name], field="dependencies", status="MISSING"))
    for component, version in app.get("dependencies", {}).items():
        require(component.strip() and isinstance(version, str) and version.strip(), "Invalid dependency")
        dependencies[component.casefold()].append((name, version))


def review(bundle):
    require(bundle["contract"] == 1 and len(bundle["applications"]) >= 2, "Multiple applications required")
    names, assignments, dependencies, issues = set(), defaultdict(list), defaultdict(list), []
    for app in bundle["applications"]:
        name = app["name"]
        require(isinstance(name, str) and name.strip() and name.strip().casefold() not in names, "Duplicate application")
        names.add(name.strip().casefold())
        collect(app, name, assignments, dependencies, issues)
    for (key, _), apps in assignments.items():
        if len(apps) > 1:
            issues.append(dict(apps=apps, field=key, status="SHARED"))
    shared = []
    for name, entries in dependencies.items():
        if len(entries) > 1:
            shared.append(dict(component=name, apps=[a for a, v in entries],
                               status="DRIFT" if len({v for a, v in entries}) > 1 else "SHARED"))
    require(bundle["host"].strip(), "Host required")
    return dict(contract=1, host=safe_label(bundle["host"]), issues=issues, dependencies=shared,
                gate="REVIEW" if issues or any(d["status"] == "DRIFT" for d in shared) else "ALLOW")
