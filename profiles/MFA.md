# MFA and Passkeys

**Control owner** — Identity owner

**Applicability** — Deployments using MFA and Passkeys. Retain [AUTH](../profiles/AUTH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

| ID | PASS criterion | Suggested evidence |
|---|---|---|
| MFA.01 | Privileged roles require a second factor | Enrollment coverage |
| MFA.02 | Passkey relying parties have verified domains | Domain register |
| MFA.03 | Factor replacement requires identity verification | Replacement record |
| MFA.04 | Recovery codes are individually revocable | Recovery procedure |
| MFA.05 | Temporary exemptions have end dates | Exemption list |
| MFA.06 | Lost devices trigger credential retirement | Loss record |
| MFA.07 | Enrollment changes notify account owners | Notification receipt |
