# OVH Infrastructure

**Control owner** — VPS owner

**Applicability** — Deployments using OVH Infrastructure. Retain [LINUX](../profiles/LINUX.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| OVH.01 | Provider contacts include a recovery delegate | Contact roster |
| OVH.02 | Console rescue access has an approver | Rescue procedure |
| OVH.03 | Snapshot access is separately delegated | Entitlement list |
| OVH.04 | Public IP reassignments require handover | Allocation history |
| OVH.05 | Provider alerts reach a monitored mailbox | Alert receipt |
| OVH.06 | Service renewal risks have a named owner | Renewal calendar |
| OVH.07 | Terminated server disks have disposal records | Closure ticket |
