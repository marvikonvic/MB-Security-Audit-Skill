# MySQL and MariaDB

Suggested evidence — Account matrix, connection records and approved topology.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DB.01 | Application accounts have minimal privileges | Database grants and workload matrix |
| DB.02 | Administrative migrations are separate from daily operations | Migration role and runtime grants |
| DB.03 | Only approved services can access the database | Connection allowlist and service inventory |
| DB.04 | Database connections follow data protection policy | Transport settings and data handling policy |
