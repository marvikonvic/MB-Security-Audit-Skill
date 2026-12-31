# Secrets

Suggested evidence — Redacted secret inventory and rotation records without values.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SEC.01 | Local secrets are excluded from version control | Ignore rules and tracked file inventory |
| SEC.02 | History review is documented with its scope | Dated history review scope |
| SEC.03 | Release evidence confirms the absence of embedded credentials. Exclude secrets from generated files, embedded environment values and package layers. | Release credential review record plus redacted release secret review by artifact digest. |
| SEC.04 | Configuration examples use only placeholders when needed | Example variable inventory |
| SEC.05 | Exposed secrets have revocation and rotation evidence | Revocation and replacement timestamps |
| SEC.06 | Production values come from a separate secret store limited to authorized runtime identities and operators | Runtime secret store grants and deployment source |
