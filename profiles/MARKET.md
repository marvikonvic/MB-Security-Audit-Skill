# Magento Marketplace

**Control owner** — Distribution lead

**Applicability** — Extensions submitted to Marketplace. Use MEX for module functionality.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MARKET.01 | Publisher identity matches the package and listing | Approved publisher profile and manifest |
| MARKET.02 | The submitted ZIP matches the approved revision | Submission record and archive digest |
| MARKET.03 | Listing name, release and dependencies match the Composer manifest | Listing copy and composer.json |
| MARKET.04 | Installation and removal instructions explain data impact | Release guide |
| MARKET.05 | Users receive details of external services and required accounts | Integration disclosure |
| MARKET.06 | Distribution rights cover bundled materials | Package license register |
| MARKET.07 | Each review comment has a decision for the exact package | Review and response records |
