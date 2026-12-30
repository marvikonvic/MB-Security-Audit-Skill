# Elasticsearch

**Control owner** — Search owner

**Applicability** — Deployments using Elasticsearch. Retain [SEARCH](../profiles/SEARCH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| ELASTIC.01 | Data streams have a lifecycle owner. Assign an accountable owner to each active and rolled stream. | Stream inventory with dated outcomes for existing and rolled streams |
| ELASTIC.02 | Cold tier access matches live tier restrictions. Preserve reader restrictions through tier transitions. | Tier comparison with dated outcomes for the same reader before and after migration |
| ELASTIC.03 | API key grants expire on schedule. Verify effective revocation at the approved key deadline. | Expiry report with dated outcomes for access before and after key expiry |
| ELASTIC.04 | Cross cluster aliases have documented readers. Resolve aliases to remote indices and entitled roles. | Reader matrix with dated outcomes for approved and unrelated remote indices |
| ELASTIC.05 | Restored indices inherit deletion obligations. Reapply retention dates and deletion records before reopening restored data. | Restore checklist with dated outcomes for a removed record and a retained neighbor |
| ELASTIC.06 | Ingest processors omit disallowed fields. Validate field removal through each ingest branch. | Pipeline review with dated outcomes for normal and fallback processing |
| ELASTIC.07 | Legal holds suspend scheduled deletion. Match active holds to affected indices before deletion. | Hold register with dated outcomes for active and released holds |
