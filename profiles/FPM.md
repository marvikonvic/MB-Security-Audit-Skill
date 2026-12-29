# PHP-FPM

**Control owner** — Runtime owner

**Applicability** — Deployments using PHP-FPM. Retain [LINUX](../profiles/LINUX.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| FPM.01 | Pool users are unique per application | Pool roster |
| FPM.02 | Socket groups match the intended web worker | Socket policy |
| FPM.03 | Environment inheritance uses an allowlist | Variable register |
| FPM.04 | Worker counts respect a memory budget | Capacity plan |
| FPM.05 | Slow traces follow redaction policy | Trace review |
| FPM.06 | Pool reloads include continuity checks | Reload record |
| FPM.07 | Upload directories are pool specific | Directory ownership map |
