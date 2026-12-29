# ERP Integration

**Control owner** — Integration owner

**Applicability** — Catalog, stock or order synchronization. Use AUTH for network permissions.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| ERP.01 | Each field has an authoritative system | Approved source matrix |
| ERP.02 | Product identifiers and units map unambiguously | Versioned SKU and unit map |
| ERP.03 | Warehouses map to approved locations | ERP and sales location map |
| ERP.04 | Zero values, missing values and inactive products have distinct rules | Approved state examples |
| ERP.05 | Late and inconsistent records have defined resolution rules | Version precedence rules |
| ERP.06 | Partial imports record the last confirmed unit and rejected rows | Redacted batch log |
| ERP.07 | Total quantities or values reconcile after transfer | Variance report by source |
