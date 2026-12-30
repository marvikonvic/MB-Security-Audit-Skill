"""Bundle the local dashboard. No remote assets, file imports or executable evidence."""
import base64
import hashlib
import json
from datetime import date
from pathlib import Path

from private_io import read_bytes
from reliability import VERSION, redact

TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "dashboard"


def logo_uri(path):
    if not path:
        return ""
    content = read_bytes(path, 512 * 1024)
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif content.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    else:
        raise ValueError("Use a PNG or JPEG logo")
    return "data:" + mime + ";base64," + base64.b64encode(content).decode("ascii")


def history_points(previous, current):
    plan = current["plan"]
    points = []
    seen = set()
    for report in [*previous, current]:
        source = report["plan"]
        data = report["input"]
        if any(source[k] != plan[k] for k in ("project", "env")):
            raise ValueError("Different project or environment in history")
        if any(source[k] != data[k] for k in ("project", "env", "revision")):
            raise ValueError("Inconsistent history metadata")
        day = date.fromisoformat(data["run_date"])
        if source["revision"] in seen or (points and day < date.fromisoformat(points[-1]["date"])):
            raise ValueError("Provide unique releases in chronological order")
        seen.add(source["revision"])
        rows = data["rows"]
        if len(rows) != len(source["controls"]) or {r["id"] for r in rows} != set(source["controls"]):
            raise ValueError("History register differs from plan")
        applicable = sum(r["status"] != "N/A" for r in rows)
        done = sum(r["status"] in ("PASS", "FAIL", "WARN") for r in rows)
        points.append(dict(revision=source["revision"], date=day.isoformat(),
                           comparable=set(source["controls"]) == set(plan["controls"]),
                           failed=sum(r["status"] == "FAIL" for r in rows),
                           warned=sum(r["status"] == "WARN" for r in rows),
                           coverage=round(100 * done / applicable, 2) if applicable else None,
                           count=len(rows), gate=report["gate"]))
    return points


def build(result, snapshot, exceptions, *, history=(), organization="", logo=None,
          language="en", theme="light", scorecard=None):
    if language not in ("sr-Latn", "en") or theme not in ("light", "dark"):
        raise ValueError("Invalid dashboard preferences")
    if len(organization) > 100:
        raise ValueError("Organization name exceeds 100 characters")
    accepted = [item for item in exceptions.get("accepted", [])
                if item["revision"] == result["plan"]["revision"]
                and result["decisions"].get(item["id"]) == "ACCEPTED"]
    if scorecard is None:
        from scorecard import overview
        scorecard = overview(result)
    payload = redact(dict(score=scorecard, result=result, baseline=snapshot["records"], accepted=accepted,
                          timeline=history_points(history, result), organization=organization,
                          language=language, theme=theme, version=VERSION))
    # Only the fixed raster prefixes and base64 bytes from logo_uri enter the attribute.
    uri = logo_uri(logo)
    logo_attribute = f' src="{uri}"' if uri else ""
    encoded = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))
    encoded = encoded.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    script = (TEMPLATES / "app.js").read_text("utf8").strip()
    digest = base64.b64encode(hashlib.sha256(script.encode("utf8")).digest()).decode("ascii")
    css = (TEMPLATES / "style.css").read_text("utf8")
    page = (TEMPLATES / "index.html").read_text("utf8")
    return (page.replace("@@LANG@@", language).replace("@@HASH@@", digest).replace("@@STYLE@@", css)
            .replace("@@LOGO@@", logo_attribute).replace("@@SCRIPT@@", script).replace("@@DATA@@", encoded))
