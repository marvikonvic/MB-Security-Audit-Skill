# Hyvä Checkout

**Control owner** — Checkout team

**Applicability** — Hyvä Checkout. HYVA covers theme rendering and PAY covers payment confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HYVAC.01 | The active checkout flow is approved for each store view. Resolve inherited checkout settings per active store view. | Store and flow map with dated outcomes for default and overridden store views |
| HYVAC.02 | Additional components have verified versions and rendering stages. Match rendered components to approved packages and steps. | Step and extension inventory with dated outcomes for initial rendering and a conditional step |
| HYVAC.03 | Required fields match across display and final processing. Enforce the same mandatory fields at display and submission. | Guest and customer validation records with dated outcomes for guest and signed-in submissions with missing values |
| HYVAC.04 | Address changes refresh shipping options. Invalidate obsolete shipping selections on address changes. | Shipping regression report with dated outcomes for a supported address and a newly excluded region |
| HYVAC.05 | Shipping method changes refresh available payment methods. Recalculate payment eligibility after each shipping selection. | Shipping and payment matrix with dated outcomes for delivery and pickup transitions |
| HYVAC.06 | Returning from an external step preserves the correct cart association. Bind returned state to the authorized active quote. | Return flow record with dated outcomes for original session and a replaced cart |
| HYVAC.07 | Final confirmation records the accepted terms version. Persist the terms edition accepted for the placed order. | Redacted order confirmation with dated outcomes for an existing order and a newly published edition |
