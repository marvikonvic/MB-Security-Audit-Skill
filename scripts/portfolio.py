"""Build a scoped view before any rendering or serialization."""
from collections import defaultdict
from datetime import date
from pathlib import Path
import re

from evidence_io import artifact, decode, local_file, safe_label
from report import RANK, require, validate
from report_languages import LANGUAGES, language_option
from risk import area_for, score
from professional_exports import export
from professional_pdf import logo
from export_guard import ClientView
from reliability import ReportParser, redact, redaction_option

MODES = {"PORTFOLIO_REVIEW": "portfolio", "CLIENT_REPORT": "client", "EXECUTIVE_REPORT": "executive"}
FOCUSED = {
    "evidence": "ID status evidence",
    "gaps": "ID status evidence owner",
    "remediation": "ID severity fix owner deadline",
    "retest": "ID status retest owner",
    "owners": "owner ID title deadline",
    "deadlines": "deadline ID owner SLA",
    "components": "component ID status severity",
    "changes": "ID status changes",
    "priority": "ID severity title impact",
    "warnings": "ID severity title fix",
}
DETAIL = ("technical", "infrastructure", "compliance", "developer", "release") + tuple(FOCUSED)


def cell(value):
    if value is None:
        return "—"
    return re.sub(r"[\x00-\x1f\ud800-\udfff\ufffe\uffff]", "", safe_label(str(value)))


def table(name, columns, rows):
    return dict(name=name, columns=columns.split(), rows=[[cell(v) for v in row] for row in rows])


def load_snapshot(root, client, entry):
    def load(key):
        return decode(artifact(root, client + "/" + entry[key]).decode("utf-8-sig"))

    result = validate("report", load("file"))
    plan, data = result["plan"], result["input"]
    keys = ("project", "env", "revision")
    require(all(plan[k] == data[k] == entry[k] for k in keys), "Snapshot mismatch")
    rows = {r["id"]: r for r in data["rows"]}
    require(len(rows) == len(data["rows"]) and set(rows) == set(plan["controls"]), "Control mismatch")
    rating = score(result, {})
    tasks = {}
    if "risk" in entry:
        risk = load("risk")
        require(all(risk[k] == plan[k] for k in keys) and risk["gate"] == result["gate"]
                and risk["score"]["severity"] == rating["severity"], "Risk mismatch")
        tasks = {t["id"]: t for t in risk["findings"]}
        require(len(tasks) == len(risk["findings"]) and
                {k for k, r in rows.items() if r["status"] in ("FAIL", "WARN")} <= set(tasks) <= set(rows)
                and all(t["control_status"] == rows[k]["status"] for k, t in tasks.items()),
                "Risk control mismatch")
    overdue = [k for k, t in tasks.items() if t["sla"] == "OVERDUE"] if "risk" in entry else None
    return dict(entry=entry, result=result, rows=rows, rating=rating, tasks=tasks, overdue=overdue,
                date=date.fromisoformat(data["run_date"]).isoformat())


def focused(item, kind, rows, issues):
    """Select the same control IDs for human and machine outputs."""
    if kind == "gaps":
        return [r for r in rows if r["status"] not in ("PASS", "FAIL", "WARN", "N/A")]
    if kind == "evidence":
        return rows
    if kind == "changes":
        return [r for r in rows if r["id"] in item["result"]["changes"]]
    if kind == "priority":
        return [r for r in issues if r["severity"] in ("Critical", "High")]
    if kind == "warnings":
        return [r for r in issues if r["status"] == "WARN"]
    return issues


def focus_table(item, kind, rows):
    columns = FOCUSED[kind]
    values = []
    for row in rows:
        key = row["id"]
        task = item["tasks"].get(key, {})
        record = dict(row, ID=key, changes=item["result"]["changes"].get(key),
                      owner=task.get("owner", row.get("owner")),
                      deadline=task.get("due", row.get("deadline")), SLA=task.get("sla"))
        values.append([record.get(k) for k in columns.split()])
    if kind in ("owners", "components", "deadlines"):
        values.sort(key=lambda v: (not v[0], v[0] or "", v[1]))
    return table(kind, columns, values)


def details(view, item, kind):
    result, tasks = item["result"], item["tasks"]
    rows = list(item["rows"].values())
    if kind == "infrastructure":
        rows = [r for r in rows if area_for(r["id"], {}) in ("infrastructure", "recovery", "deployment", "data")]
    tables = view["tables"]
    issues = sorted((r for r in rows if r["status"] in ("FAIL", "WARN")),
                    key=lambda r: RANK.index(r["severity"]))
    if kind in FOCUSED:
        rows = focused(item, kind, rows, issues)
    view["controls"] = [{k: cell(r.get(k)) for k in ("id", "status", "severity")} for r in rows]
    if kind in FOCUSED:
        tables.append(focus_table(item, kind, rows))
    elif kind == "technical":
        tables.append(table("register", "ID status severity title evidence retest",
                            ([r.get(k) for k in ("id", "status", "severity", "title", "evidence", "retest")]
                             for r in rows)))
    elif kind == "executive":
        tables.append(table("impact", "severity impact CI", [(r["severity"], r.get("impact"), result["gate"])
                                                             for r in issues]))
    elif kind == "compliance":
        require("compliance" in result, "Compliance matrix required")
        tables.append(table("compliance", "ID status coverage missing", [
            (f + " / " + i["id"], i["status"], round(100 * len(i["records"]) / len(i["controls"]), 1)
             if i["controls"] else None, ", ".join(i["missing"]))
            for f, section in result["compliance"]["frameworks"].items() for i in section["items"]]))
    elif kind == "release":
        require("release_review" in result and result["plan"]["mode"] == "RELEASE_REVIEW",
                "Release review required")
        tables.append(table("condition", "ID status condition owner decision", [
            (k, a["status"], a["condition"], a["owner"], result["release_review"]["decision"])
            for k, a in result["input"]["release"]["areas"].items()]))
    else:
        tables.append(table("register", "ID status severity", [(r["id"], r["status"], r.get("severity"))
                                                               for r in rows]))
    if kind in ("technical", "developer", "infrastructure"):
        actions = []
        for r in issues:
            task = tasks.get(r["id"], {})
            actions.append((r["id"], r["severity"], r.get("fix"), task.get("owner", r.get("owner")),
                            task.get("due", r.get("deadline")), task.get("sla")))
        tables.append(table("developer", "ID severity fix owner deadline status", actions))
    if kind in ("portfolio", "release", "technical"):
        for ext in item["entry"].get("extensions", []):
            require(result["plan"]["mode"] == "RELEASE_REVIEW" and
                    ext["release"] == result["plan"]["revision"], "Passport revision mismatch")
            decision = result["release_review"]["decision"]
            view["passports"].append([
                table("passport", "module revision Magento PHP decision", [
                    (ext["module"], ext["release"], ext["magento"], ext["php"], decision)]),
                table("register", "ID status evidence", [(k, v["status"], v["evidence"])
                                                        for k, v in ext["checks"].items()])])


def project_view(client, project, env, history, kind):
    history.sort(key=lambda x: x["date"])
    require(len({x["date"] for x in history}) == len(history), "Ambiguous snapshot date")
    current = history[-1]
    entry = current["entry"]
    view = dict(client=client, project=cell(project), env=cell(env), technology=cell(entry["technology"]),
                revision=cell(entry["revision"]), tables=[], passports=[])
    trend = []
    prior = None
    for item in history:
        rating = item["rating"]
        value = rating["value"]
        scope = (sorted(item["rows"]), sorted(item["result"]["plan"]["required"]),
                 item["entry"]["technology"], rating["coverage"])
        delta = None
        if prior and prior[0] == scope and value is not None and prior[1] is not None:
            delta = round(value - prior[1], 2)
        prior = scope, value
        trend.append((item["date"], item["entry"]["revision"], value, delta, rating["status"],
                      rating["coverage"], item["result"]["gate"],
                      None if item["overdue"] is None else len(item["overdue"])))
    view["tables"].append(table("history", "date revision score Δ status coverage CI overdue", trend))
    counts = current["rating"]["severity"]
    view["tables"].append(table("severity", "critical high medium low informational",
                                [[counts[k] for k in RANK]]))
    if current["overdue"] and kind not in FOCUSED:
        view["tables"].append(table("overdue", "ID", [[k] for k in current["overdue"]]))
    if kind == "client":
        result = current["result"]
        release = result.get("release_review", {}).get("decision")
        # Preserve scope qualifications by private reference. Never copy evidence prose.
        limitation = "input.limits" if result["input"]["limits"].strip() else None
        view["tables"].append(table("limits", "revision status coverage CI decision limits", [
            (entry["revision"], result["completion"], current["rating"]["coverage"],
             result["gate"], release, limitation)]))
        if result["decisions"]:
            view["tables"].append(table("decision", "ID decision", result["decisions"].items()))
    details(view, current, kind)
    return view


def build(path, mode, client=None, detail=None, language="en", redaction="standard", *, manifest=None):
    require(mode in MODES and language in LANGUAGES, "Unknown mode or language. Use sr-Latn for Serbian.")
    require(not detail or (detail in DETAIL and mode == "PORTFOLIO_REVIEW"), "Invalid report type")
    kind = detail or MODES[mode]
    require(redaction != "client" or kind == "client", "Use CLIENT_REPORT for client exports")
    if manifest is None:
        manifest = validate("portfolio", decode(local_file(path).decode("utf-8-sig")))
    clients = manifest["clients"]
    require(len(set(k.lower() for k in clients)) == len(clients), "Ambiguous clients")
    require(client in clients or (client is None and kind not in DETAIL + ("client",)), "Select one client")
    account = clients[client] if client else {}
    custom = "brand" in account
    brand = account.get("brand", manifest["brand"]).copy()
    images = []
    if "logo" in brand:
        name = brand.pop("logo")
        require("/" not in name, "Company logo must be at bundle root")
        images.append(logo(artifact(path.parent, client + "/" + name if custom else name)))
    if client and "logo" in clients[client]:
        images.append(logo(artifact(path.parent, client + "/" + clients[client]["logo"])))
    history = [cell(x) for x in brand.pop("history")]
    model = dict(kind=kind, language=language, brand={k: cell(v) for k, v in brand.items()},
                 history=history, groups=[])
    for account in ([client] if client else sorted(clients)):
        groups = defaultdict(list)
        for entry in clients[account]["snapshots"]:
            groups[entry["project"], entry["env"]].append(load_snapshot(path.parent, account, entry))
        views, components, environments = [], defaultdict(set), defaultdict(dict)
        for (project, env), records in sorted(groups.items()):
            view = project_view(account, project, env, records, kind)
            views.append(view)
            current = records[-1]
            environments[project][env] = current["rating"]["value"]
            for row in current["rows"].values():
                if row["status"] in ("FAIL", "WARN") and row.get("component"):
                    components[row["component"]].add(project)
        for (name, env), view in zip(sorted(groups), views, strict=True):
            values = environments[name]
            if "production" in values and "staging" in values:
                view["tables"].insert(2, table("comparison", "production staging",
                                               [(values["production"], values["staging"])]))
            if kind == "portfolio":
                shared = [(k, ", ".join(sorted(v))) for k, v in components.items() if name in v and len(v) > 1]
                if shared:
                    view["tables"].append(table("shared", "component project", shared))
        model["groups"].append(dict(client=account, views=views))
    if kind == "client":
        return ClientView(redact(model, "client"), images, client, clients), images
    if redaction == "strict":
        for group in model["groups"]:
            for view in group["views"]:
                for block in view["tables"]:
                    if "owner" in block["columns"]:
                        for row in block["rows"]:
                            row[block["columns"].index("owner")] = "[REDACTED]"
    return redact(model, redaction), images


def main():
    parser = ReportParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--client")
    parser.add_argument("--type", choices=DETAIL)
    language_option(parser, portfolio=True)
    redaction_option(parser)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        model, images = build(args.manifest, args.mode, args.client, args.type, args.language, args.redaction)
        export(args.out, model, images)
    except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
        parser.error("Invalid reporting bundle or output (" + type(error).__name__ + ")")
    print(model["kind"], model["language"])


if __name__ == "__main__":
    main()
