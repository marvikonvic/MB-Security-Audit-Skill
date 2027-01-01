# Selective instructions and report views

Use the [command index](../references/routes.md#modes) when the mode is unknown. Run commands from the verified installation root. For SELF_TEST run only the self-test. Other routes select the workflow row, safety rules and relevant procedures. Keep the mandatory boundaries in SKILL.md visible throughout. Full references remain available for unusual cases.

~~~sh
python mb-audit context QUICK
python mb-audit context COMPLIANCE --control APP.01 --standard ASVS
python mb-audit context RELEASE_REVIEW --context detailed --examples
~~~

Repeat --control and --standard to request more rows. Standards alone list their mappings. Missing links do not establish compliance. Presentation selectors cannot narrow a plan or waive required evidence. Use plan --guidance for the complete scoped criteria and retest procedures.

## Private results

Choose --context minimal, standard (default) or detailed on context, report, compliance, release-review and the views below. Minimal compresses the gap and uncertainty lists to counts. Standard keeps IDs. Detailed adds review information. Always inspect disagreements, low confidence and evidence gaps before making a recommendation. Report commands keep full local output at every level, including a compact summary.json. The summary counts FAIL and WARN by severity before exceptions, lists MANUAL, BLOCKED and SKIPPED as missing evidence, and highlights up to three priorities. A stop, policy rule, denial or release hold can prevent progress even with no blocking ID. The CI exit code depends on --ci and the command. Never equate it with release approval.

Use a new unified CLI assessment and keep its TRAIL anchor independently. Substitute its directory and anchor for RUN and ANCHOR. Views check the complete sealed inventory locally before returning selected fields. Never derive a trusted anchor from an incoming report.

~~~sh
python mb-audit summary --folder RUN --anchor ANCHOR
python mb-audit findings --folder RUN --anchor ANCHOR --severity High
python mb-audit control APP.29 --folder RUN --anchor ANCHOR
python mb-audit evidence --missing --folder RUN --anchor ANCHOR
python mb-audit changes --new --folder RUN --anchor ANCHOR
python mb-audit exceptions --expiring --folder RUN --anchor ANCHOR
~~~

Filters preserve the overall summary and blockers. Exceptions include approved-risk and false-positive records supplied with the assessment. Expiring includes overdue entries and the next 30 days from the report date or explicit --as-of YYYY-MM-DD. Expiry is exclusive. Inspect the original decision and scope before relying on a record. Legacy and direct-script reports remain readable locally. Do not edit them to add a summary or a trail.

## Reproducible measurement

Run python ci/context_budget.py in a separate maintainer environment with tiktoken 0.14.0 and the o200k_base encoding cached. CI pins Linux x86-64 Python 3.13 wheels in ci/context-requirements.txt. Installed reviews require neither tokenizer nor network. CI runs safety and decision comparisons before accepting route budgets and reports every overrun.

Cold counts SKILL.md and the actual standard procedure output with LF endings. SELF_TEST reads only the entry. Repeat assumes an unchanged procedure already in context. FULL covers common instructions. Count optional control rows, mappings, examples, evidence, other tool output and responses separately. These numbers measure instruction text and do not predict total session cost.

Compared with v3.0.5, entry instructions fell from 986 to 607 tokens (38.4%). QUICK fell from 5,226 to 1,699 (67.5%), COMPLIANCE from 7,398 to 2,126 (71.3%), RELEASE_REVIEW from 4,996 to 1,951 (60.9%) and CLIENT_REPORT from 3,017 to 1,399 (53.6%). Combined instructions fell from 20,637 to 7,175 (65.2%). The remaining route limits round measured costs upward with room for maintenance.

| Mode | Cold | Repeat | Limit |
|---|---:|---:|---:|
| SELF_TEST | 607 | 607 | 700 |
| QUICK | 1699 | 607 | 2500 |
| FULL | 1699 | 607 | 3500 |
| COMPLIANCE | 2126 | 607 | 3500 |
| RELEASE_REVIEW | 1951 | 607 | 2500 |
| CLIENT_REPORT | 1399 | 607 | 1800 |
| EVIDENCE_IMPORT | 1772 | 607 | 2000 |
| RISK_ASSESSMENT | 2367 | 607 | 3500 |
| GUIDANCE | 1010 | 607 | 1150 |
| THREAT_MODEL | 1149 | 607 | 1300 |
| REPORT_ONLY | 1700 | 607 | 1900 |
| DEPENDENCY_REVIEW | 1644 | 607 | 1850 |
| REMEDIATION_REVIEW | 2131 | 607 | 2400 |
| SLA_REVIEW | 2218 | 607 | 2500 |
| PORTFOLIO_REVIEW | 1406 | 607 | 1600 |
| EXECUTIVE_REPORT | 1399 | 607 | 1600 |
| DIFF | 1702 | 607 | 1900 |
| PR_REVIEW | 1707 | 607 | 1900 |
| INCREMENTAL | 1710 | 607 | 1900 |
| RETEST | 1706 | 607 | 1900 |
