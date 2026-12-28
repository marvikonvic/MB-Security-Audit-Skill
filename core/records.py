"""Immutable run directories, externally anchored audit logs and reversible upgrades."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from scripts.catalog import load_controls
from scripts.evidence_io import decode, local_file, safe_label
from scripts.reliability import VERSION, migrate
from scripts.report import ROOT, require, validate


def digest(raw):
    return sha256(raw).hexdigest()


def encoded(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf8")


def save(path, obj):
    with path.open("xb") as stream:
        stream.write(encoded(obj)+b"\n")


def read_json(path):
    return decode(local_file(path).decode("utf-8-sig"))


def inventory(folder):
    result = {}
    for file in sorted(folder.rglob("*")):
        require(not file.is_symlink() and not getattr(file, "is_junction", lambda: False)(), "Linked output")
        if file.is_file() and file != folder/"trail.json":
            result[file.relative_to(folder).as_posix()] = digest(file.read_bytes())
    return result


def seal(folder, reviewer, action, inputs, events=(), started=None):
    require(reviewer.strip() and len(reviewer) <= 100, "Reviewer required")
    records = []
    previous = "0"*64
    for event in [dict(action=action, inputs=inputs), *events, dict(action="outputs", files=inventory(folder))]:
        record = dict(contract=1, version=VERSION, previous=previous,
                      time=started if not records and started else datetime.now(timezone.utc).isoformat(),
                      reviewer=safe_label(reviewer), event=event)
        previous = digest(encoded(record))
        records.append(record)
    save(folder/"trail.json", records)
    return previous


def verify(folder, anchor, destination=None):
    records = read_json(folder/"trail.json")
    require(isinstance(records, list) and len(records) >= 2, "Empty audit trail")
    previous = "0"*64
    for record in records:
        require(record["previous"] == previous and record["contract"] == 1, "Broken chain")
        previous = digest(encoded(record))
    require(previous == anchor and inventory(folder) == records[-1]["event"]["files"], "Integrity mismatch")
    if destination:
        require(not destination.resolve().is_relative_to(folder.resolve()), "Export outside run directory")
        save(destination, records)
    return previous


def upgrade(raw):
    value = decode(raw.decode("utf-8-sig"))
    known = {key for p in (ROOT/"profiles").glob("*.md") for key in load_controls(p)}
    if "records" in value:
        kind = "baseline"
        validate(kind, value)
        ids = [r["id"] for r in value["records"]]
        updated = migrate(value)
    else:
        kind = "report"
        validate(kind, value)
        ids = value["plan"]["controls"]
        data = value["input"]
        require(all(value["plan"][k] == data[k] for k in ("project", "env", "revision"))
                and len(data["rows"]) == len(ids) and set(ids) == {r["id"] for r in data["rows"]},
                "Report scope mismatch")
        updated = value
        updated["plan"]["catalog"] = "2.0"
    require(len(ids) == len(set(ids)) and set(ids) <= known, "Unknown or duplicate controls")
    return kind, validate(kind, updated)


def convert(source, destination=None, reviewer=None):
    raw = local_file(source)
    kind, updated = upgrade(raw)
    if destination is None:
        return kind, digest(raw)
    require(not destination.exists(), "Use a new migration folder")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        folder = Path(tmp)/"migration"
        folder.mkdir()
        backup = folder/"original.json"
        backup.write_bytes(raw)
        require(backup.read_bytes() == raw, "Backup failed")
        save(folder/(kind+".json"), updated)
        anchor = seal(folder, reviewer, "migration", {"source": digest(raw)})
        folder.rename(destination)
    return kind, anchor


def restore(folder, anchor, destination):
    verify(folder, anchor)
    require(not destination.resolve().is_relative_to(folder.resolve()), "Restore outside migration folder")
    original = local_file(folder/"original.json")
    require(digest(original) == read_json(folder/"trail.json")[0]["event"]["inputs"]["source"],
            "Backup changed")
    with destination.open("xb") as stream:
        stream.write(original)


def compare(before, after):
    left, right = before["plan"], after["plan"]
    require(all(left[k] == right[k] for k in ("project", "env")), "Different project or environment")
    def statuses(report):
        return {r["id"]: r["status"] for r in report["input"]["rows"]}
    a, b = statuses(before), statuses(after)
    return [dict(id=k, before=a.get(k, "OUT_OF_SCOPE"), after=b.get(k, "OUT_OF_SCOPE"))
            for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
