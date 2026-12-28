# Selecting controls

Use AUTH, APP, DEP, SEC, PRIV and CI as shared profiles where applicable. Add EC for commerce. Use MEX for Magento modules, MAG for installations and HYVA for themes. Use WPL for WordPress plugins, WP for installations and WOO plus EC for WooCommerce. Laravel uses LAR. Generic PHP uses shared profiles. Include WEB and infrastructure components only for deployed services according to their architecture. Exclude operator responsibilities when reviewing extensions. Reuse evidence across overlaps and assign one priority per root cause. Control totals do not represent distinct incidents.

For QUICK start with AUTH.15, DEP.03, SEC.01, PRIV.04, CI.06 and BACKUP.03 where relevant. FULL covers every selected ID. Add a unique component identifier to the plan for repeated assessments. MB 1.0 numbering differs from the original document.

- [AUTH · Identity and access](../profiles/AUTH.md) (21)
- [APP · PHP and application security](../profiles/APP.md) (30)
- [DEP · Dependencies](../profiles/DEP.md) (8)
- [SEC · Secrets](../profiles/SEC.md) (6)
- [PRIV · Privacy](../profiles/PRIV.md) (13)
- [EC · E-commerce](../profiles/EC.md) (12)
- [MEX · Magento 2 extension](../profiles/MEX.md) (9)
- [MAG · Magento 2 installation](../profiles/MAG.md) (17)
- [HYVA · Hyvä](../profiles/HYVA.md) (4)
- [WPL · WordPress plugin](../profiles/WPL.md) (5)
- [WP · WordPress installation](../profiles/WP.md) (7)
- [WOO · WooCommerce](../profiles/WOO.md) (3)
- [LAR · Laravel](../profiles/LAR.md) (13)
- [WEB · Web and production](../profiles/WEB.md) (12)
- [LINUX · Linux and PHP-FPM](../profiles/LINUX.md) (6)
- [NGINX · Nginx](../profiles/NGINX.md) (2)
- [APACHE · Apache](../profiles/APACHE.md) (2)
- [DB · MySQL and MariaDB](../profiles/DB.md) (4)
- [REDIS · Redis and Valkey](../profiles/REDIS.md) (2)
- [SEARCH · OpenSearch](../profiles/SEARCH.md) (2)
- [QUEUE · RabbitMQ](../profiles/QUEUE.md) (2)
- [VARNISH · Varnish](../profiles/VARNISH.md) (2)
- [CF · Cloudflare and CDN](../profiles/CF.md) (4)
- [DOCKER · Docker](../profiles/DOCKER.md) (5)
- [BACKUP · Backup and recovery](../profiles/BACKUP.md) (5)
- [CI · GitHub and CI/CD](../profiles/CI.md) (11)

## Specialized profiles since 1.2

Each row requires a reference for the relevant revision and date. The owner confirms applicability. Use MANUAL or BLOCKED for missing evidence and explain N/A. Share an issue_ref for the same underlying business cause. Marketplace prepares a submission internally and cannot confirm publisher approval.

- [MARKET · Magento Marketplace](../profiles/MARKET.md) (7)
- [ERP · ERP Integration](../profiles/ERP.md) (7)
- [SAAS · SaaS](../profiles/SAAS.md) (7)
- [PAY · Payment Gateway](../profiles/PAY.md) (7)
- [ADOBE · Adobe Commerce](../profiles/ADOBE.md) (7)
- [HYVAC · Hyvä Checkout](../profiles/HYVAC.md) (7)
- [SYMFONY · Symfony](../profiles/SYMFONY.md) (7)
- [LAMINAS · Laminas](../profiles/LAMINAS.md) (7)
- [REST · REST API](../profiles/REST.md) (7)
- [GQL · GraphQL](../profiles/GQL.md) (7)
- [EMAIL · Email](../profiles/EMAIL.md) (10)
- [S3 · Object Storage](../profiles/S3.md) (7)
- [CPANEL · cPanel](../profiles/CPANEL.md) (7)
- [SUPPLY · Supply Chain](../profiles/SUPPLY.md) (7)
- [AI · AI Application](../profiles/AI.md) (7)

## Metadata selection

Select one platform key from the table or a previously supported option. Automatic selection adds AUTH, APP, DEP, SEC, PRIV and CI. Extra services add only named profiles. Setting deployed adds WEB. Set "sends_email": true in metadata for any outbound mail to add EMAIL. Review [privacy and messaging](privacy.md) before freezing the plan. Manual --profiles selects exactly the specified codes. Repeated codes add no rows.

| platform | Specialized profiles |
|---|---|
| magento-marketplace | MEX, MARKET |
| erp-integration | ERP |
| saas | SAAS |
| payment-gateway | EC, PAY |
| adobe-commerce | MEX, MAG, EC, ADOBE |
| hyva-checkout | MEX, HYVA, EC, HYVAC |
| symfony | SYMFONY |
| laminas | LAMINAS |
| rest-api | REST |
| graphql | GQL |
| email | EMAIL |
| object-storage | S3 |
| cpanel | CPANEL |
| supply-chain | SUPPLY |
| ai-application | AI |

Laravel example with shared infrastructure and a payment service

```json
{"platform":"laravel","services":["SAAS","EC","PAY","REST","EMAIL"],"deployed":true}
```

## Platform profiles

Select the companion in each metadata preset to reuse the original baseline controls. Explicit --profiles selects only named tables.

- [EDGE · Cloudflare](../profiles/EDGE.md) (7) with CF
- [OVH · OVH Infrastructure](../profiles/OVH.md) (7) with LINUX
- [NGPOL · Nginx](../profiles/NGPOL.md) (7) with NGINX
- [HTTPD · Apache](../profiles/HTTPD.md) (7) with APACHE
- [FPM · PHP-FPM](../profiles/FPM.md) (7) with LINUX
- [MYSQL · MySQL](../profiles/MYSQL.md) (7) with DB
- [MARIA · MariaDB](../profiles/MARIA.md) (7) with DB
- [KV · Redis and Valkey](../profiles/KV.md) (7) with REDIS
- [OSIDX · OpenSearch](../profiles/OSIDX.md) (7) with SEARCH
- [ELASTIC · Elasticsearch](../profiles/ELASTIC.md) (7) with SEARCH
- [VCL · Varnish](../profiles/VCL.md) (7) with VARNISH
- [AMQP · RabbitMQ](../profiles/AMQP.md) (7) with QUEUE
- [K8S · Kubernetes](../profiles/K8S.md) (7) with DOCKER
- [GHA · GitHub Actions](../profiles/GHA.md) (7) with CI
- [GLCI · GitLab CI/CD](../profiles/GLCI.md) (7) with CI
- [OIDC · OAuth2 and OpenID Connect](../profiles/OIDC.md) (7) with AUTH
- [MFA · MFA and Passkeys](../profiles/MFA.md) (7) with AUTH
- [HOOK · Webhooks](../profiles/HOOK.md) (7) with REST
- [RET · Data Retention](../profiles/RET.md) (7) with PRIV
- [DR · Disaster Recovery](../profiles/DR.md) (7) with BACKUP
