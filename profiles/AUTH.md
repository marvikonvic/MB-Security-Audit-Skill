# Identity and access

Suggested evidence — Role matrix, redacted session policy and identity test records. For each criterion, cite a separate reference, version and date or describe the specific gap.

| ID | PASS criterion |
|---|---|
| AUTH.01 | Public and private APIs have approved identity policies |
| AUTH.02 | Session cookies use Secure, HttpOnly and a justified SameSite setting |
| AUTH.03 | Rate limits cover login, OTP, reset, registration and expensive calls |
| AUTH.04 | Passwords follow approved length and secure storage policies or identity is managed |
| AUTH.05 | Administration requires an appropriate role |
| AUTH.06 | Object permissions respect ownership or explicit delegation |
| AUTH.07 | State changes use appropriate methods and CSRF protection for cookie sessions |
| AUTH.08 | Recovery uses a single-use expiring confirmation invalidated by password changes |
| AUTH.09 | Token issuance uses a standard secure generator |
| AUTH.10 | Failed logins trigger controlled throttling |
| AUTH.11 | Session IDs change on login and privilege changes |
| AUTH.12 | Logout revokes the server session |
| AUTH.13 | Sessions have absolute and idle timeouts |
| AUTH.14 | Password changes allow users to terminate other sessions |
| AUTH.15 | Privileged accounts require MFA |
| AUTH.16 | Changing MFA, passwords or primary contacts requires reauthentication |
| AUTH.17 | Recovery responses preserve account privacy |
| AUTH.18 | API tokens have limited scope, expiry and revocation |
| AUTH.19 | Organizations have isolated data |
| AUTH.20 | Administrative privileges are minimal and periodically reapproved |
| AUTH.21 | JWT policy defines permitted algorithms, issuer, audience, expiry and rotation |
