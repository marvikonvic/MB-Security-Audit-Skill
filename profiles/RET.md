# Data Retention

**Control owner** — Privacy owner

**Applicability** — Deployments using Data Retention. Retain [PRIV](../profiles/PRIV.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| RET.01 | Each record class has an expiry trigger | Retention schedule |
| RET.02 | Deletion tasks produce reconciliation totals | Deletion summary |
| RET.03 | Legal hold releases restart expiry processing | Release ticket |
| RET.04 | Restores reapply prior deletion requests | Restore ledger |
| RET.05 | Processor deletion is confirmed by receipt | Processor confirmation |
| RET.06 | Derived datasets inherit retention deadlines | Lineage table |
| RET.07 | Overdue deletions have escalation owners | Escalation register |
