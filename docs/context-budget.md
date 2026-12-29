# Instruction and context budget

Use the [mode table](../SKILL.md#modes) directly. For SELF_TEST, run the trusted script and report the result. For other tasks select only relevant procedures, control profiles and requested standards. Open the platform guide for platform operations and the upgrade guide for upgrades. Keep safety rules visible even when loading a single section.

## Reproducible comparison

In a full checkout containing tag v3.0.0, run `python ci/context_budget.py` with tiktoken 0.14.0 and the o200k_base encoding available in a separate maintainer environment. Prepare the encoding cache in advance for offline measurement. The installed Skill and SELF_TEST require neither this tokenizer nor a token service.

| Synthetic task | Cold v3.0.0 | Cold v3.0.1 | Repeat v3.0.0 | Repeat v3.0.1 |
|---|---:|---:|---:|---:|
| SELF_TEST | 1,644 | 975 | 1,644 | 975 |
| QUICK | 9,105 | 5,140 | 1,644 | 975 |
| COMPLIANCE | 12,097 | 7,312 | 1,644 | 975 |
| RELEASE_REVIEW | 9,695 | 4,910 | 1,644 | 975 |
| CLIENT_REPORT | 7,757 | 2,972 | 1,644 | 975 |

These counts measure UTF-8 instruction files with LF endings. Cold means one full read of SKILL.md and each selected procedure. Both versions exclude optional examples and README. For non-test tasks the baseline includes the previous general platform, workflow and upgrade instructions. The candidate reads those guides only when routed to them. Repeat models an unchanged task with references already available and only SKILL.md read again. Hosts may cache differently. The 669-token reduction in the entry file is 40.7%. Session savings depend on the actual route.

## What to compare

- Record instructions, referenced sections, evidence files, tool output and the final answer separately. Use host telemetry for actual model input, output and cached tokens if available. Never infer a bill from file sizes. No host usage was measured in this comparison.
- For QUICK use assets/plan.json and assets/input.json. For COMPLIANCE plan BACKUP with ALL standards. For RELEASE_REVIEW use the bundled release plan and input. Use the approved Atlas snapshots for CLIENT_REPORT. Keep the same policy date and compare decisions, scope, coverage, gaps, baseline and client isolation. Ignore only expected version metadata and separate trail anchors.
- The synthetic CLI replay used 490, 827, 1,090 and 4,333 tokens of local input files respectively, unchanged across versions. CLI stdout ranged from 39 to 53 tokens including variable trail digests. The CLI reads the inputs locally. Do not paste them into chat just to run a command. SELF_TEST uses packaged fixtures and needs no target evidence.
- Keep complete records privately. Summarize with stable IDs, gaps and artifact locations. Inspect detailed rows for conflicts, missing evidence or explicit requests. Reuse previously verified records only within an identical client, environment, scope, revision, policy and evidence digest. Recheck expiry and authorization. Never share cached records across clients or skip mandatory review.

The optional benchmark rejects entry files above 990 tokens or routes without a reduction against v3.0.0. Offline routing tests check the 20 modes, procedure files, CLI help and examples in both READMEs without executing target code.

## 3.0.5 workflow replay

The same benchmark now covers all 20 routes. Each row groups modes that read the same files. Compare the same procedures for both versions, with the common platform, upgrade and workflow reads added to the original baseline. Conditional deep dives such as a receipt investigation are excluded.

| Modes | Cold 3.0.0 | Cold 3.0.5 |
|---|---:|---:|
| SELF_TEST | 1,644 | 986 |
| QUICK, FULL, DIFF, PR_REVIEW, INCREMENTAL, RETEST | 9,105 | 5,226 |
| COMPLIANCE | 12,097 | 7,398 |
| RELEASE_REVIEW | 9,695 | 4,996 |
| CLIENT_REPORT, PORTFOLIO_REVIEW, EXECUTIVE_REPORT | 7,757 | 3,017 |
| GUIDANCE | 6,079 | 2,163 |
| THREAT_MODEL | 6,210 | 1,474 |
| REPORT_ONLY | 6,922 | 2,203 |
| EVIDENCE_IMPORT, DEPENDENCY_REVIEW | 8,590 | 3,854 |
| RISK_ASSESSMENT, REMEDIATION_REVIEW, SLA_REVIEW | 11,829 | 7,130 |

Repeated entry costs 986 tokens for every route, unchanged from 3.0.4. The safety note adds 38 tokens to cold non-test routes. The file benchmark measures instructions only. The safety suite compares the three shared CLI and SDK assessment commands, including incomplete coverage, redaction and denied requests. CLI-only modes retain their separate workflow tests. Compare release reasons after applying the CLI export language to a copy of the SDK result. No live credentials or external service are used.
