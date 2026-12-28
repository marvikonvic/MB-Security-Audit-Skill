# Nginx

**Control owner** — Web administrator

**Applicability** — Deployments using Nginx. Retain [NGINX](../profiles/NGINX.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

| ID | PASS criterion | Suggested evidence |
|---|---|---|
| NGPOL.01 | Default listeners reject unknown host names | Listener policy |
| NGPOL.02 | Upstream timeout budgets reflect service limits | Timeout matrix |
| NGPOL.03 | Upload limits match route requirements | Route size table |
| NGPOL.04 | Temporary request files use restricted storage | Storage policy |
| NGPOL.05 | Reloads retain a tested fallback configuration | Change rehearsal |
| NGPOL.06 | Access logs omit sensitive query fields | Log sample |
| NGPOL.07 | Inherited location policies have review records | Inheritance review |
