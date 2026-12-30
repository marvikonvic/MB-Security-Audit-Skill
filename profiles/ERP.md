# ERP Integration

**Control owner** — Integration owner

**Applicability** — Catalog, stock or order synchronization. Use AUTH for network permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| ERP.01 | Each field has an authoritative system. Assign one effective writer per field and direction. | Approved source matrix with dated outcomes for authoritative update and competing write |
| ERP.02 | Product identifiers and units map unambiguously. Validate unique SKU translation and unit conversion factors. | Versioned SKU and unit map with dated outcomes for single unit and multipack conversions |
| ERP.03 | Warehouses map to approved locations. Reconcile source warehouses with active fulfillment locations. | ERP and sales location map with dated outcomes for active and retired warehouse codes |
| ERP.04 | Zero values, missing values and inactive products have distinct rules. Preserve separate zero, absent and inactive states. | Approved state examples with dated outcomes for zero stock and omitted quantity on an inactive item |
| ERP.05 | Late and inconsistent records have defined resolution rules. Apply deterministic ordering and conflict handling. | Version precedence rules with dated outcomes for late arrival and equal-version conflict |
| ERP.06 | Partial imports record the last confirmed unit and rejected rows. Resume only after the last committed unit and track rejected rows. | Redacted batch log with dated outcomes for interrupted batch and resumed rejected item |
| ERP.07 | Total quantities or values reconcile after transfer. Compare transferred totals per source with approved tolerances. | Variance report by source with dated outcomes for offsetting variances and rounding tolerance |
