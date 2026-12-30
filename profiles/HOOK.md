# Webhooks

**Control owner** — Integration owner

**Applicability** — Deployments using Webhooks. Retain [REST](../profiles/REST.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HOOK.01 | Delivery identity is verified per sender. Bind accepted deliveries to the registered sender identity. | Authenticity policy with dated outcomes for registered sender and mismatched identity |
| HOOK.02 | Event timestamps have an acceptance window. Compare accepted event age and clock tolerance to policy. | Freshness policy with dated outcomes for the allowed cutoff and a later delivery |
| HOOK.03 | Duplicate deliveries preserve business state. Reconcile repeated event IDs with durable business effects. | Reconciliation record with dated outcomes for immediate duplicate and delayed redelivery |
| HOOK.04 | Retry limits match recipient capacity. Bound retry count and spacing to the downstream agreement. | Retry schedule with dated outcomes for recipient outage and service recovery |
| HOOK.05 | Destination changes require confirmation. Tie the approved endpoint and owner to the effective routing record. | Endpoint approval with dated outcomes for previous endpoint and newly approved endpoint |
| HOOK.06 | Delivery logs omit payload secrets. Review error and success records for prohibited fields. | Redacted receipt with dated outcomes for success receipt and provider rejection log |
| HOOK.07 | Failed deliveries enter an assigned work queue. Verify exhausted attempts create tracked work for a named owner. | Queue sample with dated outcomes for last retry and subsequent operator resolution |
