# Magento 2 installation

Suggested evidence — Redacted deployment record, version, module inventory and operator confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MAG.01 | Production uses production mode or a documented exception | Deployment mode and approved exceptions |
| MAG.02 | The installed release has records of Adobe bulletin implementation | Release version and bulletin disposition register |
| MAG.03 | Magento Admin login records show a factor challenge for each enabled administrator authentication provider | Admin login challenge records by access path |
| MAG.04 | Admin path policy is recorded separately from MFA | Redacted admin route policy |
| MAG.05 | Checkout enforces CSP with separate report-only records | Checkout enforcement headers and reporting records |
| MAG.06 | The web root is pub or equivalent with isolated private directories | Document root and private path checks |
| MAG.07 | env.php has restricted permissions and a separate lifecycle | Configuration permissions and deployment policy |
| MAG.08 | auth.json and Composer credentials remain private | Composer credential access list |
| MAG.09 | Environments use distinct encryption key identifiers with access limited to their assigned identities | Key identifiers and environment grants |
| MAG.10 | Integrations use minimal ACL permissions | Integration resource grants |
| MAG.11 | FPC and Varnish isolate private data | Cache isolation test for separate accounts |
| MAG.12 | Checkout scripts have an owner, source and purpose | Checkout script register |
| MAG.13 | Third-party modules and versions are inventoried | Installed extension inventory |
| MAG.14 | Unused integrations and tokens are revoked | Revocation records for retired integrations |
| MAG.15 | Cron jobs and consumers use minimal system permissions | Cron and consumer account grants |
| MAG.16 | Critical administrative changes leave an audit trail | Dated admin change records |
| MAG.17 | Supporting services follow the supported version matrix | Service versions and release compatibility matrix |
