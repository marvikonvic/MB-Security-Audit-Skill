"""Create provider drafts locally. No credentials or network transport."""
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


def destination_digest(provider, url, payload):
    """Legacy integrity calculation only. Never evidence of human authorization."""
    require(provider in DESTINATIONS, "Unknown provider")
    parsed = urlsplit(url)
    host, path = DESTINATIONS[provider]
    require(parsed.scheme == "https" and parsed.netloc == parsed.hostname and not parsed.fragment
            and re.fullmatch(path, parsed.path) and ".." not in parsed.path
            and (parsed.hostname.endswith(host) if host.startswith(".") else
                 parsed.hostname == ("api.github.com" if provider == "github" else host)), "Invalid destination")
    return digest(encoded([provider, url, payload]))


# Retain the old import for integrations comparing archived checksums.
approval = destination_digest


def deliver(provider, url, payload, approved):
    """Deprecated compatibility boundary. Never inspect arguments or make a request."""
    raise ValueError("External delivery disabled. Use a local draft.")
