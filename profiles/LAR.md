# Laravel

Suggested evidence — Application policy and redacted installation record.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| LAR.01 | Every mass assignment path limits writable attributes to the approved fields for that operation and actor | Revision evidence — model assignment rules and recorded persisted fields from create and update cases |
| LAR.02 | Each protected operation authorizes its subject and validates accepted fields before any side effect through policies, Form Requests or equivalent checks | Revision evidence — route-to-policy and validator mapping with denial and invalid-input state comparisons |
| LAR.03 | Each raw output has a traced fixed trusted source or a reviewed sanitizer matching its exact rendering context | Revision evidence — source-to-template traces and sanitized output examples for each raw sink |
| LAR.04 | All external values use query bindings and variable SQL structure is selected from fixed approved expressions | Revision evidence — raw expression inventory with separate binding lists and sort mappings |
| LAR.05 | The effective debug flag is false across production processes and external error responses omit diagnostics | Deployment evidence required — resolved debug flags after configuration caching and redacted production error dispositions |
| LAR.06 | Each environment has independent key material with effective grants limited to its approved runtime and maintenance identities | Deployment evidence required — opaque key identities and environment-specific grant records including any rotation overlap |
| LAR.07 | Each serving root exposes only the public entry directory or an equivalent mapping excluding private application files | Deployment evidence required — effective origin mappings and approved denial records for nonpublic paths |
| LAR.08 | Each enabled dashboard requires an approved authenticated role on every exposed route and rejects unauthorized users | Deployment evidence required — deployed route inventory with gate outcomes for guest, ordinary and authorized users |
| LAR.09 | Token operations enforce approved abilities or scopes and revoked credentials lose access by the policy deadline | Deployment evidence required — token-to-operation permission map and redacted before and after revocation decisions |
| LAR.10 | Private objects reject anonymous and unrelated access and delegated access expires under the approved policy | Deployment evidence required — effective disk and object grants with download decisions by identity and expiry |
| LAR.11 | Serialized jobs and failure records contain only fields required for processing or approved diagnostics and exclude credentials | Revision evidence — redacted serialized payload fields mapped to worker needs and failure storage |
| LAR.12 | Each resolved primary and fallback mail or payment transport uses an approved provider account for its production purpose | Deployment evidence required — effective transport and fallback bindings matched to provider approvals by environment |
| LAR.13 | Workers restore the authorized tenant before access and clear it on success, retry and failure without crossing tenant boundaries | Deployment evidence required — redacted tenant and resource traces for sequential jobs on the same deployed worker |
