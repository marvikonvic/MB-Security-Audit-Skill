# MFA and Passkeys

**Control owner** — Identity owner

**Applicability** — Deployments using MFA and Passkeys. Retain [AUTH](../profiles/AUTH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MFA.01 | Each active privileged identity is enrolled and enforced MFA rejects single-factor access on every privileged sign-in path | Enrollment roster and single-factor denial results by path |
| MFA.02 | Passkey relying parties have verified domains. Match each active relying party to approved sign-in domains. | Domain register with dated outcomes for approved domain and removed alias |
| MFA.03 | Factor replacement requires identity verification. Verify identity before activating a replacement factor. | Replacement record with dated outcomes for verified replacement and incomplete recovery request |
| MFA.04 | Recovery codes are individually revocable. Confirm one recovery code can be retired without retaining its authority. | Recovery procedure with dated outcomes for revoked code and another active code |
| MFA.05 | Temporary exemptions have end dates. Verify enforcement resumes automatically or through documented closure. | Exemption list with dated outcomes for last exempt interval and first required challenge |
| MFA.06 | Lost devices trigger credential retirement. Match each reported loss to retirement of affected credentials. | Loss record with dated outcomes for lost device and retained registered device |
| MFA.07 | Enrollment changes notify account owners. Correlate changes with delivery to the existing trusted contact. | Notification receipt with dated outcomes for new enrollment and factor removal |
