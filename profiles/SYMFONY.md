# Symfony

**Control owner** — Symfony application team

**Applicability** — Projects using Symfony components. AUTH defines general session rules.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SYMFONY.01 | Each route matches the intended first firewall under deployed ordering and every public exception has a documented boundary | Deployment evidence required — resolved firewall order joined to representative route match results by host and path |
| SYMFONY.02 | The first matching access rule enforces the approved role for each path, method and host combination including explicit public exceptions | Deployment evidence required — effective ordered rule matrix with allowed and denied route decisions |
| SYMFONY.03 | The configured decision strategy matches approved outcomes for conflicting votes and all-abstain cases on protected subjects | Revision evidence — strategy configuration and observed decisions for grant, denial and abstention combinations |
| SYMFONY.04 | Each firewall resolves users only through approved identity sources with deterministic handling of duplicate identifiers | Deployment evidence required — deployed provider chains and redacted identity decisions for duplicate names across realms |
| SYMFONY.05 | Each environment loads only the approved profiler services and production exposes no unauthorized profiler routes or collected traces | Deployment evidence required — effective bundle, collector and route inventory by environment with access outcomes |
| SYMFONY.06 | Each view emits only the fields in its approved audience contract including nested objects and optional expansions | Revision evidence — serializer group mapping and redacted field sets by audience and nesting level |
| SYMFONY.07 | Each asynchronous transport has a named failure owner, a documented handling path and evidence that exhausted messages reach that path | Deployment evidence required — deployed transport routing joined to ownership and redacted exhausted-retry dispositions |
