# Cloudflare

**Control owner** — Edge administrator

**Applicability** — Deployments using Cloudflare. Retain [CF](../profiles/CF.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| EDGE.01 | DNSSEC changes include registrar coordination. Match zone changes to approved registrar updates and completion records. | Delegation ticket with dated outcomes for planned change and registrar completion |
| EDGE.02 | WAF exceptions have expiry dates. Require bounded exception scope and automatic or verified removal. | Exception register with dated outcomes for the exception before and after its deadline |
| EDGE.03 | Zone transfers have two custodians. Record two distinct authorized custodians per transfer. | Transfer approval with dated outcomes for dual approval and repeated single identity |
| EDGE.04 | Origin host overrides match routing policy. Compare effective upstream hostnames to approved routes. | Route map with dated outcomes for default route and an overridden path |
| EDGE.05 | Bot exclusions have documented scope. Limit exclusions to named traffic classes and routes. | Exclusion list with dated outcomes for approved automation and unrelated traffic |
| EDGE.06 | Zone exports omit credential values. Review exported fields and nested settings before distribution. | Export review with dated outcomes for normal export and nested integration settings |
| EDGE.07 | Emergency bypasses undergo closure review. Confirm removal and owner review when the incident ends. | Incident timeline with dated outcomes for incident closure and a later policy snapshot |
