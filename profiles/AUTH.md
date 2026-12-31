# Identity and access

Suggested evidence — Role matrix, redacted session policy and identity test records.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| AUTH.01 | Public and private APIs have approved identity policies. All API routes require authentication by default. Public exceptions require explicit declaration, justification, documentation and independent review by method, route and version with owner, purpose and allowed fields. Verify user or service identity before protected access. | Endpoint identity matrix plus effective fallback policy, public allowlist with approvals and anonymous versus authenticated outcomes. |
| AUTH.02 | Session cookies use Secure, HttpOnly and a justified SameSite setting | Redacted Set-Cookie samples and cross-site rationale |
| AUTH.03 | Rate limits cover login, OTP, reset, registration and expensive calls. Apply per-actor or source rate and workload limits to public and protected operations including request size and concurrency. | Route limit configuration and approved thresholds plus quota policy and boundary outcomes for normal and excessive workloads. |
| AUTH.04 | Local passwords meet approved length and password hashing parameters or all logins use the designated identity provider | Password policy and storage settings or identity provider coverage |
| AUTH.05 | Every admin route denies identities outside its approved role list | Admin route grants and role matrix |
| AUTH.06 | Object permissions respect ownership or explicit delegation. Enforce tenant boundaries for each object including nested and bulk access. | Owner and delegate authorization tests plus owner, delegate and unrelated tenant outcomes for individual and batch objects. |
| AUTH.07 | State changes reject read-only methods and verify CSRF tokens or approved equivalents for cookie sessions | Route methods and CSRF rejection results |
| AUTH.08 | Recovery uses a single-use expiring confirmation invalidated by password changes | Recovery expiry and invalidation tests |
| AUTH.09 | Tokens come from a platform cryptographic random generator with the policy minimum entropy | Token generation API reference and reviewed call site |
| AUTH.10 | Failed logins enforce the configured delay or lockout at the approved attempt threshold | Failed login counters and throttle test timestamps |
| AUTH.11 | Session IDs change on login and privilege changes | Session rotation test results |
| AUTH.12 | Logout revokes the server session | Server logout invalidation record |
| AUTH.13 | Sessions have absolute and idle timeouts | Idle and absolute expiry settings |
| AUTH.14 | Password changes allow users to terminate other sessions | Session termination test after credential change |
| AUTH.15 | The approved access policy mandates MFA for every privileged role in the role inventory | Approved privileged role inventory and MFA policy revision |
| AUTH.16 | Changing MFA, passwords or primary contacts requires reauthentication | Reauthentication tests for account changes |
| AUTH.17 | Recovery responses return the same status and public message for registered and unregistered identifiers | Matched recovery response samples |
| AUTH.18 | API tokens have limited scope, expiry and revocation | Token grant register and revocation records |
| AUTH.19 | Organizations have isolated data | Cross-organization denial tests |
| AUTH.20 | Administrative privileges are minimal and periodically reapproved | Dated entitlement reviews and role justifications |
| AUTH.21 | JWT policy defines permitted algorithms, issuer, audience, expiry and rotation | Token verification settings and key rotation schedule |
