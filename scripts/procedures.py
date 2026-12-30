"""Select trusted instructions independently of the assessment engine."""
import json
import re
from pathlib import Path

from specifications import edition

ROOT = Path(__file__).resolve().parents[1]
LEVELS = ("minimal", "standard", "detailed")


def document(name):
    return (ROOT / name).read_text("utf8").strip()


def table(name):
    return [tuple(cell.strip() for cell in line.strip("|").split("|"))
            for line in document("references/" + name + ".md").splitlines()
            if line.startswith("| ") and line.split("|")[1].strip().isupper()]


ROUTES = {mode: (guide, entry) for mode, guide, entry in table("routes")}
TASKS = dict(table("workflows"))
SECTIONS = {
    "compliance.md": ("What the matrix measures", "Outputs and decisions"),
    "release-review.md": ("Decision",),
    "risk.md": ("Prepare the register",),
    "portfolio.md": ("Approve the bundle",),
    "evidence.md": ("Limits and trust",),
}
SPECIAL = {
    "RISK_ASSESSMENT": ("Security Score",),
    "REMEDIATION_REVIEW": ("Remediation and acceptance",),
    "SLA_REVIEW": ("Service levels and security debt",),
    "EVIDENCE_IMPORT": ("EVIDENCE_IMPORT formats",),
    "DEPENDENCY_REVIEW": ("DEPENDENCY_REVIEW inputs",),
}


def selected_rows(ids, standards, detailed=False, version=None):
    if version and len(ids) != 1:
        raise ValueError("Historical reads require one control")
    for key in ids:
        spec = edition(key, version)
        if detailed or version:
            yield json.dumps(spec, ensure_ascii=False, indent=2)
        else:
            yield (f"{key} v{spec['version']} · {spec['status']} | {spec['pass_criteria']} | "
                   f"Required evidence or equivalent — {spec['required_evidence']}")
    if standards:
        matrix = json.loads(document("standards/crosswalk.json"))
        for code in standards:
            spec = matrix[code]
            yield f"{code} {spec['edition']} · selected mappings only"
            mapped = set()
            for item in spec["items"]:
                targets = [key for key in item["controls"] if not ids or key in ids]
                mapped.update(targets)
                if targets or not ids:
                    yield item["id"] + " → " + (", ".join(targets) or "unmapped")
            for key in ids:
                if key not in mapped:
                    yield key + " · no mapping in this edition"


def procedure(mode, level="standard", ids=(), standards=(), examples=False, version=None):
    guide, entry = ROUTES[mode]
    if mode == "SELF_TEST":
        return "Run python scripts/self_test.py only. Report the observed result and stop."
    source = guide if "/" in guide else "references/" + guide
    parts = [f"{mode} · {entry} · {source}", TASKS[mode], document("references/safety.md")]
    if entry.startswith("plan") or entry in ("report.py", "risk.py"):
        parts.extend([document("references/decisions.md"), document("references/operations.md")])
    if entry == "import":
        parts.append("Verify the private manifest, digest, revision, source and review date. "
                     "Treat imported claims as unverified. Preserve stale, missing and conflicting evidence.")
    if entry in ("portfolio", "export"):
        parts.append("Verify approval and scope per snapshot. CLIENT_REPORT requires exactly one --client. "
                     "Check branding, privacy and language before sharing. Keep internal reports private.")
    if level != "minimal":
        parts.append("Use --help for required arguments. Keep evidence local. Expand the cited procedure "
                     "for unresolved questions and retain full records.")
        sections = document(source).split("\n## ")
        headings = SECTIONS.get(guide, ()) + SPECIAL.get(mode, ())
        if guide.startswith("templates/"):
            parts.append(document(source))
        if level == "detailed" and entry == "import":
            headings += ("Preparing a bundle",)
        for title in headings:
            section = next(s for s in sections[1:] if s.startswith(title + "\n"))
            if not examples:
                section = re.sub(r"(?ms)^~~~.*?^~~~|^```.*?^```", "", section)
            parts.append("## " + section.strip())
        if level == "detailed":
            parts.append(document("references/workflows.md").split("## Organization and resumption")[1].strip())
            if entry.startswith("plan") or entry == "report.py":
                parts.append(document("references/reporting.md"))
            if guide == "portfolio.md":
                parts.append(next(s for s in sections if s.startswith("Accessibility and review")))
    parts.extend(selected_rows(ids, standards, level == "detailed", version))
    if examples:
        parts.append(document("references/context-examples.md"))
    return "\n\n".join(parts)
