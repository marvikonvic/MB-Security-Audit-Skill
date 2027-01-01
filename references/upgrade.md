# Upgrading to 3.1.11

New managed compliance plans use mapping version 3.1.11. Keep previous artifacts and create a fresh plan in a new directory. Old baselines without a mapping snapshot cannot prove earlier coverage. See [mapping history](../references/compliance.md#mapping-trace).

## Changes in 3.1.4

Edition 1.1.0 replaces 249 provisional P4 entries. MFA.01 is unchanged. Preserve historical artifacts, regenerate affected plans in new directories and reassess changed criteria before reusing decisions. See [specialized review](../docs/specifications.md#specialized-review).

## Changes in 3.1.3

The 32 LINUX, DOCKER, DB, WEB and BACKUP controls now use edition 1.1.0. Retain previous plans and baselines. Generate fresh affected plans and reassess decisions under the [infrastructure criteria](../docs/specifications.md#infrastructure-review), including those selected through composite profiles.

## Changes in 3.1.2

All WP, WPL, WOO, LAR and SYMFONY controls now use edition 1.1.0. Keep earlier records, regenerate affected plans in separate folders and reassess decisions against the [deployment evidence requirements](../docs/specifications.md#framework-review).

## Changes in 3.1.1

All MAG, MEX, HYVA, MARKET and EC controls have new criteria. Preserve existing results and regenerate affected plans in new folders. Recheck any exemptions against the new edition and [separate commerce scopes](../docs/specifications.md#commerce-review).

Review [confidence and exception compatibility](../docs/precision.md). Keep historical snapshots. Reconfirm legacy false positives before applying exemptions.

Read the [trust boundaries](../docs/evidence-trust.md). SDK callers must tolerate optional conflict and denial fields. Existing artifacts remain unchanged.

For new assessments use the [control review guide](../docs/control-quality.md). Profile tables now require a third evidence column. Existing plans and saved reports need no edits.

Follow the [readiness checklist](../docs/readiness.md). Install the new package separately with pinned dependencies. Preserve the old runtime. Follow the [migration and rollback procedure](../docs/platform.md). Existing Python entry points remain available. Revalidate approved presets and keep the independent digest before using new policy outputs.

## Upgrading to 1.9.0

Keep the previous installation, private results and baselines. Install the updated requirements in a fresh environment, check [PDF fonts](portfolio.md) and run SELF_TEST. Existing assessments remain unchanged. Create a separate approved manifest for multi-project reporting. Earlier versions cannot render this manifest.

## Upgrading to 1.8.0

Keep the old installation and approved baselines. Run SELF_TEST in the new installation. Existing plans, assessment inputs, exceptions and evidence registries require no conversion. The [risk sidecar](risk.md) is optional. Keep prior risk.json files, event histories and approval evidence private. Earlier versions do not read them.

## Upgrading to 1.7.0

Keep the previous installation and approved private records. Install separately and run SELF_TEST. Existing plans, baselines and prepared integration excerpts need no migration. [Evidence Automation](evidence.md) uses a separate contract 1 bundle and a private registry. Older versions cannot import that registry. Keep prior registries to retain history. Expanded redaction may change text in regenerated reports.

## Upgrading to 1.6.0

Earlier plans and baselines remain readable. Generate a new plan for [release review](release-review.md). Older versions reject this mode. Keep your previous installation and run SELF_TEST.

## Upgrading to 1.5.0

[Integrations](integrations.md) are optional. Plans, input.json, baselines and the dashboard remain compatible with 1.4.0. Keep the previous installation, install separately and run SELF_TEST.

## Upgrading to 1.4.0

Keep local reports and the previous installation. New plans and baselines include optional [criterion versions](../docs/specifications.md). Retain historical records without rewriting them. Existing HTML files remain intact. For the [new dashboard](dashboard.md), generate a report in a separate directory using approved data. Run SELF_TEST from the installed root.

## Upgrading to 1.3.0

Control catalog 1.2 retains 305 IDs in 41 profiles. The [crosswalk](compliance.md) has its own version, 1.3.0. Older manually tagged plans remain readable. Create a new plan for a matrix and approve any evidence transfer. Earlier versions cannot load plans with mapping_version. Keep the old plan and installation for rollback. SELF_TEST includes 110 tests.

## Upgrading to 1.2.0

New plans and snapshots use catalog 1.2. All 200 earlier IDs and existing platform scopes are preserved. Select [new profiles](catalog.md#metadata-selection) for 105 additional controls and approve the expanded scope.

- Loading a v1 baseline or a v2 baseline with catalog 1.1 carries open and closed records into a v2 snapshot with catalog 1.2. Preserve the original for rollback.
- Resume an interrupted 1.1 assessment with its unchanged plan and corresponding final.json. Resuming preserves the plan version. Prepare a new plan for expanded scope.
- Run python scripts/self_test.py. Expect 41 profiles, 305 controls and at least 79 tests.

## Options introduced in 1.1.0

All new options are voluntary. Earlier rules still apply to plans without them. Never store real secrets in the register. Catalog 1.1 retains 1.0 IDs.

## Plan and evidence

Use --metadata with a JSON object like the [example](../assets/metadata.json) as an alternative to --profiles. Platforms include php, magento2, magento2-extension, wordpress, wordpress-plugin, woocommerce and laravel. List explicit profile codes in services. Setting deployed adds WEB. Selection uses supplied metadata only. Approve the plan independently.

--max-age-days sets max_age_days for all IDs. Owners may adjust individual limits before approval. For PASS, FAIL and WARN under this policy provide observed_on in YYYY-MM-DD format. The threshold is inclusive. Processing date also counts, so later recalculation may reject old evidence. Keep original historical results. Future dates and expired evidence stop assessment. Use MANUAL with a reason when confirmation is missing.

--expected-commit sets expected_commit in the plan. Add deployed_commit from approved records to the register. Full 40- or 64-character hexadecimal identifiers must match or processing stops. Owners verify authenticity and linkage to the actual deployment.

## Grouping and storage

Use a shared issue_ref for rows with the same cause. For matching decisions and statuses, findings.json retains the most severe finding and a controls array. All row details remain in final.json. Coverage, trends and decisions still count individual controls.

Loading a v1 baseline creates a v2 copy with initial history and preserves the original file. Version 2 records the catalog and per-record history. Older installations cannot read the new format. Check compatibility before approving a new baseline.

Before export, recognized email, authorization, cookie, named password and selected token patterns are masked. Redaction may miss sensitive data. Keep inputs, plans and work directories private and redacted from the outset.

## Resuming

Save the report with stop set to INTERRUPTED. Use the previously approved plan from the same catalog version and a verified private copy of final.json.

```sh
python scripts/resume.py --plan ../mb-plan/plan.json --report ../mb-result/final.json --out ../mb-continued
```

Compare pending.json, continue in the new input.json and supply valid baseline and exception records again during assessment. Keep policy and plan versions unchanged. The script checks plan and catalog equality. File authenticity requires separate verification. Finish data entry before setting stop to NONE.

See the [SDK and portable installation guide](../docs/sdk.md) for verification, supported systems and rollback.

## External delivery in v3.0.2

Provider integrations support preview and local export only. Remove delivery credentials and migrate existing automation using the [draft-only guide](../docs/draft-only.md). The deprecated send command fails closed. A digest cannot authenticate an approver.

## Language settings in 3.0.3

English is the default. Review the [language settings and migration guide](../docs/languages.md) for independent dashboard preferences, CLI precedence and Serbian Latin. Preserve historical snapshots and original evidence.

## Score reliability

See [score interpretation](../docs/scoring.md) for mandatory gaps, confidence, coverage and release holds. Review original snapshots separately from regenerated reports.
