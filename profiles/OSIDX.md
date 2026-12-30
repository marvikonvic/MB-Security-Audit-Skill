# OpenSearch

**Control owner** — Search owner

**Applicability** — Deployments using OpenSearch. Retain [SEARCH](../profiles/SEARCH.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| OSIDX.01 | Index templates have ownership records. Assign owners to effective templates and inherited components. | Template list with dated outcomes for existing index and newly created index |
| OSIDX.02 | Dashboard tenants reflect organization roles. Match dashboard spaces to current organization assignments. | Tenant matrix with dated outcomes for assigned user and transferred employee |
| OSIDX.03 | Snapshot repositories have scoped writers. Restrict snapshot creation and overwrite rights to approved jobs. | Repository policy with dated outcomes for scheduled writer and ordinary reader |
| OSIDX.04 | Index rollover follows size limits. Compare actual index sizes at rollover with approved tolerances. | Rollover history with dated outcomes for the trigger size and first post-rollover writes |
| OSIDX.05 | Cluster plugins follow support policy. Confirm each installed plugin supports the deployed cluster version. | Plugin register with dated outcomes for current cluster and planned upgrade pair |
| OSIDX.06 | Reindex tasks preserve field restrictions. Preserve field and reader restrictions before switching index aliases. | Reindex approval with dated outcomes for authorized reader and restricted projection after switch |
| OSIDX.07 | Security events have independent retention. Protect security events from ordinary index disposal. | Audit archive policy with dated outcomes for normal data purge and retained security events |
