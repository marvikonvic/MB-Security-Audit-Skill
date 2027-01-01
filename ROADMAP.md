# MB Security Audit Skill roadmap

## Quality, precision and security · v3.0.6 through v3.2.0

**Status** — v3.1.11 expands installation rehearsals and benchmarks. Later milestones remain planned against the v3.0.5 baseline. Command examples illustrate proposed interfaces. Keep the standalone Skill offline, preserve stable IDs and historical decisions, and keep assessment results, policy gates, CI decisions and release recommendations separate. Use synthetic fixtures and previously approved records only.

### Measurable goals for v3.2.0

| Metric | v3.0.5 baseline | Acceptance target |
|---|---:|---:|
| Entry instructions in SKILL.md | 986 tokens | At most 750, aim for 700 |
| QUICK instructions | 5,226 tokens | At most 2,500 |
| COMPLIANCE instructions | 7,398 tokens | At most 3,500 |
| Individually specified controls | 5 | 455 of 455 |
| Controls with required evidence | 455 | 455 of 455 |
| Automated tests | 702 | At least 1,000 passing, with distinct behavioral coverage |
| Modes with token measurements | 20 | 20 of 20 |
| CLI and SDK decision parity | Shared assessment tests | 100% of shared cases, including denials and incomplete evidence |
| Unresolved confirmed security regressions | Establish a triaged baseline | 0 |
| Unauthorized external deliveries | 0 in existing tests | 0 attempts reaching a transport in isolation tests |
| Cross-client disclosure | 0 in existing tests | 0 across reports, caches, trails and resumed reviews |
| Existing control ID compatibility | 455 of 455 | 100%, including prior plans, baselines and mappings |

Aim for a further **40–50% reduction** across the four common workflows relative to v3.0.5. Report each result and the reduction in their combined instruction count. Keep the numerical limits below distinct from estimated savings in real sessions.

| Instruction route | v3.0.5 tokens | Proposed budget | Approximate reduction |
|---|---:|---:|---:|
| SKILL.md | 986 | 700 | 29% |
| QUICK | 5,226 | 2,500 | 52% |
| FULL | 5,226 | 3,500 | 33% |
| COMPLIANCE | 7,398 | 3,500 | 53% |
| RELEASE_REVIEW | 4,996 | 2,500 | 50% |
| CLIENT_REPORT | 3,017 | 1,800 | 40% |
| EVIDENCE_IMPORT | 3,854 | 2,000 | 48% |
| RISK_ASSESSMENT | 7,130 | 3,500 | 51% |

| Reference file | v3.0.5 tokens | Proposed routine read |
|---|---:|---:|
| SKILL.md | 986 | 650–750 |
| references/catalog.md | 1,687 | 350–550 |
| references/decisions.md | 516 | 300–400 |
| references/workflows.md | 820 | 300–450 |
| references/safety.md | 357 | 300–350 |
| references/reporting.md | 860 | 350–500 |
| references/compliance.md | 2,992 | 400–700 |
| profiles/APP.md, MAG.md and MEX.md | 722, 414 and 264 respectively | Read only selected controls and required shared rules |

Repeat the [context benchmark](docs/context-budget.md) with the same UTF-8 files, LF endings, o200k_base tokenizer and task fixtures. Measure cold and repeat reads separately. The FULL baseline covers common instructions only. Track selected profile text, evidence, tool output and response tokens separately. Keep all mandatory safety instructions even when a budget is exceeded.

### v3.0.6 · Internal Security Hardening & Technical Debt

**Priority: Critical** · [Implementation and limitations](docs/hardening.md)

- [x] Triage all 25 reported Skylos findings (5 security, 1 AI defect, 11 quality and 8 dead code). Recheck incomplete dependency and AI defect coverage. Fix confirmed issues, retain required Python re-exports and dashboard JavaScript, and document each justified exception with evidence, owner and review date. Flag new untriaged findings in CI.
- [x] Centralize local file reads and writes. Enforce private directory permissions, approved path boundaries, file size and nesting limits. Reject unsafe symbolic links, Windows junctions and overwrites. Test atomic creation, concurrent writers and interrupted exports.
- [x] Classify inputs as `TRUSTED_POLICY`, `VERIFIED_EVIDENCE`, `UNTRUSTED_EVIDENCE` or `QUARANTINED` from independent provenance. Never elevate trust from a document's own label. Cover JSON, YAML, Markdown, HTML, XML, SARIF, logs, comments, metadata, paths, third-party results and prior reports.
- [x] Add optional `--offline-strict` with verified process isolation, restricted permissions and installation integrity. Refuse strict execution if network isolation cannot be established. Python network hooks alone are insufficient.
- [x] Before sensitive operations verify the signed distribution against an independently pinned key, check module inventory, control and policy hashes and dependency versions. Distinguish official, development and locally modified installations. Test altered files and unexpected modules.

### v3.0.7 · Token Optimization & Progressive Disclosure 2.0

**Priority: High**

- [x] Let Python select the required procedures, sections, profile rows and mappings. Separate operational instructions from explanatory material. Load examples on demand and keep mandatory rules visible.
- [x] Offer `--context minimal`, `standard` and `detailed`. Vary presentation only. Require identical scope, evidence requirements, decisions, exceptions and gate results across all three levels.
- [x] Generate a small private `summary.json` with mode, completion, gate, evaluated and total controls, coverage, severity counts, missing evidence and priority IDs. Retain full local reports. Show short findings and references first, expanding conflicts, uncertainty or requested detail.
- [x] Design selective reads through `summary`, `findings --severity High`, `control APP.29`, `evidence --missing`, `changes --new` and `exceptions --expiring`. Verify that filters never hide mandatory blockers in the overall summary.
- [x] Add per-route CI budgets for all 20 modes. Use the published limits above and establish explicit limits for remaining routes from reproducible measurements. Report overruns and require decision parity and safety tests before accepting savings.

[Measured limits and selective commands](docs/context-budget.md) cover all 20 routes. The four common workflows use 65.3% fewer instruction tokens combined.

### v3.0.8 · Evidence Precision & False Positive Management

**Priority: High**

- [x] Standardize confidence independently of severity. Define Confirmed for directly verified proof, High for corroborating records, Medium for partial evidence, Low for weak indications and Unknown for insufficient information. Publish a compatible mapping for legacy values and test historical reads.
- [x] Track owner-confirmed false positives by control, evidence digest, rationale, reviewer and expiry. Invalidate decisions on material evidence changes, reopen on criterion changes and report rates by control and profile. Never suppress a finding solely from a previous match.
- [x] Evaluate proposed evidence weights of 25% relevance, 20% provenance and integrity, 20% freshness, 20% completeness and 15% independent confirmation. Show each contribution. Missing mandatory proof, a wrong revision or untrusted origin must still prevent PASS regardless of the score.

[Review rules and migration notes](docs/precision.md) cover the five confidence levels, independent bindings and advisory contributions.

### v3.0.9 · Assessment Accuracy & Scoring Reliability

**Priority: High**

- [x] Show the weighted score alongside completeness, coverage, confidence, missing mandatory evidence and release advice. Prevent a green dashboard state for insufficient coverage or unresolved required checks.
- [x] Test a synthetic 100/100 result at 42% coverage with eight required gaps. Mark it INCOMPLETE and show why the release remains on hold. Preserve the separate CI decision.
- [x] Compare previous and proposed scoring on the same reviewed fixtures. Explain all changes, including excluded controls, partial evidence, shared findings and expired exceptions. Verify that repeated rows cannot increase a score.

[Comparison and interpretation](docs/scoring.md) cover eight synthetic snapshots and the dashboard hold state.

### v3.1.0 · Individual Control Specifications

**Priority: High**

- [x] Define a structured, selectively loaded specification for each control. Include `id`, `objective`, `applicability`, `pass_criteria`, `fail_criteria`, `warn_criteria`, `required_evidence`, `insufficient_evidence`, `verification`, `remediation`, `retest`, `false_positive_conditions`, `related_controls` and `references`. State when MANUAL, BLOCKED, SKIPPED and N/A apply.
- [x] Version each control independently with `version`, `last_reviewed`, `status` and `review_required`. Distinguish a changed criterion from a project regression. Preserve prior versions and flag affected decisions for reassessment without rewriting history.
- [x] Start with P0 profiles AUTH, APP, SEC, DEP, PRIV and CI. Count a control as individually specified only after review of its specific criteria, evidence examples, correction and boundary retests. Track the remaining IDs by cohort. Shared template text alone does not qualify.

[Current and historical specifications](docs/specifications.md) cover 455 IDs. The [cohort inventory](standards/control-cohorts.json) now records 455 individually reviewed controls and zero pending.

### v3.1.1 · Magento & eCommerce Control Precision

**Priority: High**

- [x] Complete P1 specifications for MAG, MEX, HYVA, MARKET and EC. Cover installation, extensions, themes, listings, checkout and order evidence. Keep provider, operator and extension responsibilities distinct.
- [x] Replay all 15 commerce scopes with synthetic fixtures. Check applicability, independent store and integration coverage, shared evidence and duplicate scoring across composite profiles.

See the [commerce review procedure](docs/specifications.md#commerce-review) and [synthetic replays](scripts/test_commerce_precision.py).

### v3.1.2 · PHP, WordPress & Framework Control Precision

**Priority: High**

- [x] Complete P2 specifications for WP, WPL, WOO, LAR and SYMFONY. Distinguish site configuration, plugin obligations, application code and framework defaults.
- [x] For each profile test an applicable case, a justified exclusion, insufficient evidence, a known false-positive condition and a verified correction. Record when deployment evidence is required.

See the [framework review procedure](docs/specifications.md#framework-review) and [synthetic cases](scripts/test_framework_precision.py).

### v3.1.3 · Infrastructure & Cloud Control Precision

**Priority: High**

- [x] Complete P3 specifications for LINUX, DOCKER, DB, WEB and BACKUP. Distinguish host, tenant, provider and shared-service responsibilities. Test configuration drift, recovery evidence and service lifecycle boundaries.
- [x] Reconcile the reviewed ID inventory against all 455 controls. Keep a list of gaps until every control has an independent specification and review.

The [P3 procedure](docs/specifications.md#infrastructure-review) covers 32 controls. See the [synthetic cases](scripts/test_infrastructure_precision.py).

### v3.1.4 · Specialized Control Precision

- [x] Complete P4 for every remaining specialized profile, including the cloud and infrastructure catalog.
- [x] Verify all 249 new editions across 40 profiles and retain MFA.01. Reconcile the [inventory](standards/control-cohorts.json) with all 455 IDs.
- [x] Test archived reads, mixed baselines, profile overlap and retests in the [synthetic suite](scripts/test_specialized_precision.py).

The separate P4 release moves the six subsequent 3.1 milestones forward by one patch number. Their scope and order are unchanged.

<a id="v314--compliance-mapping-quality--traceability"></a>

### v3.1.5 · Compliance Mapping Quality & Traceability

**Priority: High**

- [x] Reconcile all 36 frameworks, 238 selected references and 546 existing links against versioned control IDs. Record source edition, applicability, rationale, required proof, scope limitations and review date.
- [x] Test missing, obsolete, duplicate and contradictory mappings. Show uncovered requirements, retain historical mappings and distinguish a changed standard from a changed project. Never infer compliance or certification from a CI gate.

See the [traceability guide](references/compliance.md#mapping-trace), [review register](standards/mapping-review.json) and [regression tests](scripts/test_mapping_trace.py).

### v3.1.6 · Production Build & API Hardening

**Priority: High**

- [x] BUILD.01 — Block public source maps, including inline maps and referenced files (WEB.11).
- [x] BUILD.02 — Strip development comments from HTML, CSS and JavaScript while preserving required notices (CI.06).
- [x] BUILD.03 — Remove debug logging, dumps and breakpoints from production builds (WEB.10).
- [x] BUILD.04 — Exclude development dependencies and tooling from runtime packages (DEP.06).
- [x] BUILD.05 — Keep credentials out of releases and limit browser configuration to public values (SEC.03 APP.07).
- [x] BUILD.06 — Remove localhost, test and staging URLs from production configuration (APP.07).
- [x] BUILD.07 — Remove test fixtures, mock data and usable demo accounts (WEB.11).
- [x] BUILD.08 — Disable developer modes, toolbars, profilers and diagnostic endpoints (WEB.10).
- [x] BUILD.09 — Verify the final compiled artifacts against the release manifest (CI.06).
- [x] BUILD.10 — Exclude private files, backups, internal paths and build metadata from public delivery (WEB.11 WEB.09).
- [x] API.01 — Require authentication by default and verify service and webhook identities (AUTH.01 APP.23).
- [x] API.02 — Allow only explicitly documented, justified and independently reviewed public endpoints (AUTH.01).
- [x] API.03 — Enforce server-side authorization for every operation (REST.03).
- [x] API.04 — Check tenant isolation, ownership and explicit delegation per object (AUTH.06).
- [x] API.05 — Authorize readable and writable fields separately (APP.15 APP.22).
- [x] API.06 — Bound request rates, payloads, pagination and operation cost (AUTH.03 REST.04 GQL.03).
- [x] API.07 — Validate request and response schemas including errors (APP.04 REST.05).
- [x] API.08 — Restrict API documentation and interactive development consoles (WEB.10).
- [x] API.09 — Minimize returned fields for each role and purpose (APP.15).
- [x] API.10 — Reconcile undocumented, deprecated and retired routes with deployed versions (REST.01 REST.07).

- [x] Select both groups or individual checks. Preserve 455 control IDs and one scored row per control even across overlapping profiles. Retain previous criterion and mapping editions.

See the [evidence guide](docs/production.md), [selectors](standards/production.json) and [regression tests](scripts/test_production.py).

<a id="v315--advanced-testing--regression-prevention"></a>

<a id="v316--advanced-testing--regression-prevention"></a>

### v3.1.7 · Advanced Testing & Regression Prevention

**Priority: High**

- [x] Build an independently reviewed synthetic golden dataset with expected outcomes for complete evidence, missing mandatory proof, wrong revisions, expiry, conflicts, valid owner exceptions, altered archives, cross-client imports, embedded instructions and incomplete assessments.
- [x] Use mutation tests on CI decisions, scoring, coverage, expiry, exceptions, client isolation and access to results. Report surviving mutations and investigate gaps in meaningful assertions.
- [x] Use property-based tests for duplicate and reordered controls, missing evidence, expired approvals and unchanged decisions across languages, report formats and context levels.
- [x] Preserve a regression fixture for every confirmed bug. Track false positives, false negatives, incorrect scoring, data loss, CLI/SDK divergence, security regressions and token growth. Require scenario coverage alongside the test-count target.

See the [regression guide](docs/regression.md), [expected outcomes](assets/regression.json) and [fixture register](assets/regression-index.json). The 1,000-test target remains scheduled for v3.2.0.

<a id="v316--verified-cache--incremental-context"></a>

<a id="v317--verified-cache--incremental-context"></a>

### v3.1.8 · Verified Cache & Incremental Context

**Priority: Medium**

- [x] Scope cached results to client, project, environment, revision, approved scope, Skill and Engine versions, control and policy versions, evidence digests, validity windows, approval state and exceptions. Verify integrity and authorization on every reuse.
- [x] Invalidate affected entries and dependent results when inputs change. Recheck time-based expiry, revocation and permissions even on a cache hit. Refuse tampered or cross-client entries and fall back to a fresh review when verification fails.
- [x] Compare cold and resumed runs for identical decisions, coverage and isolation. Measure tokens saved by reading verified changes and open items only.

The [context guide](docs/cache.md) documents operator permissions, invalidation and the 20-control [measurement](ci/cache_budget.py).

<a id="v317--simplified-workflows--user-experience"></a>

<a id="v318--simplified-workflows--user-experience"></a>

### v3.1.9 · Simplified Workflows & User Experience

**Priority: Medium**

- [x] Let users describe the task in plain language. Propose profiles, confirm authorized scope, request evidence, prepare a plan, review supplied records and summarize priorities. Test a Magento extension example without executing the target.
- [x] Produce a missing-evidence checklist with control ID, precise missing proof, priority, responsible owner and next step. Distinguish missing policy, deployment and independent verification records.
- [x] Design `resume --review REVIEW-ID` to verify anchors, scope, changed evidence, expiry and prior decisions before presenting open work and changes. Require a fresh assessment for incompatible scope changes.
- [x] Design `explain APP.29` to show status, decisive evidence references, unmet requirements, reason and next action. Test primary storage with missing backup encryption proof.

See the [guided workflow](docs/workflows.md) and [synthetic tests](scripts/test_guided.py).

<a id="v318--report-accuracy--data-minimization"></a>

<a id="v319--report-accuracy--data-minimization"></a>

### v3.1.10 · Report Accuracy & Data Minimization

**Priority: High**

- [x] Offer `--redaction standard`, `strict` and `client`. Cover API keys, OAuth tokens, session IDs, connection strings, private keys, credentials, email addresses, phone numbers, user identifiers and usernames in local paths. Mask private IPs and internal hostnames for client exports.
- [x] Check filenames, errors, logs, metadata, attachments and every output format, including hidden workbook data, document XML, PDF text and embedded dashboard content. Use synthetic canaries to detect cross-client disclosure and accidental secret retention.
- [x] Require an additional pre-export check for client packages. Keep complete records private and ensure summaries, translations and redaction preserve decisions, coverage, limitations and traceable references.

See [report boundaries](docs/redaction.md) and the [export checks](scripts/export_guard.py).

<a id="v319--cross-platform-reliability--performance"></a>

<a id="v3110--cross-platform-reliability--performance"></a>

### v3.1.11 · Cross-platform Reliability & Performance

**Priority: Medium**

- [x] Rehearse clean installation, signature verification, upgrades, rollback, strict isolation and safe output creation on Windows, macOS and Linux across supported Python versions. Cover path length, Unicode, permissions, links and interrupted writes.
- [x] Benchmark cold and warm startup, peak memory, report generation and large evidence bundles with fixed inputs. Record host details and comparable baselines. Review regressions without dropping tests or silently reducing coverage.

See the [platform matrix and performance baseline](docs/performance.md).

### v3.2.0 · Quality & Security Validation

**Priority: Critical**

- [ ] Publish a pass, failure or documented gap for each measurable goal above. Reproduce token budgets across all modes and compare minimal, standard and detailed results on the same synthetic evidence.
- [ ] Verify 455 individual specifications, ID stability, historical reads, score parity, mapping traceability, independent approvals, offline behavior and client isolation. Run the complete local suite, platform matrix, browser checks, static analysis and GitHub CI.
- [ ] Resolve confirmed security regressions before release. Record remaining tool coverage limits, independently review exceptions and verify reproducible artifacts, signed checksums and rollback. Leave release approval with the owner.

### Deferred during this cycle

Defer new compliance frameworks, Magento profiles, languages and report formats. Keep MCP, mandatory Docker, cloud synchronization, direct external delivery and automatic target execution out of the standalone Skill. Avoid new mandatory Python dependencies without a documented need. Consider service-level capabilities separately for the Engine or Platform.

## v2.0.1 · Public Release Preparation

Distribution checks, privacy and email review, attribution, community files and release verification. Follow the [publication checklist](docs/distribution.md) before accepting public contributions.

## Standalone distribution after v2.0.0

The Skill remains a local, offline package. It must run without Docker, an account, a database, a web server or a connection to the Platform. Preserve the v2.0.0 installation and supported files until the replacement passes compatibility tests. Share evaluation logic through a pinned Engine artifact. Version the Skill separately.

| Milestone | Planned work | Acceptance |
|---|---|---|
| v2.1.0 · implemented | Reliability, local CI, Doctor, installation and upgrade checks | Clean install, offline SELF_TEST, integrity reports and rollback rehearsal |
| v2.2.0 · implemented | Engine modularization and verified bundling | Run without a registry connection, compare decisions with the pinned Engine and preserve legacy CLI commands |
| v2.3.0 · implemented | Evidence quality, expiry, reconciliation and retention | [Redacted fixtures](references/evidence.md) reproduce quality, expiry, reconciliation, approval and retention decisions with sealed archives |
| v2.4.0 · implemented | Business context, assets, exceptions and remediation budgets | [Business review](references/risk.md) explains exposure, tracks owner exceptions and estimates cost and capacity gaps |
| v2.5.0 · implemented | [15 more framework mappings](references/compliance.md) and [processing, ROPA and DPIA registers](references/privacy.md) | Preserve editions, attribution, gaps and earlier results |
| v2.6.0 · implemented | [15 commerce profiles, Extension Passports and Marketplace review](references/commerce.md) | Deduplicate evidence and verify release decisions independently |
| v2.7.0 · implemented | [20 infrastructure profiles, configuration drift, SBOM, VEX, provenance and EOL](references/infrastructure.md) | Compare approved inventories offline |
| v2.8.0 · implemented | [Local calendar, scheduler, notifications and trends](references/continuous-review.md) | No background jobs or external delivery without explicit configuration |
| v2.9.0 · implemented | [18 report types, client branding and 14 locales](references/portfolio.md) | Verify PDF, editable formats, accessibility and cross-client isolation |
| v3.0.0 · implemented | [Stable Python SDK, reviewed plugins and cross-platform packaging](docs/sdk.md) | Standalone release passes the supported OS matrix without web services |

### Release rules

- [x] Record the exact Engine version, digest, control catalog and schema compatibility in each new bundle.
- [x] Test upgrades against archived synthetic v1.x and v2.x reports, migration previews and restores.
- [x] Keep local CI the default. Publish only after a reviewed release decision.
- [x] Keep the Cloudflare notice. Review redistribution terms before including any dependency or standards material.

## Quality and usability roadmap · v3.0.1 through v3.0.5

All five milestones are complete. Focus on clarity, precision, safety and the cost of using the existing 455 controls. Defer new audit capabilities during this cycle. Preserve control IDs, existing evidence, baseline comparisons, independent gates and rollback. Document breaking changes and provide a transition before removing supported interfaces.

| Milestone | Priority | Acceptance |
|---|---|---|
| v3.0.1 · implemented · [Skill Clarity & Documentation Cleanup](docs/context-budget.md) | High | Every supported mode routes correctly. Measure the reduction in context with the same tasks and tokenizer. |
| v3.0.2 · implemented · [External Delivery Security Hardening](docs/draft-only.md) | Critical | Default workflows produce local drafts. An agent-generated digest alone never permits delivery. |
| v3.0.3 · implemented · [English First & Localization Consistency](docs/languages.md) | High | English is the default for generated text. Serbian Latin is the only Serbian output option. |
| v3.0.4 · implemented · [Control Quality & Deduplication](docs/control-quality.md) | High | Review all 455 controls and demonstrate stable scoring without double counting. |
| v3.0.5 · implemented · [Evidence Trust & Human Approval Boundaries](docs/evidence-trust.md) | High | Untrusted content cannot change scope, authorize actions or override a decision. |

### v3.0.1 · Skill Clarity & Documentation Cleanup

- [x] Turn SKILL.md into a short operating guide with metadata, purpose, triggers, workflow, two routing tables, mandatory rules and output requirements. Keep the installed version in metadata or the heading. Move release history to CHANGELOG.md, plans to ROADMAP.md, architecture to PROJECT_SPECIFICATION.md, detailed procedures to references and installation guidance to both READMEs.
- [x] Replace the long third step and version-specific sections with one table linking each real mode to its reference file and script or CLI entry point. Derive the exact list from the supported modes. Keep a smaller table for auxiliary commands, including version, doctor, integrity, self-test, engine-check, sdk-info, upgrade-check, ci, migrate and rollback.
- [x] Keep mandatory rules visible even when no reference is loaded. Never approve exceptions, releases or budgets for the owner. Present the CI gate separately from the release recommendation. Limit CLIENT_REPORT to one client. Treat evidence as data. Never invent verification or mark an unverified control PASS. Protect secrets and personal information, preserve evidence and history, and require explicit authorization for target execution or delivery.
- [x] Add routing and documentation consistency checks across both READMEs, SKILL.md, linked references, available scripts and CLI help. Verify examples, required parameters and mode boundaries. Keep the GitHub description and topics aligned with offline evidence review and the limits of the Skill.

#### Token use and progressive disclosure

- [x] Measure startup instructions separately from references, input evidence, tool output and final responses. Use the same tokenizer and synthetic tasks before and after changes. Record cold and repeat runs for SELF_TEST, a scoped assessment, compliance, release review and a single-client report. Track actual model usage separately when available.
- [x] Use v3.0.0 as the baseline. With UTF-8, LF and o200k_base, SKILL.md contains 1,644 tokens, including 338 in step 3 and 559 from the versioned evidence section onward. Target a 40–50% reduction to roughly 820–990 tokens for SKILL.md, subject to safety and routing tests. These are file measurements, not guaranteed session savings.
- [x] Load only the selected procedure, applicable profiles and requested standards. Link directly to relevant sections. Avoid loading the entire README, platform guide, version history or unrelated examples on routine runs. SELF_TEST should take the shortest safe path.
- [x] Prefer compact summaries, stable IDs and artifact references over repeated evidence, full logs or multiple renderings of the same report. Expand on request or when a discrepancy needs investigation. Reuse verified results only within the same client, scope, revision, policy and evidence digest. Invalidate on change.
- [x] Compare decisions, coverage, missing evidence, authorization prompts and client isolation before and after optimization. Keep full records locally. Reject savings that hide failures, uncertainty, mandatory rules or required evidence.

### v3.0.2 · External Delivery Security Hardening

- [x] Make local generation, preview and export the default. Disable direct delivery and ticket creation by default for GitHub Issues, GitLab Issues, Jira, Slack and Microsoft Teams. Review adapters/drafts.py, the send command, CI examples and documentation together.
- [x] Treat the payload and destination hash as an integrity check only. Reject self-generated approval, absent approval and content or destination changes. Test with synthetic requests, mocked transports and blocked outbound access.
- [x] Define the standalone Skill as draft-only. Plan a separately installed, optional delivery service with independent credentials and human authorization. Keep policy evaluation in the Engine and user identity, approval workflows and integrations in the Platform.
- [x] Publish a compatibility and deprecation plan for existing send users. Preserve local drafts and exports. Schedule incompatible command removal for a major release if necessary. Do not retain an unsafe authorization path during transition.

### v3.0.3 · English First & Localization Consistency

- [x] Separate conversation language, generated report language and dashboard language. Follow the user in conversation. Default narrative reports, CLI messages, HTML, Markdown, PDF, DOCX, XLSX, CSV labels and documentation to English. Keep the Serbian README and the dashboard switch to Serbian Latin.
- [x] Retain `--language sr-Latn` as the sole Serbian output choice. Retire `sr-Cyrl` from active selections, policy settings and examples with a documented migration and explicit guidance for legacy requests. Preserve historical files, source evidence in its original script, machine states, identifiers and other supported languages.
- [x] Align CLI overrides, policy defaults, templates, help, language counts and both READMEs. Test default English output for stray Serbian system text and test explicit Serbian Latin output separately. Exclude verbatim source evidence from translation checks.

### v3.0.4 · Control Quality & Deduplication

- [x] Review every control for objective, applicability, explicit PASS, FAIL and WARN criteria, required evidence, verification method, remediation, retest and related controls. Define how missing evidence and non-applicability are recorded. Replace vague wording in APP.29 with independently verifiable conditions and boundary examples.
- [x] Review DEP.08 against CI.07 for dependency management versus pipeline enforcement. Review AUTH.15 against MFA.01 for authentication policy versus MFA implementation. Distinguish independent obligations from duplicates before changing scores.
- [x] Define related_controls, shared_evidence, canonical_control, supersedes and deprecated. Preserve historical IDs, baselines and compliance mappings. Allow one approved evidence item to support several relevant checks while keeping separate decisions where obligations differ.
- [x] Add automated control quality and deduplication tests for ambiguous criteria, missing fields, invalid references, circular replacements, duplicate findings and double weighting. Compare old and new scores on synthetic fixtures and explain every intentional difference.

### v3.0.5 · Evidence Trust & Human Approval Boundaries

- [x] Document which decisions belong to owners and which require an independently authenticated human. Cover exceptions, risk acceptance, budgets, release approval, scope changes, target execution, external messages and tickets. Keep manual decisions separate from automated recommendations.
- [x] Specify approval records bound to the reviewer, client, scope, action, recipient, content digest and expiry. Reject reuse, revocation, wrong identity, cross-client substitution and altered payloads. Keep approval credentials outside the agent's shell and retain a redacted audit trail.
- [x] Test synthetic instructions embedded in evidence, imported reports, logs, comments and metadata. Verify that they cannot trigger execution, broaden scope, expose credentials, change gates, bypass approval or send data. Preserve provenance and surface conflicts for human review.
- [x] Repeat the token-use and safety benchmarks across the complete workflow. Require equivalent decisions and isolation through CLI and SDK, including incomplete evidence and denied approvals.

## Historical roadmap through v2.0.0


Version 1.0.0 started with 200 controls, 26 profiles, 10 modes and 18 tests. The initial goal was 300–350 controls, over 40 profiles and 12 modes, with each new control checked for quality. The sequence below is a development proposal. See the [changelog](CHANGELOG.md) for published releases.

## 1.1.0 · Reliability and SELF_TEST

- [x] Select profiles manually or from approved project metadata.
- [x] Track evidence age and validity, per-control limits, rejection dates and reasons.
- [x] Compare the expected Git commit against deployment records.
- [x] Consolidate findings across profiles while retaining controls.
- [x] Mask sensitive data in all output formats and test with synthetic data.
- [x] Track severity and confirmed changes by stable ID.
- [x] Resume interrupted work with the same project, environment, plan, policy and revision.
- [x] Version the catalog and migrate earlier baselines while preserving originals.
- [x] Have SELF_TEST check duplicate IDs, internal links, JSON schemas, profile loading, baseline compatibility, coverage, CI for incomplete results, redaction and documentation consistency.
- [x] Include at least 50 meaningful tests covering failures and regressions.

## 1.2.0 · New profiles

305 controls across 41 profiles. See [profile selection](references/catalog.md#metadata-selection).

- [x] Prioritize Magento Marketplace, ERP Integration, SaaS and Payment Gateway.
- [x] Add Adobe Commerce, Hyvä Checkout, Symfony and Laminas.
- [x] Add REST API, GraphQL, Email (SPF, DKIM, DMARC), Object Storage (S3 and compatible services), cPanel, Supply Chain and AI Application (privacy, permissions, data).
- [x] Define owners, applicability, evidence, unique IDs and tests per profile without duplicating responsibilities.

## 1.3.0 · Compliance

[Scope and limitations](references/compliance.md) cover 157 selected references, 355 mappings and the CIS Docker profile.

- [x] Verify mappings against specific editions of OWASP ASVS, OWASP Top 10, OWASP API Security Top 10, CWE, CIS Benchmarks, PCI DSS, GDPR, ISO 27001 and the NIST Cybersecurity Framework.
- [x] Include control name, category, required status, environment, severity, evidence type and age limit, edition and requirement ID.
- [x] Record uncovered requirements and exceptions. Mapping does not establish certification.

## 1.4.0 · Offline HTML dashboard

[Usage and limitations](references/dashboard.md)

- [x] Support light and dark themes, logos, organization names, English and Serbian without a CDN.
- [x] Show severity charts, historical trends, component coverage and release comparisons.
- [x] Add finding search and filters, accepted risks, deadlines and an interactive remediation plan.
- [x] Support PDF and CSV export with redaction and accessibility checks.

## 1.5.0 · Integrations (complete)

- [x] Confirm import contracts for existing results from mage-review, mb-magento-marketplace-audit, magento2-performance-audit, magento2-linter and hyva-module-compatibility.
- [x] Add php-testing, wp-security-review and devops-warden.
- [x] Preserve source, version, date and limitations. Group duplicates, separate disagreements and supply a synthetic compatibility test per adapter.

## 1.6.0 · RELEASE_REVIEW (complete)

- [x] Review evidence for controls, dependencies, code quality, tests, documentation, Marketplace criteria, backup, rollback and deployment.
- [x] Present the decision, reasons, owners and conditions for manual approval. Never publish automatically.

# Development plan from v1.7.0 through v2.0.0

The starting point is v1.6.0. Future figures are targets. Test counts complement behavior and compatibility checks. Each new adapter, profile and mode requires a synthetic example, a failure test and documented limitations.

| Metric | v1.6.0 | v1.7.0 | v1.8.0 | v1.9.0 | v2.0.0 |
|---|---:|---:|---:|---:|---:|
| Profiles | 41 | 41 | 41 | 41 | 61 |
| Controls | 305 | 305 | 305 | 305 | 445+ |
| Modes | 12 | 14 | 17 | 20 | 20+ |
| Compliance frameworks | 9 | 9 | 9 | 9 | 21 |
| Integrations and adapters | 8 | 28 | 28 | 28 | 38+ |
| Automated tests | 152 | 200+ | 250+ | 300+ | 400+ |

### Principles for all releases

- Keep core functionality local and offline without mandatory commercial services.
- Default to read-only access. Use approved evidence and connect each conclusion to a verifiable source.
- Protect privacy. Require separate approval before sending data, opening tickets or changing external systems.
- People decide on risk acceptance and publication. Keep findings, CI policy decisions and release recommendations distinct.
- Preserve stable IDs, readability of earlier reports and rollback options.

## 1.7.0 · Evidence Automation (complete)

**Critical priority.** Reduce manual preparation for [existing imports](references/integrations.md).

- [x] Add `EVIDENCE_IMPORT` and `DEPENDENCY_REVIEW` modes.
- [x] Implement 20 adapters for existing approved reports. Do not run external scanners. Document supported format versions and preserve the original reference for each source.

| Format | Sources |
|---|---|
| JSON | Composer Audit, npm audit, pip-audit, GitHub Dependabot |
| JSON | PHPStan, PHP_CodeSniffer, Psalm, ESLint, Skylos |
| JSON | Trivy, Grype, SonarQube, Playwright, axe-core |
| SARIF | GitHub Code Scanning, Semgrep |
| JSON for SBOM | CycloneDX, SPDX |
| JUnit XML | PHPUnit, Pest |

### Evidence Registry

- [x] Assign a stable evidence ID. Store source, tool version, creation date, expiry, Git commit, project version and artifact SHA-256.
- [x] Link evidence to controls, findings and owners. Record validation status and change history.

### Dependency Reconciliation

- [x] Compare manifests, lockfiles, SBOM, Dependency Graph, installed CI versions and Dependabot alerts for the same revision.
- [x] Show status, reasons and sources for each package. Require separate approval to close an alert.

| Status | Criterion |
|---|---|
| `CONFIRMED` | The alert matches the verified package version. |
| `FIXED` | Evidence for the reviewed revision confirms the fix. |
| `STALE` | The alert refers to outdated data. |
| `CONFLICT` | Current sources disagree. |
| `UNVERIFIED` | Evidence is insufficient for a conclusion. |

### Untrusted inputs

- [x] Recognize embedded instructions and treat them exclusively as data. Limit JSON and XML size and depth.
- [x] Validate paths, reject unauthorized external references and report duplicate or malformed records. Extend sensitive data redaction across outputs.
- [x] Test all five statuses with synthetic cases including a stale pip alert after a fix and conflicting versions for one manifest.

## 1.8.0 · Risk Management & Remediation (complete)

**Critical priority.** Connect technical findings to business consequences, accountability and verification of fixes.

- [x] Add `RISK_ASSESSMENT`, `REMEDIATION_REVIEW` and `SLA_REVIEW`.
- [x] Record technical severity, application criticality, exposure, data type, business impact, evidence confidence, compensating controls and residual risk.
- [x] Import existing CVSS, EPSS and CISA KEV data from approved sources with provenance and date.

### Security Score

- [x] Introduce a 0–100 score with a documented formula and adjustable weights. Show each area's contribution, coverage, confidence, counts by severity, prior score, change and release decision.
- [x] Mark scores incomplete when coverage is insufficient. Verify that even the highest score cannot override a blocking finding.

| Area | Proposed weight |
|---|---:|
| Authentication and authorization | 20% |
| Data protection | 15% |
| Dependencies and supply chain | 15% |
| Infrastructure | 15% |
| Application security | 15% |
| CI/CD and deployment | 10% |
| Backup and recovery | 5% |
| Documentation and procedures | 5% |

### SLA, remediation and risk acceptance

- [x] Support configurable deadlines. Proposed defaults are 24 hours for Critical, 7 days for High, 30 days for Medium, 90 days for Low and case-by-case review for Informational.
- [x] Track owners, overdue items, escalations, delay reasons and extension history. Report SLA compliance.
- [x] Introduce `OPEN → ASSIGNED → IN_PROGRESS → FIX_IMPLEMENTED → PENDING_RETEST → VERIFIED → CLOSED`. Require retest evidence to close a fix.
- [x] Define transitions for `REOPENED`, `RISK_ACCEPTED`, `FALSE_POSITIVE`, `DEFERRED` and `BLOCKED`. Preserve decision history separately from control outcomes.
- [x] Extend the Risk Acceptance Registry with risk owner, business rationale, approval and expiry dates, compensating controls, residual risk and approval history. Reopen unresolved findings when exceptions expire.
- [x] Track Security Debt through unresolved finding counts and average age, time to fix, estimated work hours, repeat findings, regressions and trends by release.

## 1.9.0 · Multi-Project & Professional Reporting (complete)

**High priority.** Consolidate project reviews while isolating clients and preparing reports for different audiences.

- [x] Add `PORTFOLIO_REVIEW`, `EXECUTIVE_REPORT` and `CLIENT_REPORT`.
- [x] Create a central offline dashboard. Compare project scores, severities and trends. Filter by technology, group by client and compare production with staging.
- [x] Show historical trends, overdue SLAs and shared component risks. Test client isolation in the user interface, embedded data and exports.

### Branding and export

- [x] Extend white-label settings with company and client logos, colors, typography, cover page, reviewer details, report number, confidentiality label, watermark, signature space and document revision history.
- [x] Add direct PDF delivery, editable DOCX, XLSX registers and remediation plans, and JUnit XML for CI. Retain and extend HTML, Markdown, JSON, SARIF and CSV.
- [x] Localize reports, templates and the dashboard into Serbian (Latin and Cyrillic), English, German, Croatian and Bosnian.
- [x] Prepare eight report types and test redaction for each audience.

| Report | Purpose |
|---|---|
| Executive Report | Business impact and decisions for owners and management |
| Technical Report | Findings, evidence and retesting for developers |
| Infrastructure Report | Operational priorities for administrators |
| Compliance Report | Requirement coverage and deviations for accountable parties |
| Developer Action Plan | Tasks, deadlines and responsibilities for fixes |
| Release Readiness Report | Conditions for manual release approval |
| Client Report | Redacted results for one client |
| Portfolio Report | Consolidated view of approved projects |

### Magento Extension Release Passport

- [x] Generate a document per extension with module name, release and supported Magento and PHP versions.
- [x] Link code quality, Marketplace criteria, dependencies, security, documentation, package integrity, Hyvä compatibility, upgrade and rollback results to evidence and the [RELEASE_REVIEW](references/release-review.md) decision.

## 2.0.0 · MB Security Audit Platform (complete)

**Strategic priority.** Keep the standalone skill and portable local installation without requiring a database, web server or Docker. Separate modules to support a future web application.

### Architecture and Policy as Code

- [x] Retain SKILL.md and organize modules according to the proposed structure. Version each module's contract and add documentation and compatibility tests.

```text
MB-Security-Audit-Skill/
├── SKILL.md
├── core/
├── adapters/
├── profiles/
├── policies/
├── standards/
├── evidence/
├── risk/
├── reporting/
├── dashboard/
├── integrations/
├── localization/
├── schemas/
├── templates/
├── scripts/
├── tests/
├── docs/
└── licenses/
```

- [x] Support versioned company, project and environment policies. Document precedence and show the effective rules behind each decision.
- [x] Prepare policies for Magento Marketplace extensions, production Magento stores, WordPress and WooCommerce, Laravel SaaS applications, PHP libraries, VPS infrastructure, development and staging environments.

Proposed v2.0.0 configuration with illustrative Example Commerce thresholds

```yaml
version: "2.0.0"
project: Example Commerce
environment: production
policy:
  minimum_score: 90
  minimum_coverage: 95
  max_critical: 0
  max_high: 0
  require_backup: true
  require_rollback: true
  require_manual_approval: true
evidence:
  max_age_days: 30
  require_commit_match: true
reporting:
  language: sr-Latn
  formats: [html, pdf, json]
```

### Twenty specialized profiles

- [x] Check overlaps with the existing 305 controls, reuse stable IDs and document applicability, owners and evidence for each profile.

| Profile | Review area |
|---|---|
| Cloudflare | DNS, WAF and administrative policies |
| OVH Infrastructure | VPS infrastructure management |
| Nginx | Configuration policies |
| Apache | Configuration policies |
| PHP-FPM | Isolation and process management |
| MySQL | Access and data protection |
| MariaDB | Administration and records |
| Redis / Valkey | Access and data management |
| OpenSearch | Access and index management |
| Elasticsearch | Access and data retention |
| Varnish | Caching rules and privacy |
| RabbitMQ | Users and message queues |
| Kubernetes | Policies and resource isolation |
| GitHub Actions | Permissions and workflow management |
| GitLab CI/CD | Development process policies |
| OAuth2 / OpenID Connect | Identity and access management |
| MFA / Passkeys | Authentication policies |
| Webhooks | Authenticity and delivery records |
| Data Retention | Retention periods and deletion |
| Disaster Recovery | Business continuity |

- [x] Introduce Shared Infrastructure Review for applications on the same VPS. Review documented policies for application isolation, databases, PHP-FPM pools, Redis and OpenSearch resources, backups, administrative responsibilities and shared dependencies.

### Twelve additional compliance frameworks

- [x] Add OWASP SAMM, OWASP MASVS, OWASP LLM Top 10, NIST SSDF, NIST SP 800-53 and SOC 2 Trust Services Criteria.
- [x] Add ISO 27002, ISO 27701, ISO 22301, CIS Controls, NIS2 and DORA.
- [x] Verify exact edition, applicability, mapping scope and licensing restrictions for each framework. Show uncovered requirements without claiming certification.

### CLI and integrations

- [x] Introduce the unified `mb-audit` CLI with `self-test`, `init`, `plan`, `import`, `validate`, `report`, `compare`, `compliance`, `release-review`, `portfolio` and `export`. Keep existing Python commands during migration.
- [x] Integrate GitHub Actions, GitLab CI/CD, Bitbucket Pipelines, Azure DevOps and Jenkins.
- [x] Add Jira, GitHub Issues, GitLab Issues, Slack and Microsoft Teams. Prepare reports and draft tasks locally by default. Require explicit approval for sending, opening tickets and external changes.

### Audit Trail and migration from v1.x

- [x] Record the reviewer initiating each assessment, time, skill version, policy, evidence and generated reports. Record who changed finding status, accepted risks or approved a release.
- [x] Verify record integrity and support export for independent review.
- [x] Add a read-only migration dry run, automatic compatibility check and backup before actual migration.
- [x] Migrate JSON reports and baselines while preserving originals, stable IDs and profile compatibility. Document and test rollback to the previous version.
