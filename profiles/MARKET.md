# Magento Marketplace

**Control owner** — Distribution lead

**Applicability** — Extensions submitted to Marketplace. Use MEX for module functionality.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MARKET.01 | Package vendor and listing publisher resolve to the approved publisher or documented delegate | Publisher approval and vendor mapping for the submitted package |
| MARKET.02 | The submitted ZIP digest equals the approved build digest tied to the exact revision | Approval record and submission receipt with independently compared ZIP digests |
| MARKET.03 | Listing package name, version and required dependency constraints agree with the submitted Composer manifest | Dated listing snapshot matched to submitted manifest constraints |
| MARKET.04 | Instructions explain prerequisites, installation, removal and which data is retained or lost at each step | Versioned guide compared with synthetic installation and removal results |
| MARKET.05 | Each external service is disclosed with purpose, account requirements and conditions for activation | Service inventory and listing disclosures for mandatory and optional connections |
| MARKET.06 | Every redistributed item has documented distribution permission and fulfills required notice conditions | Archive inventory mapped to license records and included notices |
| MARKET.07 | Every comment has a recorded decision tied to the exact submission digest and any required follow-up | Comment identifiers joined to decisions and submission receipts |
