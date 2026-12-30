# Email

**Control owner** — Domain administrator

**Applicability** — Sending domains. Use redacted owner records without sending mail or accessing DNS.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| EMAIL.01 | Sending domains and services have an approved inventory. Reconcile each observed sending channel with its owner and domain. | Sender inventory with dated outcomes for primary and fallback senders |
| EMAIL.02 | SPF policy matches approved sources. Resolve included sender policies to the approved service set. | SPF record owner confirmation with dated outcomes for active and retired sender records |
| EMAIL.03 | DKIM signing has named selectors and rotation deadlines. Tie each active signing selector to its owner and due date. | Selector register without keys with dated outcomes for new signing and old selector withdrawal |
| EMAIL.04 | DMARC matches each domain's approved mode. Resolve inherited and explicit domain modes against owner decisions. | Domain and subdomain policy excerpt with dated outcomes for parent and overridden subdomain modes |
| EMAIL.05 | Sender domain alignment is verified for each channel. Match visible sender identity to approved authentication alignment. | Redacted Authentication-Results with dated outcomes for transactional and campaign samples |
| EMAIL.06 | Aggregate reports have named recipients and review deadlines. Confirm aggregate reports reach assigned reviewers on schedule. | DMARC review log with dated outcomes for normal review and overdue escalation |
| EMAIL.07 | Service retirement revokes sending permissions. Remove delegated credentials and domain grants at retirement. | Sender removal confirmation with dated outcomes for retired and remaining provider permissions |
| EMAIL.08 | Each sending purpose has an approved eligibility rule, with separate marketing permission or an applicable documented exception where required. Match each message class to current recipient eligibility. | Message inventory and redacted permission record with dated outcomes for permitted service notice and excluded promotion |
| EMAIL.09 | Every marketing template includes a prominent working unsubscribe link without login or fees, or a documented lawful equivalent where a link is impracticable. Check each rendered campaign variant and destination. | Redacted rendered templates and existing opt-out test results with dated outcomes for mobile and localized opt-out outcomes |
| EMAIL.10 | Opt-outs stop marketing within the applicable deadline across senders, queues and reimports while necessary non-promotional service messages remain separate. Reconcile suppression timestamps with every downstream send attempt. | Dated synthetic suppression and service delivery results with dated outcomes for queued campaign and later list reimport |

See the [privacy and messaging guide](../references/privacy.md). Do not send messages or activate live unsubscribe links.
