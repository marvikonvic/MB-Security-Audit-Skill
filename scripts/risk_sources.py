"""Extract approved local CVSS, EPSS and KEV records for explicitly linked CVEs."""
import csv
from datetime import date
from hashlib import sha256
import io
import re

from evidence_io import artifact, decode
from report import require


def signal_rows(kind, raw):
    if kind == "epss":
        lines = (line for line in io.StringIO(raw) if not line.startswith("#"))
        reader = csv.DictReader(lines)
        require(reader.fieldnames == ["cve", "epss", "percentile"], "Invalid EPSS header")
        for row in reader:
            require(None not in row, "Invalid EPSS row")
            probability, percentile = float(row["epss"]), float(row["percentile"])
            require(0 <= probability <= 1 and 0 <= percentile <= 1, "Invalid EPSS data")
            yield row["cve"], dict(probability=probability, percentile=percentile)
        return
    data = decode(raw)
    if kind == "kev":
        require(isinstance(data["vulnerabilities"], list), "Expected KEV array")
        for row in data["vulnerabilities"]:
            yield row["cveID"], dict(listed=True, added=date.fromisoformat(row["dateAdded"]).isoformat())
    else:
        require(kind == "cvss" and isinstance(data, list), "Expected CVSS excerpt")
        for row in data:
            metric = row["cvssData"]
            score = metric["baseScore"]
            require(metric["version"] in ("2.0", "3.0", "3.1", "4.0")
                    and type(score) in (float, int) and 0 <= score <= 10, "Invalid CVSS data")
            yield row["cve"], dict(version=metric["version"], base_score=score)


def import_signals(root, sources, wanted, day):
    links = {key: {} for key in wanted}
    provenance = {}
    for source in sources:
        kind = source["kind"]
        require(kind not in provenance, "Duplicate source")
        observed = date.fromisoformat(source["date"])
        require(observed <= day, "Future source")
        raw = artifact(root, source["file"])
        provenance[kind] = dict(source, sha256=sha256(raw).hexdigest())
        seen = set()
        for key, value in signal_rows(kind, raw.decode("utf-8-sig")):
            require(re.fullmatch(r"CVE-\d{4}-\d{4,}", key) and key not in seen, "Invalid or duplicate CVE")
            if kind == "kev":
                require(date.fromisoformat(value["added"]) <= observed, "KEV date after source")
            seen.add(key)
            if key in links:
                links[key][kind] = value
    return provenance, links
