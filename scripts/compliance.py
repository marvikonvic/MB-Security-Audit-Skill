"""Versioned evidence crosswalk. No certification or external calls."""
from collections import Counter, defaultdict
from pathlib import Path
import json
import re

from catalog import load_controls
from report_languages import translator

ROOT = Path(__file__).resolve().parents[1]
REVISION = "2.5.0"
LEGACY = ("ASVS", "TOP10", "API10", "CWE", "CIS", "PCI", "GDPR", "ISO27001", "NIST")
V2 = LEGACY + ('SAMM', 'MASVS', 'LLM10', 'SSDF', 'SP80053', 'SOC2', 'ISO27002', 'ISO27701', 'ISO22301', 'CISCONTROLS', 'NIS2', 'DORA')
KEYS = V2 + ("ISO27017", "ISO27018", "ISO27005", "ISO27035", "ISO42001", "ISO23894",
             "NISTPF", "AIRMF", "SP800171", "CSACCM", "SLSA", "SCORECARD", "CRA", "AIACT", "ZZPL")
EDITIONS = {"1.3.0": LEGACY, "2.0.0": V2, REVISION: KEYS}
NOTICE = ("Izbor referenci MB 2.5.0. Statusi opisuju lokalne dokaze. "
          "Nema potvrde usklađenosti, sertifikacije ili ukupnog procenta standarda.")


def unique_fields(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate mapping field")
    return obj


def registry():
    path = ROOT / "standards/crosswalk.json"
    book = json.loads(path.read_text("utf8"), object_pairs_hook=unique_fields)
    if set(book) != set(KEYS):
        raise ValueError("Unexpected framework set")
    return book


def select(value, version=REVISION):
    if version not in EDITIONS:
        raise ValueError("Unsupported crosswalk version")
    available = EDITIONS[version]
    if not isinstance(value, str):
        raise ValueError("Select a standard")
    keys = [k.strip().upper() for k in value.split(",")]
    if keys == ["ALL"]:
        return list(available)
    if len(set(keys)) != len(keys) or not set(keys) <= set(available):
        raise ValueError("Unknown or repeated standard")
    return keys


def prepare(plan, rows, additional):
    keys = select(plan.get("standard"))
    plan["standard"] = ",".join(keys)
    plan["mapping_version"] = REVISION
    if additional:
        plan["additional_references"] = additional
    tags = references(plan, registry())
    for row in rows:
        row["standard"] = tags.get(row["id"], "UNMAPPED")


def references(plan, book):
    keys = select(plan["standard"], plan.get("mapping_version", REVISION))
    links = defaultdict(list)
    for key in keys:
        section = book[key]
        for item in section["items"]:
            for code in item["controls"]:
                links[code].append(f"{key}@{section['edition']}:{item['id']}")
    for raw in plan.get("additional_references", []):
        key, _, ref = raw.partition(":")
        if key not in keys or not re.fullmatch(r"[A-Za-z0-9.()_:-]{1,64}", ref):
            raise ValueError("Use a selected standard and reference ID")
        if any(item["id"] == ref for item in book[key]["items"]):
            raise ValueError("Reference already in catalog")
    return {code: ", ".join(values) for code, values in links.items()}


def control_metadata(plan, book):
    """Build metadata from the approved plan and the actual profile tables."""
    wanted = set(plan["controls"])
    links = references(plan, book)
    policy = json.loads((ROOT / "standards/policy.json").read_text("utf8"), object_pairs_hook=unique_fields)
    required = set(plan["required"])
    details = {}
    for path in sorted((ROOT / "profiles").glob("*.md")):
        if not any(code.startswith(path.stem + ".") for code in wanted):
            continue
        lines = path.read_text("utf8").splitlines()
        category = lines[0].removeprefix("# ")
        default = next((line.split(" — ", 1)[1].split(". For each criterion")[0]
                        for line in lines if line.startswith("Suggested evidence — ")), "")
        evidence = {}
        for line in lines:
            if line.startswith("| ") and not line.startswith("| ID "):
                fields = [s.strip() for s in line.strip("|").split("|")]
                evidence[fields[0]] = fields[2] if len(fields) == 3 else default
        for code, title in load_controls(path).items():
            if code not in wanted:
                continue
            settings = policy[path.stem]
            details[code] = dict(title=title, category=category, required=code in required,
                                 environment=plan["env"], suggested_severity=settings["severity"],
                                 evidence_type=settings["type"], evidence=evidence[code],
                                 max_age_days=plan.get("max_age_days", {}).get(code),
                                 references=links.get(code, "UNMAPPED"))
    if set(details) != wanted:
        raise ValueError("Unknown local control in managed compliance plan")
    return details


def outcome(mapped, rows, decisions):
    if not mapped:
        return "UNMAPPED"
    present = [code for code in mapped if code in rows]
    if not present:
        return "OUT_OF_SCOPE"
    if any(rows[c]["status"] == "FAIL" and c not in decisions for c in present):
        return "FINDING"
    if any(c in decisions for c in present):
        return "EXCEPTION"
    if all(rows[c]["status"] == "N/A" for c in present) and len(present) == len(mapped):
        return "NOT_APPLICABLE"
    if len(present) != len(mapped) or any(rows[c]["status"] != "PASS" for c in present):
        return "REVIEW"
    return "EVIDENCED"


def assess(plan, rows, decisions):
    keys = select(plan["standard"], plan["mapping_version"])
    book = registry()
    details = control_metadata(plan, book)
    if any(row.get("standard") != details[key]["references"] for key, row in rows.items()):
        raise ValueError("Row references differ from approved mapping")
    results = {}
    for key in keys:
        section = book[key]
        items = list(section["items"])
        for extra in plan.get("additional_references", []):
            group, _, code = extra.partition(":")
            if group == key:
                items.append(dict(id=code, topic="Dodatna referenca vlasnika", controls=[]))
        results[key] = {k: v for k, v in section.items() if k != "items"}
        entries = []
        for item in items:
            codes = item["controls"]
            entries.append(dict(item, status=outcome(codes, rows, decisions),
                                missing=[c for c in codes if c not in rows],
                                records=[dict(id=c, status=rows[c]["status"], evidence=rows[c]["evidence"],
                                              decision=decisions.get(c)) for c in codes if c in rows]))
        results[key].update(items=entries, counts=dict(Counter(e["status"] for e in entries)))
    return dict(version=plan["mapping_version"], notice=notice(plan["mapping_version"], "en"),
                frameworks=results, controls=details,
                unmapped_controls=sorted(c for c, info in details.items() if info["references"] == "UNMAPPED"))


def notice(version, language):
    tr = translator(language)
    if version == REVISION:
        return tr("Selected evidence links for MB 2.5.0. MB- identifiers are local topics. "
                  "Verify applicability and editions independently. No certification or legal conclusion.",
                  "Izabrane veze dokaza za MB 2.5.0. MB- oznake su lokalne teme. "
                  "Proveri primenljivost i izdanja. Bez sertifikacije ili pravnog zaključka.")
    return tr(f"MB {version} reference selection. Local evidence only. No certification or overall score.",
              NOTICE.replace(REVISION, version))


def render(matrix, clean, language="en"):
    tr = translator(language)
    lines = [tr("# Compliance", "# Usklađenost"), notice(matrix["version"], language)]
    for key, section in matrix["frameworks"].items():
        lines.append(f"## {section['name']} · {section['edition']} ({section['kind']})")
        lines.append(section["url"])
        lines.append(" · ".join(f"{k} {v}" for k, v in section["counts"].items()))
        for item in section["items"]:
            level = " " + item["level"] if "level" in item else ""
            lines.append(f"### {key} {item['id']}{level} · {item['topic']} · {item['status']}")
            if item["missing"]:
                lines.append(tr("Outside plan — ", "Van plana — ") + ", ".join(item["missing"]))
            for record in item["records"]:
                decision = " · " + record["decision"] if record["decision"] else ""
                lines.append(f"- {record['id']} · {record['status']}{decision} · {clean(record['evidence'])}")
    if matrix["unmapped_controls"]:
        lines.append(tr("## Controls without selected references", "## Kontrole bez veze sa izabranim referencama"))
        lines.append(", ".join(matrix["unmapped_controls"]))
    return lines
