# Score reliability

Read the weighted score with its assessment completion, score status, coverage, finding confidence, mandatory evidence gaps and release advice. The dashboard and Markdown reports show these together. Inspect the score object in summary.json for control IDs and reason codes. The risk report includes the same checks alongside the configured weights.

## Interpretation

- Each area averages evaluated controls. PASS earns 100 points. FAIL and WARN retain the [existing penalties and weights](../references/risk.md). Unassessed controls earn no credit and do not enter the average. A report can therefore show 100/100 while much of the scope is unknown.
- Coverage is the evaluated count divided by applicable controls. N/A leaves the denominator. The threshold comparison uses the underlying counts before rounding. The dashboard uses at least 90% and respects stricter policy minimums. Standalone risk reports use the configured threshold, defaulting to 90%.
- INCOMPLETE applies when the review stopped, no weighted area was evaluated, coverage falls short or a required control lacks adequate evidence. An excluded required control remains unresolved until the owner revises the plan. Partial evidence includes Medium, Low or Unknown confidence, unresolved verification or review, and invalid structured proof. The proof date uses the assessment date for historical snapshots.
- Confidence averages the [finding confidence points](precision.md) independently of severity. No findings means N/A. A well-supported failure can have high confidence and still block the release.
- HOLD is advisory whenever scoring is incomplete or a required failure, gate or release review prevents clearance. OWNER_REVIEW leaves the decision to the owner. Always read the original CI gate, policy gate and formal release recommendation separately. Filtered results and local dashboard edits cannot remove a global hold.
- Reject repeated IDs and equivalent obligations, missing rows and inconsistent coverage. Count separate controls linked by one issue reference once each. Keep the observed severity penalty even when an exception is active. An expired exception cannot excuse a failure. The risk trend requires compatible, complete snapshots. Portfolio history retains descriptive differences for matching scope and coverage with the score status beside each value.

## Reviewed synthetic comparison

The same fixtures were evaluated against the installed v3.0.8 and the candidate. [Frozen measurements](../assets/scoring.json) record the original and revised status. Reproduce with `python -B -m unittest discover -s scripts -p test_scoring.py`. The numeric score and assessment gate stayed unchanged in all eight cases.

| Fixture | Score | Coverage | v3.0.8 → v3.0.9 | CI | Explanation |
|---|---:|---:|---|---|---|
| Low coverage | 100 | 42% | INCOMPLETE → INCOMPLETE | BLOCK | 21 of 50 evaluated. Eight required gaps and insufficient coverage keep release advice on HOLD. |
| Mandatory gap | 100 | 98% | COMPLETE → INCOMPLETE | BLOCK | A single missing required record overrides the threshold. |
| Optional gap | 100 | 98% | COMPLETE → COMPLETE | REVIEW | Coverage meets the threshold. The optional question still requires review. |
| Optional exclusion | 100 | 100% | COMPLETE → COMPLETE | ALLOW | 49 applicable controls, all verified. |
| Required exclusion | 100 | 100% | COMPLETE → INCOMPLETE | BLOCK | An exclusion cannot waive a mandatory check. |
| Partial proof | 98.93 | 100% | COMPLETE → INCOMPLETE | BLOCK | A required finding with Medium confidence needs corroboration. Its penalty remains. |
| Shared finding | 97.86 | 100% | COMPLETE → COMPLETE | BLOCK | Two independent control failures share one issue reference. Both penalties remain. |
| Expired exception | 98.93 | 100% | COMPLETE → COMPLETE | REVIEW | The existing failure remains open after expiry. |

Historical reports remain readable. Regenerate reports in a new directory to see the updated display. Retain original snapshots and their independent anchors.
