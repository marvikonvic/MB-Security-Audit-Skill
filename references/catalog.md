# Izbor kontrola

Zajednički su AUTH, APP, DEP, SEC, PRIV i CI prema obimu. Za prodaju dodaj EC. Za Magento modul koristi MEX, za instalaciju dodaj MAG, za temu HYVA. WordPress dodatak koristi WPL, instalacija dodaje WP, WooCommerce dodaje WOO i EC. Laravel koristi LAR. Za generički PHP koristi zajedničke profile. WEB i komponente infrastrukture uključi samo za postavljenu uslugu i prema stvarnoj arhitekturi. Za ekstenzije izostavi odgovornost operatera. Za preklapanje koristi isti dokaz i jedan prioritet po osnovnom uzroku. Ne tumači zbir kontrola kao broj različitih incidenata.

Za QUICK započni sa AUTH.15, DEP.03, SEC.01, PRIV.04, CI.06 i po potrebi BACKUP.03. Za FULL preuzmi sve odabrane ID. U plan dodaj jedinstvenu oznaku komponente kad se ista kontrola ocenjuje više puta. Numeracija MB 1.0 razlikuje se od izvornog dokumenta.

- [AUTH · Identitet i pristup](../profiles/AUTH.md) (21)
- [APP · PHP i aplikacija](../profiles/APP.md) (30)
- [DEP · Zavisnosti](../profiles/DEP.md) (8)
- [SEC · Tajne](../profiles/SEC.md) (6)
- [PRIV · Privatnost](../profiles/PRIV.md) (6)
- [EC · E-commerce](../profiles/EC.md) (12)
- [MEX · Magento 2 ekstenzija](../profiles/MEX.md) (9)
- [MAG · Magento 2 instalacija](../profiles/MAG.md) (17)
- [HYVA · Hyvä](../profiles/HYVA.md) (4)
- [WPL · WordPress plugin](../profiles/WPL.md) (5)
- [WP · WordPress instalacija](../profiles/WP.md) (7)
- [WOO · WooCommerce](../profiles/WOO.md) (3)
- [LAR · Laravel](../profiles/LAR.md) (13)
- [WEB · Web i produkcija](../profiles/WEB.md) (12)
- [LINUX · Linux i PHP-FPM](../profiles/LINUX.md) (6)
- [NGINX · Nginx](../profiles/NGINX.md) (2)
- [APACHE · Apache](../profiles/APACHE.md) (2)
- [DB · MySQL i MariaDB](../profiles/DB.md) (4)
- [REDIS · Redis i Valkey](../profiles/REDIS.md) (2)
- [SEARCH · OpenSearch](../profiles/SEARCH.md) (2)
- [QUEUE · RabbitMQ](../profiles/QUEUE.md) (2)
- [VARNISH · Varnish](../profiles/VARNISH.md) (2)
- [CF · Cloudflare i CDN](../profiles/CF.md) (4)
- [DOCKER · Docker](../profiles/DOCKER.md) (5)
- [BACKUP · Backup i oporavak](../profiles/BACKUP.md) (5)
- [CI · GitHub i CI/CD](../profiles/CI.md) (11)


## Specijalizovani profili od 1.2

Svaki red zahteva referencu za odgovarajuću reviziju i datum. Vlasnik potvrđuje primenljivost. Za nedostajući dokaz koristi MANUAL ili BLOCKED, a za neprimenljiv uslov obrazloži N/A. Za isti poslovni uzrok koristi zajednički issue_ref. Marketplace profil je interna priprema za predaju i ne potvrđuje odobrenje izdavača.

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
- [EMAIL · Email](../profiles/EMAIL.md) (7)
- [S3 · Object Storage](../profiles/S3.md) (7)
- [CPANEL · cPanel](../profiles/CPANEL.md) (7)
- [SUPPLY · Supply Chain](../profiles/SUPPLY.md) (7)
- [AI · AI Application](../profiles/AI.md) (7)

## Izbor preko metapodataka

Izaberi jedan platform ključ iz tabele ili ranije podržanih opcija. Uz automatski izbor dodaju se zajednički AUTH, APP, DEP, SEC, PRIV i CI. Dodatne oznake u services uključuju samo navedene profile. deployed dodaje WEB. Ručni izbor --profiles uključuje tačno navedene oznake. Ponavljanje iste oznake ne dodaje nove redove.

| platform | Specijalizovani profili |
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

Primer za Laravel sa deljenom infrastrukturom i platnim servisom

```json
{"platform":"laravel","services":["SAAS","EC","PAY","REST","EMAIL"],"deployed":true}
```
