# MB Security Audit Platform 2.0

The platform is an offline CLI over approved evidence. It needs no service, database, target checkout or Docker at runtime. Install pinned requirements as described in the [README](../README.md). Run from the package root with the prepared interpreter. Use python mb-audit on any supported OS, .\mb-audit.cmd on Windows or ./mb-audit on Unix after enabling execution. Keep generated directories private and separate. All commands below use synthetic data.

## Reproduce a review

~~~sh
python mb-audit self-test
python mb-audit init --reviewer QA --out ../settings
python mb-audit plan --reviewer QA --project demo --env staging --revision v3 --scope operations --profiles CF EDGE OVH FPM KV OSIDX DR --out ../scope
python mb-audit import --reviewer QA --plan assets/evidence/demo-plan.json --bundle assets/evidence/import.json --out ../registry
python mb-audit validate --schema policy --source policies/example-commerce.json
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --company ../settings/company.json --out ../run
python mb-audit compare --reviewer QA --before assets/portfolio/Atlas/sample-0.json --after assets/portfolio/Atlas/sample-1.json --out ../comparison
python mb-audit plan --reviewer QA --mode COMPLIANCE --standard ALL --project demo --env staging --revision v3 --scope operations --profiles GHA GLCI K8S DR --out ../mapping
python mb-audit compliance --reviewer QA --plan ../mapping/plan.json --input ../mapping/input.json --out ../coverage
python mb-audit release-review --reviewer QA --plan assets/release-plan.json --input assets/release-input.json --out ../readiness
python mb-audit portfolio --reviewer QA --manifest assets/portfolio/manifest.json --out ../internal
python mb-audit export --reviewer QA --manifest assets/portfolio/manifest.json --client Atlas --language sr-Latn --out ../recipient
python mb-audit shared --reviewer QA --source assets/shared-vps.json --out ../shared
~~~

A generated plan starts interrupted until evidence has been reviewed. The first report intentionally blocks and the release fixture remains HOLD. The [shared infrastructure example](../assets/shared-vps.json) flags a shared backup boundary and PHP version drift. List all applications for one host. Provide canonical IDs for OS users, databases, PHP pools, Redis namespaces, OpenSearch indices and backup scopes, plus administrators, isolation policy, backup evidence and dependency versions. The adapter compares normalized identifiers and declared facts only. Missing data or overlaps need owner review. It cannot prove runtime isolation.

Use [catalog presets](../scripts/catalog.py) with --metadata for companion selection or name every desired profile explicitly. Consult the [crosswalk](../references/compliance.md) for scope and terms. Compare by project and environment. A control leaving scope has no verified closure.

## Policy contract 1

Use JSON or a single safe YAML document of at most 64 KiB. No aliases, duplicate keys or unknown rules. See the [schema](../schemas/policy.schema.json) and [example](../policies/example-commerce.json). Policies are illustrative local decisions. Have an owner approve thresholds and supply configuration from a trusted path independent of assessed code.

Each field inherits from default, then --preset, --company, --project and --environment, in that order. A later explicit value replaces the earlier field, including a less restrictive value. Lists replace whole lists. Company files omit scope. Project files require project only. Environment files require both project and environment to match the plan. Every file requires a semantic version. Review the resulting policy.json including sources before trusting a gate. The project option takes a file in reporting commands and a project ID in plan.

~~~yaml
version: "2.0.0"
project: demo
environment: staging
policy:
  minimum_score: 85
  minimum_coverage: 90
  max_critical: 0
  max_high: 1
  require_backup: true
  require_rollback: true
  require_manual_approval: true
evidence:
  max_age_days: 30
  require_commit_match: true
reporting:
  language: sr-Latn
  formats: [html, pdf, json]
~~~

[Presets](../policies/presets.json) cover marketplace, magento-production, wordpress, woocommerce, laravel-saas, php-library, vps, development and staging. Start from the closest workload. Scores use the established area weights. Counts include reported findings regardless of exceptions. Evidence age uses observation dates of evaluated rows at review time. Null disables the age limit. Commit matching requires the expected and deployed commit. Backup and rollback require passing release areas, or BACKUP.01 plus BACKUP.03 and CI.10 respectively outside release review. Missing measurements fail enabled thresholds. The policy cannot relax an assessment block. Incomplete scores, manual approval requirements and a release awaiting a human decision prevent automatic approval. The original gate remains in final.json. With --ci the effective outcome returns 0 for ALLOW, 1 for BLOCK and 2 for REVIEW. Invalid inputs fail the command. Without --ci, check the saved decision.

The internal assessment package remains complete. The separate distribution directory contains only requested formats of an internal technical report using the selected language. Available formats are html, pdf, docx, csv, xlsx, sarif, xml, md and json. For external recipients generate a dedicated [client export](../references/portfolio.md). Never distribute the internal trail or manifest.

## Traceability and migration

Save the printed TRAIL digest separately in a trusted change record. Each private run directory contains trail.json with UTC times, reviewer, version, input digests, action records and an inventory of outputs. A SHA-256 chain detects changes relative to the independently retained digest. It cannot authenticate a self-declared reviewer or protect against replacement of both files and trusted digest. Preserve each previous run. Use record for a documented human action, with an approved reference and the actual actor. Allowed actions are status-change, risk-accepted and release-approved. Include the control and transition or exact revision in --subject. Record creates a new linked directory and never changes a decision or publishes an artifact.

~~~sh
python mb-audit verify --folder ../run --anchor SAVED_DIGEST --out ../independent.json
python mb-audit record --reviewer Owner --folder ../run --anchor SAVED_DIGEST --action status-change --subject "BACKUP.03 open to assigned" --reference OPS-14 --out ../event
python mb-audit migrate --source ../run/baseline.json
python mb-audit migrate --source ../run/baseline.json --apply --reviewer QA --out ../upgrade
python mb-audit rollback --folder ../upgrade --anchor MIGRATION_DIGEST --out ../restored.json
~~~

Replace digest placeholders with trusted values. Verify each parent independently using its anchor. Migration without --apply validates compatibility and prints the source kind and checksum without writing. Use one directory per approved v1.x final report or baseline. The tool checks schema, known control IDs, scope and baseline history, backs up the original bytes before conversion and writes the current catalog marker. Version 1 baseline records acquire initial history. Historical conclusions and mapping revisions remain historical. Unsupported shapes stop migration. Rollback verifies the migration inventory and writes an exact copy to a new path. To revert the runtime, select the saved old package and its own interpreter, then reopen original records. Never feed new catalog records to the old runtime.

## CI and external integrations

[GitHub](../integrations/github.yml), [GitLab](../integrations/gitlab.yml), [Bitbucket](../integrations/bitbucket.yml), [Azure](../integrations/azure.yml) and [Jenkins](../integrations/Jenkinsfile) are manually installed templates for isolated, prepared shell runners. Set MB_HOME to the trusted installation, MB_INPUT to approved plan and evidence files, MB_REVIEWER to the initiating reviewer, MB_POLICY to the approved company file and MB_OUTPUT to a unique private output directory. Set the Python environment on the runner. Preserve the printed anchor independently. No template installs software, sends reports or changes repository settings.

~~~sh
python mb-audit draft --provider github --source ../run/final.json --reviewer QA --out ../draft
~~~

Use github, gitlab, jira (add --jira-key DEMO), slack or teams. Review the proposed gate and open control IDs. No evidence text is included. Sending is separate. Only after explicit authorization, set MB_ENDPOINT privately to the approved HTTPS endpoint and MB_AUTHORIZATION to the complete authorization header for ticket providers. Supported destinations are GitHub REST issues, GitLab.com numeric project issues, Jira Cloud REST v3 issues, Slack incoming webhooks and Teams Power Automate workflows. Keep webhook URLs out of logs. Running send with the same source and provider and no --approve only computes the confirmation digest. Supply --approve with that digest only after a person approves the exact payload and destination. This confirms intent locally and does not authenticate the approver. Do not retry ambiguous network failures until the provider confirms the outcome.

## Module boundaries

Every module directory contains contract.json with its interface version, release, entry and supported input generation. Existing scripts remain valid migration entry points. Core owns policy evaluation, traceability and migration. Adapters normalize shared assignments. Profiles, policies, standards and schemas own data contracts. Evidence, risk, dashboard and localization retain their tested Python entry points under scripts. Reporting creates distribution subsets. Integrations own outbound payloads and runner templates. Tests, docs, licenses and templates declare package resources. See [contributor checks](../CONTRIBUTING.md) for compatibility and synthetic tests.
