# GitHub Actions

**Control owner** — Workflow owner

**Applicability** — Deployments using GitHub Actions. Retain [CI](../profiles/CI.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| GHA.01 | Environment reviewers are independent of contributors | Reviewer matrix |
| GHA.02 | Federated identities constrain repository and ref | Trust summary |
| GHA.03 | Reusable workflows have approved callers | Caller list |
| GHA.04 | Cache sharing follows branch trust levels | Cache scope table |
| GHA.05 | Self hosted labels match runner groups | Runner roster |
| GHA.06 | Artifact provenance names the triggering workflow | Attestation record |
| GHA.07 | Fork executions require documented authorization | Run approval |
