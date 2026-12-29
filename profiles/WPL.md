# WordPress plugin

Suggested evidence — Plugin permission contract and approved test results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WPL.01 | Privileged actions verify capabilities and validate a nonce for cookie-authenticated state changes | Capability and nonce validation records |
| WPL.02 | REST routes have a justified permission_callback | Route permission callback inventory |
| WPL.03 | Variable SQL parameters use prepared statements | Query placeholders and binding examples |
| WPL.04 | Input is validated and output encoded for its context | Input schema and output context matrix |
| WPL.05 | Direct access to internal PHP components is restricted | Public entry point list and internal file guards |
