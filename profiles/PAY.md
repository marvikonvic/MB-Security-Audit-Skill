# Payment Gateway

**Control owner** — Payment integration owner

**Applicability** — Payment processor integrations. EC covers amounts, orders and refunds.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| PAY.01 | Merchant accounts match approved channels and legal entities. Resolve active merchant identifiers per channel and contracting entity. | Store and merchant map with dated outcomes for primary storefront and alternate legal entity |
| PAY.02 | Payment data collection follows agreed responsibilities. Trace each collected field to an approved processing party. | Payment data flow diagram with dated outcomes for standard checkout and failed payment handling |
| PAY.03 | Tokenized instruments have replacement and expiry rules. Confirm expired or replaced instrument references become unusable. | Processor token management confirmation with dated outcomes for expired reference and approved replacement |
| PAY.04 | Separate authorization and capture steps have distinct confirmations. Link each capture to its own confirmation and prior authorization. | Redacted event excerpt with dated outcomes for authorized-only state and confirmed capture |
| PAY.05 | Expired authorizations prevent further processing without a new decision. Require renewed authorization after the original hold expires. | Authorization hold expiry record with dated outcomes for valid hold and first action after expiry |
| PAY.06 | Pending payments have deadlines and processor reconciliation procedures. Age every pending item against its reconciliation deadline. | Open item register with dated outcomes for late confirmation and timed-out payment |
| PAY.07 | Payouts and disputes link to accounting entries. Trace settlement components to ledger references including adjustments. | Settlement report with dated outcomes for normal settlement and partial dispute reversal |
