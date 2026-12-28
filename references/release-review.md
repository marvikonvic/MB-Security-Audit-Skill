# Reviewing a release candidate

Generate a plan using the [README](../README.md#release-review). Select profiles and required controls before assessment. Confirm project, environment and exact package revision. Complete input.json rows under the [reporting rules](reporting.md), including date and limitations. Set stop to NONE only after completing the review. For release use the [schema](../schemas/release.schema.json) and [example](../assets/release-input.json).

| Area | What to confirm for the same package |
|---|---|
| controls | Agreed scope, open items, exceptions and independent review |
| dependencies | Locked versions, component inventory and dependency check results |
| quality | Change review, static analysis and reasons for deviations |
| tests | Required test results and coverage of supported environments |
| documentation | Release notes, upgrades, migrations and known limitations |
| marketplace | Distribution channel requirements, manifest and package contents review |
| backup | Backup identity, scope, time and successful restoration evidence |
| rollback | Owner, trigger, trial rollback and data compatibility |
| deployment | Exact artifact, window, responsibilities, monitoring and stop criteria |

Provide owner, reason and condition for each area. PASS and FAIL require a redacted evidence reference and observed_on no later than the review date. Only marketplace may use N/A with equivalent documentation and justification. Keep unknown outcomes PENDING. Never assume a pass from missing information. Manually review [integration excerpts](integrations.md) and resolve disagreements. Specify the responsible person or authorized role in approver and the final sign-off requirement in condition.

```sh
python scripts/report.py --plan ../release-plan/plan.json --input ../release-plan/input.json --ci --out ../release-review
```

## Decision

Read the reasons in RELEASE-REVIEW.md and structured data in release-review.json. The gate field retains the control policy result. In this mode --ci uses the following precedence.

| Code | Recommendation | Meaning |
|---|---|---|
| 1 | BLOCK | CI blocks, a required control fails or at least one area has FAIL. |
| 2 | HOLD | No block applies but the review is incomplete, CI requests review, a control is neither PASS nor N/A, a prior open finding is outside the plan, an area is pending or an approver or final condition is missing. |
| 0 | READY_FOR_MANUAL_APPROVAL | All applicable conditions are confirmed. An authorized person must separately decide and record approval for this package. |
| 3 | Error | Invalid input or file failure. Correct the cause and rerun in a new directory. |

Without --ci successful generation returns 0 for every recommendation. Never connect an exit code directly to publication. The script checks structure and consistency. The team remains responsible for evidence authenticity, signer identity and execution. This mode never runs the target project, tests, backup, rollback or deployment.
