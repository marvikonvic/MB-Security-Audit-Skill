# Symfony

**Control owner** — Symfony application team

**Applicability** — Projects using Symfony components. AUTH defines general session rules.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| SYMFONY.01 | Application security zones have documented boundaries and order | Approved firewall configuration map |
| SYMFONY.02 | access_control rules map to route groups | Rule and route matrix |
| SYMFONY.03 | Voter decisions have a documented conflict resolution method | Decision policy and test results |
| SYMFONY.04 | User sources have clear identity boundaries | User provider map |
| SYMFONY.05 | Profiler loading policies vary by environment | Registered bundle excerpt |
| SYMFONY.06 | Serializer groups match each view contract | Approved output field example |
| SYMFONY.07 | Messenger transports have owners for failed messages | Transport register and handling procedure |
