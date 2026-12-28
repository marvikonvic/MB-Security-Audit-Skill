"""Compare exact package observations for a single approved revision."""
from collections import defaultdict
import re

from evidence_formats import array, inventory, mapping, text
from report import require

ROLES = ("manifest", "lockfile", "sbom", "graph", "ci", "dependabot")
DECIMAL = re.compile(r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){1,3}")


def package_name(value, ecosystem):
    name = text(value)
    require(re.fullmatch(r"@?[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)?", name), "Package identifier")
    if ecosystem == "pip":
        return re.sub(r"[-_.]+", "-", name.lower())
    return name


def pip_requirements(raw):
    """Accept an exact, hash-pinned or plain requirements export. Never follow includes."""
    items = []
    for line in raw.replace("\\\r\n", " ").replace("\\\n", " ").splitlines():
        line = line.partition("#")[0].strip()
        if not line:
            continue
        fields = line.split()
        pin = re.fullmatch(r"([A-Za-z0-9_.-]+)==([a-zA-Z0-9._+-]+)", fields[0])
        require(pin and all(re.fullmatch(r"--hash=sha256:[0-9a-fA-F]{64}", field)
                            for field in fields[1:]), "Unsupported requirement")
        items.append({"name": pin[1], "version": pin[2]})
    require(items, "Empty requirements")
    return items


def pins(role, data):
    if role in ("sbom", "graph"):
        yield from inventory("cyclonedx" if "bomFormat" in data else "spdx", data)
    elif role == "ci" or (role in ("manifest", "lockfile") and isinstance(data, list)):
        for item in array(data):
            yield item["name"], item["version"]
    elif role == "manifest" and "require" in data:
        yield from mapping(data["require"]).items()
    elif role == "manifest" and "dependencies" in data:
        yield from mapping(data["dependencies"]).items()
    elif role == "lockfile" and "lockfileVersion" in data:
        require(data["lockfileVersion"] in (2, 3), "Unsupported lockfile")
        for path, item in mapping(data["packages"]).items():
            if path:
                yield item.get("name") or path.split("node_modules/")[-1], item["version"]
    elif role == "lockfile" and isinstance(data.get("packages"), list):
        for item in data["packages"]:
            yield item["name"], item["version"]
    else:
        yield from mapping(data["pins"]).items()


def alert_record(alert, ecosystem):
    dep = alert["dependency"]
    require(dep["package"]["ecosystem"] == ecosystem, "Alert ecosystem mismatch")
    name = package_name(dep["package"]["name"], ecosystem)
    state = alert["state"]
    require(state in {"open", "fixed", "dismissed", "auto_dismissed"}, "Unknown alert state")
    vuln = alert["security_vulnerability"]
    patch = vuln.get("first_patched_version") or {}
    identifier = text(alert["security_advisory"]["ghsa_id"])
    require(re.fullmatch(r"[A-Za-z0-9_.-]+", identifier), "Alert ID")
    version = dep.get("version_requirement") or ""
    require(isinstance(version, str) and len(version) <= 120, "Invalid version requirement")
    if patch:
        text(patch["identifier"])
    path = text(dep["manifest_path"])
    require(not path.startswith(("/", "\\")) and ".." not in path.split("/") and ":" not in path,
            "Invalid alert manifest")
    return name, dict(id=identifier, manifest=path, state=state, affected=text(vuln["vulnerable_version_range"]),
                      reported=re.sub(r"^={1,2} *", "", version.strip()),
                      patched=patch.get("identifier"))


def compare(left, right):
    if not all(isinstance(v, str) and DECIMAL.fullmatch(v) for v in (left, right)):
        return None
    def parts(value):
        return tuple(map(int, value.split("."))) + (0,) * (3 - value.count("."))
    return (parts(left) > parts(right)) - (parts(left) < parts(right))


def classify(version, alert):
    # A fix boundary by itself is insufficient for disjoint or bounded ranges.
    if alert["state"] not in {"open", "fixed"}:
        return "UNVERIFIED"
    match = re.fullmatch(r"(<|<=|=|==)\s*([0-9.]+)", alert["affected"].strip())
    if not match:
        return "UNVERIFIED"
    operator, bound = match.groups()
    result = compare(version, bound)
    if result is None:
        return "UNVERIFIED"
    def affected(order):
        if operator == "<":
            return order < 0
        return order <= 0 if operator == "<=" else order == 0
    if affected(result):
        return "CONFIRMED" if alert["state"] == "open" else "CONFLICT"
    if compare(version, alert["patched"]) not in (0, 1):
        return "UNVERIFIED"
    if alert["state"] == "fixed":
        return "FIXED"
    old = compare(alert["reported"], bound)
    if alert["state"] == "open" and old is not None and affected(old):
        return "STALE"
    return "UNVERIFIED"


def review(packages, alerts):
    results = []
    for name in sorted(packages.keys() | alerts.keys()):
        sources = packages[name]
        versions = {v for values in sources.values() for v in values}
        missing = [role for role in ROLES[:-1] if not sources.get(role)]
        statements = alerts[name]
        for alert in statements or [None]:
            if len(versions) > 1:
                status = "CONFLICT"
            elif missing or not alert:
                status = "UNVERIFIED"
            else:
                status = classify(next(iter(versions)), alert)
            reasons = {
                "CONFLICT": "Package versions or alert state disagree.",
                "UNVERIFIED": "Missing evidence, absent alert or unsupported version range.",
                "CONFIRMED": "All inventories agree on a version covered by the open alert.",
                "FIXED": "A fixed alert and the verified version agree on remediation.",
                "STALE": "The open alert cites an older affected pin. All inventories agree on a patched version.",
            }
            results.append(dict(package=name, status=status, reason=reasons[status], missing=missing,
                                sources={key: sorted(values) for key, values in sources.items()}, alert=alert))
    require(results, "No dependency observations")
    return results


class Reconciliation:
    def __init__(self, ecosystem):
        self.ecosystem = ecosystem
        self.packages = defaultdict(lambda: defaultdict(set))
        self.alerts = defaultdict(list)
        self.duplicates = 0
        self.links = defaultdict(lambda: defaultdict(set))
        self.count = 0

    def track(self, name, role, evidence_id):
        self.count += 1
        require(self.count <= 10000, "Package observation limit")
        self.links[name][role].add(evidence_id)

    def add(self, role, data, evidence_id):
        if role == "dependabot":
            for row in array(data):
                name, alert = alert_record(row, self.ecosystem)
                self.track(name, role, evidence_id)
                if alert in self.alerts[name]:
                    self.duplicates += 1
                else:
                    self.alerts[name].append(alert)
        else:
            for raw, version in pins(role, data):
                name = package_name(raw, self.ecosystem)
                self.track(name, role, evidence_id)
                version = text(version)
                require(re.fullmatch(r"[a-zA-Z0-9._+-]+", version), "Use exact pins")
                bucket = self.packages[name][role]
                self.duplicates += int(version in bucket)
                bucket.add(version)
