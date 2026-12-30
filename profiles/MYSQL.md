# MySQL

**Control owner** — Database owner

**Applicability** — Deployments using MySQL. Retain [DB](../profiles/DB.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MYSQL.01 | Server roles are reviewed by schema. Resolve effective role privileges separately for each schema. | Role export with dated outcomes for application schema and unrelated reporting schema |
| MYSQL.02 | Transport policy covers replication links. Confirm actual replication transport on every channel. | Channel policy with dated outcomes for primary replication and alternate channel |
| MYSQL.03 | Binary logs have an approved lifetime. Compare actual retained binary logs with recovery and deletion limits. | Rotation schedule with dated outcomes for oldest recoverable point and disposal deadline |
| MYSQL.04 | Bulk import capability is restricted. Limit bulk loading rights to assigned identities and sources. | Privilege review with dated outcomes for approved import job and ordinary application role |
| MYSQL.05 | Definer accounts have active owners. Resolve each active routine definer to an accountable maintained identity. | Routine inventory with dated outcomes for current routine and migrated definition |
| MYSQL.06 | Temporary exports use encrypted volumes restricted to approved export operators. Verify staging encryption and effective export reader grants. | Export log with dated outcomes for initial export and an interrupted transfer |
| MYSQL.07 | Failover includes grant reconciliation. Compare effective privileges before and after primary changes. | Failover record with dated outcomes for failover and return to the former primary |
