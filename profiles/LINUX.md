# Linux and PHP-FPM

Suggested evidence — System inventory, approved network policy and operator confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| LINUX.01 | Systems and services have agreed support and patch deadlines | Patch calendar and support matrix |
| LINUX.02 | Firewall rules match the approved architecture | Firewall export and network diagram |
| LINUX.03 | SSH identities and administrative privileges receive periodic reviews | Dated SSH and privilege review |
| LINUX.04 | PHP-FPM pools isolate different owners | Pool user and filesystem ownership map |
| LINUX.05 | Logs have rotation, access restrictions and retention limits | Rotation schedule and log ACL |
| LINUX.06 | Automatic certificate renewal includes advance expiry alerts at the local threshold | Renewal job and expiry alert receipt |
