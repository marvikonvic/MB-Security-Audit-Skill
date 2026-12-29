# Kubernetes

**Control owner** — Cluster owner

**Applicability** — Deployments using Kubernetes. Retain [DOCKER](../profiles/DOCKER.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| K8S.01 | Namespace permissions match tenant assignments | Role bindings |
| K8S.02 | Service accounts have workload owners | Account register |
| K8S.03 | Network policies cover namespace boundaries | Policy inventory |
| K8S.04 | Admission exceptions expire automatically | Exception schedule |
| K8S.05 | Resource quotas cover shared namespaces | Quota export |
| K8S.06 | Secret volume access follows pod roles | Mount matrix |
| K8S.07 | Disruption budgets match service objectives | Availability plan |
