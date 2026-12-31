# GraphQL

**Control owner** — Schema owner

**Applicability** — GraphQL services. Use AUTH.06 and, where relevant, MEX.05 for object ownership.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| GQL.01 | Published schemas match consumer versions. Verify schema changes against every supported consumer contract. | Schema diff review with dated outcomes for current and oldest supported consumers |
| GQL.02 | Field access follows approved business purposes. Match resolved field values to actor and purpose. | Type and field matrix with dated outcomes for authorized parent and restricted nested field |
| GQL.03 | Operation complexity has an approved resource budget. Account for nested work under the approved cost ceiling. Apply depth and aggregate cost limits across batched operations. | Operation cost policy with dated outcomes for a request at budget and one above plus recorded depth and total cost decisions for simple and batched queries. |
| GQL.04 | Result lists have per-connection limits. Enforce pagination limits on each nested connection. | Schema pagination contract with dated outcomes for default limit and oversized nested page |
| GQL.05 | Shared data loader lifetimes match user context. Scope loader caches to the active principal and tenant. | Data loader lifecycle documentation with dated outcomes for two principals requesting the same object reference |
| GQL.06 | Subscriptions respect permission changes during connections. Stop protected delivery when subscription authority changes. | Subscription termination confirmation with dated outcomes for active session and mid-session revocation |
| GQL.07 | Field retirement tracks remaining consumers. Verify remaining field users before removal. | Deprecated field register with dated outcomes for last legacy reader and migrated reader |
