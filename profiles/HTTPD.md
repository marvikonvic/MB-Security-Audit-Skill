# Apache

**Control owner** — Web administrator

**Applicability** — Deployments using Apache. Retain [APACHE](../profiles/APACHE.md) controls for the base assessment. Evaluate these additional criteria only in the named scope.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| HTTPD.01 | Enabled modules have business justification. Match loaded modules to active service requirements. | Module inventory with dated outcomes for active virtual host and retired feature |
| HTTPD.02 | Directory indexes require explicit publication. Restrict listing behavior to approved directories. | Directory approval with dated outcomes for approved listing and private child |
| HTTPD.03 | Handler assignments match content types. Resolve handler inheritance by file class and directory. | Handler map with dated outcomes for application content and uploaded data |
| HTTPD.04 | Server status output has restricted readership. Confirm effective access to every status endpoint. | Access roster with dated outcomes for authorized monitoring and ordinary traffic |
| HTTPD.05 | Worker ceilings account for tenant load. Compare combined worker demand with tenant allocations. | Capacity worksheet with dated outcomes for one busy tenant and concurrent peak loads |
| HTTPD.06 | Alias changes include boundary review. Resolve each alias to its reviewed filesystem boundary. | Alias register with dated outcomes for mapped directory and adjacent private tree |
| HTTPD.07 | Error pages exclude internal identifiers. Check generated errors across all virtual hosts. | Error page approval with dated outcomes for default host and named host failures |
