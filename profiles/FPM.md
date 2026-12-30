# PHP-FPM

**Control owner** — Runtime owner

**Applicability** — Deployments using PHP-FPM. Retain [LINUX](../profiles/LINUX.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| FPM.01 | Pool users are unique per application. Resolve pool identities to distinct application principals. | Pool roster with dated outcomes for two applications and a replacement worker |
| FPM.02 | Socket groups match the intended web worker. Limit socket access to the designated web worker group. | Socket policy with dated outcomes for intended worker and unrelated group |
| FPM.03 | Environment inheritance uses an allowlist. Compare inherited names with the explicit variable register. | Variable register with dated outcomes for registered and unlisted variable names |
| FPM.04 | Worker counts respect a memory budget. Budget combined peak worker memory against host capacity. | Capacity plan with dated outcomes for normal occupancy and concurrent pool peaks |
| FPM.05 | Slow traces follow redaction policy. Confirm trace fields are redacted before retention. | Trace review with dated outcomes for ordinary and slow-request trace samples |
| FPM.06 | Pool reloads include continuity checks. Verify readiness and draining across worker replacement. | Reload record with dated outcomes for in-flight work and new requests |
| FPM.07 | Upload directories are pool specific. Resolve temporary paths and effective pool ownership. | Directory ownership map with dated outcomes for concurrent uploads by distinct owners |
