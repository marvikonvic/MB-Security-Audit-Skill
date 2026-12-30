# MariaDB

**Control owner** — Database owner

**Applicability** — Deployments using MariaDB. Retain [DB](../profiles/DB.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MARIA.01 | Administrative authentication plugins have approval. Match enabled administrative login methods to approved accounts. | Plugin inventory with dated outcomes for primary and fallback administrator paths |
| MARIA.02 | Galera members match approved nodes. Reconcile cluster membership and joining nodes with approved identities. | Membership record with dated outcomes for planned replacement and retired node |
| MARIA.03 | Replication users have distinct identities. Bind each replication relationship to an accountable principal. | User register with dated outcomes for two independent replica connections |
| MARIA.04 | Audit events include privilege changes. Correlate role grants and withdrawals with attributable events. | Audit sample with dated outcomes for grant and revocation records |
| MARIA.05 | Storage engines meet durability policy. Match active table engines to approved recovery guarantees. | Engine matrix with dated outcomes for persistent ledger and approved temporary table |
| MARIA.06 | Schema changes preserve role assignments. Compare effective grants across migration boundaries. | Migration review with dated outcomes for pre-migration and post-migration permissions |
| MARIA.07 | Historical table versions respect deletion deadlines. Apply deletion schedules to version history as well as current rows. | History policy with dated outcomes for a removed record and a retained historical version |
