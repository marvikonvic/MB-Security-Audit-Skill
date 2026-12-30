# WordPress plugin

Suggested evidence — Plugin permission contract and approved test results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WPL.01 | Every privileged action checks the acting user's capability for the target and cookie-authenticated writes also verify an action-specific nonce before mutation | Revision evidence — handler map with separate denied capability and invalid nonce outcomes |
| WPL.02 | Each route method has a permission callback enforcing its resource policy or an explicitly approved public purpose limited to the documented response | Revision evidence — method and permission mapping with anonymous and restricted response examples |
| WPL.03 | Every variable value uses a typed placeholder and dynamic identifiers are restricted to an approved set or an identifier-safe binding | Revision evidence — query templates with parameter types and identifier selection records |
| WPL.04 | Each input is checked against its field contract and each dynamic output uses encoding or filtering matched to the final context | Revision evidence — field constraints paired with rejection results and rendered text, URL and attribute samples |
| WPL.05 | Internal files cannot perform privileged work outside the approved application bootstrap and authorized entry points | Revision evidence — entry point inventory and control flow showing guards precede side effects |
