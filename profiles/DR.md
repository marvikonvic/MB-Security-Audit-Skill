# Disaster Recovery

**Control owner** — Continuity owner

**Applicability** — Deployments using Disaster Recovery. Retain [BACKUP](../profiles/BACKUP.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DR.01 | Service dependencies determine recovery sequence. Place each dependency before dependent service acceptance. | Dependency graph with dated outcomes for dependency delay and dependent service startup |
| DR.02 | Recovery roles have trained alternates. Verify current training for primary and alternate responders. | Exercise roster with dated outcomes for primary absence and alternate handover |
| DR.03 | Alternate capacity meets critical demand. Compare available failover capacity with approved peak demand. | Capacity assessment with dated outcomes for normal load and peak recovery demand |
| DR.04 | Failback criteria have business approval. Require signed readiness conditions before returning traffic. | Failback record with dated outcomes for unmet criterion and approved return |
| DR.05 | Workarounds preserve transaction reconciliation. Track manual entries through final ledger reconciliation. | Continuity worksheet with dated outcomes for one manual entry and a repeated submission |
| DR.06 | Emergency communications reach affected partners. Match affected partner contacts to confirmed delivery outcomes. | Exercise receipts with dated outcomes for primary delivery and unreachable contact escalation |
| DR.07 | Exercise gaps close against assigned deadlines. Verify ownership, due dates and closure proof for each exercise issue. | Improvement log with dated outcomes for an on-time fix and an overdue action |
