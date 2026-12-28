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


def oldest_age(rows, today):
    ages = []
    for row in rows:
        if row["status"] not in ("PASS", "FAIL", "WARN"):
            continue
        if not row.get("observed_on"):
            return None
        age = (today - date.fromisoformat(row["observed_on"])).days
        if age < 0:
            return None
        ages.append(age)
    return max(ages, default=None)


def measures(result, rating, today):
    data, plan = result["input"], result["plan"]
    areas = data.get("release", {}).get("areas", {})
    passing = {r["id"] for r in data["rows"] if r["status"] == "PASS"}
    expected = plan.get("expected_commit", "").lower()
    backup = {"BACKUP.01", "BACKUP.03"} <= passing
    rollback = "CI.10" in passing
    if areas:
        backup = areas["backup"]["status"] == "PASS"
        rollback = areas["rollback"]["status"] == "PASS"
    return dict(minimum_score=rating["value"], minimum_coverage=rating["coverage"],
                max_critical=rating["severity"]["Critical"], max_high=rating["severity"]["High"],
                require_backup=backup, require_rollback=rollback,
                max_age_days=oldest_age(data["rows"], today),
                require_commit_match=bool(expected) and expected == data.get("deployed_commit", "").lower())


def rule_passes(key, value, limit):
    if key.startswith("require_"):
        return not limit or value
    if value is None:
        return False
    if key.startswith("minimum_"):
        return value >= limit
    return value <= limit


def decide(result, rules, today=None):
    settings = rules["values"]
    rating = score(result, {})
    measured = measures(result, rating, today or date.today())
    checks = []
    for key, value in measured.items():
        limit = settings[key]
        if limit is None:
            continue
        passed = rule_passes(key, value, limit)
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
