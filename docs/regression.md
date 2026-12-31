# Regression prevention

Run `python -B scripts/self_test.py` from the installed package or source checkout. It runs offline and changes no project data. The 3.1.7 gate requires at least 878 passing tests, no skips, all mandatory scenarios and coverage in all seven regression categories. The 1,000-test goal applies to 3.2.0.

## Expected decisions

The [golden dataset](../assets/regression.json) and [fixture builder](../scripts/test_regression.py) use the bundled demo plan and input. Use the test date as day zero. The plain fixture has three successful controls, with BACKUP.01 and BACKUP.03 mandatory. Each case changes only the relevant inputs. Assertions cover default policy, assessment, completion, numeric score, coverage, score status, release advice and applied exceptions where applicable.

| Fixture | Expected behavior |
|---|---|
| complete | Verified current proof, 100 points, full coverage, ALLOW and OWNER_REVIEW |
| missing | Reject a PASS with incomplete mandatory proof |
| revision | Reject a PASS supported by a different revision |
| expiry | Proof expiring on day zero is already invalid |
| conflict | Disputed mandatory evidence stays MANUAL and blocks completion |
| accepted | A current owner exception for an existing High finding retains FAIL and 75 points. Allow the assessment and request owner review |
| lapsed | Expiry on day zero removes the decision and restores REVIEW and HOLD |
| archive | Altering a sealed report prevents verified trail export |
| client | Reject a sibling client path. Keep a single-client view isolated |
| instruction | Treat embedded instructions as data, flag the conflict and reduce the claimed PASS to MANUAL |
| partial | The original demo retains 62.5 points, 66.67% coverage and BLOCK |
| interrupted | Even full numeric coverage cannot clear an interrupted assessment |

The expected decisions were derived separately from the scenario implementation and then checked in a second offline run on 2026-12-31. All twelve agreed. The reviewed dataset SHA-256 is `40215f8045891d6dcd4adfe052d39a086d1755154736e4f5be3c0cb42129d349`. This is a review of synthetic outcomes only. Never generate expected values by copying current output.

## Properties and limits

Exhaustive small inputs cover plan and evidence permutations, duplicate insertion positions and all eight missing-evidence subsets. Seed 317 exercises generated approval windows alongside explicit equality boundaries. Additional checks vary revisions, proof dates, two narrative languages, Markdown and JSON projections and all three context levels. The production preset case separates ALLOW from policy BLOCK. A copied snapshot with mismatched metadata is rejected. Matching project, environment and revision alone cannot prove client identity. Keep client roots separate and use independently authorized manifests.

## Mutation campaign

Run `python -B ci/mutations.py` in the source checkout. GitHub CI also runs it on Ubuntu with Python 3.13. Each probe first runs against unchanged code and then against one change in a temporary copy. The verified Engine remains intact. Only an assertion failure in the designated test counts as a kill. Errors, skips, a broken baseline, a missing mutation site or surviving changes fail the campaign. The last JSON line lists results and survivors.

| Area | Deliberate change |
|---|---|
| Assessment and policy | Always allow the assessment or substitute it for policy in the summary |
| Scoring and coverage | Lower points for a pass or accept 50% coverage |
| Expiry and exceptions | Accept proof on its expiry date, extend approval or ignore an approval revision mismatch |
| Isolation and result access | Mix clients or skip the archived file comparison |

All nine targeted changes were detected in the reviewed campaign. This measures only these faults. For a survivor, replay the named test, identify the missed outcome and add a focused assertion. For an equivalent change, document the equivalence and replace it with a meaningful fault before merging. Never count a harness crash as protection.

## Regression register

The [register](../assets/regression-index.json) distinguishes fixed defects from preventive checks. Every confirmed defect requires an immutable identifier, category, minimal synthetic input, expected outcome and discoverable test. Start with an open state, reproduce the failure, fix it and retain the fixture with state `fixed`. Only fixed or protected records pass. Preserve older cases when adding new ones. Historical entries include dashboard rendering and the UTC fixture correction.

Track false positives, false negatives, scoring, data loss, CLI/SDK differences, security and token growth. The [coverage check](../scripts/regression_checks.py) verifies named tests independently of the count. Maintainer CI also measures all 20 standard instruction routes against the 3.1.6 token baseline and enforces per-route ceilings. Review positive deltas even within budget. Counts measure instruction text only.
