# Control quality and deduplication

Use the profile table as the decision source. Each row states an objective as a testable PASS condition and names the required evidence or equivalent. For a scoped worksheet run the following command from the installation root.

```sh
python mb-audit plan --reviewer QA --project demo --env staging --revision r4 --scope identity --profiles AUTH MFA --guidance --out ../identity-review
```

Read only the relevant IDs in control-guidance.json. The optional English worksheet combines the exact criterion, evidence, profile remediation and common decision rules. It adds no controls to the plan. The five focus controls have dedicated scope, verification, correction and retest instructions. Other controls use the profile context and the operation or asset stated in the row. Confirm the approved scope with its owner. Never execute a target to collect missing proof.

## Decide each row

Reconcile the inventory to the dated, redacted record for the same client, environment, revision and review period. Identify the expected value from the approved policy or contract, then record the observed value, source location and coverage for each clause. A sample alone cannot prove a universal requirement.

| Decision | Required observation |
|---|---|
| PASS | Every mandatory clause is evidenced across applicable instances. |
| FAIL | At least one confirmed deviation violates a mandatory clause. Record impact, severity, confidence and the affected instance. |
| WARN | All mandatory clauses hold but an identified advisory target is missed. Cite it and the deviation. Use Medium or lower. |
| MANUAL | Evidence is conflicting, inconclusive or stale. Identify the unresolved question. |
| BLOCKED | Access or a required record is unavailable. Name the missing item and request it from its owner. |
| SKIPPED | Work was interrupted or has yet to start. Record why and who will resume it. |
| N/A | An approved inventory shows that the operation or asset is absent. Cite it and explain the exclusion. Missing proof cannot justify exclusion. |

For each gap record the owner and requested proof. For each finding state the corrective action, effort and expected retest result. Compare fresh evidence on the corrected revision with the failed instance and a boundary case. Keep earlier records unchanged. A required unevaluated control can still block CI.

## APP.29 boundaries

Include all persistent sensitive copies, including snapshots, backups and temporary exports. Compare the classification register, effective encryption evidence and authorized key users for each store. Use identifiers only.

| Record | Decision |
|---|---|
| Every listed copy uses the approved encryption and all key users match the grant list | PASS |
| The database is encrypted but one sensitive export is plaintext, or an unauthorized role can use its key | FAIL |
| The mandatory controls hold but the owner missed a recommended earlier grant review date with low impact | WARN |
| Two grant exports for the same revision disagree | MANUAL |
| The export inventory cannot be obtained | BLOCKED |
| The approved data flow confirms no stored sensitive data or retained copies | N/A |

Correct uncovered copies and remove unapproved grants. Reconcile the complete inventory again, including a fresh export and a retained snapshot. BACKUP.02 also checks separation from production. Record that observation independently.

## Relationships and counting

| Field | Meaning |
|---|---|
| related_controls | Symmetric references to other obligations. They do not extend scope. |
| shared_evidence | A reusable record type per linked ID. Cite one approved artifact with multiple in-scope IDs and a separate location or observation for each. |
| canonical_control | Current scoring identity. A repeated identity is rejected before risk scoring or finding grouping. |
| supersedes | Direct predecessor IDs replaced by this control. Unknown, circular and competing replacements are invalid. |
| deprecated | A replaced ID retained for history. No control is retired in this release. |

Never copy a decision, exception or approval between controls. The same issue_ref can group one finding for display when status and decision match. Independent obligations still contribute once each. Different decisions stay separate. No fuzzy text matching determines equivalence. The quality check detects repeated criteria, known vague wording, missing fields and invalid relationships. A reviewer still assesses semantic overlap.

DEP.08 checks owner disposition of dependency changes. CI.07 checks required pipeline results for each shipped revision. An approved change can ship without the required run. AUTH.15 checks policy coverage of privileged roles. MFA.01 checks enrollment and enforcement. An approved policy can coexist with an uncovered login path. Keep both decisions in each pair.

## Score comparison

The first control passes. The second has Medium severity and High confidence for FAIL or WARN. These synthetic inputs produced identical scores in 3.0.3 and 3.0.4.

| Pair | FAIL | WARN | N/A | MANUAL |
|---|---:|---:|---:|---:|
| DEP.08 and CI.07 | 80 | 90 | 100 | 100 incomplete |
| AUTH.15 and MFA.01 | 75 | 87.5 | 100 | 100 incomplete |
| APP.29 and BACKUP.02 | 87.5 | 93.75 | 100 | 100 incomplete |

Only evaluated controls contribute. MANUAL yields 50% coverage here. No weights, IDs, historical decisions, baselines or compliance links changed. A new review may reach a different conclusion when older evidence fails the clarified criterion. Keep the original assessment and document the new observation. Duplicate rows passed directly to the scorer now raise an error instead of distorting the score.

Run `python -m unittest discover -s scripts -p test_control_quality.py` to reproduce the compatibility checks.
