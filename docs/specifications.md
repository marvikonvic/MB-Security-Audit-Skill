# Individual control specifications

All 455 stable control IDs have structured records. Use a selected row for routine work. Detailed instructions are available without loading unrelated profiles.

~~~sh
python mb-audit context QUICK --control AUTH.15
python mb-audit context QUICK --control APP.29 --context detailed
python mb-audit context QUICK --control CI.07 --control-version 1.0.0
python mb-audit plan --reviewer QA --project demo --env staging --revision r4 --scope identity --profiles AUTH MFA --guidance --out ../identity-review
~~~

The standard view includes the current edition, status, PASS criterion and evidence requirement. Detailed and historical reads include applicability, negative and advisory outcomes, insufficient evidence, verification, correction, boundary retest, false-positive conditions, related controls and local references. Read historical editions for comparison only. The worksheet retains the PASS, FAIL and WARN aliases. MANUAL, BLOCKED, SKIPPED and N/A never substitute for verified evidence. A possible false positive still needs independent confirmation.

## Review inventory

| Cohort | Profiles | Reviewed | Pending |
|---|---|---:|---:|
| P0 | AUTH, APP, SEC, DEP, PRIV, CI | 89 | 0 |
| P1 | MAG, MEX, HYVA, MARKET, EC | 49 | 0 |
| P2 | WP, WPL, WOO, LAR, SYMFONY | 35 | 0 |
| P3 | LINUX, DOCKER, DB, WEB, BACKUP | 32 | 0 |
| P4 | Remaining specialized profiles including MFA | 250 | 0 |
| Total | 61 profiles | 455 | 0 |

MFA.01 retains its individual treatment alongside the P0 policy control AUTH.15. See the [complete ID inventory](../standards/control-cohorts.json). Reviewed means the control text has a specific editorial review. This does not attest to a project's implementation, certify a control or represent owner approval. Provisional entries share guidance and require individual review. Their last_reviewed date is null. Apply the full approved scope even when an entry is provisional.

## Criteria and history

The initial 1.0.0 editions capture the v3.0.9 guidance. The first individual editions use 1.1.0. Each control has its own revision history. Control versions are independent of the package version. New plans record a per-ID version and criterion digest. A mismatched plan requires regeneration in a new folder. Retain the prior plan, report, baseline and independent anchor.

A baseline with a different criterion digest flags the corresponding decision for reassessment. CRITERION_CHANGED replaces a project regression label for that failure. The original comparison is retained in precision.json. The previous history is preserved, exemptions cannot carry over for that ID, and all observed failures still count. A version-only edit with unchanged decision rules does not establish a change to the criterion. A legacy baseline without pins cannot establish which criteria applied. Review historical decisions manually before reuse.

## Commerce review

The P1 cohort covers Magento installation (17), extension behavior (9), Hyvä (4), Marketplace submission (7) and commerce operations (12). These 49 controls are distinct from the 15 composite scopes. M2-ALL selects 177 distinct obligations across profiles. Include the five base profiles explicitly for complete P1 coverage.

~~~sh
python mb-audit context QUICK --control EC.05 --context detailed
python mb-audit plan --reviewer QA --project store-a-gateway-1 --env staging --revision r7 --scope checkout --profiles M2-CHECKOUT M2-PAYMENTS --guidance --out ../store-a-gateway-1
~~~

Use a distinct project identifier and output directory for each independently assessed store and integration pair. Scope text alone cannot isolate inputs. Check the inventory for missing pairs before aggregating. A provider statement covers only that service and merchant. The operator supplies effective store settings and dated transaction records. The extension maintainer supplies implementation and release-specific test results. EC.05 requires both authoritative provider confirmation and the corresponding local decision. EC.06 reconciles the operator ledger. EC.07 checks that repeated events do not duplicate effects.

Compare each selected obligation with the approved inventory. Document N/A only for verified absence. Missing provider records require MANUAL or BLOCKED. Shared headers can support MAG.05 and HYVA.04, but each needs its own decision. A repeated ID contributes once across composite profiles. Distinct IDs remain separate even when the same artifact supports both. Keep secrets, personal data and payment details out of fixtures.

Use synthetic replays only. These tests verify the review workflow and do not establish behavior of an installed store or payment service.

## Framework review

Use the approved site, plugin, application and environment inventory to select the relevant obligations. Review each site's effective settings independently of its installed plugin code. A framework default or a sample environment file cannot establish a deployed setting.

| Profile | Deployment evidence required | Revision evidence with matching tests |
|---|---|---|
| WordPress | WP.01–07 | None |
| WordPress plugins | Conditional | WPL.01–05 |
| WooCommerce | WOO.01–03 | None |
| Laravel | LAR.05–10, LAR.12–13 | LAR.01–04, LAR.11 |
| Symfony | SYMFONY.01–02, SYMFONY.04–05, SYMFONY.07 | SYMFONY.03, SYMFONY.06 |

For the 23 deployment controls, obtain dated, redacted records from the reviewed environment tied to the release. For the other 12, require deployment records too if runtime settings or a different deployed build could change the result. The reviewer checks this boundary. The tool cannot establish the origin or truth of a free-text claim.

~~~sh
python mb-audit context QUICK --control LAR.05 --context detailed
python mb-audit context QUICK --control WPL.01 --control-version 1.0.0
python mb-audit plan --reviewer QA --project shop --env staging --revision r8 --scope storefront --profiles WP WPL WOO --guidance --out ../shop-review
~~~

For example, a plugin may delegate authorization to a shared dispatcher. Verify that it covers the exact action before proposing a false positive. A candidate explanation alone cannot dismiss the finding. Record N/A only for verified absence, MANUAL for incomplete evidence and BLOCKED for unavailable access. A correction needs fresh evidence on the affected path and a boundary case. The [synthetic cases](../scripts/test_framework_precision.py) cover these decision paths without running a target application.

## Infrastructure review

The 32 P3 controls cover Linux (6), Docker (5), database services (4), web delivery (12) and recovery (5). Select by actual asset and responsibility. The 20 infrastructure composites reuse controls across profiles. The [inventory](../standards/control-cohorts.json) tracks each ID once across cohorts.

~~~sh
python mb-audit context QUICK --control BACKUP.03 --context detailed
python mb-audit context QUICK --control BACKUP.03 --control-version 1.0.0
python mb-audit plan --reviewer QA --project shop --env staging --revision r9 --scope infrastructure --profiles LINUX DOCKER DB WEB BACKUP --guidance --out ../infra-r9
~~~

| Evidence source | What to reconcile |
|---|---|
| Host | Effective identities, grants, jobs and network rules for the workloads actually served |
| Tenant | Approved application settings, workloads and recovery objectives against deployed results |
| Provider | Dated service records tied to the exact resource, region, account and covered period |
| Shared service | Both sides of the handoff, such as a gateway event and its tenant-specific alert receipt |

Confirm the assignment against the service agreement. A self-hosted operator may hold several roles. Delegating an obligation does not justify N/A. For missing delegated records, record MANUAL for inconclusive evidence or BLOCKED for unavailable access and identify the next owner.

Compare redacted settings for the same resource and scope. Missing fields on both sides still require review. Drift is advisory and needs assessment against the approved configuration. The support warning window includes its last day. The end-of-life date itself counts as EOL. A refresh due today is stale even if the service is supported. No recorded end date means UNKNOWN.

For recovery, link scheduled job coverage to retained artifact IDs, protection records and an isolated drill. Measure RPO from the last recovered data timestamp to the incident and RTO from the agreed start to accepted service restoration on the same time basis. With targets of 15 and 60 minutes, a 10-minute data gap and 61-minute recovery fail the time objective. A completed backup alone cannot close a failed restore drill. Record a fresh drill receipt for retest.

These are review criteria. The reviewer verifies timestamps, responsibilities and the substance of approved records. The [synthetic tests](../scripts/test_infrastructure_precision.py) exercise decision handling without accessing deployed services.

## Specialized review

P4 contains 250 IDs across 40 profiles. Release 3.1.4 adds 249 individual editions and preserves the existing MFA.01 edition. All five cohorts have zero pending IDs. This describes editorial coverage. Verify implementation and applicability separately for each project.

| Area | Profiles |
|---|---|
| Commerce and integrations | ADOBE, ERP, HYVAC, PAY, HOOK, REST, GQL |
| Identity, data and messaging | MFA, OIDC, AI, EMAIL, RET, SAAS |
| Delivery and recovery | GHA, GLCI, SUPPLY, DR |
| Hosting and cloud | CF, EDGE, CPANEL, OVH, S3, K8S |
| Web delivery and applications | APACHE, HTTPD, NGINX, NGPOL, FPM, LAMINAS, VARNISH, VCL |
| Storage, queues and search | MARIA, MYSQL, QUEUE, AMQP, REDIS, KV, SEARCH, ELASTIC, OSIDX |

~~~sh
python mb-audit context QUICK --control S3.06 --context detailed
python mb-audit context QUICK --control S3.06 --control-version 1.0.0
python mb-audit plan --reviewer QA --project shop --env staging --revision r10 --scope delivery --profiles GHA SUPPLY --guidance --out ../delivery-r10
~~~

For S3.06, compare both primary and failover replica locations with the approved region set. A regional alias is only a possible explanation until independently verified. For EMAIL.10, use approved suppression and reimport records without sending mail. For AI.06, match human confirmation to the exact consequential action. An editorial review digest does not grant permission.

Use a fresh plan for changed criteria, including controls inherited from composite profiles. Preserve previous evidence and inspect the affected IDs in the comparison. A change to MFA.02 does not invalidate an unchanged MFA.01 rule. The [synthetic suite](../scripts/test_specialized_precision.py) checks these boundaries offline.

## Maintaining an edition

Append an entry in the corresponding profile under standards/controls. Never edit an earlier edition. Match the PASS criterion and required evidence to the profile table. Preserve related-control links in both directions. Review a concrete failure and advisory boundary, a dated evidence example, a specific correction, the corrected and adjacent case, and a plausible false-positive condition. A template or digest alone cannot establish this review.

Use provisional status, review_required set to true and a null last_reviewed until review is complete. After review, set the date and reviewed status, clear review_required and record the value of specifications.review_digest for that edition. Update the cohort inventory with specifications.inventory and run SELF_TEST. The review digest detects edits to reviewed wording. The criterion digest covers decision rules and excludes editorial metadata and correction wording. Review bindings are independent of human authorization.
