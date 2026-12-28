"""Create provider payloads locally. Delivery requires a destination-bound digest."""
from http.client import HTTPSConnection
import os
import re
from urllib.parse import urlsplit

from core.records import digest, encoded
from scripts.report import require

DESTINATIONS = {
    "github": ("github.com", r"/repos/[\w.-]+/[\w.-]+/issues"),
    "gitlab": ("gitlab.com", r"/api/v4/projects/\d+/issues"),
    "jira": (".atlassian.net", r"/rest/api/3/issue"),
    "slack": ("hooks.slack.com", r"/services/[\w/-]+"),
    "teams": (".environment.api.powerplatform.com", r"/powerautomate/automations/direct/workflows/[\w/-]+"),
}


def draft(provider, result, project=None):
    require(provider in DESTINATIONS, "Unknown provider")
    ids = [r["id"] for r in result["input"]["rows"] if r["status"] in ("FAIL", "WARN")]
    title = f"Control review / {result['gate']} / {len(ids)} open"
    body = ", ".join(ids) or "No open findings. Check coverage before sign-off."
    if provider == "jira":
        require(project and re.fullmatch("[A-Z][A-Z0-9]{1,30}", project), "Jira key required")
        description = dict(type="doc", version=1, content=[dict(type="paragraph",
                           content=[dict(type="text", text=body)])])
        return dict(fields=dict(project=dict(key=project), summary=title, description=description,
                                issuetype=dict(name="Task")))
    if provider == "teams":
        card = dict(type="AdaptiveCard", version="1.4", body=[dict(type="TextBlock", text=text, wrap=True)
                                                              for text in (title, body)])
        return dict(type="message", attachments=[dict(contentType="application/vnd.microsoft.card.adaptive",
                                                      content=card)])
    if provider == "slack":
        return dict(text=title+"\n"+body, mrkdwn=False)
    return {"title": title, "body" if provider == "github" else "description": body}


def approval(provider, url, payload):
    parsed = urlsplit(url)
    host, path = DESTINATIONS[provider]
    require(parsed.scheme == "https" and parsed.netloc == parsed.hostname and not parsed.fragment
            and re.fullmatch(path, parsed.path) and ".." not in parsed.path
            and (parsed.hostname.endswith(host) if host.startswith(".") else
                 parsed.hostname == ("api.github.com" if provider == "github" else host)), "Invalid destination")
    return digest(encoded([provider, url, payload]))


def deliver(provider, url, payload, approved):
    require(approved and approved == approval(provider, url, payload), "Approval mismatch")
    parsed = urlsplit(url)
    headers = {"Content-Type": "application/json"}
    if provider in ("github", "gitlab", "jira"):
        headers["Authorization"] = os.environ["MB_AUTHORIZATION"]
    client = HTTPSConnection(parsed.hostname, timeout=15)
    try:
        target = parsed.path + ("?"+parsed.query if parsed.query else "")
        client.request("POST", target, encoded(payload), headers)
        response = client.getresponse()
        require(200 <= response.status < 300, "Delivery failed")
        return response.status
    finally:
        client.close()
