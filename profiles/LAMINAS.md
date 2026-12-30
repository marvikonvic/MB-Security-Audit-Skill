# Laminas

**Control owner** — Laminas application team

**Applicability** — Laminas MVC or middleware applications. Include only components in use.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| LAMINAS.01 | Configuration merge order is reproducible per environment. Compare resolved precedence across builds of the same release. | Module order manifest with dated outcomes for clean build and cached configuration |
| LAMINAS.02 | Service aliases resolve to approved implementations. Trace aliases through factories to the instantiated service. | ServiceManager map excerpt with dated outcomes for primary alias and delegated factory |
| LAMINAS.03 | Middleware or MVC event order follows the approved flow. Confirm access checks occur before protected processing. | Request lifecycle diagram with dated outcomes for allowed and rejected request timelines |
| LAMINAS.04 | Routes specify target controllers or handlers. Resolve route defaults and overrides to authorized handlers. | Registered route records with dated outcomes for named route and unmatched path |
| LAMINAS.05 | InputFilter groups match form purpose. Apply required validators to every field used by the selected operation. | Field and validation group contract with dated outcomes for create and partial update inputs |
| LAMINAS.06 | Hydrators document writable property mappings. Limit writable object properties by actor and operation. | Object mapping with dated outcomes for permitted edit and protected attribute |
| LAMINAS.07 | Generated configuration identifies the correct release. Match the active cache artifact to the deployment revision. | Configuration cache refresh record with dated outcomes for fresh deployment and rollback revision |
