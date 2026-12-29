# Email

**Control owner** — Domain administrator

**Applicability** — Sending domains. Use redacted owner records without sending mail or accessing DNS.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| EMAIL.01 | Sending domains and services have an approved inventory | Sender inventory |
| EMAIL.02 | SPF policy matches approved sources | SPF record owner confirmation |
| EMAIL.03 | DKIM signing has named selectors and rotation deadlines | Selector register without keys |
| EMAIL.04 | DMARC matches each domain's approved mode | Domain and subdomain policy excerpt |
| EMAIL.05 | Sender domain alignment is verified for each channel | Redacted Authentication-Results |
| EMAIL.06 | Aggregate reports have named recipients and review deadlines | DMARC review log |
| EMAIL.07 | Service retirement revokes sending permissions | Sender removal confirmation |
| EMAIL.08 | Each sending purpose has an approved eligibility rule, with separate marketing permission or an applicable documented exception where required | Message inventory and redacted permission record |
| EMAIL.09 | Every marketing template includes a prominent working unsubscribe link without login or fees, or a documented lawful equivalent where a link is impracticable | Redacted rendered templates and existing opt-out test results |
| EMAIL.10 | Opt-outs stop marketing within the applicable deadline across senders, queues and reimports while necessary non-promotional service messages remain separate | Dated synthetic suppression and service delivery results |

See the [privacy and messaging guide](../references/privacy.md). Do not send messages or activate live unsubscribe links.
