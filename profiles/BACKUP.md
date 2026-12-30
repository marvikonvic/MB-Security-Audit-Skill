# Backup and recovery

Suggested evidence — Backup report and separate restore drill record.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| BACKUP.01 | Scheduled jobs include the database and every required file set in the approved restore inventory with a successful run in the agreed window | Restore inventory joined to job selections, exclusions and last successful artifact manifests |
| BACKUP.02 | Every retained copy is encrypted and isolated from the production failure domain with independent access and recovery key controls | Copy-level encryption state, recovery key grants and failure-domain separation records |
| BACKUP.03 | A completed drill within the required interval restores the selected database and files in isolation and verifies integrity and application usability | Dated drill record with source artifact IDs, isolated destination, integrity results and functional acceptance |
| BACKUP.04 | Both measured data loss and elapsed time to accepted service restoration are at or below the owner's approved RPO and RTO respectively | Approved targets and aligned incident, last recovered data and service acceptance timestamps |
| BACKUP.05 | Each qualifying backup failure reaches its assigned recipient within the approved notification window and follows the escalation policy | Failure event timestamps and correlated delivery and escalation receipts |
