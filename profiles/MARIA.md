# MariaDB

**Control owner** — Database owner

**Applicability** — Deployments using MariaDB. Retain [DB](../profiles/DB.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

| ID | PASS criterion | Suggested evidence |
|---|---|---|
| MARIA.01 | Administrative authentication plugins have approval | Plugin inventory |
| MARIA.02 | Galera members match approved nodes | Membership record |
| MARIA.03 | Replication users have distinct identities | User register |
| MARIA.04 | Audit events include privilege changes | Audit sample |
| MARIA.05 | Storage engines meet durability policy | Engine matrix |
| MARIA.06 | Schema changes preserve role assignments | Migration review |
| MARIA.07 | Historical table versions respect deletion deadlines | History policy |
