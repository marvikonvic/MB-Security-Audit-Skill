# Data Retention

**Control owner** — Privacy owner

**Applicability** — Deployments using Data Retention. Retain [PRIV](../profiles/PRIV.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| RET.01 | Each record class has an expiry trigger. Tie each record class to a measurable lifetime start and duration. | Retention schedule with dated outcomes for new record and migrated historical record |
| RET.02 | Deletion tasks produce reconciliation totals. Balance eligible counts against removed, deferred and failed records. | Deletion summary with dated outcomes for partial batch and resumed deletion |
| RET.03 | Legal hold releases restart expiry processing. Recalculate deletion eligibility after the last applicable hold ends. | Release ticket with dated outcomes for one remaining hold and release of the last hold |
| RET.04 | Restores reapply prior deletion requests. Reconcile restored records against completed deletion requests before reuse. | Restore ledger with dated outcomes for previously deleted and still eligible records |
| RET.05 | Processor deletion is confirmed by receipt. Link each external deletion request to processor completion. | Processor confirmation with dated outcomes for accepted request and final disposal confirmation |
| RET.06 | Derived datasets inherit retention deadlines. Trace derivative expiry to source retention decisions. | Lineage table with dated outcomes for source deletion and downstream refresh |
| RET.07 | Overdue deletions have escalation owners. Assign unresolved removals to a named escalation path at deadline. | Escalation register with dated outcomes for deadline crossing and escalated retry |
