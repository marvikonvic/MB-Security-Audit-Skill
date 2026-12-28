# Importing results · contract 1

For supported native reports use [Evidence Automation](evidence.md). The eight adapters below continue to accept prepared excerpts.

Accept only approved, redacted excerpts of existing reports. For each source copy relevant items into a separate JSON file following the [schema](../schemas/integration.schema.json). The labels below belong to the MB exchange contract. Sources have different native formats. Adapters never launch tools, interpret free text or read raw logs.

| Source and example | Information to transfer | PASS | WARN | FAIL | UNKNOWN |
|---|---|---|---|---|---|
| [mage-review](../assets/integrations/mage-review.json) | Finding, location and review confirmation | verified | finding | blocker | — |
| [mb-magento-marketplace-audit](../assets/integrations/mb-magento-marketplace-audit.json) | Item from the corresponding JSON list | — | review | errors | excluded |
| [magento2-performance-audit](../assets/integrations/magento2-performance-audit.json) | Checklist criterion and measurement | met | — | missed | skipped |
| [magento2-linter](../assets/integrations/magento2-linter.json) | Rule, tool and location | clean | warning | error | — |
| [hyva-module-compatibility](../assets/integrations/hyva-module-compatibility.json) | Component and compatibility confirmation | compatible | partial | incompatible | — |
| [php-testing](../assets/integrations/php-testing.json) | Test name and outcome | passed | — | failed, error | skipped |
| [wp-security-review](../assets/integrations/wp-security-review.json) | Rating, location and control | — | WARNING | CRITICAL | INFO |
| [devops-warden](../assets/integrations/devops-warden.json) | Verified condition and diagnostic result | ok | warning | failed | unchecked |

Set contract to 1. Copy project, env and revision from the frozen plan. Use the table's source name, source version in version, evidence date in date (YYYY-MM-DD) and actual limitations in limits. Request missing information. For each entry in items provide the planned control, a stable subject ID, the original reference, an evidence summary and the appropriate label. Absence of errors cannot prove a pass.

Run the [README example](../README.md#integrations). Limits are 1–64 files, 8 MiB total and 5000 observations. Invalid contracts stop the import. Use a new private output directory. Inspect redaction manually before sharing.

Group evidence under the same control and subject only for the same claim. Use distinct identifiers for different modules or criteria. Identical entries appear once. Different references, versions and dates remain visible. Two distinct known ratings go to conflicts. UNKNOWN without such a conflict goes to unresolved. Other groups go to agreements, including single observations. The observations count includes duplicates.

Read REVIEW.txt and check original references. Assign an owner and request further proof for disagreements. Transfer confirmed facts into input.json only after review under the [reporting rules](reporting.md). Exit code 0 indicates successful import. Control statuses, baselines and CI decisions remain unchanged.
