# Cloudflare and CDN

Suggested evidence — Edge policy excerpt and assigned responsibilities.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| CF.01 | Domain and token administration follows least privilege. Check zone scope and actions for each administrative principal. | Zone and token grant matrix with dated outcomes for assigned zone and unrelated zone |
| CF.02 | Origin connections verify the origin certificate and encrypt traffic. Confirm verified encrypted connections on every origin leg. | Origin authentication and transport settings with dated outcomes for primary and fallback certificate outcomes |
| CF.03 | Shared cache rules respect private routes and sessions. Exclude personalized responses from shared reuse. | Cache bypass rules and session tests with dated outcomes for two customers and an anonymous cache hit |
| CF.04 | DNS and CDN rule changes leave an audit trail. Include actor, time, affected zone and before and after state. | Dated DNS and CDN change log with dated outcomes for manual DNS edit and automated CDN change |
