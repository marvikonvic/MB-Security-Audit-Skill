# Redis and Valkey

Suggested evidence — Confirmation from the session storage owner.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| REDIS.01 | Service access is restricted per application. Reconcile effective application identities with permitted data and commands. | Client grants and instance map with dated outcomes for own application and adjacent namespace |
| REDIS.02 | Session isolation and lifetime match policy. Validate session separation and effective expiry on every instance. | Session namespace and expiry settings with dated outcomes for two applications and the session timeout boundary |
