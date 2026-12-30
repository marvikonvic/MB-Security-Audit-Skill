# Evidence precision and false positives

Use private, independently reviewed records. Select severity from impact and exposure. Determine confidence from supporting evidence. Never promote a weak indication to a verified finding because the possible impact is serious.

| Confidence | Basis | Risk reporting points |
|---|---|---:|
| Confirmed | Direct verification for the exact revision | 100 |
| High | Corroborating records | 85 |
| Medium | Partial evidence | 70 |
| Low | Weak indications | 40 |
| Unknown | Insufficient information | 0 |

High, Medium and Low keep their original names in saved inputs. Previously exported High aggregates may use 100 points. Preserve those snapshots and label comparisons across versions. Never automatically upgrade High to Confirmed. Unknown uses the weakest review boundary of the bundled engine. A PASS requires complete verified evidence. Use MANUAL for unresolved claims. Rows flagged for instructions cannot retain PASS.

## Weighted evidence

Inspect precision.json beside final.json and the quality object of each evidence-review.json record. The original six-factor import score is preserved. The new advisory total is the sum of individual contributions. Each earns its full weight or zero.

| Contribution | Points | Assessment proof | Sealed import |
|---|---:|---|---|
| Relevance | 25 | Relevant to this revision | Scoped controls |
| Provenance and integrity | 20 | Independently bound, verified origin, no instructions | Valid source, matching revision and commit, clean and not rejected or revoked |
| Freshness | 20 | Before expiry and subject to existing age policy | Current or expiring |
| Completeness | 20 | Required proof present and verification classified | Observations or dependency records without unresolved reconciliation issues |
| Independent confirmation | 15 | Documented CONFIRMED second review | Independent APPROVE event |

The score cannot create a PASS or authorize an action. Wrong revision, untrusted origin, incomplete mandatory proof, irrelevance or expiry disqualify a structured PASS even if the remaining factors score highly. Repair the input or record MANUAL. Existing reviewed rows without proof retain legacy verification and age checks. No weighted score is inferred for them.

For new evidence add a proof object to the input row. Replace the synthetic digest with the SHA-256 of the approved source bytes. The reviewer checks the source outside the Skill. The Skill checks the bound record and does not fetch a source or authenticate a human.

~~~json
{
  "sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "revision": "release-2",
  "origin": "VERIFIED",
  "relevant": true,
  "mandatory_complete": true,
  "expires": "2030-01-01"
}
~~~

Origin can also be UNTRUSTED or QUARANTINED. Expiry starts at midnight on the listed date. Use [approved input bindings](hardening.md#input-provenance) with the unified CLI. Cover every supplied file, including exceptions and baseline. Keep the expected digest separate from the received files. A local claim of VERIFIED alone cannot establish trust.

## Review a disputed finding

1. Retain the initial result and the row and criterion digests in precision.json under bindings. A selective control view of a sealed run also returns the digests. The entire reviewed row is bound, including any proof digest. The criterion digest covers the ID, profile criterion, evidence requirement and decision rubric.
2. Have the owner document the rationale and compensating controls. Record an independent reviewer. Use the existing exceptions ledger and supply id, revision, owner, reason, ticket, approved, expires, compensation, reviewer, owner_confirmed, evidence_sha256 and criterion_sha256. Only set owner_confirmed to true for an actual owner decision. Never infer permission from a digest. Preserve superseded versions separately.
3. Obtain a fresh independent provenance pin for the complete reviewed inputs. Use report, compliance or release-review with --exceptions, --baseline, --provenance and --provenance-sha256. The direct report script lacks this trust input and keeps disputed findings open.
4. Check false_positives in precision.json. Only CONFIRMED entries were applied. The original FAIL stays visible. New, worsened and recurring failures retain normal engine review. An expired, changed, incomplete or unbound record cannot suppress a finding. Reopen on any evidence or criterion change. Require a fresh owner decision. Legacy records without bindings remain readable.
5. Use by_control and by_profile for this run. Each denominator counts current FAIL and WARN rows before grouping. The numerator counts applied false positives. Empty groups are omitted. Never pool client records. The risk workflow uses the same four additional fields on FALSE_POSITIVE events, with risk_owner as owner. Unbound or changed events reopen the SLA. Workflow states cannot override the assessment gate.

## SDK

Use include_precision=True for the private breakdown on legacy inputs. Structured proof and false-positive records include it automatically. The optional review_pin is the independently approved SHA-256 of the UTF-8 JSON array [plan, data, base, exceptions] in this order. Use null for absent values, sorted object keys, no ASCII escaping, no extra whitespace, finite numbers and no trailing newline. Never compute the trusted pin from incoming data during evaluation. This binds a reviewed snapshot and cannot prove reviewer identity. The CLI additionally verifies exact file bytes.
