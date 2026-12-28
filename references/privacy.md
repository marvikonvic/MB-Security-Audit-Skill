# Registration, privacy and email review

Use approved, redacted evidence only. Never register accounts, collect identity documents, send mail or follow personalized links. This is a scoped evidence review, not legal advice or certification. The new checks are local control IDs, not additional framework selectors.

## Scope and decisions

Before freezing the plan, inventory markets, users, processing purposes, registration routes and mail providers. Include PRIV for personal data or sign-up. For outbound mail add EMAIL, including third-party senders. Automatic selection accepts this metadata:

~~~json
{"platform":"laravel","sends_email":true}
~~~

Manual selection uses --profiles PRIV EMAIL. Mark applicable mandatory IDs with --required after scope approval. Existing frozen plans keep their original IDs. Create a new plan for expanded coverage.

For PRIV.07 retain a dated owner decision for each applicable regime and reasons for exclusions. Use MANUAL for unresolved applicability, BLOCKED for missing required evidence and N/A only with a documented exclusion. A checkbox or published policy alone cannot establish PASS.

## Registration and children

- PRIV.08 — Record the approved age threshold per market and purpose. For an adults-only service, check an initially unchecked “I confirm that I am at least 18 years old” declaration when appropriate, server-side enforcement and existing synthetic tests for missing confirmation, underage and eligible users across web, API and social registration. Check stronger assurance if required. Avoid retaining exact birth dates or identity documents without a justified need. Do not prescribe an adult-only policy for every service.
- PRIV.09 — Assess child-directed services and actual knowledge of collection from children under 13 under [FTC COPPA guidance](https://www.ftc.gov/business-guidance/resources/complying-coppa-frequently-asked-questions). Document audience and collection before sign-up, including third parties. An age declaration does not override actual knowledge or exempt a child-directed service. Where screening is permitted use neutral screening without prompting a qualifying age. Review verifiable parental consent, applicable separate disclosure permission, exceptions, withdrawal, parent access and deletion, security and retention evidence. Request only a redacted process record.

## Privacy evidence

- PRIV.10 — For [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng), sample the processing register, legal basis per purpose, notices, rights requests, retention and transfers. For consent-based information society services offered directly to children, check the relevant national threshold of 13–16 and appropriate parental authorization below it. See [European Commission guidance](https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/legal-grounds-processing-data/are-there-any-specific-safeguards-data-about-children_en).
- PRIV.11 — For [California CCPA as amended by CPRA](https://oag.ca.gov/privacy/ccpa), record the business scope decision. Check notice at collection, access, deletion, correction, non-discrimination, applicable sensitive data limits, sale or sharing choices and Global Privacy Control handling. Review affirmative authorization for sale or sharing when the business knows a consumer is under 16, including parental authorization under 13.
- PRIV.12 — For Swiss FADP, request the [collection notice](https://www.edoeb.admin.ch/en/duty-to-provide-information), transfer register, risk assessment decision and redacted [access](https://www.edoeb.admin.ch/en/right-to-information) and correction records. Document any exceptions.

## Outbound email

PRIV.13 and EMAIL.08–10 cover the message inventory, permission, opt-out and suppression. Classify promotions, newsletters, mixed templates, receipts, password resets and mandatory notices by actual content. Document why purely transactional mail is outside marketing controls. Check each locale and provider.

Review [EU ePrivacy Article 13](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02002L0058-20091219) and national rules for consent, exceptions and easy refusal. For covered US commercial messages, [FTC CAN-SPAM guidance](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business) requires a working opt-out mechanism for at least 30 days after sending and honoring requests within 10 business days. Apply any stricter applicable deadline.

Prefer a clear unsubscribe link in each marketing message. If impracticable, require evidence of a permitted, equally accessible alternative. Check provider-specific one-click headers where required. Review existing synthetic results showing a recipient can stop all marketing without signing in, queued campaigns respect the request, reimports do not restore permission and required service notices still arrive.

## Offline privacy registers in 2.5.0

Create a scoped compliance plan, then review a redacted copy of the registers. Use new output directories. The synthetic input starts with skipped checks so the example intentionally reports gaps.

```sh
python mb-audit plan --reviewer QA --mode COMPLIANCE --project demo --env staging --revision release-2 --scope privacy --profiles PRIV RET --standard GDPR,NISTPF,ZZPL --out ../privacy-plan
python mb-audit privacy-review --reviewer QA --plan ../privacy-plan/plan.json --input ../privacy-plan/input.json --register assets/privacy.json --out ../privacy-run
python mb-audit verify --folder ../privacy-run --anchor SAVED_DIGEST
```

Keep the last printed TRAIL digest separately. Replace SAVED_DIGEST with that trusted digest. Use optional --baseline and --exceptions for existing assessment records.

Start with the [synthetic example](../assets/privacy.json) and [schema](../schemas/privacy.schema.json). Use approved aliases and reference codes only. Exclude personal details, raw correspondence, credentials, full assessments and contact data. Reviewers must verify the referenced records and applicable law independently.

- processing.json indexes activities by ID, role, owner, purpose, legal basis reference, subjects, data categories, recipients, transfers, safeguards, retention schedule, high-risk screening, controls and frameworks.
- ropa.json tracks evidence for records of processing activities. dpia.json tracks impact assessments, mitigating measures and residual concerns. Link one current entry per activity in each register. Supply an owner, decision, reason code, evidence IDs and review and expiry dates. Keep previous runs for history.
- privacy-review.json lists gaps by activity. A missing entry, absent evidence, pending decision or expiry on or before as_of requires follow-up. NOT_REQUIRED records a documented owner decision. High-risk activities still flag an undocumented impact assessment. Review high or unknown residual risk and missing measures separately.
- The register as_of date is independent of the assessment run date. Check both before relying on results. Unknown links and mismatched scope are rejected. Unmapped frameworks and non-passing controls remain visible. An empty gap list does not verify legal sufficiency or evidence contents.

The three register files preserve the supplied fields. Protect the whole output directory as internal data. The review is advisory and preserves the existing gate. Consult the [Serbian Commissioner](https://poverenik.rs/zastita-podataka-o-licnosti/) and the [statutory text](https://www.paragraf.rs/propisi/zakon_o_zastiti_podataka_o_licnosti.html) for Serbian scope and the selected article numbers.
