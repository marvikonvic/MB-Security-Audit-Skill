# Linux and PHP-FPM

Suggested evidence — System inventory, approved network policy and operator confirmation.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| LINUX.01 | Each deployed build has current support evidence and an owner with an agreed patch deadline for each applicable update | Runtime versions joined to support end dates, source refresh dates and patch due dates |
| LINUX.02 | Each effective inbound and outbound path matches the approved source, destination, protocol and service boundary, including inherited rules | Dated host and upstream rule sets mapped to approved traffic flows and denial records |
| LINUX.03 | All interactive keys, service logins and direct or inherited administrative grants have current owner reviews within the agreed interval | Identity roster with key aliases, effective privileges, review dates and revocation outcomes |
| LINUX.04 | Pools for different owners use distinct effective identities and exclude cross-owner access to private files and sockets | Pool-to-identity map with socket grants, file ownership and cross-owner denial results |
| LINUX.05 | Each log stream rotates within its configured limit, permits only assigned readers and expires all copies by the retention deadline | Rotation outcomes and effective grants for active and archived logs with purge timestamps |
| LINUX.06 | Each serving certificate has automatic renewal and a delivered expiry warning at or before the local advance notice deadline | Renewal job outcomes, certificate expiry and timestamped warning receipts matched to the local threshold |
