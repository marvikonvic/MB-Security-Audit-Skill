# Varnish

**Control owner** — Caching owner

**Applicability** — Deployments using Varnish. Retain [VARNISH](../profiles/VARNISH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| VCL.01 | Cache keys account for language and tenant. Partition cache variants by effective tenant and locale. | Variation matrix with dated outcomes for two tenants and two languages on one path |
| VCL.02 | Grace windows respect content expiry. Bound stale delivery by the approved content lifetime. | Grace policy with dated outcomes for origin outage before and after final expiry |
| VCL.03 | Cookie handling preserves personalization boundaries. Classify cookies before removing them from variation decisions. | Cookie classification with dated outcomes for anonymous tracking cookie and authenticated session |
| VCL.04 | Purge requests are attributable to a service. Correlate each invalidation with an authorized service identity. | Purge log with dated outcomes for deployment purge and manual maintenance action |
| VCL.05 | Cache warming excludes authenticated content. Limit warming to approved public response variants. | Warm list with dated outcomes for public landing page and excluded account route |
| VCL.06 | Backend changes invalidate affected objects. Map backend releases to affected objects and confirmed invalidation. | Change record with dated outcomes for changed object and unaffected neighboring route |
| VCL.07 | Diagnostic headers follow disclosure rules. Check externally visible cache diagnostics against disclosure policy. | Header sample with dated outcomes for internal diagnostic view and public cache hit |
