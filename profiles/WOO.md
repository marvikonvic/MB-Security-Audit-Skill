# WooCommerce

Suggested evidence — Integration matrix and store owner confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WOO.01 | Each active key is bound to an approved identity with the minimum operation permissions and a future review deadline | Deployment evidence required — opaque key IDs joined to user capabilities, integration purpose and next review date |
| WOO.02 | Every enabled gateway has a named responsible owner and its active merchant and mode match the approved store environment | Deployment evidence required — gateway inventory joined to owner, effective mode and redacted merchant environment records |
| WOO.03 | Only approved roles can generate private exports and each delivery and retrieval is limited to recipients authorized for that store and dataset | Deployment evidence required — export role decisions and redacted delivery and retrieval records matched to recipient grants |
