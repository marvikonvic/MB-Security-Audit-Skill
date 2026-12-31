# REST API

**Control owner** — API contract owner

**Applicability** — REST interfaces. AUTH covers basic user and object permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| REST.01 | Published specifications match approved service versions. Compare published operations and schemas to the deployed release. Reconcile deployed method, path and version inventories with documentation and flag undocumented operations. | OpenAPI document version and release with dated outcomes for current and deprecated service versions plus dated differences between router, gateway and contract inventories. |
| REST.02 | Public contract changes have compatibility decisions. Classify breaking changes and obtain a migration decision before publication. | Version change record with dated outcomes for existing clients and new contract consumers |
| REST.03 | Each operation documents required client permissions. Map each method and resource to effective client rights. Enforce authorization server-side for every operation before returning data or applying changes. | Operation and scope matrix with dated outcomes for permitted read and restricted write plus per-operation server decisions for permitted and denied actors. |
| REST.04 | Pagination specifies a maximum response size. Enforce a bounded page size on every list route. Bound returned records and bytes even with client-selected page sizes. | List contract confirmation with dated outcomes for default request and a page beyond the maximum plus response measurements below and above the page cap. |
| REST.05 | Supported content types and error responses have approved examples. Verify accepted formats and failure bodies against the released contract. Validate successful and error response shapes, types and status codes against the deployed schema. | Contract test results with dated outcomes for supported format and unsupported representation plus success and error schema comparison for each released representation. |
| REST.06 | Concurrent resource updates have a version conflict policy. Apply the approved version rule to overlapping writes. | Concurrent write decision with dated outcomes for simultaneous updates and a retry against the current version |
| REST.07 | Version retirement includes a deadline and records of notified users. Reconcile active client identities with notification receipts and cutoff dates. Track deprecated routes through cutoff and confirm retired versions no longer serve operations. | Client migration plan with dated outcomes for last active consumer and retired integration plus retirement register and post-cutoff route decisions. |
