"""Local task proposals, evidence requests and verified review projections."""
from datetime import date, datetime
import re

import brief
import plan
from core.records import digest, encoded, read_json, save, seal, verify
from evidence_io import artifact, decode, safe_label
from private_io import staging
from reliability import VERSION, select_profiles
from report import ROOT
from specifications import edition, pins

class WorkflowError(ValueError):
    """Only static, reviewer-facing messages may be displayed."""


def expect(condition, message):
    if not condition:
        raise WorkflowError(message)


COMMANDS = ("guide", "checklist", "explain", "resume")
OPEN = {"MANUAL", "BLOCKED", "SKIPPED"}
REQUESTS = {
    "policy": "Approved policy with owner, scope and effective date",
    "deployment": "Dated effective deployment settings for this environment and revision",
    "independent": "Independent verification record with reviewer, date, evidence reference and outcome",
    "backup-encryption": "Encryption state and key access grants for each in-scope backup and snapshot",
}


def options(parser, command, path):
    parser.add_argument("--owner", help="Accountable fallback for rows without an assigned owner")
    if command == "guide":
        parser.add_argument("task")
        parser.add_argument("--confirm-scope", action="store_true")
        parser.add_argument("--profiles", nargs="+")
        parser.add_argument("--required", nargs="+", default=[])
        for name in ("project", "env", "revision", "scope", "reviewer"):
            parser.add_argument("--" + name)
        parser.add_argument("--out", type=path)
        return
    if command == "explain":
        parser.add_argument("id")
    if command == "resume":
        parser.add_argument("--review", type=path, required=True)
        parser.add_argument("--current", type=path, required=True)
        parser.add_argument("--current-anchor", required=True)
    else:
        parser.add_argument("--folder", type=path, required=True)
    parser.add_argument("--anchor", required=True)


def propose(task):
    expect(0 < len(task.strip()) <= 1000, "Describe the task briefly")
    words = set(re.findall(r"\w+", task.casefold()))
    extension = any(word.startswith(("ekstenzij", "modul", "extension", "plugin", "dodat")) for word in words)
    platforms = []
    if words & {"mage", "magento", "magento2", "hyva", "hyvä"} or {"adobe", "commerce"} <= words:
        platforms.append("magento2-extension" if extension else "magento2")
    if "woocommerce" in words:
        platforms.append("woocommerce")
    elif words & {"wordpress", "wp"}:
        platforms.append("wordpress-plugin" if extension else "wordpress")
    if "laravel" in words:
        platforms.append("laravel")
    if not platforms and "php" in words:
        platforms.append("php")
    if len(platforms) != 1:
        return dict(profiles=[], next_step="Clarify one platform or specify approved profiles manually.")
    available = {file.stem for file in (ROOT / "profiles").glob("*.md")}
    names = {"REST": {"rest"}, "GQL": {"graphql"}, "HYVA": {"hyva", "hyvä"}}
    services = [key for key, terms in names.items() if words & terms]
    meta = dict(platform=platforms[0], services=services,
                sends_email=bool(words & {"email", "mail", "newsletter", "mejl"}),
                deployed=bool(words & {"deployed", "production", "produkcija", "produkciji"}))
    return dict(profiles=select_profiles(meta, available),
                next_step="Confirm scope with the owner. Specify approved profiles, exclusions and mandatory IDs.")


def prepare(args):
    suggestion = propose(args.task)
    if not args.confirm_scope:
        expect(not args.out, "Confirm authorized scope before creating a plan")
        brief.display(suggestion)
        return
    fields = ("project", "env", "revision", "scope", "owner", "reviewer")
    expect(args.profiles and args.out and all((getattr(args, k) or "").strip() for k in fields),
            "Supply approved profiles, owner, reviewer, project, env, revision, scope and out")
    expect(all(re.fullmatch(r"[A-Za-z0-9_.-]+", key) and not key.startswith("-")
                for key in args.profiles + args.required), "Invalid profile or control")
    with staging(args.out) as folder:
        argv = ["--" + key + "=" + getattr(args, key) for key in fields[:4]]
        plan.main([*argv, "--out=" + str(folder), "--profiles", *args.profiles, "--required", *args.required])
        frozen = read_json(folder / "plan.json")
        data = read_json(folder / "input.json")
        model = dict(plan=frozen, input=data, decisions={})
        save(folder / "missing-evidence.json", checklist(model, args.owner))
        event = dict(action="scope-confirmed", owner=safe_label(args.owner), profiles=args.profiles)
        anchor = seal(folder, args.reviewer, "guide", {}, [event])
    print("TRAIL", anchor)


def gaps(row):
    if row["status"] not in OPEN:
        return []
    codes = []
    condition = row.get("condition", "")
    if condition.startswith("missing:"):
        codes = [key.strip() for key in condition[8:].split(",")]
        expect(all(key in REQUESTS for key in codes), "Unknown missing proof category")
        expect("backup-encryption" not in codes or row["id"] == "APP.29", "Wrong backup criterion")
    if row["review"] in ("DISPUTED", "REFUTED"):
        codes.append("independent")
    if not codes:
        codes = ["control"]
    return list(dict.fromkeys(codes))


def details(result, index, owner):
    row = result["input"]["rows"][index]
    key, status = row["id"], row["status"]
    pin = result["plan"].get("criteria", {}).get(key, {})
    spec = edition(key, pin.get("version"))
    missing = [dict(kind=k, proof=REQUESTS.get(k, spec["required_evidence"])) for k in gaps(row)]
    priority = "high" if key in result["plan"]["required"] or row.get("severity") in ("High", "Critical") else "normal"
    reason = {"PASS": "Recorded as satisfied for the reviewed scope", "N/A": "Recorded outside applicability",
              "WARN": "Advisory deviation", "FAIL": "Recorded failure against the criterion",
              "BLOCKED": "Review access or proof blocked", "SKIPPED": "No completed review",
              "MANUAL": "Review incomplete or disputed"}[status]
    action = "Retain the reviewed record"
    if missing:
        action = "Collect the listed records for this revision and reassess"
    elif status in ("WARN", "FAIL"):
        action = spec["remediation"]
    ref = f"final.json#/input/rows/{index}"
    if missing:
        reason += ". Outstanding proof — " + ", ".join(item["proof"] for item in missing)
    return dict(id=key, status=status, priority=priority, owner=safe_label(row.get("owner") or owner or "Unassigned"),
                criterion=spec["pass_criteria"], required_proof=spec["required_evidence"],
                missing=missing, reason=reason, next_step=action, decision=result["decisions"].get(key),
                references=[ref + "/" + k for k in ("evidence", "proof", "review_note", "condition", "retest_evidence")
                            if k in row])


def checklist(result, owner):
    items = []
    for i, row in enumerate(result["input"]["rows"]):
        if row["status"] in OPEN:
            item = details(result, i, owner)
            items.append({key: item[key] for key in ("id", "priority", "owner", "missing", "required_proof", "next_step")})
    return sorted(items, key=lambda item: (item["priority"], item["id"]))


def snapshot(folder, anchor):
    try:
        verify(folder, anchor)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as error:
        raise WorkflowError("Check the review directory and independent trail anchor.") from error
    trail = read_json(folder / "trail.json")
    expect(digest(encoded(trail[-1])) == anchor, "Changed review trail")
    files = trail[-1]["event"]["files"]

    def read(name):
        raw = artifact(folder, name)
        expect(digest(raw) == files[name], "Changed review record")
        return decode(raw)

    expect(trail[0]["event"]["action"] in ("report", "release-review", "compliance"), "Assessment required")
    decisions = read("accepted-risks.json") + read("false-positives.json")
    contexts = [item["event"] for item in trail if item["event"].get("action") == "context"]
    client = contexts[0].get("client_scope") if contexts else None
    return dict(client_scope=client, policy=read("policy.json")["effective"], bindings=read("precision.json").get("bindings", {}),
                result=read("final.json"), summary=read("summary.json"), decisions=decisions,
                instant=datetime.fromisoformat(trail[-1]["time"]), version=trail[-1]["version"])


def expired(record, today):
    result = record["result"]
    limits = result["plan"].get("max_age_days", {})
    stale = {item["id"] for item in record["decisions"] if date.fromisoformat(item["expires"]) <= today}
    for row in result["input"]["rows"]:
        key = row["id"]
        if "proof" in row and date.fromisoformat(row["proof"]["expires"]) <= today:
            stale.add(key)
        if key in limits and row.get("observed_on"):
            if (today - date.fromisoformat(row["observed_on"])).days > limits[key]:
                stale.add(key)
    return stale


def compare(before, after):
    old, new = before["result"], after["result"]
    scope = new["plan"]
    expect(before.get("client_scope") == after.get("client_scope"),
           "Different client bindings. Run a fresh assessment")
    compatible = old["plan"] == scope and before["version"] == after["version"] == VERSION
    compatible = compatible and before["policy"] == after["policy"]
    if "criteria" in scope:
        compatible = compatible and scope["criteria"] == pins(scope["controls"])
    expect(compatible, "Incompatible scope or edition. Run a fresh assessment")
    expect(before["instant"] <= after["instant"], "Current assessment predates prior review")
    today = date.today()
    stale = expired(after, today)
    rows = {row["id"]: row for row in new["input"]["rows"]}
    prior = {row["id"]: row for row in old["input"]["rows"]}
    expect(set(rows) == set(prior) == set(scope["controls"]), "Inconsistent control set")
    changed = sorted(key for key in rows if rows[key] != prior[key]
                     or before["bindings"].get(key) != after["bindings"].get(key))
    previous = {item["id"]: item for item in before["decisions"]}
    current = {item["id"]: item for item in after["decisions"]}
    decisions = sorted(key for key in rows if old["decisions"].get(key) != new["decisions"].get(key)
                       or previous.get(key) != current.get(key))
    opened = {key for key, row in rows.items() if row["status"] in OPEN | {"WARN", "FAIL"}}
    opened.update(after["summary"].get("reassessment", []))
    return dict(changed=changed, decisions_changed=decisions, expired=sorted(stale),
                previous_gate=old["gate"], current_gate=None if stale else new["gate"],
                previously_expired=sorted(expired(before, today)), open=sorted(opened | stale),
                next_step="Reassess expired records" if stale else "Review changes and outstanding items",
                summary=None if stale else brief.present(after["summary"], "minimal"))


def run(args):
    if args.command == "guide":
        prepare(args)
        return
    if args.command == "resume":
        expect(args.review.resolve() != args.current.resolve(), "Supply a new assessment for comparison")
        expect(args.review.resolve().parent == args.current.resolve().parent, "Use the same private client root")
        before = snapshot(args.review, args.anchor)
        after = snapshot(args.current, args.current_anchor)
        brief.display(compare(before, after))
        return
    record = snapshot(args.folder, args.anchor)
    result = record["result"]
    stale = expired(record, date.today())
    if args.command == "checklist":
        summary = None if stale else brief.present(record["summary"], "minimal")
        brief.display(dict(items=checklist(result, args.owner), summary=summary, expired=sorted(stale)))
        return
    for index, row in enumerate(result["input"]["rows"]):
        if row["id"] == args.id:
            item = details(result, index, args.owner)
            if args.id in stale:
                item.update(expired=True, next_step="Refresh expired proof or decision and reassess")
            brief.display(item)
            return
    raise WorkflowError("Control outside the verified plan. Check the control ID and scope.")
