# SaaS

**Control owner** — Service owner

**Applicability** — Services sharing infrastructure across organizations. AUTH.19 covers basic isolation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SAAS.01 | New organizations have verified owners. Confirm owner identity before enabling organization administration. | Activation record with dated outcomes for pending enrollment and completed verification |
| SAAS.02 | Invitation acceptance binds the approved organization and role. Check the accepted invitation against the intended recipient, workspace and role. | Invitation lifecycle confirmation with dated outcomes for invited workspace and a different signed-in account |
| SAAS.03 | Ownership transfers maintain administrative continuity. Ensure the successor accepts before the last administrator leaves. | Responsibility transfer record with dated outcomes for accepted transfer and declined handover |
| SAAS.04 | Support access to customer workspaces has a reason and end time. Expire tenant-specific support sessions with their approved ticket. | Redacted support ticket with dated outcomes for open support case and expired authorization |
| SAAS.05 | Subscription changes reconcile features and organization limits. Apply entitlement changes to active sessions and background enforcement. | Plan matrix and change log with dated outcomes for upgrade activation and downgrade after grace |
| SAAS.06 | Single-organization restores have documented data boundaries. Reconcile restored identities and records to the selected organization. | Isolated restore drill record with dated outcomes for target workspace and unrelated tenant inventory |
| SAAS.07 | Organization closure covers exports, access and removal deadlines. Track closure through final export, access removal and disposal milestones. | Closure checklist with dated outcomes for scheduled export and post-closure access |
