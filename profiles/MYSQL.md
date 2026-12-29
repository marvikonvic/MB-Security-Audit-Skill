# MySQL

**Control owner** — Database owner

**Applicability** — Deployments using MySQL. Retain [DB](../profiles/DB.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MYSQL.01 | Server roles are reviewed by schema | Role export |
| MYSQL.02 | Transport policy covers replication links | Channel policy |
| MYSQL.03 | Binary logs have an approved lifetime | Rotation schedule |
| MYSQL.04 | Bulk import capability is restricted | Privilege review |
| MYSQL.05 | Definer accounts have active owners | Routine inventory |
| MYSQL.06 | Temporary exports use encrypted volumes restricted to approved export operators | Export log |
| MYSQL.07 | Failover includes grant reconciliation | Failover record |
