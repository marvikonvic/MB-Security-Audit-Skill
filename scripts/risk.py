"""Read-only risk assessment, remediation and SLA reporting from trusted records."""
import argparse
import csv
from collections import Counter
from datetime import date, datetime, timezone
import json
from pathlib import Path

from private_io import private_dir, staging, write_new
from catalog import load_controls
from control_quality import distinct
from scorecard import explain
from precision import CONFIDENCE
from evidence_io import decode, local_file
from reliability import VERSION, redact
from report import ROOT, DONE, RANK, clean, evaluate, index, require, validate
from risk_sources import import_signals
from risk_workflow import SLA, iso, replay

MODES = ("RISK_ASSESSMENT", "REMEDIATION_REVIEW", "SLA_REVIEW")
WEIGHTS = dict(identity=20, data=15, dependencies=15, infrastructure=15,
               application=15, deployment=10, recovery=5, documentation=5)
PROFILES = {
    "identity": {"AUTH", "OIDC", "MFA"},
    "data": {"PRIV", "SEC", "DB", "RET", "MYSQL", "MARIA", "S3"},
    "dependencies": {"DEP", "SUPPLY"},
    "infrastructure": {"WEB", "LINUX", "NGINX", "APACHE", "DOCKER", "CF", "CPANEL",
                       "EDGE", "OVH", "NGPOL", "HTTPD", "FPM", "KV", "OSIDX", "ELASTIC",
                       "VCL", "AMQP", "K8S", "REDIS", "SEARCH", "VARNISH", "QUEUE", "EMAIL"},
    "deployment": {"CI", "GHA", "GLCI"},
    "recovery": {"BACKUP", "DR"},
    "documentation": {"MARKET"},
}

PENALTY = dict(zip(RANK, (100, 75, 50, 25, 10), strict=True))


def average(values):
    return round(sum(values) / len(values), 2) if values else None


def area_for(key, overrides):
    if key in overrides:
        return overrides[key]
    prefix = key.split(".")[0]
    return next((name for name, group in PROFILES.items() if prefix in group), "application")


def score(result, config):
    distinct([row["id"] for row in result["input"]["rows"]])
    weights = {**WEIGHTS, **config.get("weights", {})}
    require(set(weights) == set(WEIGHTS) and all(type(w) is int and w > 0 for w in weights.values())
            and sum(weights.values()) == 100, "Use positive area weights totaling 100")
    overrides = config.get("areas", {})
    require(set(overrides) <= set(result["plan"]["controls"]), "Unknown area override")
    threshold = config.get("minimum_coverage", 90)
    points = {area: [] for area in weights}
    applicable = Counter()
    confidence, severity = [], Counter()
    for row in result["input"]["rows"]:
        area = area_for(row["id"], overrides)
        if row["status"] != "N/A":
            applicable[area] += 1
        if row["status"] not in DONE:
            continue
        if row["status"] == "PASS":
            value = 100
        else:
            severity[row["severity"]] += 1
            confidence.append(CONFIDENCE[row["confidence"]])
            factor = 0.5 if row["status"] == "WARN" else 1
            value = 100 - factor * PENALTY[row["severity"]]
        points[area].append(value)

    total = sum(weights[a] for a in points if points[a])
    areas = {}
    for name, values in points.items():
        contribution = sum(values) * weights[name] / len(values) / total if values and total else 0
        areas[name] = dict(weight=weights[name], applicable=applicable[name], evaluated=len(values),
                           score=average(values), contribution=round(contribution, 6))
    coverage = result["coverage"]["percent"]
    rating = round(sum(a["contribution"] for a in areas.values()), 2) if total else None
    return dict(value=rating, areas=areas, **explain(result, threshold, rating),
                coverage=coverage, minimum_coverage=threshold, confidence=average(confidence),
                severity={key: severity[key] for key in RANK}, previous=None, delta=None)


def debt(items, changes):
    active = [r for r in items if r["state"] not in {"CLOSED", "FALSE_POSITIVE"}]
    return dict(unresolved=len(active), average_age_hours=average([r["age_hours"] for r in active]),
                average_fix_hours=average([r["fix_hours"] for r in items if r["fix_hours"] is not None]),
                estimated_hours=round(sum(r["effort_hours"] for r in active), 2),
                repeats=sum(changes.get(r["id"]) == "EXISTING" or
                            any(e["action"] == "REOPENED" for e in r["history"]) for r in items),
                regressions=sum(status == "REGRESSION" for status in changes.values()))


def service_levels(items):
    counts = Counter(r["sla"] for r in items)
    due = counts["MET"] + counts["MISSED"] + counts["OVERDUE"]
    return dict(counts=dict(counts), compliance=round(100 * counts["MET"] / due, 2) if due else None,
                overdue=[r["id"] for r in items if r["sla"] == "OVERDUE"],
                extensions=sum(len(r["extensions"]) for r in items),
                escalations=sum(len(r["escalations"]) for r in items))


def compare_previous(previous, current, now):
    if previous is None:
        return []
    require(previous["contract"] == 1 and all(previous[k] == current[k] for k in ("project", "env"))
            and previous["revision"] == current["base_ref"] != current["revision"],
            "Previous risk review must match base_ref")
    require(datetime.fromisoformat(previous["as_of"]) <= now, "Future snapshot")
    prior_items = index(previous["findings"])
    current_items = index(current["findings"])
    for key, old in prior_items.items():
        if key not in current_items:
            require(old["state"] == "CLOSED" or key not in current["scope"],
                    "Prior in-scope item needs a disposition")
            continue
        updated = current_items[key]
        require(old["opened"] == updated["opened"]
                and redact(updated["events"][:len(old["events"])]) == old["events"],
                "Prior remediation history must be preserved")
    current["outside_scope"] = sorted(key for key in prior_items if key not in current["scope"]
                                      and prior_items[key]["state"] != "CLOSED")
    last = previous["score"]
    rating = current["score"]
    rating["previous"] = last["value"]
    if (previous["scope"] == current["scope"] and previous["weights"] == current["weights"]
            and last["status"] == rating["status"] == "COMPLETE"
            and last["minimum_coverage"] == rating["minimum_coverage"]):
        rating["delta"] = round(rating["value"] - last["value"], 2)
    prior = previous["trend"]
    require(prior and prior[-1]["revision"] == previous["revision"]
            and current["revision"] not in {event["revision"] for event in prior}, "Invalid release trend")
    return list(prior)


def assess(mode, plan, data, config, root, base=None, exceptions=None, previous=None, now=None):
    now = now or datetime.now(timezone.utc)
    require(mode in MODES, "Unknown review mode")
    validate("risk", config)
    result, _ = evaluate(plan, data, base, exceptions)
    require(all(plan[key] == config[key] for key in ("project", "env", "revision")), "Risk scope mismatch")
    day = date.fromisoformat(data["run_date"])
    require(day <= now.date(), "Future assessment")
    known = {key for profile in (ROOT / "profiles").glob("*.md") for key in load_controls(profile)}
    rows = index(data["rows"])
    require(set(rows) <= known, "Unknown control")
    records = index(config["findings"])
    affected = {key for key, row in rows.items() if row["status"] in {"FAIL", "WARN"}}
    require(affected <= set(records) <= set(rows), "Missing or out-of-scope risk record")
    policy = {**SLA, **config.get("sla_hours", {})}
    wanted = {cve for item in records.values() for cve in item["cves"]}
    sources, signals = import_signals(root, config.get("sources", []), wanted, now.date())
    findings = []
    for key, item in records.items():
        row = rows[key]
        if key in affected:
            require(item["severity"] == row["severity"], "Severity mismatch")
        workflow = replay(item, row, plan["revision"], now, policy)
        findings.append(dict(item, **workflow, control_status=row["status"],
                             control_decision=result["decisions"].get(key),
                             confidence=row.get("confidence"), change=result["changes"].get(key),
                             intelligence={cve: signals[cve] for cve in item["cves"]}))
    rating = score(result, config)
    release = result.get("release_review", {}).get("decision", "NOT_ASSESSED")
    report = dict(contract=1, skill=VERSION, mode=mode, project=plan["project"], env=plan["env"],
                  revision=plan["revision"], base_ref=plan.get("base_ref"), as_of=iso(now),
                  gate=result["gate"], release_decision=release, completion=result["completion"],
                  score=rating, findings=findings, sources=sources, sla_hours=policy,
                  sla=service_levels(findings), debt=debt(findings, result["changes"]),
                  scope={k: [area_for(k, config.get("areas", {})), rows[k]["status"] in DONE,
                             k in plan["required"]] for k in sorted(rows)})
    report["acceptance_registry"] = [
        dict(event, id=item["id"], approved=event["at"], current_state=item["state"])
        for item in findings for event in item["approvals"]
    ]
    report["outside_scope"] = []
    report["weights"] = {key: area["weight"] for key, area in rating["areas"].items()}
    trend = compare_previous(previous, report, now)
    report["trend"] = trend + [dict(revision=plan["revision"], score=rating["value"],
                                   status=rating["status"], debt=report["debt"])]
    return redact(report)


def display(value):
    return "N/A" if value is None else clean(value)


def markdown(report):
    rating = report["score"]
    lines = [f"# {report['mode']} · {report['project']} / {report['env']} / {report['revision']}",
             f"CI **{report['gate']}** · Release **{report['release_decision']}** · {report['as_of']}",
             "Scores are advisory. Manual approval is required for release.",
             f"**{display(rating['value'])} / 100** · {rating['status']} · "
             f"Coverage (%) {display(rating['coverage'])} · Finding confidence (%) {display(rating['confidence'])}",
             f"Minimum coverage {rating['minimum_coverage']}% · Release advice {rating['release_advice']}",
             "Missing required evidence " + (", ".join(rating["missing_required"]) or "—"),
             "Open required failures " + (", ".join(rating["failed_required"]) or "—"),
             "Score gaps " + (", ".join(rating["reasons"]) or "—"),
             f"Previous {display(rating['previous'])} · Change {display(rating['delta'])}",
             " · ".join(f"{k} {v}" for k, v in rating["severity"].items())]
    if report["mode"] == "RISK_ASSESSMENT":
        table = ["| Area | Weight | Evaluated / applicable | Score | Points |",
                 "|---|---:|---:|---:|---:|"]
        for key, a in rating["areas"].items():
            table.append(f"| {key} | {a['weight']} | {a['evaluated']}/{a['applicable']} | "
                         f"{display(a['score'])} | {a['contribution']:.2f} |")
        lines += ["## Score contributions", "\n".join(table)]
    sla = report["sla"]
    lines += ["## Service levels",
              f"Compliance (%) {display(sla['compliance'])} · Extensions {sla['extensions']} · "
              f"Escalations {sla['escalations']}",
              " · ".join(f"{key} {count}" for key, count in sla["counts"].items()) or "No findings",
              "## Security debt by release"]
    table = ["| Revision | Open | Mean age (h) | Mean fix (h) | Effort (h) | Repeats | Regressions |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for entry in report["trend"]:
        values = [entry["revision"]] + [entry["debt"][key] for key in
                  ("unresolved", "average_age_hours", "average_fix_hours", "estimated_hours", "repeats", "regressions")]
        table.append("| " + " | ".join(display(value) for value in values) + " |")
    lines.append("\n".join(table))
    if report["outside_scope"]:
        lines.append("Prior unresolved items outside current scope — " + clean(", ".join(report["outside_scope"])))
    lines.append("## Findings")
    for item in report["findings"]:
        lines += [f"### {item['id']} · {item['state']} · {item['severity']}",
                  f"Owner {clean(item['owner'])} · {item['sla']} · Due {display(item['due'])}",
                  f"Control {item['control_status']} · Effort (h) {item['effort_hours']}"]
        if item["escalation_required"]:
            lines.append("**Overdue. Review escalation with the owner.**")
        if report["mode"] == "RISK_ASSESSMENT":
            for key in ("criticality", "exposure", "data_type", "impact", "confidence", "compensation", "residual"):
                lines.append(f"- {key.replace('_', ' ').capitalize()} — {display(item[key])}")
            for key, signals in item["intelligence"].items():
                lines.append(f"**{key}**")
                for kind, signal in signals.items():
                    origin = report["sources"][kind]
                    fields = ", ".join(f"{k} {v}" for k, v in signal.items())
                    lines.append(f"- {kind.upper()} · {fields} · {clean(origin['source'])} ({origin['date']})")
                if not signals:
                    lines.append("No matching source record.")
        else:
            for event in item["history"]:
                info = " · ".join(f"{k} {display(v)}" for k, v in event.items() if k not in ("action", "at"))
                lines.append(f"- {clean(event['at'])} · {event['action']} · {info}")
    return "\n\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=MODES)
    for key in ("plan", "input", "risk", "out", "baseline", "exceptions", "previous"):
        parser.add_argument("--" + key, type=Path, required=key in ("plan", "input", "risk", "out"))
    args = parser.parse_args()

    def read(path):
        return decode(local_file(path).decode("utf-8-sig")) if path else None

    try:
        result = assess(args.mode, read(args.plan), read(args.input), read(args.risk), args.risk.parent,
                        read(args.baseline), read(args.exceptions), read(args.previous))
        payload = json.dumps(result, indent=2)
        require(len(payload) <= 4194304, "Risk report exceeds history import limit")
        decode(payload)
        document = markdown(result)
        with staging(args.out) as pending:
            private_dir(pending)
            write_new(pending / "risk.json", payload.encode())
            write_new(pending / (args.mode + ".md"), document.encode())
    except (ValueError, OSError, csv.Error, TypeError, KeyError, IndexError, AttributeError, OverflowError, RecursionError):
        parser.error("Review rejected. Check plan, records, history, dates, sources and output path.")
    print(args.mode, result["score"]["status"], "CI", result["gate"], "Release", result["release_decision"])


if __name__ == "__main__":
    main()
