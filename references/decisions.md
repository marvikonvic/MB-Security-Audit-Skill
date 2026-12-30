# Assessment rules

Use [plan --guidance](../docs/control-quality.md) for scoped criteria and retests.

Keep a separate plan with unique IDs, project, environment, revision and required controls. Record a result for each ID. Evidence is a redacted reference with date, version and location in a document, configuration or test. For MANUAL, BLOCKED and SKIPPED specify the gap, requested proof and owner. Explain N/A. A silent tool report cannot establish PASS.

| Status | Criterion |
|---|---|
| PASS | Evidence confirms the entire rule within scope |
| FAIL | Evidence confirms a specific deviation with impact |
| WARN | An improvement is documented and the mandatory minimum is met |
| MANUAL | Owner judgment or further confirmation is needed |
| BLOCKED | Access, a required record or a tool is missing |
| SKIPPED | A planned step was incomplete. Give the reason |
| N/A | Justified exclusion from the denominator |

Coverage is (PASS + FAIL + WARN) / (planned − N/A). Show undefined coverage for a zero denominator. Stop status takes precedence over percentages. COMPLETE describes execution and does not guarantee absence of risk.

## Impact and evidence

Critical means confirmed systemic impact on a key service or confidential data. High means a serious violation of an important business condition. Medium indicates limited impact, Low a minor operational gap and Informational a recommendation. Consider affected scope, actual environment and compensating controls. A category or CVE alone cannot determine severity.

Confidence is independent of severity. Confirmed requires direct verification, High corroboration, Medium partial proof, Low weak indications, Unknown insufficient information. Mark conditions MANUAL with CONDITIONAL and the missing fact. Record independent reviewers and rationale. Keep disagreements MANUAL. Preserve rejected claims and reasons. Reading alone cannot verify tests.

## Continuity

Identify records by project, environment and stable component and control IDs. Separate independent deviations at planning time. Reconcile the baseline manually after rule wording or ownership changes. Keep private snapshots per release and compare only compatible approved snapshots. Missing records cannot prove a fix. FIXED requires PASS and a new retest reference. REGRESSION follows a verified fix. WORSENED indicates increased severity. Carry open items forward even outside the new scope.

Keep ACCEPTED and FALSE_POSITIVE approvals separate. Record owner, rationale, compensation, ticket, approval date, expiry and exact version. Require [bound owner decisions](../docs/precision.md) for false positives. Reopen on evidence or criterion changes. Preserve history and reassess new, worsened or recurring issues.
