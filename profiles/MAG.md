# Magento 2 installation

Suggested evidence — Redacted deployment record, version, module inventory and operator confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MAG.01 | Every node runs production mode or has an approved, unexpired node-specific exception | Node mode snapshot with exception scope and expiry |
| MAG.02 | Every applicable bulletin has a deployed fix or a recorded outstanding decision under the approved patch policy and within deadline | Build identifiers joined to bulletin decisions and patch dates |
| MAG.03 | Each enabled Admin login path records a successful factor challenge before access, including delegated sign-in | Provider and path login decisions linked to factor events |
| MAG.04 | Every Admin entry matches its approved route policy with a separate MFA decision | Redacted effective entry mappings and dated policy approvals |
| MAG.05 | Every checkout route enforces the approved CSP and identifies report-only policies separately | Response policy samples by checkout step and enforcement disposition |
| MAG.06 | Each public document root is pub or an equivalent boundary excluding private directories | Effective root mappings and approved private-path denial results |
| MAG.07 | Only assigned identities can read or change env.php and its lifecycle is separate from published builds | Effective file grants joined to deployment and rotation records |
| MAG.08 | Only assigned build identities can access credentials and no distributable artifact contains them | Redacted credential grants and sanitized artifact inventory |
| MAG.09 | Each environment uses distinct encryption key material accessible only to its designated identities | Opaque key identifiers and underlying key grants by environment |
| MAG.10 | Every granted resource is justified by a documented integration operation within its approved scope | Effective resource grants mapped to approved integration actions |
| MAG.11 | Shared cache responses exclude account-specific content and private fragments resolve only for the current account | Redacted paired account and guest cache observations with cache status |
| MAG.12 | Every loaded checkout script has an approved source, accountable owner and documented purpose | Observed script origins matched to owner and purpose records |
| MAG.13 | Each installed third-party module maps to an inventory entry with its exact deployed version or immutable revision | Deployed package and local module list reconciled to inventory |
| MAG.14 | Every retired integration is disabled and all associated tokens have confirmed revocation by the policy deadline | Retirement dates, token aliases and revocation outcomes |
| MAG.15 | Effective job identities have only the file, queue and system privileges needed for assigned tasks | Job definitions and effective grants by execution identity |
| MAG.16 | Each sampled critical change records actor, time, affected scope, action and outcome in the approved audit trail | Change tickets joined to redacted event records by action and scope |
| MAG.17 | Each active service version falls within the approved compatibility matrix for the exact installed release | Runtime service versions joined to the release-specific matrix |
