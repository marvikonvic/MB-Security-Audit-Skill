# OpenSearch

**Control owner** — Search owner

**Applicability** — Deployments using OpenSearch. Retain [SEARCH](../profiles/SEARCH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| OSIDX.01 | Index templates have ownership records | Template list |
| OSIDX.02 | Dashboard tenants reflect organization roles | Tenant matrix |
| OSIDX.03 | Snapshot repositories have scoped writers | Repository policy |
| OSIDX.04 | Index rollover follows size limits | Rollover history |
| OSIDX.05 | Cluster plugins follow support policy | Plugin register |
| OSIDX.06 | Reindex tasks preserve field restrictions | Reindex approval |
| OSIDX.07 | Security events have independent retention | Audit archive policy |
