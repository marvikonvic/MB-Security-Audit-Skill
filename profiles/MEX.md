# Magento 2 extension

Suggested evidence — Module permission matrix, package documentation and integration test results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MEX.01 | Every anonymous operation has an approved public purpose matching the effective method, route and returned data | Effective anonymous route inventory with purpose and response field review |
| MEX.02 | Each dynamic value uses escaping matched to its final text, attribute, URL or script context or a reviewed equivalent | Template output map and synthetic rendering samples by context |
| MEX.03 | Every Admin controller declares or inherits the correct ADMIN_RESOURCE and denies roles without the mapped ACL grant | Resolved resource declarations and paired role decisions per action |
| MEX.04 | Every state-changing user form validates a session-bound form key before mutation and rejects missing or invalid keys | Accepted and rejected form results with before and after state |
| MEX.05 | Every operation enforces both role permission and object ownership or explicit delegation across stores | Operation and actor matrix with same-owner and cross-owner decisions |
| MEX.06 | Every private setting uses the encrypted backend or a restricted secret store and reads are limited to assigned consumers | Field backend mappings and redacted effective secret grants |
| MEX.07 | Each returned field serves a documented storefront function for the current user and excludes unrelated personal data | Redacted section field lists mapped to consuming components |
| MEX.08 | Each transfer requires an authorized role and temporary files expire within the approved retention period | Transfer role decisions and timestamped cleanup records |
| MEX.09 | Every claimed Magento and PHP combination has matching successful installation and functional results for this release | Declared support grid matched to build and runtime test results |
