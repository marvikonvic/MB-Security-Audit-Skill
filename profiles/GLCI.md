# GitLab CI/CD

**Control owner** — Pipeline owner

**Applicability** — Deployments using GitLab CI/CD. Retain [CI](../profiles/CI.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| GLCI.01 | Protected variables have environment scope | Variable metadata |
| GLCI.02 | Runner tags separate project trust levels | Runner assignment |
| GLCI.03 | Job token access has an explicit project list | Project authorization |
| GLCI.04 | Remote includes have approved revisions | Include inventory |
| GLCI.05 | Deployment freezes cover protected environments | Freeze calendar |
| GLCI.06 | Child pipelines inherit approved permissions | Pipeline review |
| GLCI.07 | Artifact readers match project membership | Access export |
