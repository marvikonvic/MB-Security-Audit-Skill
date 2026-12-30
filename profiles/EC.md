# E-commerce

Suggested evidence — Business rules and redacted transaction reconciliation results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| EC.01 | Server-side recalculation of items, discounts, tax and shipping matches the persisted total before acceptance | Dated quote breakdown and server-calculated order ledger |
| EC.02 | Applied promotions obey permitted combinations, eligibility and usage caps at placement | Promotion rules joined to combined discount and redemption counts |
| EC.03 | Accepted quantities meet configured minimum, maximum and increment rules for the product and group | Effective quantity rules and accepted or rejected order lines |
| EC.04 | Placement confirms salable quantity and records a reservation or authorized backorder under the effective stock policy | Stock policy and reservation ledger linked to order lines |
| EC.05 | The store accepts a paid state only on an authoritative confirmation from the assigned provider for that merchant and order | Provider confirmation linked to merchant, order and local status history |
| EC.06 | Merchant, transaction identifier, currency and amount reconcile to the order including authorized split captures | Order ledger matched to provider amounts in the same currency and units |
| EC.07 | Replaying the same payment confirmation leaves one intended charge and one authorized fulfillment effect | Event identifiers joined to charge and fulfillment counts before and after replay |
| EC.08 | Every refund has an authorized actor, required approval and amount linked to the original payment before execution | Refund trail with role, approval time and original payment reference |
| EC.09 | Each document is delivered only to recipients entitled for that order and store at dispatch | Redacted delivery outcomes joined to order-specific recipient grants |
| EC.10 | Concurrent orders preserve the stock and credit ledger invariants without duplicate debits or unauthorized overdrafts | Overlapping transaction timeline with opening and closing balances |
| EC.11 | Each committed transition has an allowed predecessor, authorized actor and required business preconditions | State matrix joined to successful and rejected transition events |
| EC.12 | Test and live environments use distinct credentials restricted to their assigned provider environment | Redacted key aliases and effective merchant environment grants |
