# Payment Gateway

**Control owner** — Payment integration owner

**Applicability** — Payment processor integrations. EC covers amounts, orders and refunds.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| PAY.01 | Merchant accounts match approved channels and legal entities | Store and merchant map |
| PAY.02 | Payment data collection follows agreed responsibilities | Payment data flow diagram |
| PAY.03 | Tokenized instruments have replacement and expiry rules | Processor token management confirmation |
| PAY.04 | Separate authorization and capture steps have distinct confirmations | Redacted event excerpt |
| PAY.05 | Expired authorizations prevent further processing without a new decision | Authorization hold expiry record |
| PAY.06 | Pending payments have deadlines and processor reconciliation procedures | Open item register |
| PAY.07 | Payouts and disputes link to accounting entries | Settlement report |
