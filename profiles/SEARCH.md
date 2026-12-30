# OpenSearch

Suggested evidence — Index and role register.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SEARCH.01 | Network and user access to the service is restricted. Verify both service reachability and authenticated reader grants. | Endpoint grants and network rules with dated outcomes for designated reader and unrelated workload |
| SEARCH.02 | Indexes respect organizational boundaries and minimize fields. Check tenant filters and field selection on every indexed view. | Index field mapping and tenant grants with dated outcomes for same query under two organization identities |
