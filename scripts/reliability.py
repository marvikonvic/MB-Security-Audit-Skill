"""Local control selection, evidence policy, history and export hygiene."""
import argparse
from copy import deepcopy
from datetime import date
import re

from catalog import SPECIALIZED

VERSION = "3.1.10"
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


LEVELS = ("standard", "strict", "client")
MASK = "[REDACTED]"
IDENTITY = {"owner", "reviewer", "author", "assignee", "approved_by"}
FIELDS = (r"(?:sig|signature|api[_-]?key|x-api-key|oauth[_-]?token|access[_-]?token|refresh[_-]?token|"
          r"id[_-]?token|token|bearer|authorization|set-cookie|cookie|session[_-]?id|"
          r"phpsessid|jsessionid|connect\.sid|session|password|passwd|pwd|secret|"
          r"client[_-]?secret|credentials?|connection[_-]?string|dsn|private[_-]?key|"
          r"email|phone|mobile|user(?:[_-]?(?:id|name))?|uid|login)")
FIELD = re.compile(FIELDS, re.I)
NETWORK = [
    re.compile(r"(?i)(?<![\w.])(?:(?:10|127)\.\d{1,3}|192\.168|169\.254|172\.(?:1[6-9]|2\d|3[01]))(?:\.\d{1,3}){2}(?!\w)"),
    re.compile(r"(?i)(?<![\w:])(?:f[cd][\da-f]{2}:|fe[89ab][\da-f]:|::(?:ffff:)?)[\da-f:.]+"),
    re.compile(r"(?i)\b(?:localhost|(?:[\w-]+\.)+(?:local|internal|intranet|lan|corp|home|private|localdomain))\b"),
    re.compile(r"(?i)(?:https?|ssh)://[\w-]+(?=[:/\s]|$)"),
    re.compile(r"(?i)\b(?:owner|reviewer|assignee|author)\s*[:=]\s*[^,;\r\n]+"),
]


class ReportParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse embeds arbitrary values, including local paths, in diagnostics.
        super().error("Invalid report arguments. See --help for options.")


def redaction_option(parser):
    parser.add_argument("--redaction", choices=LEVELS, default="standard",
                        help="Report masking. CLIENT_REPORT always enforces client protection.")


MASKS = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)"), "[REDACTED]"),
    (re.compile(r"(?i)\b(?:jdbc:\S+|(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|rediss?|amqp[s]?|mssql|jdbc|sqlserver|mariadb|oracle|sqlite)://\S+)"), MASK),
    (re.compile(r"(?i)\b(?:server|data source|host|driver|initial catalog|database|accountkey)\s*=[^\r\n]+"), MASK),
    (re.compile(r"(?i)(?:[a-z]:)?[/\\](?:users|home)[/\\][^/\\\r\n]+"), MASK),
    (re.compile(r"(?i)\b(?:Basic\s+[\w+/-]{8,}={0,2}|ya29\.[\w.-]+|xox[baprs]-[\w-]+|sk-proj-[\w-]+)"), MASK),
    (re.compile(r"(?i)\b" + FIELDS + r"""["']?\s*[:=]\s*[^\r\n]+"""), MASK),
    (re.compile(r"(?<![\w])(?:\+(?:\d[ ().-]?){7,14}\d|\(\d{3}\)\s*\d{3}[ -]\d{4}|0\d{1,2}[ /.-]\d{3}[ -]?\d{3,4}|\d{3}[-. ]\d{3}[-. ]\d{4}|\d{10,15})(?!\w)"), MASK),
    (re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/@]+@"), r"\1[REDACTED]@"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"), "[REDACTED]"),
    (re.compile(r"(?i)\bbearer\s+\S+"), "[REDACTED]"),
    (re.compile(r"\b(?:gh[pousr]_|github_pat_|sk_live_|AKIA)[A-Za-z0-9_-]{8,}\b"), "[REDACTED]"),
    (re.compile(r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}"), "[REDACTED]"),
]


def redact(value, level="standard"):
    if level not in LEVELS:
        raise ValueError("Unknown redaction level")
    if isinstance(value, dict):
        clean = {}
        for key, child in value.items():
            name = redact(key, level)
            if name in clean:
                raise ValueError("Redaction produced duplicate keys")
            sensitive = isinstance(key, str) and (
                FIELD.fullmatch(key) or (level != "standard" and key.lower() in IDENTITY))
            clean[name] = MASK if sensitive else redact(child, level)
        return clean
    if isinstance(value, list):
        return [redact(item, level) for item in value]
    if isinstance(value, str):
        for pattern, replacement in MASKS:
            value = pattern.sub(replacement, value)
        if level != "standard":
            for pattern in NETWORK:
                value = pattern.sub(MASK, value)
    return value
