# OAuth2 and OpenID Connect

**Control owner** — Identity owner

**Applicability** — Deployments using OAuth2 and OpenID Connect. Retain [AUTH](../profiles/AUTH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| OIDC.01 | Clients register exact callback destinations | Client metadata |
| OIDC.02 | Issuer relationships have named approvers | Trust registry |
| OIDC.03 | Audience assignments match consuming services | Audience map |
| OIDC.04 | Public clients require proof of authorization request binding | Client policy |
| OIDC.05 | Refresh grants expire after inactivity | Lifetime policy |
| OIDC.06 | Consent screens match requested scopes | Consent review |
| OIDC.07 | Provider retirement includes grant revocation | Exit record |
