# Email

**Control owner** — Domain administrator

**Applicability** — Sending domains. Use redacted owner records without sending mail or accessing DNS.

| ID | PASS criterion | Suggested evidence |
|---|---|---|
| EMAIL.01 | Sending domains and services have an approved inventory | Sender inventory |
| EMAIL.02 | SPF policy matches approved sources | SPF record owner confirmation |
| EMAIL.03 | DKIM signing has named selectors and rotation deadlines | Selector register without keys |
| EMAIL.04 | DMARC matches each domain's approved mode | Domain and subdomain policy excerpt |
| EMAIL.05 | Sender domain alignment is verified for each channel | Redacted Authentication-Results |
| EMAIL.06 | Aggregate reports have named recipients and review deadlines | DMARC review log |
| EMAIL.07 | Service retirement revokes sending permissions | Sender removal confirmation |
