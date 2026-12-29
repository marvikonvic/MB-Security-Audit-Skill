# Apache

**Control owner** — Web administrator

**Applicability** — Deployments using Apache. Retain [APACHE](../profiles/APACHE.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HTTPD.01 | Enabled modules have business justification | Module inventory |
| HTTPD.02 | Directory indexes require explicit publication | Directory approval |
| HTTPD.03 | Handler assignments match content types | Handler map |
| HTTPD.04 | Server status output has restricted readership | Access roster |
| HTTPD.05 | Worker ceilings account for tenant load | Capacity worksheet |
| HTTPD.06 | Alias changes include boundary review | Alias register |
| HTTPD.07 | Error pages exclude internal identifiers | Error page approval |
