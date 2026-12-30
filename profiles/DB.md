# MySQL and MariaDB

Suggested evidence — Account matrix, connection records and approved topology.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| DB.01 | Each effective grant including inherited roles is justified by the workload and restricted to its assigned objects and operations | Role expansion and object grants mapped to required application operations |
| DB.02 | Schema changes use a separate authorized migration identity and runtime accounts cannot assume its elevated permissions | Migration job identity and time-bounded grants compared with effective application roles |
| DB.03 | Each database endpoint admits only approved services through both effective network restrictions and authenticated service assignments | Endpoint allowlists and connection decisions correlated to tenant service identities |
| DB.04 | Each connection segment satisfies the approved data transport policy including required encryption and peer verification | Effective client, proxy and server settings with negotiated transport evidence for each segment |
