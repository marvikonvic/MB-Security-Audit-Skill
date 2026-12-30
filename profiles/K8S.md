# Kubernetes

**Control owner** — Cluster owner

**Applicability** — Deployments using Kubernetes. Retain [DOCKER](../profiles/DOCKER.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| K8S.01 | Namespace permissions match tenant assignments. Resolve namespace grants including inherited cluster roles. | Role bindings with dated outcomes for assigned namespace and neighboring tenant |
| K8S.02 | Service accounts have workload owners. Tie each active workload identity to a service owner. | Account register with dated outcomes for new deployment and retired service |
| K8S.03 | Network policies cover namespace boundaries. Compare effective traffic paths with approved namespace flows. | Policy inventory with dated outcomes for intended peer and unrelated namespace |
| K8S.04 | Admission exceptions expire automatically. Verify automatic withdrawal at the authorized deadline. | Exception schedule with dated outcomes for a workload before and after the cutoff |
| K8S.05 | Resource quotas cover shared namespaces. Check effective limits across every shared namespace. | Quota export with dated outcomes for ordinary allocation and over-quota request |
| K8S.06 | Secret volume access follows pod roles. Resolve each mounted secret to approved container identities. | Mount matrix with dated outcomes for main container and nonconsumer sidecar |
| K8S.07 | Disruption budgets match service objectives. Compare permitted simultaneous disruptions with minimum healthy replicas. | Availability plan with dated outcomes for steady state and maintenance at minimum scale |
