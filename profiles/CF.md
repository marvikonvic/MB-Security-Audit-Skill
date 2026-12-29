# Cloudflare and CDN

Suggested evidence — Edge policy excerpt and assigned responsibilities.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| CF.01 | Domain and token administration follows least privilege | Zone and token grant matrix |
| CF.02 | Origin connections verify the origin certificate and encrypt traffic | Origin authentication and transport settings |
| CF.03 | Shared cache rules respect private routes and sessions | Cache bypass rules and session tests |
| CF.04 | DNS and CDN rule changes leave an audit trail | Dated DNS and CDN change log |
