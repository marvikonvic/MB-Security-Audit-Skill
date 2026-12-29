"""One explicit, offline scheduler tick. No process dispatch or network delivery."""
from datetime import date, datetime, timedelta, timezone

from core.records import digest, encoded, read_json, save, seal, verify
from evidence_io import artifact, decode, local_file
from reliability import redact
from report import evaluate, require, validate
from review_calendar import calendar_bytes, deadline_events, reminders, review_events


def prior_state(args, scope, day, inputs):
    require(bool(args.previous) == bool(args.anchor), "Supply both previous run and anchor")
    if not args.previous:
        return dict(contract=1, scope=scope, history=[], sent=[], attempts=[])
    require(not args.out.resolve().is_relative_to(args.previous.resolve()), "Write outside the prior run")
    inputs["previous"] = verify(args.previous, args.anchor)
    last = read_json(args.previous/"trail.json")[-1]
    raw = local_file(args.previous/"schedule-state.json")
    require(digest(encoded(last)) == args.anchor and digest(raw) == last["event"]["files"]["schedule-state.json"],
            "Changed schedule state")
    state = decode(raw.decode("utf8"))
    require(state["contract"] == 1 and state["scope"] == scope and date.fromisoformat(state["day"]) <= day,
            "Incompatible scheduler history")
    return state


def check_scope(data, schedule):
    require(all(data[k] == schedule[k] for k in ("project", "env")), "Wrong project or environment")


def sample(report, schedule, day):
    validate("report", report)
    plan, data = report["plan"], report["input"]
    check_scope(plan, schedule)
    check_scope(data, schedule)
    require(data["revision"] == plan["revision"] and date.fromisoformat(data["run_date"]) <= day,
            "Invalid review date or revision")
    ids = [row["id"] for row in data["rows"]]
    require(len(ids) == len(set(ids)) == len(plan["controls"]) and set(ids) == set(plan["controls"]),
            "Review control mismatch")
    comparison = {k: v for k, v in plan.items() if k not in {"revision", "expected_commit", "base_ref", "pr"}}
    for key in ("controls", "required"):
        comparison[key] = sorted(plan.get(key, []))
    return dict(date=data["run_date"], scope=digest(encoded(comparison)), report=digest(encoded(report)),
                completion=report["completion"], gate=report["gate"], coverage=report["coverage"]["percent"],
                findings=sum(row["status"] in {"FAIL", "WARN"} for row in data["rows"]))


def trends(history, day, windows):
    result = []
    for days in windows:
        start = day - timedelta(days=days - 1)
        rows = [s for s in history if start <= date.fromisoformat(s["date"]) <= day]
        delta = None
        if len(rows) > 1:
            first, last = rows[0], rows[-1]
            coverage = None
            if None not in (first["coverage"], last["coverage"]):
                coverage = round(last["coverage"] - first["coverage"], 2)
            delta = dict(findings=last["findings"] - first["findings"], coverage_points=coverage)
        result.append(dict(days=days, start=start.isoformat(), samples=len(rows), delta=delta,
                           blocked=sum(r["gate"] == "BLOCK" for r in rows),
                           incomplete=sum(r["completion"] != "COMPLETE" for r in rows)))
    return result


def deadlines(schedule, read, day):
    rows = list(schedule["deadlines"])
    if "registry" in schedule:
        registry = read(schedule["registry"])
        check_scope(registry["context"], schedule)
        require(registry["contract"] == 1, "Invalid registry")
        for item in registry["records"]:
            require(date.fromisoformat(item["created"]) <= day, "Future evidence")
            rows.append(dict(id=digest(encoded(item["id"]))[:32], owner=schedule["owner"],
                             due=item["expires"], kind="EVIDENCE", resolved=False))
    if "risk" in schedule:
        risk = read(schedule["risk"])
        check_scope(risk, schedule)
        stamp = datetime.fromisoformat(risk["as_of"])
        require(risk["contract"] == 1 and stamp.tzinfo and stamp.astimezone(timezone.utc).date() <= day,
                "Invalid risk report")
        for item in risk["findings"]:
            if item["due"] and item["state"] not in {"CLOSED", "FALSE_POSITIVE"}:
                due = datetime.fromisoformat(item["due"])
                require(due.tzinfo, "Deadline needs a timezone")
                rows.append(dict(id=digest(encoded(item["id"]))[:32], owner=schedule["owner"],
                                 due=due.astimezone(timezone.utc).date().isoformat(),
                                 kind="REMEDIATION", resolved=False))
    require(len(rows) <= 2000, "Too many deadlines")
    return deadline_events(rows, day, schedule["lookahead_days"])


def tick(schedule, state, day, read, execute):
    history = {row["date"]: row for row in state["history"]}
    attempts = set(state["attempts"])
    for ref in schedule["history"]:
        record = sample(read(ref), schedule, day)
        require(history.setdefault(record["date"], record) == record, "Conflicting daily snapshots")
    events = review_events(schedule, history.values(), day)
    active = next((e for e in reversed(events) if e["due"] <= day.isoformat()), None)
    status = "PREVIEW" if schedule["enabled"] else "DISABLED"
    if execute and schedule["enabled"]:
        require("job" in schedule, "No job configured")
        status = "NOT_DUE"
        if active and active["status"] in {"DUE", "MISSED", "INCOMPLETE"}:
            job = schedule["job"]
            attempt = digest(encoded([active["due"], job]))
            if attempt in attempts:
                status = "ALREADY_RUN"
            else:
                docs = {key: read(ref) for key, ref in job.items()}
                check_scope(docs["plan"], schedule)
                check_scope(docs["input"], schedule)
                evidence_day = date.fromisoformat(docs["input"]["run_date"])
                require(evidence_day <= day, "Future evidence")
                if evidence_day < day:
                    status = "STALE_INPUT"
                else:
                    result, _ = evaluate(docs["plan"], docs["input"], docs.get("baseline"), docs.get("exceptions"))
                    row = sample(result, schedule, day)
                    require(history.setdefault(row["date"], row) == row, "Conflicting daily snapshots")
                    attempts.add(attempt)
                    status = "EXECUTED"
                    events = review_events(schedule, history.values(), day)
    rows = sorted(history.values(), key=lambda row: row["date"])
    require(len({r["scope"] for r in rows}) <= 1, "Incomparable review scopes")
    if schedule["enabled"]:
        events.extend(deadlines(schedule, read, day))
    events.sort(key=lambda e: (e["due"], e["kind"], e["id"]))
    sent = set(state["sent"])
    notices = reminders(events, sent, state["scope"], day, schedule["warning_days"])
    state.update(day=day.isoformat(), attempts=sorted(attempts), history=rows, sent=sorted(sent))
    return dict(contract=1, advisory=True, as_of=day.isoformat(), scheduler=status, events=events,
                latest=rows[-1] if rows else None, trends=trends(rows, day, schedule["windows"])), notices


def run(args, started):
    day = date.fromisoformat(args.as_of) if args.as_of else datetime.fromisoformat(started).date()
    raw = local_file(args.schedule)
    inputs = dict(schedule=digest(raw))
    schedule = validate("schedule", decode(raw.decode("utf-8-sig")))
    require(all(type(n) is int for n in [schedule["interval"], schedule["lookahead_days"],
                                          schedule["warning_days"], *schedule["windows"]]), "Use whole days")
    require(redact(schedule) == schedule, "Use aliases and redacted local paths")
    scope = digest(encoded([schedule[k] for k in ("project", "env", "id", "start", "frequency", "interval")]))
    state = prior_state(args, scope, day, inputs)
    total = 0

    def read(ref):
        nonlocal total
        payload = artifact(args.schedule.parent, ref["file"])
        total += len(payload)
        require(total <= 32 * 1024 * 1024 and digest(payload) == ref["sha256"], "Changed schedule input")
        inputs["source-" + str(len(inputs))] = ref["sha256"]
        return decode(payload.decode("utf-8-sig"))

    report, notices = tick(schedule, state, day, read, args.run_due)
    calendar = calendar_bytes(report["events"], day)
    outputs = {"continuous-review.json": report, "notifications.json": notices, "schedule-state.json": state}
    require(all(len(encoded(obj)) < 4194304 for obj in outputs.values()), "Archive older schedule history")
    args.out.mkdir(parents=True)
    for name, obj in outputs.items():
        save(args.out/name, obj)
    with (args.out/"calendar.ics").open("xb") as stream:
        stream.write(calendar)
    print(report["scheduler"], len(notices), "local notifications")
    for notice in notices[:20]:
        print(notice["due"], notice["kind"], notice["id"], notice["status"], notice["owner"])
    print("TRAIL", seal(args.out, args.reviewer, args.command, inputs, started=started))
    return 0
