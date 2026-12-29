# Webhooks

**Control owner** — Integration owner

**Applicability** — Deployments using Webhooks. Retain [REST](../profiles/REST.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HOOK.01 | Delivery identity is verified per sender | Authenticity policy |
| HOOK.02 | Event timestamps have an acceptance window | Freshness policy |
| HOOK.03 | Duplicate deliveries preserve business state | Reconciliation record |
| HOOK.04 | Retry limits match recipient capacity | Retry schedule |
| HOOK.05 | Destination changes require confirmation | Endpoint approval |
| HOOK.06 | Delivery logs omit payload secrets | Redacted receipt |
| HOOK.07 | Failed deliveries enter an assigned work queue | Queue sample |
