# Magento 2 extension

Suggested evidence — Module permission matrix, package documentation and integration test results.

Apply the [decision and retest rules](../docs/control-quality.md) to each row.

| ID | PASS criterion | Required evidence or equivalent |
|---|---|---|
| MEX.01 | Public webapi.xml operations have a justified purpose | Public API route register and purpose |
| MEX.02 | PHTML uses the contextual Escaper or a documented equivalent | Escaper use by output context |
| MEX.03 | Each admin controller declares an ADMIN_RESOURCE mapped to its ACL and denies roles without that grant | Admin resource declarations and role denial tests |
| MEX.04 | Changes through user forms use form key protection | Form submission rejection tests |
| MEX.05 | REST and GraphQL respect ownership and roles | Endpoint permission matrix |
| MEX.06 | Private settings use the encrypted configuration backend or a restricted external secret store | Configuration backend and secret access grants |
| MEX.07 | Customer data sections minimize data | Customer section field register |
| MEX.08 | Imports and exports have access controls and retention limits | Transfer permissions and deletion schedule |
| MEX.09 | Release compatibility covers the stated Magento and PHP versions | PHP and Magento compatibility results |
