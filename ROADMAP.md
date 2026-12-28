# Roadmap

Početno stanje 1.0.0 obuhvata 200 kontrola, 26 profila, 10 režima i 18 testova. Cilj je 300–350 kontrola, više od 40 profila i 12 režima, uz proveru kvaliteta svake nove kontrole. Redosled je predlog razvoja. Objavljena izdanja prati [changelog](CHANGELOG.md).

## 1.1.0 · Pouzdanost i SELF_TEST

- [x] Izbor profila po odobrenim metapodacima projekta, uz ručni izbor.
- [x] Starost i validnost dokaza, prag po kontroli, datum i razlog odbijanja.
- [x] Poređenje očekivanog Git commita sa evidencijom deploymenta.
- [x] Objedinjavanje istog nalaza kroz više profila bez gubitka kontrola.
- [x] Automatsko maskiranje poverljivih podataka u svim izlaznim formatima i sintetički testovi.
- [x] Istorija ozbiljnosti i potvrđenih promena po stabilnom ID.
- [x] Nastavak prekinutog rada uz isti projekat, okruženje, plan, politiku i reviziju.
- [x] Verzija kataloga i migracija stare osnove bez menjanja originala.
- [x] SELF_TEST proverava duplirane ID, interne veze, JSON šeme, učitavanje svih profila, kompatibilnost osnove, pokrivenost, CI za nepotpune rezultate, redakciju i usaglašenost dokumentacije sa kodom.
- [x] Najmanje 50 smislenih testova, uključujući neuspešne scenarije i regresije.

## 1.2.0 · Novi profili

Ukupno 305 kontrola u 41 profilu. [Izbor profila](references/catalog.md#izbor-preko-metapodataka).

- [x] Prvi prioritet imaju Magento Marketplace, ERP Integration, SaaS i Payment Gateway.
- [x] Adobe Commerce, Hyvä Checkout, Symfony i Laminas.
- [x] REST API, GraphQL, Email (SPF, DKIM, DMARC), Object Storage (S3 i kompatibilni servisi), cPanel, Supply Chain i AI Application (privatnost, dozvole, podaci).
- [x] Svaki profil ima vlasnika kriterijuma, primenljivost, dokaze, jedinstvene ID i testove bez dupliranja odgovornosti.

## 1.3.0 · Usklađenost

[Obim i ograničenja](references/compliance.md) — 157 odabranih referenci, 355 veza, CIS profil za Docker.

- [x] Proveriti mapiranja prema tačnim izdanjima OWASP ASVS, OWASP Top 10, OWASP API Security Top 10, CWE, CIS Benchmarks, PCI DSS, GDPR, ISO 27001 i NIST Cybersecurity Framework.
- [x] Metapodaci po kontroli obuhvataju naziv, kategoriju, obaveznost, okruženje, ozbiljnost, vrstu i rok dokaza, izdanje i oznaku zahteva.
- [x] Evidentirati nepokrivene zahteve i izuzetke. Mapiranje ne potvrđuje sertifikaciju.

## 1.4.0 · Offline HTML dashboard

[Upotreba i ograničenja](references/dashboard.md)

- [x] Svetla i tamna tema, logo i naziv organizacije, engleski i srpski jezik, bez CDN-a.
- [x] Grafikoni ozbiljnosti, istorijski trendovi, pokrivenost po komponentama i poređenje izdanja.
- [x] Pretraga i filteri nalaza, prihvaćeni rizici, rokovi i interaktivni plan ispravki.
- [x] PDF i CSV izvoz uz proveru redakcije i pristupačnosti.

## 1.5.0 · Integracije (završeno)

- [x] Potvrditi ugovore za uvoz postojećih rezultata mage-review, mb-magento-marketplace-audit, magento2-performance-audit, magento2-linter i hyva-module-compatibility.
- [x] Dodati php-testing, wp-security-review i devops-warden.
- [x] Očuvati izvor, verziju, datum i ograničenja. Objediniti duplikate i posebno prikazati neslaganja. Svaki adapter dobija sintetičku probu kompatibilnosti.

## 1.6.0 · RELEASE_REVIEW (završeno)

- [x] Pregledati dokaze o kontrolama, zavisnostima, kvalitetu koda, testovima, dokumentaciji, Marketplace kriterijumima, backupu, rollbacku i deploymentu.
- [x] Prikazati odluku, razloge, odgovorna lica i uslove za ručno odobrenje. Ne objavljivati izdanje automatski.

# Plan razvoja od v1.7.0 do v2.0.0

Polazna tačka je v1.6.0. Brojevi za naredne verzije su ciljevi. Kvota testova dopunjuje proveru ponašanja i kompatibilnosti. Svaki novi adapter, profil i režim zahteva sintetički primer, test neuspeha i dokumentovana ograničenja.

| Metrika | v1.6.0 | v1.7.0 | v1.8.0 | v1.9.0 | v2.0.0 |
|---|---:|---:|---:|---:|---:|
| Profili | 41 | 41 | 41 | 41 | 61 |
| Kontrole | 305 | 305 | 305 | 305 | 445+ |
| Režimi rada | 12 | 14 | 17 | 20 | 20+ |
| Okviri usklađenosti | 9 | 9 | 9 | 9 | 21 |
| Integracije i adapteri | 8 | 28 | 28 | 28 | 38+ |
| Automatizovani testovi | 152 | 200+ | 250+ | 300+ | 400+ |

### Principi za sva izdanja

- Osnovne funkcije rade lokalno, bez interneta i obaveznih komercijalnih servisa.
- Podrazumevani pristup je samo za čitanje. Koristi odobrene dokaze i poveži svaki zaključak sa proverljivim izvorom.
- Čuvaj privatnost. Ne šalji podatke, ne kreiraj tikete i ne menjaj spoljne sisteme bez posebnog odobrenja.
- Čovek odlučuje o prihvatanju rizika i objavljivanju. Razdvajaj nalaze, odluku CI politike i preporuku za izdanje.
- Čuvaj stabilne ID oznake, čitljivost ranijih izveštaja i mogućnost povratka na prethodnu verziju.

## 1.7.0 · Evidence Automation

**Kritičan prioritet.** Smanjiti ručnu pripremu podataka za [postojeći uvoz](references/integrations.md).

- [ ] Dodati režime `EVIDENCE_IMPORT` i `DEPENDENCY_REVIEW`.
- [ ] Implementirati 20 adaptera za postojeće, odobrene izveštaje. Ne pokretati spoljne skenere. Za svaki izvor dokumentovati podržane verzije formata i sačuvati izvornu referencu.

| Format | Izvori |
|---|---|
| JSON | Composer Audit, npm audit, pip-audit, GitHub Dependabot |
| JSON | PHPStan, PHP_CodeSniffer, Psalm, ESLint, Skylos |
| JSON | Trivy, Grype, SonarQube, Playwright, axe-core |
| JSON za SBOM | CycloneDX, SPDX |
| SARIF | GitHub Code Scanning, Semgrep |
| JUnit XML | PHPUnit, Pest |

### Evidence Registry

- [ ] Svakom dokazu dodeliti stabilni ID. Čuvati izvor, verziju alata, datum nastanka, rok važenja, Git commit, verziju projekta i SHA-256 artefakta.
- [ ] Povezati dokaz sa kontrolama, nalazima i odgovornom osobom. Evidentirati status validacije i istoriju promena.

### Dependency Reconciliation

- [ ] Za istu reviziju uporediti manifest, lock fajlove, SBOM, Dependency Graph, instalirane verzije iz CI-ja i Dependabot upozorenja.
- [ ] Za svaki paket prikazati status, razlog i izvore. Zatvaranje upozorenja zahteva posebno odobrenje.

| Status | Kriterijum |
|---|---|
| `CONFIRMED` | Upozorenje odgovara potvrđenoj verziji paketa. |
| `FIXED` | Dokazi za proveravanu reviziju potvrđuju ispravku. |
| `STALE` | Upozorenje se odnosi na zastarele podatke. |
| `CONFLICT` | Važeći izvori daju različite rezultate. |
| `UNVERIFIED` | Dokazi nisu dovoljni za zaključak. |

### Nepouzdani ulazi

- [ ] Prepoznati umetnute instrukcije i tretirati ih isključivo kao podatke. Ograničiti veličinu i dubinu JSON i XML dokumenata.
- [ ] Proveravati putanje, odbijati nedozvoljene spoljne reference, prijaviti duplikate i neispravne zapise. Proširiti redakciju poverljivih vrednosti u svim izlazima.
- [ ] Proveriti svih pet statusa na sintetičkim slučajevima, uključujući zastarelo upozorenje za pip posle ispravke i neusaglašene verzije za isti manifest.

## 1.8.0 · Risk Management & Remediation

**Kritičan prioritet.** Povezati tehničke nalaze sa poslovnim posledicama, odgovornostima i proverom ispravki.

- [ ] Dodati režime `RISK_ASSESSMENT`, `REMEDIATION_REVIEW` i `SLA_REVIEW`.
- [ ] Za procenu rizika beležiti tehničku ozbiljnost, kritičnost aplikacije, izloženost, vrstu podataka, poslovni uticaj, pouzdanost dokaza, kompenzacione kontrole i rezidualni rizik.
- [ ] Uvoziti postojeće CVSS, EPSS i CISA KEV podatke iz odobrenih izvora uz poreklo i datum.

### Security Score

- [ ] Uvesti ocenu 0–100 sa dokumentovanom formulom i podesivim težinama. Prikazati doprinos oblasti, pokrivenost, pouzdanost dokaza, broj nalaza po ozbiljnosti, prethodnu ocenu, promenu i odluku o izdanju.
- [ ] Označiti nepotpunu ocenu kada pokrivenost nije dovoljna. Testirati da ni najviša ocena ne poništava blokirajući nalaz.

| Oblast | Predložena težina |
|---|---:|
| Autentifikacija i autorizacija | 20% |
| Zaštita podataka | 15% |
| Zavisnosti i lanac snabdevanja | 15% |
| Infrastruktura | 15% |
| Bezbednost aplikacije | 15% |
| CI/CD i deployment | 10% |
| Backup i oporavak | 5% |
| Dokumentacija i procedure | 5% |

### SLA, sanacija i prihvatanje rizika

- [ ] Omogućiti podesive rokove. Početni predlog je 24 sata za Critical, 7 dana za High, 30 dana za Medium, 90 dana za Low i pojedinačna procena za Informational.
- [ ] Evidentirati odgovorna lica, prekoračenja, eskalacije, razloge odlaganja i istoriju produženja. Izvestiti o poštovanju SLA.
- [ ] Uvesti tok `OPEN → ASSIGNED → IN_PROGRESS → FIX_IMPLEMENTED → PENDING_RETEST → VERIFIED → CLOSED`. Za zatvaranje ispravke tražiti dokaz retesta.
- [ ] Definisati prelaze za `REOPENED`, `RISK_ACCEPTED`, `FALSE_POSITIVE`, `DEFERRED` i `BLOCKED`. Sačuvati istoriju odluka odvojeno od rezultata kontrole.
- [ ] Proširiti Risk Acceptance Registry vlasnikom rizika, poslovnim obrazloženjem, datumima odobrenja i isteka, kompenzacionim kontrolama, rezidualnim rizikom i istorijom odobrenja. Ponovo otvoriti nerešeni nalaz po isteku izuzetka.
- [ ] U pregledu bezbednosnog duga (Security Debt) pratiti broj i prosečnu starost nerešenih nalaza, vreme do ispravke, procenjene radne sate, ponovljene nalaze, regresije i trend po izdanjima.

## 1.9.0 · Multi-Project & Professional Reporting

**Visok prioritet.** Objediniti pregled projekata uz izolaciju klijenata i pripremiti izveštaje za različite čitaoce.

- [ ] Dodati režime `PORTFOLIO_REVIEW`, `EXECUTIVE_REPORT` i `CLIENT_REPORT`.
- [ ] Napraviti centralni offline dashboard. Porediti projekte po oceni, ozbiljnosti nalaza i trendu. Omogućiti filtriranje po tehnologiji, grupisanje po klijentu i poređenje produkcije sa stagingom.
- [ ] Prikazati istorijske trendove, prekoračene SLA rokove i rizike zajedničkih komponenti. Testirati izolaciju klijenata u prikazu, ugrađenim podacima i izvozu.

### Vizuelni identitet i izvoz

- [ ] Proširiti white-label podešavanja logotipima kompanije i klijenta, bojama, tipografijom, naslovnom stranom, podacima o revizoru, brojem izveštaja, oznakom poverljivosti, vodenim žigom, mestom za potpis i istorijom revizija dokumenta.
- [ ] Dodati direktan PDF za isporuku, DOCX za uređivanje, XLSX za registar i plan ispravki i JUnit XML za CI. Očuvati i proširiti HTML, Markdown, JSON, SARIF i CSV.
- [ ] Lokalizovati izveštaje, šablone i dashboard na srpski (latinica i ćirilica), engleski, nemački, hrvatski i bosanski.
- [ ] Pripremiti osam vrsta izveštaja i testirati redakciju za svaku publiku.

| Izveštaj | Namena |
|---|---|
| Executive Report | Poslovni uticaj i odluke za vlasnike i menadžment |
| Technical Report | Nalazi, dokazi i retest za razvojni tim |
| Infrastructure Report | Operativni prioriteti za administratore |
| Compliance Report | Pokrivenost zahteva i odstupanja za odgovorna lica |
| Developer Action Plan | Zadaci, rokovi i odgovornosti za ispravke |
| Release Readiness Report | Uslovi za ručno odobrenje izdanja |
| Client Report | Redigovani rezultati za pojedinačnog klijenta |
| Portfolio Report | Objedinjeni pregled odobrenog skupa projekata |

### Magento Extension Release Passport

- [ ] Za svaku ekstenziju generisati dokument sa nazivom modula, izdanjem i podržanim verzijama Magento i PHP okruženja.
- [ ] Povezati rezultate pregleda kvaliteta koda, Marketplace kriterijuma, zavisnosti, bezbednosti, dokumentacije, integriteta paketa, Hyvä kompatibilnosti, nadogradnje i rollbacka sa dokazima i odlukom iz [RELEASE_REVIEW](references/release-review.md).

## 2.0.0 · MB Security Audit Platform

**Strateški prioritet.** Sačuvati samostalan skill i prenosivu lokalnu instalaciju bez obavezne baze, web servera ili Dockera. Razdvojiti module kako bi se kasnije mogla dodati zasebna web aplikacija.

### Arhitektura i Policy as Code

- [ ] Zadržati SKILL.md i organizovati module po predloženoj strukturi. Za svaki modul verzionisati ugovor i dodati dokumentaciju i testove kompatibilnosti.

```text
MB-Security-Audit-Skill/
├── SKILL.md
├── core/
├── adapters/
├── profiles/
├── policies/
├── standards/
├── evidence/
├── risk/
├── reporting/
├── dashboard/
├── integrations/
├── localization/
├── schemas/
├── templates/
├── scripts/
├── tests/
├── docs/
└── licenses/
```

- [ ] Podržati verzionisane politike kompanije, projekta i okruženja. Dokumentovati redosled primene i prikazati konačna pravila korišćena za odluku.
- [ ] Pripremiti politike za Magento Marketplace ekstenzije, Magento produkcione prodavnice, WordPress i WooCommerce, Laravel SaaS aplikacije, PHP biblioteke, VPS infrastrukturu, razvojna i staging okruženja.

Predloženi primer konfiguracije za v2.0.0, sa ilustrativnim pragovima za Stagento

```yaml
project: Stagento
environment: production
policy:
  minimum_score: 90
  minimum_coverage: 95
  max_critical: 0
  max_high: 0
  require_backup: true
  require_rollback: true
  require_manual_approval: true
evidence:
  max_age_days: 30
  require_commit_match: true
reporting:
  language: sr-Latn
  formats: [html, pdf, json]
```

### Dvadeset specijalizovanih profila

- [ ] Proveriti preklapanja sa postojećih 305 kontrola, ponovo koristiti stabilne ID i dokumentovati primenljivost, vlasnika i dokaze za svaki profil.

| Profil | Oblast pregleda |
|---|---|
| Cloudflare | DNS, WAF i administrativne politike |
| OVH Infrastructure | Upravljanje VPS infrastrukturom |
| Nginx | Konfiguracione politike |
| Apache | Konfiguracione politike |
| PHP-FPM | Izolacija i upravljanje procesima |
| MySQL | Pristup i zaštita podataka |
| MariaDB | Administracija i evidencija |
| Redis / Valkey | Pristup i upravljanje podacima |
| OpenSearch | Pristup i upravljanje indeksima |
| Elasticsearch | Pristup i čuvanje podataka |
| Varnish | Pravila keširanja i privatnost |
| RabbitMQ | Korisnici i redovi poruka |
| Kubernetes | Politike i izolacija resursa |
| GitHub Actions | Dozvole i upravljanje radnim tokovima |
| GitLab CI/CD | Politike razvojnih procesa |
| OAuth2 / OpenID Connect | Upravljanje identitetima |
| MFA / Passkeys | Politike autentifikacije |
| Webhooks | Autentičnost i evidencija isporuke |
| Data Retention | Rokovi čuvanja i brisanja podataka |
| Disaster Recovery | Kontinuitet poslovanja |

- [ ] Uvesti Shared Infrastructure Review za aplikacije na istom VPS-u. Pregledati dokumentovane politike izolacije aplikacija, baza, PHP-FPM poolova, Redis i OpenSearch resursa, rezervnih kopija, administrativnih odgovornosti i zajedničkih zavisnosti.

### Dvanaest dodatnih okvira usklađenosti

- [ ] Dodati OWASP SAMM, OWASP MASVS, OWASP LLM Top 10, NIST SSDF, NIST SP 800-53 i SOC 2 Trust Services Criteria.
- [ ] Dodati ISO 27002, ISO 27701, ISO 22301, CIS Controls, NIS2 i DORA.
- [ ] Za svaki okvir proveriti tačno izdanje, primenljivost, obim mapiranja i licencna ograničenja. Prikazati nepokrivene zahteve bez tvrdnje o sertifikaciji.

### CLI i integracije

- [ ] Uvesti jedinstven CLI `mb-audit` sa komandama `self-test`, `init`, `plan`, `import`, `validate`, `report`, `compare`, `compliance`, `release-review`, `portfolio` i `export`. Tokom migracije zadržati postojeće Python komande.
- [ ] Dodati integracije za GitHub Actions, GitLab CI/CD, Bitbucket Pipelines, Azure DevOps i Jenkins.
- [ ] Dodati Jira, GitHub Issues, GitLab Issues, Slack i Microsoft Teams. Podrazumevano pripremati izveštaje i predloge zadataka lokalno. Za slanje, otvaranje tiketa i spoljne izmene tražiti eksplicitno odobrenje.

### Audit Trail i migracija sa v1.x

- [ ] Čuvati ko je pokrenuo pregled, vreme, verziju skilla, primenjenu politiku, dokaze i generisane izveštaje. Evidentirati ko je promenio status nalaza, prihvatio rizik ili odobrio izdanje.
- [ ] Omogućiti proveru integriteta evidencije i izvoz za nezavisnog revizora.
- [ ] Dodati probnu migraciju bez upisa (dry-run), automatsku proveru kompatibilnosti i rezervnu kopiju pre stvarne migracije.
- [ ] Migrirati JSON izveštaje i baseline podatke uz očuvanje originala, stabilnih ID oznaka i kompatibilnosti profila. Dokumentovati i testirati rollback na prethodnu verziju.
