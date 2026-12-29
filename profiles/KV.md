# Redis and Valkey

**Control owner** — Cache owner

**Applicability** — Deployments using Redis and Valkey. Retain [REDIS](../profiles/REDIS.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| KV.01 | Key patterns are allocated per tenant | Namespace map |
| KV.02 | Command groups follow workload roles | ACL summary |
| KV.03 | Eviction policy separates durable workloads | Eviction plan |
| KV.04 | Persistence files have assigned custodians | File policy |
| KV.05 | Replica promotions preserve access rules | Promotion checklist |
| KV.06 | Cache flush operations require scoped approval | Maintenance record |
| KV.07 | Resource quotas account for peak occupancy | Capacity summary |
