# Disaster Recovery

**Control owner** — Continuity owner

**Applicability** — Deployments using Disaster Recovery. Retain [BACKUP](../profiles/BACKUP.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DR.01 | Service dependencies determine recovery sequence | Dependency graph |
| DR.02 | Recovery roles have trained alternates | Exercise roster |
| DR.03 | Alternate capacity meets critical demand | Capacity assessment |
| DR.04 | Failback criteria have business approval | Failback record |
| DR.05 | Workarounds preserve transaction reconciliation | Continuity worksheet |
| DR.06 | Emergency communications reach affected partners | Exercise receipts |
| DR.07 | Exercise gaps close against assigned deadlines | Improvement log |
