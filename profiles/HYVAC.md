# Hyvä Checkout

**Control owner** — Checkout team

**Applicability** — Hyvä Checkout. HYVA covers theme rendering and PAY covers payment confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HYVAC.01 | The active checkout flow is approved for each store view | Store and flow map |
| HYVAC.02 | Additional components have verified versions and rendering stages | Step and extension inventory |
| HYVAC.03 | Required fields match across display and final processing | Guest and customer validation records |
| HYVAC.04 | Address changes refresh shipping options | Shipping regression report |
| HYVAC.05 | Shipping method changes refresh available payment methods | Shipping and payment matrix |
| HYVAC.06 | Returning from an external step preserves the correct cart association | Return flow record |
| HYVAC.07 | Final confirmation records the accepted terms version | Redacted order confirmation |
