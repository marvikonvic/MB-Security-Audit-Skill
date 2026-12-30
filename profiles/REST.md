# REST API

**Control owner** — API contract owner

**Applicability** — REST interfaces. AUTH covers basic user and object permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| REST.01 | Published specifications match approved service versions. Compare published operations and schemas to the deployed release. | OpenAPI document version and release with dated outcomes for current and deprecated service versions |
| REST.02 | Public contract changes have compatibility decisions. Classify breaking changes and obtain a migration decision before publication. | Version change record with dated outcomes for existing clients and new contract consumers |
| REST.03 | Each operation documents required client permissions. Map each method and resource to effective client rights. | Operation and scope matrix with dated outcomes for permitted read and restricted write |
| REST.04 | Pagination specifies a maximum response size. Enforce a bounded page size on every list route. | List contract confirmation with dated outcomes for default request and a page beyond the maximum |
| REST.05 | Supported content types and error responses have approved examples. Verify accepted formats and failure bodies against the released contract. | Contract test results with dated outcomes for supported format and unsupported representation |
| REST.06 | Concurrent resource updates have a version conflict policy. Apply the approved version rule to overlapping writes. | Concurrent write decision with dated outcomes for simultaneous updates and a retry against the current version |
| REST.07 | Version retirement includes a deadline and records of notified users. Reconcile active client identities with notification receipts and cutoff dates. | Client migration plan with dated outcomes for last active consumer and retired integration |
