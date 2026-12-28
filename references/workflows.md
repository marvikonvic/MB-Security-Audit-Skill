# Choosing a mode

Inputs as needed include PROJECT, ENV, PROJECT_TYPE, PLATFORM, REPO_PATH, TARGET_URL, BASE_REF, HEAD_REF, BASELINE_PATH, AUDIT_PROFILE, REPORT_LANGUAGE, REPORT_FORMATS and time and cost limits. Defaults are READ_ONLY=true, NETWORK_ACCESS=false, INCLUDE_VENDOR=false and INCLUDE_GENERATED=false. INCLUDE_TESTS=true. INCLUDE_INFRASTRUCTURE applies only to deployed systems. Use package records for dependencies. The review lead interprets these options.

| Mode | Scope and output |
|---|---|
| EVIDENCE_IMPORT | [Import existing reports](evidence.md) into a private evidence registry. Review all observations before transferring evidence. |
| DEPENDENCY_REVIEW | [Reconcile package records](evidence.md) for one revision. Explain differences and leave alerts unchanged. |
| RISK_ASSESSMENT | [Calculate the weighted score](risk.md) and show business impact, confidence, residual risk, approved intelligence and coverage. |
| REMEDIATION_REVIEW | [Replay remediation events](risk.md) and verify retest evidence, decisions, exceptions and reopening. |
| SLA_REVIEW | [Review deadlines](risk.md), extensions, delays, escalation records, compliance and security debt. |
| PORTFOLIO_REVIEW | [Group approved snapshots](portfolio.md) by client, compare environments and prepare internal reports and passports. |
| EXECUTIVE_REPORT | [Summarize business impact](portfolio.md) and decisions for management. |
| CLIENT_REPORT | [Export a single client](portfolio.md) after checking shared branding and recipient scope. |
| SELF_TEST | Run python scripts/self_test.py from the installation root. Report version, test count, limitations or failure without accessing a target project or its documentation. |
| GUIDANCE | Answer a specific question using the rules. Produce no artifacts. |
| QUICK | Select essential evidence for access, release, privacy and recovery. State the limited scope. |
| FULL | Include all applicable profiles. Organize work by component, reconcile shared responsibilities and check coverage. |
| DIFF | Record both revisions and an approved list of changed controls including shared contracts. Report only on that scope. |
| PR_REVIEW | Add a PR identifier, trusted target branch plan and CI decision to DIFF. Do not post comments or merge branches. |
| INCREMENTAL | Use the latest approved baseline and change record. Refresh evidence for changed components and dependent responsibilities. Other items remain unverified for this revision. |
| RETEST | Link the previous ID to proof of correction and the new result for the same control. Separate code changes from deployment evidence. |
| COMPLIANCE | Use the [source register](compliance.md). Record edition, level, requirement, local ID, evidence and deviation. Explicitly list uncovered requirements. |
| THREAT_MODEL | Complete the template with the owner. Distinguish assumptions from confirmed business conditions. |
| RELEASE_REVIEW | [Check nine areas](release-review.md) and present a decision, reasons, responsibilities and conditions for manual approval. Never publish. |
| REPORT_ONLY | Recalculate an existing redacted record. Preserve original mode, date and scope without reassessing. |

## Organization and resumption

Estimate cost per component before starting. MAX_DURATION_MINUTES, MAX_COST_USD and maximum control count are planning constraints. Without telemetry, avoid promising a monetary cap. Use an external limit or stay within available data. After each component save a working register, time, open questions and next ID. On interruption set INTERRUPTED and mark remaining rows SKIPPED with reasons. Resume in a new directory only for the same plan, version, policy and environment. Use FAILED for technical failure.

For larger reviews coordinate responsibilities across components, such as backup and restore teams. Note differences in evidence versions. Do not delegate without approval. For independent verification provide another authorized reviewer with the criterion and redacted evidence without revealing the initial verdict. Record disagreements and reasons. Use NOT_REVIEWED if no reviewer is available.
