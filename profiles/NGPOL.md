# Nginx

**Control owner** — Web administrator

**Applicability** — Deployments using Nginx. Retain [NGINX](../profiles/NGINX.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| NGPOL.01 | Default listeners reject unknown host names. Verify unmatched names receive the approved rejection outcome. | Listener policy with dated outcomes for registered host and unmatched name |
| NGPOL.02 | Upstream timeout budgets reflect service limits. Compare connection and response windows with end-to-end service limits. | Timeout matrix with dated outcomes for normal response and delayed upstream |
| NGPOL.03 | Upload limits match route requirements. Apply the approved request size at each upload route. | Route size table with dated outcomes for a request at the limit and one above |
| NGPOL.04 | Temporary request files use restricted storage. Restrict temporary body files to designated worker identities. | Storage policy with dated outcomes for buffered request and cleanup after interruption |
| NGPOL.05 | Reloads retain a tested fallback configuration. Bind a verified previous configuration to each reload. | Change rehearsal with dated outcomes for normal reload and rejected candidate |
| NGPOL.06 | Access logs omit sensitive query fields. Check every active access log format for private query values. | Log sample with dated outcomes for successful request and error logging |
| NGPOL.07 | Inherited location policies have review records. Review resolved directives across nested request locations. | Inheritance review with dated outcomes for parent route and nested override |
