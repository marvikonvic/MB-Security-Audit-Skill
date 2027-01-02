# MB Security Audit Skill

**English** · [Srpski](README-sr.md) · [Installation](#installation) · [Usage](#usage)

[![MIT](https://img.shields.io/badge/license-MIT-08776c)](LICENSE)
![Windows macOS Linux](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-375779)
[![v3.2.0](https://img.shields.io/badge/release-v3.2.0-08776c)](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.2.0)
![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11–3.14-275880)
![1010 tests](https://img.shields.io/badge/SELF__TEST-1010_tests-08776c)

Offline, evidence-based security control reviews for Magento 2, WordPress, Laravel, PHP and infrastructure. Built for Codex and Claude Code. Not a vulnerability scanner or penetration testing tool.

Based on [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill), MB adapts the methodology to existing evidence. The repository preserves the [original Cloudflare MIT license](licenses/Cloudflare-MIT.txt).

### Contents

[Key characteristics](#key-characteristics) · [At a glance](#at-a-glance) · [How to use it](#how-to-use-it) · [Choose a workflow](#choose-a-workflow) · [First review](#first-review) · [Policies and audit trail](#policies-and-audit-trail) · [Features](#features)

[Release review](#release-review) · [Portfolio reporting](#portfolio-reporting) · [Risk management](#risk-management) · [Evidence automation](#evidence-automation) · [Integrations](#integrations) · [Offline dashboard](#offline-dashboard) · [Compliance mapping](#compliance-mapping) · [Profiles](#profiles) · [Self-test](#self-test)

[Comparison](#comparison) · [Technology](#technology) · [Requirements](#requirements) · [Installation](#installation) · [Usage](#usage) · [Reports and CI](#reports-and-ci) · [Sample reports](#sample-reports) · [Upgrading](#upgrading) · [FAQ](#faq)

[Privacy](#privacy) · [Development](#development) · [Why use this Skill?](#why-use-this-skill) · [Supported versions and release verification](#supported-versions-and-release-verification) · [Contributing and support](#contributing-and-support) · [Credits](#credits) · [License](#license)

### Key characteristics

Use approved evidence to identify gaps, assign follow-up work and compare releases.

| Area | Capabilities |
|---|---|
| [Token use](docs/context-budget.md) | Read only the procedure for the selected mode. Python processes evidence locally. Return short findings, control IDs and file references instead of repeating logs. Reuse verified results only when client, scope, environment, revision, policy and evidence match. Recheck expiry and authorization. The benchmark covers all 20 modes. |
| [Evidence precision](docs/precision.md) | Five confidence levels independent of severity. Inspect each weighted contribution, control and profile rates, and reopened false positives in precision.json. An owner decision requires matching evidence, criteria and revision. |
| [Score reliability](docs/scoring.md) | View weighted points with coverage, finding confidence, mandatory gaps and release advice. A score of 100/100 at 42% coverage with eight missing required checks stays INCOMPLETE and on HOLD. The CI gate remains separate. |
| [Control quality](docs/control-quality.md) | Each control identifies required evidence. Generate scoped verification, remediation and retest guidance. Group repeated findings by issue reference and decision. Distinguish PASS, FAIL, WARN, MANUAL, BLOCKED, SKIPPED and N/A. Share evidence across independent decisions, reject duplicate scoring and preserve IDs and baselines. Automated checks flag missing fields and invalid relationships. |
| [Versioned specifications](docs/specifications.md) | All 455 controls have individual, versioned specifications across 89 [P0 controls](docs/specifications.md#review-inventory), 49 [commerce](docs/specifications.md#commerce-review), 35 [PHP framework and WordPress](docs/specifications.md#framework-review), 32 [infrastructure controls](docs/specifications.md#infrastructure-review) and 250 [specialized controls](docs/specifications.md#specialized-review). Use `python mb-audit context QUICK --control APP.29 --context detailed` to inspect one control. |
| [Trust and privacy](docs/evidence-trust.md) | Flag possible instructions in logs, reports, comments and metadata. Mask known credential patterns, verify package integrity, keep client records separate and stay within the approved scope. Owners retain consequential decisions. Local approval claims are denied and external delivery is disabled. |
| [Technology coverage](references/catalog.md) | Magento 2, Adobe Commerce, Hyvä, WordPress, WooCommerce, PHP, Laravel, Symfony, Laminas, REST, GraphQL, webhooks, AI applications, MFA and passkeys. Infrastructure includes Linux, Docker, Kubernetes, Nginx, Apache, MySQL, MariaDB, Redis, OpenSearch, Elasticsearch, Cloudflare, OVH, GitHub Actions and GitLab CI/CD. For Mage-OS, confirm which Magento controls apply. There is no dedicated Mage-OS profile. |
| [Compliance and privacy](#compliance-mapping) | Map controls to selected requirements and show missing evidence. Review processing, retention and deletion records, sign-up age rules, marketing consent and unsubscribe handling. Separate privacy checks cover COPPA, CCPA/CPRA and Swiss FADP alongside GDPR. |
| [Evidence automation](#evidence-automation) | Import existing reports, preserve provenance, SHA-256 digests and history, and identify duplicates, conflicts and expired evidence. Reconcile dependencies and review CycloneDX or SPDX inventories, configuration drift and end-of-support dates. |
| [Risk and remediation](#risk-management) | Track a weighted 0–100 score alongside coverage and completeness. Prioritize by severity and business impact. Record critical assets, SLAs, overdue work, exceptions, accepted risks and remediation budgets. Compare progress and verify fixes. |
| [Reporting](#reports-and-ci) | Filter and search the offline dashboard, inspect history and compare reviews. Customize logos and colors for client, executive and technical reports. Formats across workflows include HTML, Markdown, PDF, DOCX, XLSX, CSV, JSON, SARIF and JUnit. Reports and the dashboard default to English with independent Serbian Latin options. |
| [Magento Professional](references/commerce.md) | Review extension passports, marketplace submissions, version compatibility, dependencies, checkout, payments, customer data, ACLs, CSP, APIs and configuration. Include Hyvä and Hyvä Checkout where applicable and assess release readiness. |
| [Automation and integrations](#integrations) | Use the `mb-audit` CLI, Python SDK v1, verified modular Engine and reviewed opt-in plugins. Review calendars, schedules, local notifications and trends. Prepare GitHub Issues, GitLab Issues, Jira, Slack and Teams drafts. Keep assessment, policy, CI and release recommendations separate. |
| [Portfolio management](#portfolio-reporting) | Compare projects and trends across releases, review shared infrastructure and VPS resources, and isolate each client export. Use incremental reviews and retests to track changes. |
| [Installation and reliability](#installation) | Use Codex or Claude Code on Windows, macOS or Linux. The portable package runs without Docker, a database or a web server. Check signed checksums, reproducible builds and SELF_TEST. Preserve backups for migration and rollback. Based on [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill) under MIT. |

### At a glance

| Measure | Value |
|---|---:|
| Security controls | **455** |
| Profiles and composite scopes | **96** (61 base + 15 commerce + 20 infrastructure) |
| Compliance frameworks and laws | **36** |
| Selected references | **238** |
| Links between references and controls | **546** |
| Review modes | **20** |
| Professional report types | **18** |
| Professional export languages | **13** |
| Automated tests | **1010** |
| Entry instructions in `SKILL.md` | **607 tokens** |
| Reduction in entry instructions since v3.0.0 | **63%** (1,644 → 607) |
| Reduction in instructions for four common workflows | **54–71%** |
| Supported operating systems | **3** |
| Required external services at runtime | **0** |
| License | **MIT** |

The [benchmark](docs/context-budget.md) measures instruction files with `o200k_base`. The 54–71% range covers QUICK, COMPLIANCE, RELEASE_REVIEW and CLIENT_REPORT compared with v3.0.5. Actual session usage also depends on the evidence, tool output and conversation.

### How to use it

After [installation](#installation), open Codex or Claude Code and request a mode, an approved scope and the output you need. Start with the bundled synthetic data. For example, try any of these prompts.

1. **Check installation** — “Run MB Security Audit Skill in SELF_TEST mode. Report the version, test count and any failures. Stop after the check.”
2. **Try a review** — “Use QUICK with the bundled `assets/plan.json` and `assets/input.json`. Record QA as the reviewer. Save the report in a new private directory and explain the expected BLOCK result.”
3. **Plan a Magento review** — “Prepare a plan for demo release r1 in staging using MAG, MEX and HYVA with `--guidance`. List the evidence I need for checkout and admin access. Leave unverified items open and do not run the store.”

For terminal commands, see [First review](#first-review) and [Usage](#usage).

### Choose a workflow

This repository contains **standalone Skill v3.2.0**. Once installed, it runs locally without Docker, a database or a web server. The first example uses bundled synthetic records. For your own project, prepare an approved scope, a release identifier and evidence for that release.

Use `--profiles BUILD API --guidance` for [20 production checks](docs/production.md) with one evidence row per control. Select individual checks such as `BUILD.01` or `API.02` to narrow the scope.

[Regression checks](docs/regression.md) cover 12 independently reviewed synthetic scenarios. SELF_TEST verifies that the named cases are still present. Maintainer CI runs nine targeted mutations separately.

[Verified incremental context](docs/cache.md) keeps changed controls, dependent results and open items visible. An optional current operator grant enables reuse. The synthetic 20-control example reduced the context from 1,096 to 380 tokens (65.3%). Actual savings vary.

Version 3.2.0 publishes [validation results, limitations and reproduction steps](docs/validation.md).

Version 3.1.11 expands [platform checks and performance measurement](docs/performance.md).

Version 3.1.10 adds [report redaction and client export checks](docs/redaction.md). Use `--redaction strict` for extra masking on private reports. Use `export --client Atlas` with a reviewed manifest for a single client. Keep full records and the audit trail private.

Try [guided workflows](docs/workflows.md). Try `python mb-audit guide "Review a Magento 2 extension"`. Confirm scope before preparing the plan. Use `checklist` for missing proof, `explain APP.29` for a decision and `resume` to compare verified reviews.

| I want to… | Start here |
|---|---|
| Check my installation | [Installation](#installation) and [SELF_TEST](#self-test) |
| Review an extension or application | [Profile selection](#profiles) and [working plan](#usage) |
| Identify what remains before publication | [Release review](#release-review) and conditions for manual approval |
| Review evidence across projects | [Portfolio reporting](#portfolio-reporting) for internal use and `CLIENT_REPORT` for one recipient |
| Run the CLI in a container | Engine and Docker support are in development |

Local checks run without Docker or an external Engine installation. See the [readiness and upgrade guide](docs/readiness.md).

After installation run these commands from the package root. Local CI checks installation integrity, rehearses upgrades and runs SELF_TEST. Assessment decisions remain independent.

~~~sh
python mb-audit version
python mb-audit doctor
python mb-audit engine-check
python mb-audit integrity
python mb-audit upgrade-check
python mb-audit ci
~~~

Skill v3.2.0 includes a [verified Engine bundle](docs/engine.md) from the 2.1.0 development snapshot. The engine-check command compares eight synthetic decision cases offline. Existing commands and all 455 controls remain available.

Use [evidence-review](references/evidence.md) to check a sealed import, inspect six quality factors, flag conflicts and expiry, and record independent decisions. Retention holds apply to all versions. Files stay in place.

Use [business-review](references/risk.md) to link findings to assets and vendors, explain residual risk, check owner decisions and estimate funding and workload gaps. The command writes a sealed report without changing the CI gate.

Use [privacy-review](references/privacy.md) to track processing activities, ROPA and DPIA evidence against the selected controls. The sealed report highlights expired reviews, missing evidence and unresolved high-risk processing.

Use [Magento Professional](references/commerce.md) to combine 15 commerce profiles, check an Extension Passport against an exact module ZIP and review approved Marketplace evidence separately from release readiness. M2-ALL reuses 177 distinct controls.

Use [Cloud & Infrastructure](references/infrastructure.md) to plan 20 infrastructure profiles with INFRA-ALL. Run infrastructure-review on approved local inventories to compare configuration, SPDX or CycloneDX, OpenVEX evidence, support deadlines and build provenance.

Use [Continuous Review](references/continuous-review.md) for a local calendar, opt-in checks of due evidence, missed reviews, expiry and remediation reminders, and trend windows. Export calendar.ics and carry forward the verified state to suppress duplicate alerts.

### First review

After [installation](#installation), run the commands from the repository root. Use fresh output paths each time. The sample uses `QA` as the reviewer. For a real review, identify the person starting the assessment.

~~~sh
python mb-audit self-test
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --out ../demo-v2
python mb-audit shared --reviewer QA --source assets/shared-vps.json --out ../vps-v2
~~~

The example intentionally returns `Assessment BLOCK Policy BLOCK`. The [CLI guide](docs/platform.md) covers nine presets and migration from v1.x. The [36 framework mappings](references/compliance.md) cover selected requirements.

**How to read the results**

1. SELF_TEST checks the package. Expect 1010 passing tests.
2. Open `../demo-v2/report.html`. Control `BACKUP.01` passed, `BACKUP.02` awaits manual review and `BACKUP.03` records a missed recovery drill. Two of three controls were evaluated. This explains the 66.67% coverage even though only one control passed.
3. Find the proposed fix in `../demo-v2/REMEDIATION-PLAN.md`. For the retest, obtain a new record of a successful restore.
4. Open `../vps-v2/shared.json` to see why the decision is `REVIEW`. Shop and News share a backup scope and report different PHP versions. Ask the administrator whether both choices are intentional.

### Policies and audit trail

`final.json` preserves the assessment result. Compare `assessment` with `policy_gate` in `policy.json`. Each evaluated rule shows the expected and observed values, the source of the rule and its outcome. A stricter policy can hold a release even when the underlying controls pass.

Settings apply in order from defaults through the [selected preset](policies/presets.json), company, project and environment. A later layer replaces only fields it specifies. The [production example](policies/example-commerce.json) illustrates the configuration. Adapt the identifiers and approve the thresholds before reviewing your own project.

Save the `TRAIL` value printed by `report` in a separate trusted record. Replace `SAVED_DIGEST` below with that value. The `shared` command prints a separate value for its own directory.

```sh
python mb-audit verify --folder ../demo-v2 --anchor SAVED_DIGEST --out ../demo-v2-trail.json
```

A `VERIFIED` result confirms that the files match the saved digest. Check reviewer identity and the accuracy of supplied evidence separately. Keep the exported trail outside the directory being verified.

### Features

- Review [sign-up, privacy and email](references/privacy.md) with PRIV and EMAIL. Set "sends_email": true in project metadata to include EMAIL automatically. These evidence checks do not certify legal compliance.
- [455 controls across 61 profiles](references/catalog.md) cover Magento 2, Hyvä, WordPress, WooCommerce, Laravel, PHP, commerce, CI and infrastructure.
- [Twenty modes](references/workflows.md) cover guidance, threat modeling, quick and full reviews, changes, PRs, incremental assessments, retests, compliance, reporting, release review, package testing, evidence import, dependency review, risk, remediation and SLA reviews.
- [Assessment rules](references/decisions.md) distinguish severity from confidence and track independent review.
- Compare with an approved baseline, track regressions and expiring exceptions and verify fixes.
- Generate local reports, coverage and CI decisions without executing the target application or transmitting data over the network.

Use [control guidance](docs/control-quality.md) with `plan --guidance` for the evidence, decision rules and retest steps of selected controls. One approved artifact can support multiple independent decisions.

[Evidence trust](docs/evidence-trust.md) covers owner decisions and independent authorization. Review `evidence-conflicts.json` when present. Local approval requests are always denied. The assessment and CI gate remain separate.

### Release review

RELEASE_REVIEW brings together evidence for controls, dependencies, code quality, tests, documentation, Marketplace, backup, rollback and deployment. Each area lists an owner, rationale and condition. Release approval always requires a person.

```sh
python scripts/plan.py --mode RELEASE_REVIEW --project demo --env staging --revision release-2 --scope "Release review" --profiles CI DEP BACKUP --required CI.06 --out ../release-plan
python scripts/report.py --plan assets/release-plan.json --input assets/release-input.json --out ../release-demo
```

The first command prepares a plan. The second independently runs a completed synthetic example. Controls pass (ALLOW), but missing rollback evidence yields HOLD. Inspect RELEASE-REVIEW.md and release-review.json. See [rules and exit codes](references/release-review.md) for manual approval.

### Portfolio reporting

[18 report types](references/portfolio.md) support 13 locales. Choose a complete client brand to replace the shared cover and document history. Use the keyboard to scroll wide HTML tables. Compare scores, environments, overdue work and shared risks offline. Use CLIENT_REPORT for a single recipient. Internal dashboard filters retain hidden data.

PDF, DOCX, XLSX, JUnit XML, HTML, Markdown, JSON, SARIF and CSV share the selected scope. The sample includes a Magento extension passport with a HOLD recommendation. Install dependencies and Arial and Times New Roman or DejaVu Sans and Serif.

~~~sh
python scripts/portfolio.py --mode PORTFOLIO_REVIEW --manifest assets/portfolio/manifest.json --out ../mb-portfolio
python scripts/portfolio.py --mode CLIENT_REPORT --client Atlas --manifest assets/portfolio/manifest.json --language sr-Latn --out ../mb-atlas
python scripts/portfolio.py --mode PORTFOLIO_REVIEW --client Atlas --type deadlines --manifest assets/portfolio/manifest.json --language en --out ../mb-deadlines
python scripts/portfolio.py --mode EXECUTIVE_REPORT --manifest assets/portfolio/manifest.json --language en --out ../mb-executive
~~~

### Risk management

Three modes share a [risk register](assets/risk/review.json) and existing evidence. They report a 0–100 score, business impact, deadlines, owners, approval history and security debt. See the [guide](references/risk.md) for weights, deadlines and offline CVSS, EPSS and CISA KEV imports.

```sh
python scripts/risk.py --mode RISK_ASSESSMENT --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-risk
python scripts/risk.py --mode REMEDIATION_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-fixes
python scripts/risk.py --mode SLA_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-sla
```

The synthetic example scores 62.5/100 at 66.67% coverage. The score is incomplete, one item is overdue and the CI gate remains BLOCK. Each command writes risk.json and a mode-specific Markdown report. A score cannot authorize a release.

### Evidence automation

EVIDENCE_IMPORT reads 20 existing report formats. DEPENDENCY_REVIEW compares the manifest, lockfile, SBOM, Dependency Graph, installed CI versions and Dependabot alerts for one revision. The [evidence guide](references/evidence.md) covers contracts, limitations and previous registries.

```sh
python scripts/evidence.py --plan assets/evidence/demo-plan.json --bundle assets/evidence/import.json --out ../mb-evidence
python scripts/evidence.py --plan assets/evidence/demo-plan.json --bundle assets/evidence/dependencies.json --out ../mb-dependencies
```

The first example imports two artifacts. The second reports STALE for a synthetic pip alert. Review registry.json and REVIEW.txt before transferring evidence. Neither mode runs scanners, changes CI decisions or closes alerts.

### Integrations

Eight adapters consolidate approved JSON excerpts from existing reviews. Follow the [contracts and examples](references/integrations.md) to prepare each source. Try these three synthetic reports.

```sh
python scripts/integrations.py --plan assets/integrations-plan.json --out ../mb-review assets/integrations/mage-review.json assets/integrations/mb-magento-marketplace-audit.json assets/integrations/php-testing.json
```

REVIEW.txt shows one disagreement about archive contents. The integrations.json file preserves all three references, versions, dates and limitations. Check them before transferring evidence to the main report. Import leaves the CI decision unchanged.

### Offline dashboard

Download the [interactive example](docs/examples/dashboard.html) and open it locally. One HTML file bundles both languages, both themes and all resources. The example opens in English and covers five synthetic releases. Select **Serbian** to switch languages and **English** to switch back.

| v2.0.2 · light theme | v2.0.2 · dark theme |
|---|---|
| [![English dashboard in light mode](docs/images/dashboard.png)](docs/examples/dashboard.html) | [![English dashboard in dark mode](docs/images/dashboard-dark.png)](docs/examples/dashboard.html) |

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-dashboard --organization "Atlas Group" --language en --theme light
```

Add a local PNG or JPEG with --logo. Include prior final.json reports with --history. Search and sort the register, review deadlines and accepted risks, export filtered CSV or choose Print / PDF. Draft changes last until reload or close. The [dashboard guide](references/dashboard.md) covers comparisons, accessibility, privacy and both exports.

### Compliance mapping

The catalog maps **36 frameworks and laws** to security controls through **238 selected references and 546 links**. Use the IDs below with `--standard`. See the [mapping guide](references/compliance.md) for exact editions and scope limits.

The [mapping review](references/compliance.md#mapping-trace) links 313 of 455 local controls. Nine selected references have no mapping. Of the 546 links, 12 provide context only. See `COMPLIANCE.md` for gaps and `compliance.json` for control versions, rationale, proof requirements and changes since the baseline. CI success does not establish compliance.

| Area | Sources and CLI IDs |
|---|---|
| Applications and software assurance | OWASP ASVS `ASVS`, OWASP Top 10 `TOP10`, OWASP API Security Top 10 `API10`, MITRE CWE `CWE`, OWASP SAMM `SAMM`, OWASP MASVS `MASVS`, OWASP Top 10 for LLM Applications `LLM10` |
| Development and supply chain | NIST SP 800-218 `SSDF`, `SLSA`, OpenSSF Scorecard `SCORECARD`, EU Cyber Resilience Act `CRA` |
| Infrastructure and cloud | CIS Docker Benchmark `CIS`, CIS Critical Security Controls `CISCONTROLS`, CSA Cloud Controls Matrix `CSACCM`, ISO/IEC 27017 `ISO27017`, ISO/IEC 27018 `ISO27018` |
| Security and resilience | ISO/IEC 27001 Annex A `ISO27001`, ISO/IEC 27002 `ISO27002`, ISO 22301 `ISO22301`, ISO/IEC 27005 `ISO27005`, ISO/IEC 27035-1 `ISO27035`, NIST CSF `NIST`, NIST SP 800-53 `SP80053`, NIST SP 800-171 `SP800171` |
| Privacy | `GDPR`, ISO/IEC 27701 `ISO27701`, NIST Privacy Framework `NISTPF`, Serbian Law on Personal Data Protection `ZZPL` |
| AI governance | ISO/IEC 42001 `ISO42001`, ISO/IEC 23894 `ISO23894`, NIST AI RMF `AIRMF`, EU AI Act `AIACT` |
| Payments, assurance and regulation | PCI DSS `PCI`, AICPA Trust Services Criteria `SOC2`, EU Directive 2022/2555 `NIS2`, EU Regulation 2022/2554 `DORA` |

[Scope and instructions](references/compliance.md) · [Crosswalk](standards/crosswalk.json) · [Report schema](schemas/compliance.schema.json)

```sh
python scripts/plan.py --project demo --env staging --revision v3 --scope "Access and recovery" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard ALL --out ../mb-compliance
```

Select `ALL` or a subset such as `--standard GDPR,NIST`. Complete the register before reporting. `COMPLIANCE.md` and `compliance.json` show evidence, deviations and missing items. OWASP Top 10 and API Security Top 10 include all ten categories. Other sources have selective coverage. A CI decision cannot establish compliance or certification.

### Profiles

| Area | Example codes |
|---|---|
| Commerce and integrations | MARKET · ERP · SAAS · PAY · ADOBE · HYVAC |
| Frameworks and APIs | SYMFONY · LAMINAS · REST · GQL |
| Infrastructure and applications | EMAIL · S3 · CPANEL · SUPPLY · AI |
| Magento and WordPress | MEX · MAG · HYVA · WPL · WP · WOO |
| VPS and web servers | OVH · FPM · NGPOL · HTTPD · EDGE |
| Databases, cache and search | MYSQL · MARIA · KV · OSIDX · ELASTIC |
| Delivery and identity | GHA · GLCI · OIDC · MFA · HOOK |
| Privacy and recovery | PRIV · RET · BACKUP · DR |

Select individual profiles with --profiles. For a project review see the [platform map](references/catalog.md#metadata-selection) and [combined example](assets/commerce.json). The following commands only create working plans.

```sh
python scripts/plan.py --project integration --env staging --revision v3 --scope "ERP and REST" --profiles ERP REST --required ERP.01 --out ../erp-review
python scripts/plan.py --project store --env staging --revision v3 --scope "Adobe Commerce" --metadata assets/commerce.json --out ../store-review
```

### Self-test

After installing dependencies, run `python scripts/self_test.py` or invoke `$mb-security-audit SELF_TEST`. The check uses internal profiles, schemas, documentation and synthetic data. A pass confirms package operation in the current environment.

For automatic profile selection and a 90-day evidence limit, run the following command.

```sh
python scripts/plan.py --project shop --env staging --revision v2 --scope "Magento module and theme" --metadata assets/metadata.json --max-age-days 90 --out ../mb-v2
```

Approve the scope before assessment. Enter observed_on for time-limited evidence. For revision matching, add --expected-commit with the full Git identifier and record deployed_commit from approved evidence. See the [1.1 contract](references/upgrade.md) for resumption and migration.

### Comparison

| Topic | [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill#readme) | MB Security Audit Skill |
|---|---|---|
| Inputs | Source code, changes and threat model | Approved plan, redacted evidence and previous results |
| Organization | Repository units and changes | Platform, component and business control profiles |
| Continuity | Earlier findings and change reviews | Baseline versions, severity history, evidence deadlines and verified fixes |
| Results | Findings and review limitations | Control register, coverage, remediation plan and ALLOW, REVIEW or BLOCK |

Use MB to document which conditions a specific release meets based on existing evidence. Baseline formats are not directly interchangeable between projects.

### Technology

Python, jsonschema, PySide6 Essentials (Qt), python-docx, XlsxWriter, JSON Schema, Markdown, HTML, JSON and SARIF 2.1.0. The [GitHub Actions example](ci/github-actions.yml) requires a separately prepared private runner.

### Requirements

| Purpose | Requirement |
|---|---|
| Manual review | [SKILL.md](SKILL.md), selected profiles and [templates](templates/REPORT.md) |
| Automated reports | Python 3.11–3.14 and [dependencies](requirements.txt). Locally tested on Windows with Python 3.13 |
| Download | [ZIP archive](https://github.com/marvikonvic/MB-Security-Audit-Skill/archive/refs/heads/main.zip) or Git for cloning |
| Integration | An environment that reads SKILL.md or direct Python execution |

Profiles describe criteria. A platform version assessment requires evidence for that version. The example requires no PHP, database or production access.

### Installation

[Security and input trust](docs/hardening.md) covers private exports, installation checks and externally pinned input digests. Optional `--offline-strict` for assessments requires a verified Linux environment with kernel isolation and signed proof. Ordinary offline use remains available on all three platforms.

Choose an assistant or install manually. For terminal-only use, follow the manual steps. Install the entire package, including scripts, profiles and schemas. The `mb-security-audit` directory should contain `SKILL.md` directly.

#### Codex

Paste this request into a local session with filesystem and terminal access.

> Install MB Security Audit Skill from https://github.com/marvikonvic/MB-Security-Audit-Skill in `~/.agents/skills/mb-security-audit/`. Use the entire main branch. Preserve any existing installation and avoid duplicate copies. Create a dedicated Python environment, install the pinned dependencies in requirements.txt with hash verification, then run `python -m pip check` and `python scripts/self_test.py`. Report the installation path, version and result.

In a new session, run `$mb-security-audit SELF_TEST`. [Codex skills guide](https://developers.openai.com/codex/skills/)

#### Claude Code

Start Claude Code in your terminal and paste this request.

> Install MB Security Audit Skill from https://github.com/marvikonvic/MB-Security-Audit-Skill in `~/.claude/skills/mb-security-audit/` for all my projects. Use the entire main branch and preserve any existing installation. Create a dedicated Python environment, install the pinned dependencies in requirements.txt with hash verification, then run `python -m pip check` and `python scripts/self_test.py`. Report the installation path, version and result.

In a new session, run `/mb-security-audit SELF_TEST`. [Claude Code skills guide](https://code.claude.com/docs/en/skills)

For a single project, use `.agents/skills/mb-security-audit/` for Codex or `.claude/skills/mb-security-audit/` for Claude Code under the project root. The `~` symbol denotes your home directory.

#### Manual installation

Extract the ZIP, rename the directory containing `SKILL.md` to `mb-security-audit` and skip the first line below. If using Git, run all three commands from the parent directory.

```sh
git clone https://github.com/marvikonvic/MB-Security-Audit-Skill.git mb-security-audit
cd mb-security-audit
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in PowerShell or `. .venv/bin/activate` on Linux and macOS. Run the following commands from the repository root.

```sh
python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
python -m pip check
python scripts/self_test.py
```

### Usage

**Output language.** Reports and the dashboard start in English. Use `--language sr-Latn` for Serbian Latin reports and `--dashboard-language sr-Latn` for the assessment dashboard. The conversation follows your language. Original evidence remains unchanged. [Options and migration](docs/languages.md).

**Local drafts only.** Review a summary with `--preview` or create a private draft and audit trail with `--out`. GitHub, GitLab, Jira, Slack and Teams formats are supported. The deprecated `send` command refuses delivery even with a matching digest. [Migrate existing automation](docs/draft-only.md).

```sh
python mb-audit draft --provider github --reviewer QA --source assets/portfolio/Atlas/sample-1.json --preview
python mb-audit draft --provider github --reviewer QA --source assets/portfolio/Atlas/sample-1.json --out ../private-draft
```

Start with the [20-mode routing table](references/routes.md#modes). Open the procedure for your task and keep detailed evidence in private artifacts. For package checks, run only SELF_TEST. The [context benchmark](docs/context-budget.md) measures instruction text separately from actual session use.

Run `python mb-audit context QUICK` to select instructions. Choose `--context minimal`, `standard` or `detailed` on assessments. Keep the TRAIL anchor independently and use `python mb-audit summary --folder RUN --anchor ANCHOR` for a verified overview. [Filter findings, changes and exceptions](docs/context-budget.md#private-results) without losing overall blockers.

The [Python SDK v1 and portable installer](docs/sdk.md) work with the same verified ZIP on Windows, macOS and Linux. Run `python mb-audit sdk-info` to list reviewed plugins. Add `--plugin status-summary` to a report command for local status counts. Plugins are opt-in and cannot change assessment or policy decisions.

Start with the synthetic example in a new directory. Expect **PARTIAL BLOCK** with two of three controls evaluated. A required recovery drill was intentionally missed in this scenario.

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-demo
```

For a real review create a plan, approve scope and complete the private input.json following the [reporting guide](references/reporting.md). The initial state is INTERRUPTED. Set stop to NONE only after completing the review. Choose a new output path for each run. Complete the register between the two commands.

```sh
python scripts/plan.py --project store --env staging --revision v1.2 --scope "Magento module" --profiles MEX APP DEP SEC CI --required CI.06 --out ../mb-plan
python scripts/report.py --plan ../mb-plan/plan.json --input ../mb-plan/input.json --out ../mb-result
```

Example request in a session with the skill installed

> $mb-security-audit FULL — Review the supplied evidence for a Magento extension. Highlight the three most important decisions and controls missing confirmation.

### Reports and CI

When enabled, [GitHub CI](.github/workflows/ci.yml) checks the package on PRs targeting main and updates to main. It runs SELF_TEST and checks synthetic outputs on Linux, Windows and macOS. All three systems test the source and installed ZIP on Python 3.11–3.14. Chrome checks interactions, offline use, CSV, PDF and selected WCAG 2.1 A/AA criteria. CI verifies SHA-256 before installing pinned packages and applies a seven-day publication threshold to application dependencies. The report.py script evaluates supplied evidence independently.

Open `report.html` or `FINAL-REPORT.md`. The complete register is in `final.json`. Retain a previous `baseline.json` as a baseline only after owner approval. For comparison supply base_ref in the plan and the matching path with `--baseline`. Coverage measures completed work. It is not a security score.

| Ordinary --ci result | Interpretation |
|---|---|
| 0 ALLOW | Policy permits passage for the given scope |
| 1 BLOCK | A mandatory criterion blocks passage |
| 2 REVIEW | A reviewer must decide |
| Error without decision | Processing failed. Check arguments, schemas and output directory |

Without --ci a successful write returns 0 even for BLOCK.

### Sample reports

Both interactive reports were generated with v2.0.2. Each shows three synthetic controls. Download the HTML and open it locally to review evidence, filter results or change languages.

| Magento 2 · REVIEW | Laravel · ALLOW |
|---|---|
| [![Magento with two controls evaluated](docs/images/magento.png)](docs/examples/magento.html) | [![Laravel with all three controls confirmed](docs/images/laravel.png)](docs/examples/laravel.html) |
| [Markdown](docs/examples/magento.md) · [HTML](docs/examples/magento.html) | [Markdown](docs/examples/laravel.md) · [HTML](docs/examples/laravel.html) |
| PHP 8.4 compatibility needs confirmation. | Evidence covers all three controls. |

### Upgrading

1. Store the prior installation, approved baseline and private work files separately.
2. Download the [v3.2.0 package](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.2.0), verify SHA-256 and extract into a new directory. Install dependencies and run SELF_TEST from the root.
3. Use a v1 or v2 baseline and matching base_ref. Check [migration](references/upgrade.md) before approving a catalog 1.2 snapshot.
4. Replace the installation only after verification. Restore the saved copy with its original baseline for rollback. Version 1.4 retained previous baseline and plan formats.

### FAQ

**Why does the test pass when the demo reports BLOCK?** The example deliberately omits a mandatory recovery drill. CI verifies that the result remains BLOCK.

**How do I fix a report write error?** Choose a new --out path. Previous reports remain intact.

**What if jsonschema is missing?** Use the same virtual environment for installation and execution. Run `python -m pip install -r requirements.txt` and `python -m pip check`.

**What if evidence has expired?** Supply current evidence or record MANUAL with a reason. Keep the approved age threshold.

**Does automatic redaction cover everything?** It recognizes limited patterns. Review inputs and every output before sharing.

### Privacy

Keep redacted records in private directories outside Git. Exclude real secrets, personal data and complete logs. The program cannot confirm authenticity. See [security rules](SECURITY.md) for boundaries and confidential reporting.

### Development

[Specification](PROJECT_SPECIFICATION.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

### Why use this Skill?

Teams can review approved evidence locally and repeat a release decision with the same controls. The [security model](SECURITY.md) assumes trusted policies and redacted inputs. The Skill does not test a live application, certify compliance or approve a deployment. See [limits](DISCLAIMER.md) and [offline privacy](PRIVACY.md).

### Supported versions and release verification

Use the latest supported 3.1.x patch. Download the ZIP and signed checksums from the [release](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.2.0). [Verify the signing key and signature](docs/distribution.md) first. Compare the entire ZIP digest with SHA256SUMS before extraction.

- Windows PowerShell — `Get-FileHash .\mb-security-audit-3.2.0.zip -Algorithm SHA256`
- macOS — `shasum -a 256 mb-security-audit-3.2.0.zip`
- Linux — `sha256sum mb-security-audit-3.2.0.zip`

### Contributing and support

Read the [contribution guide](CONTRIBUTING.md), [conduct policy](CODE_OF_CONDUCT.md), [support guide](SUPPORT.md) and [maintainer list](MAINTAINERS.md). Use synthetic records in issues. Consult [third-party notices](THIRD_PARTY_NOTICES.md) before redistribution.

### Credits

MB Security Audit Skill is based on [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare provided the methodology for threat modeling, separate change reviews, coverage tracking and independent verification. MB supplies its own profiles, decision rules and local report generator.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Original license in this repository](licenses/Cloudflare-MIT.txt) · [License source](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Other sources](references/sources.md)

### License

MB Security Audit Skill is distributed under the [MIT License](LICENSE). When redistributing the software, retain the copyright and permission notices, including the [original Cloudflare MIT notice](licenses/Cloudflare-MIT.txt). Dependencies and third-party materials retain their own terms.
