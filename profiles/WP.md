# WordPress installation

Suggested evidence — Installation inventory and redacted administrator confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| WP.01 | Core, themes and plugins use supported versions | Component versions and support dates |
| WP.02 | Unused plugins and themes are removed according to policy | Active component list and removal records |
| WP.03 | Access to wp-config.php and keys is restricted | Configuration file grants |
| WP.04 | Production disables PHP editing through the admin interface | Production editor settings |
| WP.05 | Uploads are separate from executable code | Upload handler and execution rules |
| WP.06 | Roles follow least privilege | Role capability matrix |
| WP.07 | Debug logs are private and time-limited | Debug path grants and expiry settings |
