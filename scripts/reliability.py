"""Local control selection, evidence policy, history and export hygiene."""
from copy import deepcopy
from datetime import date
import re

from catalog import SPECIALIZED

VERSION = "3.1.4"
CATALOG = "2.0"
SUPPORTED_CATALOGS = {"1.1", "1.2", CATALOG}
COMMON = ["AUTH", "APP", "DEP", "SEC", "PRIV", "CI"]
PLATFORMS = {
    **SPECIALIZED,
    "php": [],
    "magento2": ["MEX", "MAG", "EC"],
    "magento2-extension": ["MEX"],
    "wordpress": ["WPL", "WP"],
    "wordpress-plugin": ["WPL"],
    "woocommerce": ["WPL", "WP", "WOO", "EC"],
    "laravel": ["LAR"],
}


def select_profiles(meta, available):
    platform = meta.get("platform")
    if not isinstance(platform, str) or platform not in PLATFORMS or set(meta) - {"platform", "services", "deployed", "sends_email"}:
        raise ValueError("Unsupported project metadata")
    services = meta.get("services", [])
    deployed = meta.get("deployed", False)
    if not isinstance(services, list) or type(deployed) is not bool:
        raise ValueError("Invalid services or deployed flag")
    if not all(isinstance(key, str) and key in available for key in services):
        raise ValueError("Unknown service profile")
    sends_email = meta.get("sends_email", False)
    if type(sends_email) is not bool:
        raise ValueError("Invalid sends_email flag")
    selected = COMMON + PLATFORMS[platform] + services
    if sends_email:
        selected.append("EMAIL")
    if deployed:
        selected.append("WEB")
    if not set(selected).issubset(available):
        raise ValueError("Required profile is missing")
    return list(dict.fromkeys(selected))


def check_evidence(plan, data):
    day = date.fromisoformat(data["run_date"])
    limits = plan.get("max_age_days", {})
    if set(limits) - set(plan["controls"]):
        raise ValueError("Age policy outside plan")
    target = plan.get("expected_commit")
    if target and target.lower() != data.get("deployed_commit", "").lower():
        raise ValueError("Deployment commit missing or different")
    if day > date.today() and limits:
        raise ValueError("Future assessment date")
    for row in data["rows"]:
        age = limits.get(row["id"])
        observed = row.get("observed_on")
        if observed and date.fromisoformat(observed) > day:
            raise ValueError("Evidence dated after assessment")
        if age is None or row["status"] not in ("PASS", "WARN", "FAIL"):
            continue
        if not observed or (max(day, date.today()) - date.fromisoformat(observed)).days > age:
            raise ValueError("Missing or expired evidence. Refresh it or record MANUAL.")


def migrate(base):
    """Preserve the original 200 control IDs and history across additive catalog changes."""
    copy = deepcopy(base)
    if copy["version"] == 1:
        copy.update(version=2, catalog=CATALOG)
        for record in copy["records"]:
            record["history"] = [event(record)]
    if copy.get("catalog") not in SUPPORTED_CATALOGS or copy["version"] != 2:
        raise ValueError("Unsupported baseline catalog")
    copy["catalog"] = CATALOG
    for record in copy["records"]:
        if record["history"][-1] != event(record):
            raise ValueError("History differs from current record")
    return copy


def event(record):
    return {k: record[k] for k in ("revision", "severity", "state")}


def update_history(records, previous):
    for key, record in records.items():
        history = list(previous.get(key, {}).get("history", []))
        current = event(record)
        if not history or history[-1] != current:
            history.append(current)
        record["history"] = history


def group_issues(issues, decisions):
    """Group by explicit shared reference, keeping independent control decisions."""
    from control_quality import distinct
    issues = list(issues)
    distinct([row["id"] for row in issues])
    groups = {}
    for row in issues:
        key = (row.get("issue_ref", row["id"]), "issue_ref" in row,
               decisions.get(row["id"], "OPEN"), row["status"])
        if key not in groups:
            groups[key] = dict(row, controls=[])
        groups[key]["controls"].append(row["id"])
    return list(groups.values())


MASKS = [
    (re.compile(r"(?i)\b(?:client_secret|private_key|refresh_token|x-api-key|sessionid|signature|sig)[\"']?\s*[:=]\s*[^\r\n]+"), "[REDACTED]"),
    (re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/@]+@"), r"\1[REDACTED]@"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"), "[REDACTED]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"), "[REDACTED]"),
    (re.compile(r"(?i)\b(?:authorization|cookie|set-cookie)\s*[:=]\s*[^\r\n]+"), "[REDACTED]"),
    (re.compile(r"""(?i)\b(?:password|passwd|secret|token|api[_-]?key|access[_-]?token)["']?\s*[:=]\s*[^\r\n]+"""), "[REDACTED]"),
    (re.compile(r"(?i)\bbearer\s+\S+"), "[REDACTED]"),
    (re.compile(r"\b(?:gh[pousr]_|github_pat_|sk_live_|AKIA)[A-Za-z0-9_-]{8,}\b"), "[REDACTED]"),
    (re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}"), "[REDACTED]"),
]


def redact(value):
    if isinstance(value, dict):
        clean = {}
        for key, child in value.items():
            name = redact(key)
            if name in clean:
                raise ValueError("Redaction produced duplicate keys")
            clean[name] = redact(child)
        return clean
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        for pattern, replacement in MASKS:
            value = pattern.sub(replacement, value)
    return value
