"""Date-only review windows, local reminders and iCalendar export."""
from calendar import monthrange
from datetime import date, timedelta

from core.records import digest, encoded
from report import require


def occurrences(schedule, through):
    """Anchor monthly recurrences to the original day, including leap years."""
    start = date.fromisoformat(schedule["start"])
    frequency = schedule["frequency"]
    for index in range(3662):
        step = index * schedule["interval"]
        if frequency == "MONTHLY":
            year, month = divmod(start.year * 12 + start.month - 1 + step, 12)
            if year > through.year:
                return
            day = date(year, month + 1, min(start.day, monthrange(year, month + 1)[1]))
        else:
            days = step * (7 if frequency == "WEEKLY" else 1)
            if days > (through - start).days:
                return
            day = start + timedelta(days=days)
        if day > through:
            return
        yield day
    raise ValueError("Archive older periods or choose a later schedule start")


def review_events(schedule, history, day):
    if not schedule["enabled"]:
        return []
    days = list(occurrences(schedule, day + timedelta(days=schedule["lookahead_days"])))
    samples = iter(sorted(history, key=lambda row: row["date"]))
    sample = next(samples, None)
    events = []
    for index, due in enumerate(days):
        end = days[index + 1] if index + 1 < len(days) else day + timedelta(days=1)
        state = "UPCOMING" if day < due else "DUE" if day == due else "MISSED"
        while sample and date.fromisoformat(sample["date"]) < end:
            if date.fromisoformat(sample["date"]) >= due:
                if sample["completion"] != "COMPLETE":
                    state = "INCOMPLETE"
                else:
                    state = "COMPLETE" if sample["gate"] == "ALLOW" else sample["gate"]
            sample = next(samples, None)
        events.append(dict(kind="REVIEW", id=schedule["id"], due=due.isoformat(),
                           owner=schedule["owner"], status=state))
    return events


def deadline_events(rows, day, horizon):
    seen = {}
    for row in rows:
        key = (row["kind"], row["id"])
        require(key not in seen or seen[key] == row, "Conflicting deadline")
        seen[key] = row
    events = []
    for row in seen.values():
        due = date.fromisoformat(row["due"])
        if row["resolved"] or due > day + timedelta(days=horizon):
            continue
        if row["kind"] == "EVIDENCE":
            status = "EXPIRED" if due <= day else "UPCOMING"
        else:
            status = "OVERDUE" if due < day else "DUE" if due == day else "UPCOMING"
        events.append(dict(kind=row["kind"], id=row["id"], owner=row["owner"],
                           due=row["due"], status=status))
    return events


def reminders(events, sent, scope, day, warning):
    pending = []
    for event in events:
        uid = digest(encoded([scope, event["kind"], event["id"], event["due"]]))
        event["uid"] = uid
        if event["status"] == "COMPLETE" or (date.fromisoformat(event["due"]) - day).days > warning:
            continue
        key = digest(encoded([uid, event["status"], event["owner"]]))
        if key not in sent:
            pending.append(dict(event, notification_id=key))
            sent.add(key)
    return pending


def calendar_bytes(events, day):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//MB Security Audit//Review Calendar//EN",
             "CALSCALE:GREGORIAN"]
    for event in events:
        lines.extend(["BEGIN:VEVENT", "UID:" + event["uid"] + "@mb.local",
                      f"DTSTAMP:{day:%Y%m%d}T000000Z",
                      "DTSTART;VALUE=DATE:" + event["due"].replace("-", ""),
                      f"SUMMARY:{event['kind']} {event['id']} {event['status']}",
                      "DESCRIPTION:Owner " + event["owner"], "END:VEVENT"])
    lines.append("END:VCALENDAR")
    # All fields use ASCII aliases, so octets equal characters.
    folded = []
    for line in lines:
        require(line.isascii() and "\r" not in line and "\n" not in line, "Invalid calendar field")
        while len(line) > 75:
            folded.append(line[:75])
            line = " " + line[75:]
        folded.append(line)
    return ("\r\n".join(folded) + "\r\n").encode("ascii")
