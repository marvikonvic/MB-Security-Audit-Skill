# Security policy

## Supported versions

The latest 3.0.x patch receives security fixes until the next stable line replaces it. Upgrade older installations. Historical tags are retained for comparison. Development snapshots have no support commitment.

## Confidential reporting

Use [Report a vulnerability](https://github.com/marvikonvic/MB-Security-Audit-Skill/security/advisories/new) under Security. If private reporting is unavailable, ask [the maintainer](https://github.com/marvikonvic) for a private channel in a generic support request without mentioning the affected feature. Wait for a private channel. Never post findings, tokens, reports or customer details publicly.

Provide the version, operating system, affected component, expected and observed behavior, impact and a minimal synthetic example. Keep evidence private. Revoke exposed credentials through their issuer promptly.

## Response and disclosure

Our targets are acknowledgement within seven days and a triage update within fourteen days, subject to maintainer availability. Coordinate disclosure timing privately. Confirmed fixes are documented in release notes and, where appropriate, a security advisory. No bounty is offered.

## Scope and safe harbor

Use only your own isolated local installation and synthetic data. Do not interact with third-party infrastructure, real accounts, private data or production systems. Stop if unexpected data appears. The project welcomes good-faith reports within these boundaries. This policy cannot authorize access to other systems or grant legal immunity. Report issues in third-party packages directly to their maintainers.

Obtain plans, policies, prior baselines and approvals from trusted sources. Review every export before sharing. Follow the [operating rules](references/safety.md).

## External delivery in v3.0.2

Provider integrations support preview and local export only. Remove delivery credentials and migrate existing automation using the [draft-only guide](docs/draft-only.md). The deprecated send command fails closed. A digest cannot authenticate an approver.
