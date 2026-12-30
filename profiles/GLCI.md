# GitLab CI/CD

**Control owner** — Pipeline owner

**Applicability** — Deployments using GitLab CI/CD. Retain [CI](../profiles/CI.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| GLCI.01 | Protected variables have environment scope. Match protected variable availability to approved deployment environments. | Variable metadata with dated outcomes for production release and staging pipeline |
| GLCI.02 | Runner tags separate project trust levels. Reconcile actual runner assignments with project trust classes. | Runner assignment with dated outcomes for internal and external project scheduling |
| GLCI.03 | Job token access has an explicit project list. Verify effective inbound project grants and inherited memberships. | Project authorization with dated outcomes for allowed caller and removed project |
| GLCI.04 | Remote includes have approved revisions. Resolve nested includes to reviewed immutable content. | Include inventory with dated outcomes for approved include and updated upstream reference |
| GLCI.05 | Deployment freezes cover protected environments. Compare production scheduling with protected freeze periods. | Freeze calendar with dated outcomes for the first frozen minute and permitted reopening |
| GLCI.06 | Child pipelines inherit approved permissions. Bound forwarded variables and grants to child job needs. | Pipeline review with dated outcomes for authorized child and unrelated downstream job |
| GLCI.07 | Artifact readers match project membership. Check download rights against active project entitlement. | Access export with dated outcomes for current and offboarded readers |
