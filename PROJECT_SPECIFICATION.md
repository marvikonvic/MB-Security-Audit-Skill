# Project specification

The goal is a repeatable assessment of approved evidence. Inputs include an independently approved plan, an evidence register, an optional baseline and owner decisions. Project, environment, revision and stable control ID identify each assessment. The owner remains responsible for sources and access permissions.

## Platform 2.0

Use the [module contracts and CLI](docs/platform.md) for independent policy gates, immutable run directories and explicit external handoffs. Keep the reviewer, artifact digests and effective policy with the audit record. New modules preserve legacy control identifiers and do not grant approvals.

## Professional reporting

[Portfolio reporting](references/portfolio.md) accepts approved snapshots under a separate [manifest contract](schemas/portfolio.schema.json). Select the recipient and project the audience fields before rendering any format. No report may alter the gate, grant approval or transmit evidence.

## Contract

- The [plan schema](schemas/plan.schema.json) defines scope. Every control has exactly one row in the [register](schemas/input.schema.json).
- Execution status and CI decisions are independent. An incomplete required step prevents a pass. Absence from a new scope does not prove a fix.
- The [baseline](schemas/baseline.schema.json) contains open and verified closed records. Never promote it automatically.
- Write a private output package to a new directory. Follow the [reporting rules](references/reporting.md) when interpreting it.
- Work locally. Dependency installation and Git transport are separate operations.

[Import](references/integrations.md) groups evidence by control and subject within one plan. Review the output separately.

[RELEASE_REVIEW](references/release-review.md) adds a recommendation while preserving the control decision. It cannot approve or publish a release.

[Evidence Automation](references/evidence.md) consumes approved files without invoking their producers. Evidence IDs span revisions within the same context. Dependency reconciliation requires an exact commit per source. Neither operation changes policy outcomes, baselines or alerts.

[Risk management](references/risk.md) adds advisory scoring, workflow, SLA and debt reports to a fresh evaluation. External signals and workflow decisions cannot change the gate, promote baselines or authorize a release.

## Acceptance

Tests must pass, synthetic examples must be valid, the previous baseline must remain intact and exit codes must be verified. Include before-and-after decision examples for each policy change.

## Standalone Skill 2.1.0

The [local readiness commands](docs/readiness.md) validate installation integrity, locked dependencies, the local interpreter and reversible record upgrades. The embedded runtime retains catalog 2.0 and the supported legacy contracts. Check results are independent of project decisions.

## Verified bundling in 2.2.0

Follow the [Engine verification procedure](docs/engine.md). Verify the source pair, module pin and recorded decisions before accepting a new bundle. The release inventory uses format 2 with separate runtime and Engine digests.

## Evidence review in 2.3.0

Use [evidence-review](references/evidence.md) with a trusted import anchor and explicit review date. Report all six factors, conflicts, expiry, independent decisions and holds. Preserve sealed imports and prior reviews. Never infer a release approval or delete evidence from a retention recommendation.

## Business review in 2.4.0

Use [business-review](references/risk.md) to rank residual exposure across assets and vendors. Explain score factors, owner exceptions, cost and hours. Keep owner approval, spending authorization and CI decisions separate.

## Compliance and privacy in 2.5.0

Preserve the [crosswalk edition](references/compliance.md) and gaps. Use [privacy-review](references/privacy.md) with pseudonymous processing, ROPA and DPIA references for a scoped compliance plan. Report unresolved records and owner decisions separately. Never infer legal compliance or certification.

## Magento Professional in 2.6.0

For Magento commerce scopes, Extension Passports and Marketplace reviews follow the [commerce guide](references/commerce.md). Use M2-ALL or individual profiles, preserve evidence links and report compatibility, gate, release and Marketplace decisions separately. Require explicit exchange approval. Never install, run or submit an extension during this offline review.

## Cloud and infrastructure in 2.7.0

For INFRA-ALL, individual infrastructure profiles and infrastructure-review follow the [offline guide](references/infrastructure.md). Require an independently pinned approval. Report configuration drift, inventory gaps, SBOM discrepancies, lifecycle, VEX and provenance separately. Never contact providers or infer deployment approval.

## Continuous Review in 2.8.0

Use the [continuous review guide](references/continuous-review.md) for local calendars, reminders and trend windows. Preview by default. Require an enabled schedule and --run-due for execution. Verify the previous anchor before resuming. Keep scheduler results separate from assessment gates. Do not install jobs or send notifications externally.

## Advanced reporting in 2.9.0

Use the [report guide](references/portfolio.md) to select one of 18 audiences and 13 active locales. Use CLIENT_REPORT with an explicit client for external review. Keep specialist views internal. Check client branding, approved inputs and every output before sharing. Treat empty sections as an absence of matching records. Preserve original assessment decisions and machine identifiers.

## Stable SDK and portable installation in 3.0.0

Use the [SDK v1 guide](docs/sdk.md) for local integrations and verified installation. Check sdk-info and use only explicitly selected, reviewed aggregate plugins. Protect the full assessment and its original evidence. Keep plugin summaries separate from gate decisions. Retain the previous installation until the replacement passes offline CI.

## Task routing and context use

Keep the [mode and command tables](references/routes.md#modes) aligned with the CLI, plan schema and workflow guide. The entry document owns the mandatory safety rules. Load the smallest relevant procedure and approved evidence for each task. Keep full assessment artifacts available for independent review. See the [measurement protocol](docs/context-budget.md).

## External delivery in v3.0.2

Provider integrations support preview and local export only. Remove delivery credentials and migrate existing automation using the [draft-only guide](docs/draft-only.md). The deprecated send command fails closed. A digest cannot authenticate an approver.

## Language settings in 3.1.10

English is the default. Review the [language settings and migration guide](docs/languages.md) for independent dashboard preferences, CLI precedence and Serbian Latin. Preserve historical snapshots and original evidence.
