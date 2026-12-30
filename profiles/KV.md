# Redis and Valkey

**Control owner** — Cache owner

**Applicability** — Deployments using Redis and Valkey. Retain [REDIS](../profiles/REDIS.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| KV.01 | Key patterns are allocated per tenant. Validate effective key ownership across tenant patterns. | Namespace map with dated outcomes for similar tenant prefixes and shared public keys |
| KV.02 | Command groups follow workload roles. Reconcile effective commands with each workload function. | ACL summary with dated outcomes for ordinary reads and an unapproved management operation |
| KV.03 | Eviction policy separates durable workloads. Keep durable records outside volatile eviction domains. | Eviction plan with dated outcomes for cache pressure and durable record retention |
| KV.04 | Persistence files have assigned custodians. Cover snapshots and append logs with assigned access owners. | File policy with dated outcomes for current snapshot and rotated append log |
| KV.05 | Replica promotions preserve access rules. Verify effective access after promotion against the prior policy. | Promotion checklist with dated outcomes for the active primary and promoted replica |
| KV.06 | Cache flush operations require scoped approval. Bind flush approval to the affected namespace and window. | Maintenance record with dated outcomes for approved cache segment and adjacent tenant |
| KV.07 | Resource quotas account for peak occupancy. Compare peak resident data and overhead with assigned capacity. | Capacity summary with dated outcomes for normal traffic and failover peaks |
