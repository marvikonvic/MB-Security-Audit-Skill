# Quality and security validation · v3.2.0

This record covers the standalone Skill. All behavioral evidence uses synthetic fixtures. PASS applies to the measured cases only. A test result cannot grant a release, budget or risk exception. The owner retains release authority.

## Acceptance results

| Goal | Result | Evidence |
| --- | --- | --- |
| Entry ≤750, aim 700 | PASS | 607 tokens, down 38.4% from 986 |
| QUICK ≤2,500 | PASS | 1,699 tokens |
| COMPLIANCE ≤3,500 | PASS | 2,126 tokens |
| Individual specifications | PASS | 455/455 reviewed in the [catalog tests](../scripts/test_specifications.py) |
| Required evidence | PASS | 455 nonempty evidence rows match their current specification |
| At least 1,000 tests | PASS | 1,010 discovered tests, 30 additions. Duplicate test identities, skips and missing protected cases fail SELF_TEST |
| Measured modes | PASS | 20/20 across three levels with cold and repeat costs below |
| CLI and SDK parity | PASS | 8/8 shared vectors and 3/3 denials compared with the public API, including incomplete evidence, a policy override and a release hold |
| Unresolved confirmed security regressions | PASS | Zero open in the [regression register](../assets/regression-index.json). The sibling review issue is covered by a permanent test |
| Unauthorized deliveries | PASS | Zero transports reached in [offline provider and disabled-send tests](../scripts/test_delivery.py) |
| Client disclosure | PASS | Zero observed across scoped reports, CLI trails, grant-bound cache and resume tests. Read the identity limitation below |
| Control IDs and history | PASS | Sorted LF-joined ID digest matches v3.0.5 for all 455 IDs. Historical criterion reads, plan and baseline compatibility, mapping history and exact rollback have separate tests |
| Mapping traceability | PASS | [Trace tests](../scripts/test_mapping_trace.py) check 36 frameworks, 238 selected references, 546 links and 313 linked controls. Unmapped controls confer no compliance credit |
| Common workflow reduction | PASS | 7,175 vs 20,637 tokens, down 65.2%, exceeding the 40–50% goal |

The [validation suite](../scripts/test_validation.py) uses the original [decision fixtures](../assets/engine/decisions.json). It compares machine records, coverage, scores, completion, release recommendations and policy results. Generated reason strings are compared after English localization. Local approval claims must return DENIED even if their content says approved. The tests supply neither publisher credentials nor real approvals.

## Instruction tokens

Use the [measurement protocol](context-budget.md). Repeat assumes unchanged procedures remain available. The limit applies to the standard cold route. FULL excludes optional profiles. Changes from v3.0.5 are QUICK −67.5%, FULL −67.5%, COMPLIANCE −71.3%, RELEASE_REVIEW −60.9%, CLIENT_REPORT −53.6%, EVIDENCE_IMPORT −54.0% and RISK_ASSESSMENT −66.8%.

| Mode | Minimal | Standard | Detailed | Repeat | Standard limit |
|---|---:|---:|---:|---:|---:|
| SELF_TEST | 607 | 607 | 607 | 607 | 700 |
| QUICK | 1676 | 1699 | 2755 | 607 | 2500 |
| FULL | 1676 | 1699 | 2755 | 607 | 3500 |
| COMPLIANCE | 1690 | 2126 | 3182 | 607 | 3500 |
| RELEASE_REVIEW | 1689 | 1951 | 3007 | 607 | 2500 |
| CLIENT_REPORT | 1020 | 1399 | 1697 | 607 | 1800 |
| EVIDENCE_IMPORT | 1027 | 1772 | 2364 | 607 | 2000 |
| RISK_ASSESSMENT | 1686 | 2367 | 2527 | 607 | 3500 |
| GUIDANCE | 987 | 1010 | 1170 | 607 | 1150 |
| THREAT_MODEL | 995 | 1149 | 1309 | 607 | 1300 |
| REPORT_ONLY | 1677 | 1700 | 2756 | 607 | 1900 |
| DEPENDENCY_REVIEW | 1026 | 1644 | 2236 | 607 | 1850 |
| REMEDIATION_REVIEW | 1682 | 2131 | 2291 | 607 | 2400 |
| SLA_REVIEW | 1679 | 2218 | 2378 | 607 | 2500 |
| PORTFOLIO_REVIEW | 1027 | 1406 | 1704 | 607 | 1600 |
| EXECUTIVE_REPORT | 1020 | 1399 | 1697 | 607 | 1600 |
| DIFF | 1679 | 1702 | 2758 | 607 | 1900 |
| PR_REVIEW | 1684 | 1707 | 2763 | 607 | 1900 |
| INCREMENTAL | 1687 | 1710 | 2766 | 607 | 1900 |
| RETEST | 1683 | 1706 | 2762 | 607 | 1900 |

On the same 394-token synthetic input the CLI JSON output measured 210 tokens in minimal, 213 in standard and 254 in detailed. These exclude the trail anchor and status line. The saved report, policy, baseline and summary were identical. The outcome was BLOCK for both assessment and policy, with 66.67% coverage and a 62.5 score. Fresh and incremental cache projections measured 1,096 and 380 tokens respectively. Response length and total interactive session costs remain unmeasured.

## Routine reference reads

These figures use stripped Markdown or the actual selected portion. Reference ranges are advisory. Preserve mandatory safety and decision rules.

| Reference | Routine result | Status against suggested read |
| --- | --- | --- |
| Catalog | Full 1,686. Standard routing avoids a full catalog read | GAP. No fixed 350–550 token catalog excerpt |
| Decisions | 525 for routes requiring it | ABOVE 300–400. Keep the full mandatory rules |
| Workflows | One task of 12–30 tokens, full file 820 | BELOW 300–450 through selective routing |
| Safety | 357 for every review | ABOVE 300–350 by seven tokens. No safety rule removed |
| Reporting | Omitted from the routine assessment route. Detailed expansion adds the full 896-token file | GAP. No separate 350–500 token excerpt |
| Compliance | 436 additional standard route tokens over minimal including heading and help text | PASS within 400–700 |
| Selected profiles | APP.29 adds 57, MAG.01 adds 41 and MEX.01 adds 46 tokens to FULL | PASS. Read only requested controls plus shared rules |

## Independent review and limits

- A separate review confirmed all 21 [static dispositions](../ci/skylos_review.json) against source. Fixed hosted runner labels, a maintainer-only tokenizer, ordered browser steps, compatibility imports and embedded dashboard code justify the exceptions. The gate now checks individual owners, reasons, unique findings and canonical UTC date windows. The next review is due 2027-03-29. Partial dependency and defect analysis remains a coverage gap. Unknown categories, unchecked files and new findings fail CI.
- Resume requires sibling reviews under a trusted client root. Anchored cache-enabled reviews additionally bind the client fingerprint. This protects against mixing identified reviews under the same parent. It cannot establish identity for unbound reviews. Keep the roots, grants and anchors separate. Fingerprints are private and linkable. Reassess earlier editions before resuming.
- Native strict isolation requires unprivileged Linux. Windows and macOS verify safe refusal. Default CI tests Intel macOS. ARM64 requires a separate run. See [platform limitations](performance.md) and [redaction limits](redaction.md).
- The comparison does not certify live applications or prove that all defects have been detected. Historical compatibility does not retroactively authenticate old data.

## Reproduction

Run the [contributor checks](../CONTRIBUTING.md) in the locked environment. Run python -B ci/context_budget.py with the pinned tokenizer, then python -B ci/cache_budget.py with the installed runtime dependencies. The first command compares every measured route with this table. The second compares actual output and local records. Use python -B scripts/self_test.py and python -B ci/mutations.py for the decision suite and mutation checks.

Before publishing, review the [workflow](../.github/workflows/ci.yml) for the exact commit, including all 12 runtime combinations and the browser job. Build twice from the same tree and compare bytes. Follow the [signing and verification procedure](distribution.md), check all uploaded assets and retain the previous installation for rollback. Distribution signatures and CI outcomes are separate from the owner's approval.
