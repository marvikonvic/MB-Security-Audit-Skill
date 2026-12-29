# GraphQL

**Control owner** — Schema owner

**Applicability** — GraphQL services. Use AUTH.06 and, where relevant, MEX.05 for object ownership.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| GQL.01 | Published schemas match consumer versions | Schema diff review |
| GQL.02 | Field access follows approved business purposes | Type and field matrix |
| GQL.03 | Operation complexity has an approved resource budget | Operation cost policy |
| GQL.04 | Result lists have per-connection limits | Schema pagination contract |
| GQL.05 | Shared data loader lifetimes match user context | Data loader lifecycle documentation |
| GQL.06 | Subscriptions respect permission changes during connections | Subscription termination confirmation |
| GQL.07 | Field retirement tracks remaining consumers | Deprecated field register |
