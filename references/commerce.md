# Magento Professional

## Plan a commerce review

The 15 commerce profiles combine existing controls. Select one or more names with --profiles, alongside base profiles if needed. M2-ALL selects the 15 profiles together. The planner emits one evidence row per control ID in first-seen order and retains the individual scopes and evidence prompts in commerce-scope.json. Confirm applicability separately for each deployment, including account type, stores, scheduled tasks, hosting and optional services. A shared control still needs evidence for every applicable store or integration.

```sh
python mb-audit plan --reviewer QA --project demo --env staging --revision release-2 --scope commerce --profiles M2-CHECKOUT M2-PAYMENTS M2-HYVAC --out ../checkout
python mb-audit plan --reviewer QA --project demo --env staging --revision release-2 --scope commerce --profiles M2-ALL --out ../commerce
```

| Profile | Area | Existing profiles or IDs | Evidence to request |
|---|---|---|---|
| M2-ADMIN | Administration | MAG.03 MAG.04 MAG.07 MAG.08 MEX.03 MEX.04 MFA | Admin role matrix and enrollment record |
| M2-CUSTOMERS | Customer accounts | AUTH MEX.05 MEX.07 APP.21 EC.09 PRIV.04 | Account ownership and customer section isolation tests |
| M2-CHECKOUT | Order placement | EC MAG.05 MEX.04 APP.24 | Order retries, totals, inventory and CSP test results |
| M2-PAYMENTS | Payment operations | PAY EC.05 EC.06 EC.07 EC.08 EC.12 HOOK | Sandbox payment, webhook and refund reconciliation |
| M2-API | REST and GraphQL | REST GQL MEX.01 MEX.05 AUTH.06 | Role and store scoped API test matrix |
| M2-STORES | Website and store views | MAG.06 MEX.06 MEX.07 EC.06 APP.21 SEARCH.02 VCL.03 | Two-store configuration, currency and cache isolation results |
| M2-B2B | Adobe Commerce B2B | ADOBE EC.10 MEX.03 MEX.05 | Company boundary, credit and purchase approvals |
| M2-TRANSFER | Import and export | MEX.08 APP.06 APP.08 APP.26 PRIV.03 RET | Operator permissions and export disposal records |
| M2-JOBS | Cron and consumers | QUEUE AMQP APP.24 APP.25 CPANEL.05 | Schedule, worker identity and retry records |
| M2-ERP | ERP integration | ERP HOOK EC.10 MEX.08 | Field ownership, warehouse reconciliation and retry evidence |
| M2-HYVA | Hyvä Themes | HYVA MEX.02 MEX.07 MAG.05 | Theme compatibility and private section tests |
| M2-HYVAC | Hyvä Checkout | HYVAC HYVA.04 MAG.05 EC.01 EC.05 EC.06 EC.07 | Checkout compatibility and payment flow tests |
| M2-MARKET | Marketplace submission | MEX MARKET | Exact submission digest, listing and license review |
| M2-PRIVACY | Privacy and retention | PRIV RET EMAIL MEX.07 MEX.08 | Redacted processing, retention and messaging decisions |
| M2-CONTINUITY | Business continuity | BACKUP DR CI.10 MAG.02 | Restore rehearsal and release rollback evidence |

The [profile register](../standards/commerce.json) selects 177 distinct controls from the 455-control catalog. It does not add new IDs or modify previous results. A shared artifact may support multiple checks. Keep the outcome of each test separate.

## Reproduce the offline example

Use fresh directories. The generator creates a non-installable synthetic ZIP, a passport, a sample Marketplace summary, a simulated approval and independent release inputs. Never use demo evidence for a real submission.

```sh
python scripts/commerce_demo.py --out ../extension
python mb-audit extension-passport --reviewer QA --archive ../extension/module.zip --passport ../extension/passport.json --out ../passport
python mb-audit marketplace-review --reviewer QA --archive ../extension/module.zip --passport ../extension/passport.json --summary ../extension/summary.json --exchange ../extension/exchange.json --plan ../extension/plan.json --input ../extension/input.json --out ../market
python mb-audit verify --folder ../market --anchor SAVED_DIGEST
```

Replace SAVED_DIGEST with the TRAIL digest printed by marketplace-review. Retain both anchors independently. The sample yields TESTED and READY_FOR_MANUAL_APPROVAL. Inspect JSON decisions even on exit 0. Rejected inputs return 3.

## Extension Passport

Use the [passport schema](../schemas/passport.schema.json) with the exact ZIP SHA-256, full lowercase Git commit, project, environment, revision, Magento module name, Composer package and version. Supply a regular local ZIP up to 64 MiB with composer.json and etc/module.xml at the root. Use a single magento2-module package. Each metadata file must be UTF-8, stored or deflated and at most 256 KiB. The reader inspects metadata without extraction, installation or executing the package. It does not review the contents of every member.

Create a distinct target ID per edition, Magento version, PHP version, theme and checkout combination. Use explicit versioned labels for the theme and checkout. Run once with an empty tests array to obtain each target binding from extension-passport.json. Copy that binding into each recorded test. A changed target, commit or package requires fresh results. Each target requires composer, install, upgrade, functional and uninstall outcomes. Report actual dependency resolution and environment tests from an authorized environment. The Skill checks these records offline and does not resolve Composer constraints or run Magento.

Use the SHA-256 of each retained test report as evidence. A digest shared by multiple tests appears once with all target and check links. Review the actual report separately. A failure blocks compatibility. Missing checks and REVIEW results place it on hold. TESTED refers only to the recorded matrix.

## Approved Marketplace exchange

Use a trusted [exchange record](../schemas/marketplace-exchange.schema.json) from a separate approver. Verify the approver identity and ticket externally. The command checks the declared approval, dates in UTC, different reviewer alias, scope, commit, ZIP and exact passport and summary bytes. The expiry day is excluded. Hash the original files before transfer. Store approved review evidence for technical quality, marketing, documentation, licensing and assets by digest. Review all tool output, including warnings with a zero exit code. This is a local MB workflow. Check Adobe's [technical](https://developer.adobe.com/commerce/marketplace/guides/sellers/technical-review-guidelines) and [marketing](https://developer.adobe.com/commerce/marketplace/guides/sellers/marketing-review-guidelines) guidance for the actual submission.

Use an approved summary.json from the MB Magento Marketplace audit workflow. The required fields are module, version, commit, codes, marketplace and assets. Supply the Skylos result as skylos. The ten tool names appear in the synthetic example. Nonzero codes require review, missing tools or incomplete runs are rejected, and missing asset review holds the decision. Package or asset errors block it. The tool imports no remote addresses, raw logs or HTML into the result. A summary alone cannot prove which archive was reviewed. The approving owner must check that linkage.

Prepare a separate RELEASE_REVIEW plan with M2-MARKET and --expected-commit. Match deployed_commit in the input. Include the ZIP SHA-256 as a separate word in release.areas.marketplace.evidence. All 16 module and listing controls need PASS for manual readiness. The release evaluator recomputes the CI gate and release decision. A negative decision cannot be overridden by the summary. Inspect gate, release, marketplace and flags in marketplace-review.json. No approval, submission, SSH transfer or publication is performed.
