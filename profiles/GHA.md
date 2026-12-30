# GitHub Actions

**Control owner** — Workflow owner

**Applicability** — Deployments using GitHub Actions. Retain [CI](../profiles/CI.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| GHA.01 | Environment reviewers are independent of contributors. Compare release authors and actual environment approvers. | Reviewer matrix with dated outcomes for self-review denial and independent approval |
| GHA.02 | Federated identities constrain repository and ref. Match effective trust conditions to repository and approved revision selectors. | Trust summary with dated outcomes for approved ref and unrelated repository |
| GHA.03 | Reusable workflows have approved callers. Resolve every invoking workflow to the approved caller register. | Caller list with dated outcomes for known caller and unapproved project |
| GHA.04 | Cache sharing follows branch trust levels. Keep untrusted cache writes outside trusted restore scopes. | Cache scope table with dated outcomes for fork cache and protected build restore |
| GHA.05 | Self hosted labels match runner groups. Map effective labels to approved execution groups. | Runner roster with dated outcomes for trusted workload and general project assignment |
| GHA.06 | Artifact provenance names the triggering workflow. Bind each artifact digest to the originating run and revision. | Attestation record with dated outcomes for matching artifact and superseded build |
| GHA.07 | Fork executions require documented authorization. Verify approval covers the exact external revision executed. | Run approval with dated outcomes for approved commit and changed fork head |
