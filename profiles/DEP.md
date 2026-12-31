# Dependencies

Suggested evidence — Signed release records, SBOM and existing package management reports.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DEP.01 | Direct production dependencies have risk assessments and update plans | Production package risk and update register |
| DEP.02 | Transitive dependencies follow the same policy | Transitive package assessment register |
| DEP.03 | Declared version ranges stay within the tested compatibility matrix for the supported release | Declared ranges and tested compatibility matrix |
| DEP.04 | The application lockfile matches the published release | Release lockfile digest and build record |
| DEP.05 | Each ecosystem has a documented tool and authoritative manifest | Ecosystem manifest and tool register |
| DEP.06 | Development dependencies stay out of the production package. Exclude development tools and test runners from the deployed runtime. | Production package list and development dependency list plus final layer inventory compared with runtime dependency lock. |
| DEP.07 | Runtime support deadlines are recorded | Runtime version and support calendar |
| DEP.08 | Every dependency change has a dated risk assessment, named owner and recorded disposition linked to its revision | Dependency change log with dated risk disposition and assigned owner |
