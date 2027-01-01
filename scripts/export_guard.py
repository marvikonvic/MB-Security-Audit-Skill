"""Client export checks on the scoped model and staged package."""
from hashlib import sha256
from io import BytesIO
import json
from zipfile import ZipFile
from xml.etree import ElementTree

from private_io import read_bytes
from reliability import redact

FILES = {"report." + suffix for suffix in ("md", "html", "json", "pdf", "docx", "xlsx", "csv")}
FILES.update(("junit.xml", "results.sarif"))
TABLES = {
    "history": "date revision score Δ status coverage CI overdue",
    "severity": "critical high medium low informational",
    "overdue": "ID",
    "comparison": "production staging",
    "register": "ID status severity",
    "limits": "revision status coverage CI decision limits",
    "decision": "ID decision",
}


def check(condition):
    if not condition:
        raise ValueError("Client export validation failed")


def fingerprint(model, images):
    return (sha256(json.dumps(model, sort_keys=True).encode()).digest(),
            tuple(sha256(image).digest() for image in images))


class ClientView(dict):
    """Bind the projection to its processed images. Detect accidental changes before rendering."""
    def __init__(self, model, images, client, clients):
        super().__init__(model)
        check(len(self["groups"]) == 1)
        group = self["groups"][0]
        check(group["client"] == client and group["views"])
        for view in group["views"]:
            check(view["client"] == client and not view["passports"])
            tables = {block["name"]: block for block in view["tables"]}
            check(len(tables) == len(view["tables"]))
            check({"limits", "history", "register", "severity"} <= tables.keys())
            for name, block in tables.items():
                check(name in TABLES and block["columns"] == TABLES[name].split())
            check(tables["register"]["rows"] == [
                [row["id"], row["status"], row["severity"]] for row in view["controls"]])
            last = tables["history"]["rows"][-1]
            summary = tables["limits"]["rows"][0]
            check(summary[0] == last[1] == view["revision"] and summary[2:4] == last[5:7])
        labels = [*self["brand"].values(), *self["history"]]
        for view in group["views"]:
            labels.extend(view[key] for key in ("project", "env", "technology", "revision"))
            labels.extend(row[1] for row in view["tables"][0]["rows"])
        for other in clients:
            if other != client:
                check(all(other.casefold() not in label.casefold() for label in labels))
        self.expected = fingerprint(self, images)


def preflight(model, images):
    if isinstance(model, ClientView) or model["kind"] == "client":
        check(isinstance(model, ClientView) and model.expected == fingerprint(model, images))
        check(redact(model, "client") == model)


def verify_package(folder, model):
    check({path.name for path in folder.iterdir()} == FILES)
    def member(name):
        return read_bytes(folder / name, limit=64 * 1024 * 1024, root=folder)

    check(json.loads(member("report.json")) == model)
    for suffix in ("xlsx", "docx"):
        with ZipFile(BytesIO(member("report." + suffix))) as archive:
            for name in archive.namelist():
                check("/embeddings/" not in name and not name.endswith(".bin"))
                if name.endswith(".rels"):
                    links = ElementTree.fromstring(archive.read(name))
                    check(all(link.get("TargetMode") != "External" for link in links))
            if suffix == "xlsx":
                workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
                check(all(sheet.get("state", "visible") == "visible"
                          for sheet in workbook.findall(".//{*}sheet")))
