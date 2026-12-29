"""Read control tables consistently for planning and package checks."""
from pathlib import Path
import re

SPECIALIZED = {
    "magento-marketplace": ["MEX", "MARKET"],
    "erp-integration": ["ERP"],
    "saas": ["SAAS"],
    "payment-gateway": ["EC", "PAY"],
    "adobe-commerce": ["MEX", "MAG", "EC", "ADOBE"],
    "hyva-checkout": ["MEX", "HYVA", "EC", "HYVAC"],
    "symfony": ["SYMFONY"],
    "laminas": ["LAMINAS"],
    "rest-api": ["REST"],
    "graphql": ["GQL"],
    "email": ["EMAIL"],
    "object-storage": ["S3"],
    "cpanel": ["CPANEL"],
    "supply-chain": ["SUPPLY"],
    "ai-application": ["AI"],
    "edge": ["CF", "EDGE"],
    "ovh": ["LINUX", "OVH"],
    "ngpol": ["NGINX", "NGPOL"],
    "httpd": ["APACHE", "HTTPD"],
    "fpm": ["LINUX", "FPM"],
    "mysql": ["DB", "MYSQL"],
    "maria": ["DB", "MARIA"],
    "kv": ["REDIS", "KV"],
    "osidx": ["SEARCH", "OSIDX"],
    "elastic": ["SEARCH", "ELASTIC"],
    "vcl": ["VARNISH", "VCL"],
    "amqp": ["QUEUE", "AMQP"],
    "k8s": ["DOCKER", "K8S"],
    "gha": ["CI", "GHA"],
    "glci": ["CI", "GLCI"],
    "oidc": ["AUTH", "OIDC"],
    "mfa": ["AUTH", "MFA"],
    "hook": ["REST", "HOOK"],
    "ret": ["PRIV", "RET"],
    "dr": ["BACKUP", "DR"],
}
NEW_CODES = {codes[-1] for codes in SPECIALIZED.values()}
PROFILE_COUNT = 61
CONTROL_COUNT = 455


def load_controls(path: Path):
    return {key: row[0] for key, row in load_rows(path).items()}


def load_rows(path: Path):
    """Return ordered IDs and criteria. Require evidence for each row."""
    code = path.stem
    text = path.read_text("utf-8")
    specialized = code in NEW_CODES
    if specialized:
        for label in ("Control owner", "Applicability"):
            if not any(line.startswith(f"**{label}** — ") and line.split("—", 1)[1].strip()
                       for line in text.splitlines()):
                raise ValueError(f"Missing {label} in {code}")
    controls = {}
    for line in text.splitlines():
        if not line.startswith("| ") or line.startswith("| ID "):
            continue
        fields = [field.strip() for field in line.strip("|").split("|")]
        if len(fields) != 3 or not all(fields):
            raise ValueError(f"Invalid control or missing evidence in {code}")
        key, criterion = fields[:2]
        if not re.fullmatch(rf"{re.escape(code)}\.\d{{2}}", key) or key in controls:
            raise ValueError(f"Invalid or duplicate control in {code}")
        controls[key] = (criterion, fields[2])
    expected = 10 if code == "EMAIL" else 7
    if not controls or (specialized and len(controls) != expected):
        raise ValueError(f"Incomplete control table in {code}")
    return controls
