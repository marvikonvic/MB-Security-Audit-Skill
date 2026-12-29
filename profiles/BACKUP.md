# Backup and recovery

Suggested evidence — Backup report and separate restore drill record.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| BACKUP.01 | Automated backups cover the database and each file set in the approved restore inventory | Backup job selection and restore inventory |
| BACKUP.02 | Backups are encrypted and separate from production | Encryption state and location register |
| BACKUP.03 | Records confirm a successful isolated restore drill | Isolated restore drill report |
| BACKUP.04 | Achieved RPO and RTO meet owner targets | Measured downtime and recovery point against targets |
| BACKUP.05 | Backup failures trigger a defined notification | Failure notification receipt |
