# Magento 2 installation

Suggested evidence — Redacted deployment record, version, module inventory and operator confirmation. For each criterion, cite a separate reference, version and date or describe the specific gap.

| ID | PASS criterion |
|---|---|
| MAG.01 | Production uses production mode or a documented exception |
| MAG.02 | The installed release has records of Adobe bulletin implementation |
| MAG.03 | Administrator MFA is enforced and verified |
| MAG.04 | Admin path policy is recorded separately from MFA |
| MAG.05 | Checkout enforces CSP with separate report-only records |
| MAG.06 | The web root is pub or equivalent with isolated private directories |
| MAG.07 | env.php has restricted permissions and a separate lifecycle |
| MAG.08 | auth.json and Composer credentials remain private |
| MAG.09 | Independent environments use separate protected encryption keys |
| MAG.10 | Integrations use minimal ACL permissions |
| MAG.11 | FPC and Varnish isolate private data |
| MAG.12 | Checkout scripts have an owner, source and purpose |
| MAG.13 | Third-party modules and versions are inventoried |
| MAG.14 | Unused integrations and tokens are revoked |
| MAG.15 | Cron jobs and consumers use minimal system permissions |
| MAG.16 | Critical administrative changes leave an audit trail |
| MAG.17 | Supporting services follow the supported version matrix |
