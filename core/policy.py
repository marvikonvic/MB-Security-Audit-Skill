"""Effective policy, scoped layers and independent decision reasons."""
from datetime import date
import json
import yaml
from scripts.report import ROOT, require, unique, validate
from scripts.risk import score

LAYERS = ("company", "project", "environment")


class PolicyLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        require(not self.check_event(yaml.AliasEvent), "Policy aliases are unsupported")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        return unique(self.construct_pairs(node, deep=deep))


def load_policy(raw):
    require(len(raw) <= 65536, "Oversized policy")
    loader = PolicyLoader(raw.decode("utf-8-sig"))
    try:
        value = loader.get_single_data()
    finally:
        loader.dispose()
    return validate("policy", value)


def effective(plan, preset, layers):
    presets = json.loads((ROOT/"policies/presets.json").read_text("utf8"))
    require(preset in presets and set(layers) <= set(LAYERS), "Invalid policy selection")
    values, sources = {}, {}
    for level, document in [("default", presets["default"]), (preset, presets[preset]),
                            *((k, layers[k]) for k in LAYERS if k in layers)]:
        validate("policy", document)
        if level in LAYERS:
            require(("project" in document) == (level != "company") and
                    ("environment" in document) == (level == "environment"), "Policy scope required")
        require(document.get("project", plan["project"]) == plan["project"] and
                document.get("environment", plan["env"]) == plan["env"], "Wrong policy scope")
        for group in ("policy", "evidence", "reporting"):
            for key, value in document.get(group, {}).items():
                values[key] = value
                sources[key] = level+"@"+document["version"]
    return dict(preset=preset, values=values, sources=sources)


def measures(result, rating, today):
    data, plan = result["input"], result["plan"]
    areas = data.get("release", {}).get("areas", {})
    rows = data["rows"]
    passing = {r["id"] for r in rows if r["status"] == "PASS"}
    ages = [(today-date.fromisoformat(r["observed_on"])).days if r.get("observed_on") else None
            for r in rows if r["status"] in ("PASS", "FAIL", "WARN")]
    return dict(minimum_score=rating["value"], minimum_coverage=rating["coverage"],
                    max_critical=rating["severity"]["Critical"], max_high=rating["severity"]["High"],
                    require_backup=areas.get("backup", {}).get("status") == "PASS" if areas else
                    {"BACKUP.01", "BACKUP.03"} <= passing,
                    require_rollback=areas.get("rollback", {}).get("status") == "PASS" if areas else
                    "CI.10" in passing,
                    max_age_days=max(ages) if ages and all(a is not None and a >= 0 for a in ages) else None,
                    require_commit_match=bool(plan.get("expected_commit")) and
                    plan["expected_commit"].lower() == data.get("deployed_commit", "").lower())


def decide(result, rules, today=None):
    settings = rules["values"]
    rating = score(result, {})
    measured = measures(result, rating, today or date.today())
    checks = []
    for key, value in measured.items():
        limit = settings[key]
        if limit is None:
            continue
        if key.startswith("require_"):
            passed = not limit or value
        elif key.startswith("minimum_"):
            passed = value is not None and value >= limit
        else:
            passed = value is not None and value <= limit
        checks.append(dict(rule=key, source=rules["sources"][key], expected=limit, actual=value, passed=passed))
    gate = result["gate"]
    release = result.get("release_review", {}).get("decision")
    if not all(c["passed"] for c in checks) or release == "BLOCK":
        gate = "BLOCK"
    elif gate == "ALLOW" and (settings["require_manual_approval"] or release or rating["status"] != "COMPLETE"):
        gate = "REVIEW"
    return dict(contract=1, effective=rules, checks=checks, assessment=result["gate"],
                score_status=rating["status"], release=release, policy_gate=gate,
                manual_review=settings["require_manual_approval"] or bool(release))
