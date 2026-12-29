# Elasticsearch

**Control owner** — Search owner

**Applicability** — Deployments using Elasticsearch. Retain [SEARCH](../profiles/SEARCH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| ELASTIC.01 | Data streams have a lifecycle owner | Stream inventory |
| ELASTIC.02 | Cold tier access matches live tier restrictions | Tier comparison |
| ELASTIC.03 | API key grants expire on schedule | Expiry report |
| ELASTIC.04 | Cross cluster aliases have documented readers | Reader matrix |
| ELASTIC.05 | Restored indices inherit deletion obligations | Restore checklist |
| ELASTIC.06 | Ingest processors omit disallowed fields | Pipeline review |
| ELASTIC.07 | Legal holds suspend scheduled deletion | Hold register |
