# OVH Infrastructure

**Control owner** — VPS owner

**Applicability** — Deployments using OVH Infrastructure. Retain [LINUX](../profiles/LINUX.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| OVH.01 | Provider contacts include a recovery delegate. Confirm an active alternate can perform the assigned recovery duty. | Contact roster with dated outcomes for primary unavailability and delegate handover |
| OVH.02 | Console rescue access has an approver. Match rescue sessions to prior authorized decisions. | Rescue procedure with dated outcomes for approved window and late access request |
| OVH.03 | Snapshot access is separately delegated. Compare snapshot grants separately from server administration. | Entitlement list with dated outcomes for server operator and backup custodian |
| OVH.04 | Public IP reassignments require handover. Link address release and reassignment to an accepted handover. | Allocation history with dated outcomes for released address and replacement service |
| OVH.05 | Provider alerts reach a monitored mailbox. Confirm provider notices reach an actively monitored duty queue. | Alert receipt with dated outcomes for primary notice and holiday coverage |
| OVH.06 | Service renewal risks have a named owner. Assign expiring services to owners with timely escalation. | Renewal calendar with dated outcomes for automatic renewal and a failed payment notice |
| OVH.07 | Terminated server disks have disposal records. Tie each retired disk identifier to a completed disposal outcome. | Closure ticket with dated outcomes for terminated disk and intentionally retained volume |
