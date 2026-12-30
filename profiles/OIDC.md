# OAuth2 and OpenID Connect

**Control owner** — Identity owner

**Applicability** — Deployments using OAuth2 and OpenID Connect. Retain [AUTH](../profiles/AUTH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| OIDC.01 | Clients register exact callback destinations. Compare registered destinations with the exact approved callback set. | Client metadata with dated outcomes for approved callback and retired destination |
| OIDC.02 | Issuer relationships have named approvers. Tie each active issuer relationship to a named trust decision. | Trust registry with dated outcomes for current issuer and decommissioned tenant |
| OIDC.03 | Audience assignments match consuming services. Check the intended service against each effective audience grant. | Audience map with dated outcomes for designated consumer and unrelated service |
| OIDC.04 | Public clients require proof of authorization request binding. Require public clients to demonstrate binding to the original authorization request. | Client policy with dated outcomes for bound completion and missing binding denial |
| OIDC.05 | Refresh grants expire after inactivity. Verify renewal decisions at the configured inactivity boundary. | Lifetime policy with dated outcomes for recent activity and expired idle grant |
| OIDC.06 | Consent screens match requested scopes. Match every requested permission to the displayed action and purpose. | Consent review with dated outcomes for initial consent and incremental permission request |
| OIDC.07 | Provider retirement includes grant revocation. Reconcile decommissioned providers with outstanding user grants. | Exit record with dated outcomes for retired provider and retained identity relationship |
