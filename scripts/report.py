"""Offline MB policy report. Input is already reviewed, redacted evidence."""
from pathlib import Path
from brief import summarize
from html import escape
import json

import sys

from mb_engine.assessment import DONE, RANK, ROOT, index, require, unique, validate
from private_io import private_dir, read_bytes, staging, write_new
import compliance
import dashboard
from evidence_trust import conflicts
from report_languages import labels, language_option, translator
import release_review
from reliability import VERSION, CATALOG, ReportParser, check_evidence, group_issues, migrate, redact, redaction_option, update_history
from precision import evaluate
from scorecard import narrative, overview


def read(name, path):
    from evidence_io import decode
    return validate(name, decode(read_bytes(path).decode("utf-8-sig")))


def clean(value):
    return escape(" ".join(str(value).split()), quote=False).replace("|", "&#124;").replace("[", "&#91;")


def write_reports(out, result, snapshot, exceptions, *, language="en", dashboard_language="en", warnings=None, policy_gate=None, denied=False, precision=None, minimum_coverage=0, redaction='standard', **preferences):
    tr = translator(language)
    if warnings is None:
        warnings = conflicts(result["plan"], result["input"], exceptions=exceptions)
    result, snapshot, exceptions, warnings, precision, preferences = redact(
        [result, snapshot, exceptions, warnings, precision, preferences], redaction)
    validate("report", result)
    validate("baseline", snapshot)
    plan, data, cov = result["plan"], result["input"], result["coverage"]
    rows = data["rows"]
    fields = labels(language)
    fields.update(verification=tr("Verification", "Potvrda"), review=tr("Second review", "Druga ocena"),
                  confidence=tr("Confidence", "Pouzdanost"), effort=tr("Effort", "Potreban rad"),
                  location=tr("Location", "Lokacija"), review_note=tr("Review note", "Napomena"),
                  retest_evidence=tr("Retest evidence", "Dokaz ponovne provere"))
    coverage = tr("Coverage", "Obuhvat")
    priorities = tr("## Priorities", "## Prioriteti")
    if "release_review" in result:
        release_review.localize(result, language)
    issues = sorted((r for r in rows if r["status"] in {"FAIL","WARN"}), key=lambda r: RANK.index(r["severity"]))
    issues = group_issues(issues, result["decisions"])
    card = overview(result, policy_gate, minimum_coverage)
    summary = [f"# MB Security Audit · {plan['project']} / {plan['env']} / {plan['revision']}",
               f"{data['run_date']} · {plan['mode']} · {result['completion']} · CI {result['gate']}",
               narrative(card, tr), clean(plan["scope"]), clean(data["limits"]),
               f"{coverage} {cov['evaluated']}/{cov['applicable']} ({cov['percent']}%)" if cov["applicable"] else coverage + " N/A",
               " · ".join(f"{k} {v}" for k,v in cov["counts"].items()), priorities]
    for r in [r for r in issues if r["id"] not in result["decisions"]][:3]:
        summary.append(f"- {r['id']} · {r['severity']} · {clean(r['title'])}")
    gaps = [f"- {r['id']} · {clean(r['evidence'])}" for r in rows if r["status"] not in DONE | {"N/A"}]
    changes = [tr("# Changes", "# Promene")] + [f"- {k} · {v}" for k,v in result["changes"].items()]
    changes.append(tr("## Open findings by severity (including carried findings)", "## Otvoreni zapisi po ozbiljnosti (uključujući prenete)"))
    for level, values in result["trend"].items():
        if values["before"] is None:
            changes.append(f"- {level} · {values['after']} " + tr("(no previous baseline)", "(bez prethodne osnove)"))
        else:
            changes.append(f"- {level} · {values['before']} → {values['after']} ({values['delta']:+d})")
    changes += [tr("## Decisions", "## Odluke")] + [f"- {k} · {v}" for k,v in result["decisions"].items()]
    fixes, tests, details = [tr("# Remediation plan", "# Plan ispravki")], [tr("# Retest report", "# Ponovna potvrda")], [tr("## Findings", "## Nalazi")]
    for r in issues:
        key = r["id"]
        details.append("### " + key + " · " + clean(r["title"]))
        details.extend(f"- {fields.get(k, k)} — {clean(v)}" for k,v in r.items() if k not in ("title","id"))
        if key not in result["decisions"]:
            fixes.append(f"- {key} · {r['severity']} · {clean(r['owner'])} · {clean(r['fix'])} · {clean(r['effort'])} · {clean(r.get('deadline','—'))}")
            tests.append(f"- {key} · {clean(r['retest'])}")
    tests += [f"- {r['id']} · {clean(r['retest_evidence'])}" for r in rows if "retest_evidence" in r]
    table = [tr("## Register", "## Registar"), tr("| ID | Status | Evidence | Verification | Second review |", "| ID | Status | Dokaz | Potvrda | Druga ocena |"), "|---|---|---|---|---|"]
    for r in rows:
        table.append("| " + " | ".join(clean(r[k]) for k in ("id","status","evidence","verification","review")) + " |")
    changes.append(tr("## Revision history", "## Istorija po reviziji"))
    for record in snapshot["records"]:
        trail = " → ".join(f"{e['revision']} {e['severity']} {e['state']}" for e in record["history"])
        changes.append(f"- {record['id']} · {trail}")
    if not gaps:
        gaps.append(tr("No outstanding questions in scope.", "Nema otvorenih pitanja u izabranom obimu."))
    if summary[-1] == priorities:
        summary.append(tr("No ranked findings in scope.", "Nema rangiranih nalaza u ovom obimu."))
    if len(details) == 1:
        details.append(tr("No FAIL or WARN records.", "Nema FAIL ili WARN zapisa."))
    full = summary + [tr("## Open questions", "## Otvorena pitanja")] + gaps + details + changes + ["\n".join(table)]
    full += [f"- {r['id']} · {clean(r['review_note'])}" for r in rows if "review_note" in r]
    full += [f"- {r['id']} · {clean(r[k])}" for r in rows for k in ("condition","standard") if k in r]
    matrix = result.get("compliance")
    if matrix:
        matrix["notice"] = compliance.notice(matrix["version"], language)
    appendix = compliance.render(matrix, clean, language) if matrix else []
    if appendix:
        summary.append(matrix["notice"])
        full.extend(appendix)
    page = dashboard.build(result, snapshot, exceptions, language=dashboard_language, scorecard=card, **preferences)
    private_dir(out)

    def save(name, value):
        write_new(out / name, (value + "\n").encode())

    if precision is not None:
        save("precision.json", json.dumps(precision, indent=2))
        full.append(tr("## Evidence precision", "## Preciznost dokaza"))
        full.append(tr("Advisory contributions and decision bindings in precision.json.",
                       "Informativni bodovi i podaci za proveru odluka su u precision.json."))
        for key, event in precision.get("reassessment", {}).items():
            note = f"{clean(key)} · CRITERION_CHANGED · {event['previous']['version']} → {event['current']['version']}"
            full.append(note)
            changes.append(note)
        if precision.get("baseline_unversioned"):
            full.append(tr("Prior criteria unknown. Reconcile legacy decisions manually.",
                           "Prethodni kriterijumi nisu poznati. Ručno proveri ranije odluke."))
        for key, score in precision["quality"].items():
            points = " + ".join(f"{k} {v}" for k, v in score["contributions"].items())
            full.append(f"- {clean(key)} · {points} = {score['total']}/100")
        for key, state in precision["false_positives"].items():
            full.append(f"- {clean(key)} · {state}")
        for group in ("by_control", "by_profile"):
            for key, counts in precision[group].items():
                if counts["confirmed"] or precision["false_positives"]:
                    full.append(f"- {group} · {clean(key)} · {counts['confirmed']}/{counts['findings']} ({counts['percent']}%)")
    if warnings:
        save("evidence-conflicts.json", json.dumps(warnings, indent=2))
        notice = tr("Human review required. See evidence-conflicts.json.",
                    "Potrebna je ručna provera. Pogledaj evidence-conflicts.json.")
        full.insert(1, notice)
        summary.insert(1, notice)
    if "release_review" in result:
        review = release_review.markdown(result, clean, language)
        summary.extend(review[:review.index(release_review.heading(language))])
        full.extend(review)
        save("RELEASE-REVIEW.md", "\n\n".join(review))
        packet = dict(result["release_review"], **data["release"], project=plan["project"],
                      env=plan["env"], run_date=data["run_date"], gate=result["gate"])
        save("release-review.json", json.dumps(packet, ensure_ascii=False, indent=2))
    if matrix:
        save("compliance.json", json.dumps(matrix, ensure_ascii=False, indent=2))
        save("COMPLIANCE.md", "\n\n".join(appendix))
    for name, lines in [("EXECUTIVE-SUMMARY",summary),("FINAL-REPORT",full),("CHANGE-SUMMARY",changes),
                        ("REMEDIATION-PLAN",fixes),("RETEST-REPORT",tests)]:
        save(name + ".md", "\n\n".join(lines))
    sarif = {"version":"2.1.0","runs":[{"tool":{"driver":{"name":"MB Security Audit","version":VERSION}},
             "results":[{"ruleId":r["id"],"level":"error" if r["severity"] in RANK[:2] else "warning",
                         "message":{"text":r["title"]},"properties":{"status":r["status"],"decision":result["decisions"].get(r["id"],"OPEN")}} for r in issues]}]}
    meta = {k:v for k,v in data.items() if k != "rows"}
    meta.update(skill=VERSION, language=language, dashboard_language=dashboard_language, plan=plan, gate=result["gate"], completion=result["completion"])
    for name, value in [("final.json",result),("baseline.json",snapshot),("coverage.json",cov),
                        ("findings.json",issues),("run-metadata.json",meta),("results.sarif",sarif),
                        ("accepted-risks.json",exceptions.get("accepted",[])),("false-positives.json",exceptions.get("false_positives",[]))]:
        save(name,json.dumps(value,ensure_ascii=False,indent=2))
    summary_data = summarize(result, warnings, policy_gate, denied)
    summary_data["score"] = card
    if precision and precision.get("reassessment"):
        summary_data["reassessment"] = sorted(precision["reassessment"])
    save("summary.json", json.dumps(summary_data, separators=(",", ":")))
    save("report.html", page)
    return summary_data


def main():
    parser = ReportParser()
    for opt in ("plan","input","out","baseline","exceptions"):
        parser.add_argument("--"+opt, required=opt in ("plan","input","out"),type=Path)
    parser.add_argument("--ci",action="store_true")
    parser.add_argument("--history", type=Path, action="append", default=[])
    parser.add_argument("--organization", default="")
    parser.add_argument("--logo", type=Path)
    language_option(parser)
    redaction_option(parser)
    language_option(parser, dashboard=True)
    parser.add_argument("--theme", choices=("light", "dark"), default="light")
    args = parser.parse_args()
    plan = read("plan",args.plan)
    data = read("input",args.input)
    base = read("baseline",args.baseline) if args.baseline else None
    exceptions = read("exceptions",args.exceptions) if args.exceptions else None
    precision = {}
    result, snapshot = evaluate(plan, data, base, exceptions, details=precision)
    previous = [read("report", path) for path in args.history]
    with staging(args.out) as pending:
        write_reports(pending, result, snapshot, exceptions or {}, history=previous, precision=precision,
                      redaction=args.redaction, organization=args.organization, logo=args.logo, language=args.language,
                      dashboard_language=args.dashboard_language, theme=args.theme)
    if "release_review" in result:
        decision = result["release_review"]["decision"]
        print(result["completion"], result["gate"], decision)
        return {"BLOCK": 1, "HOLD": 2, release_review.READY: 0}[decision] if args.ci else 0
    print(result["completion"],result["gate"])
    return {"ALLOW":0,"REVIEW":2,"BLOCK":1}[result["gate"]] if args.ci else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError):
        print("File or JSON error. Use a new output directory.", file=sys.stderr)
        sys.exit(3)
