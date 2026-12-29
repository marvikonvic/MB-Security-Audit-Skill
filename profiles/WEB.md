# Web and production

Suggested evidence — Redacted effective policy records for the application and proxies.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WEB.01 | HTTP permanently redirects to HTTPS with 301 or 308 and serves content over HTTPS | Redirect status and HTTPS response records |
| WEB.02 | Certificate chain, domain, renewal and TLS 1.2 or later policy are verified | Certificate inventory and TLS policy |
| WEB.03 | HSTS duration follows policy with confirmed subdomain readiness | HSTS header and subdomain inventory |
| WEB.04 | CSP restricts scripts with documented exceptions and distinct enforcement modes | Enforced and reporting script policies |
| WEB.05 | Frame embedding is limited by frame-ancestors or X-Frame-Options | Embedding directive and header samples |
| WEB.06 | MIME policy includes nosniff | Content type option header records |
| WEB.07 | Referrer policy limits disclosure of private paths | Referrer directive and navigation examples |
| WEB.08 | Permissions Policy denies browser features outside the approved feature list | Feature allowlist and business requirements |
| WEB.09 | Response headers and errors omit internal host names and software build versions | Response header and error field samples |
| WEB.10 | Production disables debugging and verbose messages | Deployment debug flags and response samples |
| WEB.11 | Production isolates test accounts, demo data, backups, metadata and internal source maps | Public file inventory and test account status |
| WEB.12 | Failed logins and denied privileges trigger redacted logging and alerts | Redacted authentication events and alert receipts |
