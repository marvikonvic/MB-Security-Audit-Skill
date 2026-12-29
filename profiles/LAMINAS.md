# Laminas

**Control owner** — Laminas application team

**Applicability** — Laminas MVC or middleware applications. Include only components in use.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| LAMINAS.01 | Configuration merge order is reproducible per environment | Module order manifest |
| LAMINAS.02 | Service aliases resolve to approved implementations | ServiceManager map excerpt |
| LAMINAS.03 | Middleware or MVC event order follows the approved flow | Request lifecycle diagram |
| LAMINAS.04 | Routes specify target controllers or handlers | Registered route records |
| LAMINAS.05 | InputFilter groups match form purpose | Field and validation group contract |
| LAMINAS.06 | Hydrators document writable property mappings | Object mapping |
| LAMINAS.07 | Generated configuration identifies the correct release | Configuration cache refresh record |
