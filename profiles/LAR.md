# Laravel

Suggested evidence — Application policy and redacted installation record.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| LAR.01 | Models restrict mass assignment fields | Model field allowlist |
| LAR.02 | Policies and Form Requests or equivalents cover authorization and validation | Route policy and request validation matrix |
| LAR.03 | Raw Blade output is limited to trusted content | Raw output source inventory |
| LAR.04 | Raw queries bind variable values through placeholders | Query placeholder and binding samples |
| LAR.05 | Effective production configuration disables APP_DEBUG | Effective production debug flag |
| LAR.06 | Each environment uses a distinct APP_KEY accessible only to its approved runtime and operators | Key identifiers and secret store grants per environment |
| LAR.07 | The web root points to public or equivalent | Document root and private path exclusion tests |
| LAR.08 | Telescope and Horizon enforce access control | Diagnostics route permission tests |
| LAR.09 | Sanctum and Passport define permissions and revocation | Token scope and revocation policy |
| LAR.10 | Private storage enforces access policy | Private disk grants and denial tests |
| LAR.11 | Queue records minimize data | Job payload field inventory |
| LAR.12 | Production uses approved mail and payment services | Effective provider list and approvals |
| LAR.13 | Tenant boundaries extend to background jobs | Job tenant context tests |
