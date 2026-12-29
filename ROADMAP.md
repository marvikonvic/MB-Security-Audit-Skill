# MB Security Audit Skill roadmap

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
