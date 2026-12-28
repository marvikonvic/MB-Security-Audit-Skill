# Cloudflare

**Control owner** — Edge administrator

**Applicability** — Deployments using Cloudflare. Retain [CF](../profiles/CF.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

| ID | PASS criterion | Suggested evidence |
|---|---|---|
| EDGE.01 | DNSSEC changes include registrar coordination | Delegation ticket |
| EDGE.02 | WAF exceptions have expiry dates | Exception register |
| EDGE.03 | Zone transfers have two custodians | Transfer approval |
| EDGE.04 | Origin host overrides match routing policy | Route map |
| EDGE.05 | Bot exclusions have documented scope | Exclusion list |
| EDGE.06 | Zone exports omit credential values | Export review |
| EDGE.07 | Emergency bypasses undergo closure review | Incident timeline |
