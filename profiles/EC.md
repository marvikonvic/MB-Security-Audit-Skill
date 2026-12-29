# E-commerce

Suggested evidence — Business rules and redacted transaction reconciliation results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| EC.01 | The server confirms the final order total | Order total recalculation tests |
| EC.02 | Discounts respect stacking rules and usage limits | Combined discount and limit cases |
| EC.03 | Quantities follow business rules | Minimum and maximum quantity cases |
| EC.04 | Stock availability is confirmed at order placement | Placement reservation results |
| EC.05 | An authorized payment service confirms payment status | Payment confirmation and provider register |
| EC.06 | Currency, amount and transaction linkage match the order | Order to transaction reconciliation |
| EC.07 | Repeated confirmations do not duplicate charges or deliveries | Duplicate notification test totals |
| EC.08 | Refunds have authorization and an approval trail | Refund approval record |
| EC.09 | Order documents reach only authorized recipients | Recipient entitlement and delivery log |
| EC.10 | Concurrent changes preserve inventory and credit balances | Concurrent reservation and credit test totals |
| EC.11 | Status transitions follow the permitted business flow | Transition matrix and rejection samples |
| EC.12 | Payment environments use separate credentials | Redacted credential identifiers per environment |
