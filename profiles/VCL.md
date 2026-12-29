# Varnish

**Control owner** — Caching owner

**Applicability** — Deployments using Varnish. Retain [VARNISH](../profiles/VARNISH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| VCL.01 | Cache keys account for language and tenant | Variation matrix |
| VCL.02 | Grace windows respect content expiry | Grace policy |
| VCL.03 | Cookie handling preserves personalization boundaries | Cookie classification |
| VCL.04 | Purge requests are attributable to a service | Purge log |
| VCL.05 | Cache warming excludes authenticated content | Warm list |
| VCL.06 | Backend changes invalidate affected objects | Change record |
| VCL.07 | Diagnostic headers follow disclosure rules | Header sample |
