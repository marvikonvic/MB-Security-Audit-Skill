# MB Security Audit Skill

[![CI](https://github.com/marvikonvic/MB-Security-Audit-Skill/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/marvikonvic/MB-Security-Audit-Skill/actions/workflows/ci.yml)
[![v2.0.0](https://img.shields.io/badge/release-v2.0.0-08776c)](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v2.0.0)
![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11–3.14-275880)
![410 tests](https://img.shields.io/badge/SELF__TEST-410_tests-08776c)

**[Srpski](#srpski) · [English](#english)**

## Srpski

Lokalni pregled bezbednosnih kontrola za PHP aplikacije, ekstenzije i infrastrukturu. Iz odobrenih dokaza pravi registar, prati promene između izdanja i predlaže odluku za CI.

Zasnovan je na projektu [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill). MB prilagođava metodologiju radu sa prethodno prikupljenim dokazima. [Originalna Cloudflare MIT licenca](licenses/Cloudflare-MIT.txt) sačuvana je u repozitorijumu.

### Sadržaj

[Platforma](#platforma) · [Ključne funkcije](#ključne-funkcije) · [RELEASE_REVIEW](#release_review) · [Portfolio](#portfolio) · [Upravljanje rizicima](#upravljanje-rizicima) · [Uvoz dokaza](#uvoz-dokaza) · [Integracije](#integracije) · [Dashboard](#dashboard) · [Compliance](#compliance) · [Profili](#profili-u-izdanju-120) · [SELF_TEST](#self_test) · [Poređenje](#poređenje) · [Tehnologije](#tehnologije) · [Preduslovi i kompatibilnost](#preduslovi-i-kompatibilnost) · [Instalacija](#instalacija) · [Upotreba](#upotreba) · [Izveštaji i CI](#izveštaji-i-ci) · [Primeri izveštaja](#primeri-izveštaja) · [Nadogradnja](#nadogradnja) · [Česta pitanja](#česta-pitanja) · [Privatnost](#privatnost) · [Razvoj](#razvoj) · [Zasluge](#zasluge)

### Platforma

[Uputstvo za v2.0.0](docs/platform.md) obuhvata objedinjeni CLI, 9 skupova pravila, deljenu VPS infrastrukturu, evidenciju promena, integracije i migraciju sa v1.x. Lokalni rad ne zahteva bazu, server ni Docker. Instaliraj zaključane zavisnosti, uključujući PyYAML. Stare Python komande ostaju dostupne.

Dodatnih 20 profila uvodi 140 kontrola, uz očuvane prethodne identifikatore. [21 okvir](references/compliance.md) obuhvata selektovane zahteve. Sačuvaj TRAIL vrednost odvojeno od izveštaja. Prvi primer izveštaja namerno daje BLOCK. Slanje nacrta zahteva zasebno odobrenje.

~~~sh
python mb-audit self-test
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --out ../demo-v2
python mb-audit shared --reviewer QA --source assets/shared-vps.json --out ../vps-v2
~~~

### Ključne funkcije

- [445 kontrola u 61 profilu](references/catalog.md) za Magento 2, Hyvä, WordPress, WooCommerce, Laravel, PHP, trgovinu, CI i infrastrukturu.
- [20 režima rada](references/workflows.md) za savetovanje, model pretnji, brz ili potpun pregled, izmene, PR, inkrementalnu proveru, retest, usklađenost, izveštavanje, pregled izdanja i proveru paketa.
- [Pravila ocenjivanja](references/decisions.md) odvajaju ozbiljnost od pouzdanosti i prate status nezavisne provere.
- Poređenje sa odobrenom osnovom, regresije, istek izuzetaka i potvrda ispravki.
- Lokalni izveštaji, pokrivenost i odluka za CI. Pregled ne izvršava ciljnu aplikaciju i ne šalje podatke mrežom.

### RELEASE_REVIEW

Pregled izdanja objedinjuje dokaze za kontrole, zavisnosti, kvalitet koda, testove, dokumentaciju, Marketplace, backup, rollback i deployment. Za svaku oblast prikazuje vlasnika, razlog i uslov. Izdanje uvek zahteva ručno odobrenje.

```sh
python scripts/plan.py --mode RELEASE_REVIEW --project demo --env staging --revision release-2 --scope "Provera izdanja" --profiles CI DEP BACKUP --required CI.06 --out ../release-plan
python scripts/report.py --plan assets/release-plan.json --input assets/release-input.json --out ../release-demo
```

Prva komanda priprema novi plan. Druga je zasebna proba sa već popunjenim sintetičkim primerom. Kontrole prolaze (ALLOW), ali zbog izostanka dokaza za rollback preporuka je HOLD. Pogledaj RELEASE-REVIEW.md i release-review.json. [Pravila i izlazni kodovi](references/release-review.md) opisuju ručno odobrenje.

### Portfolio

[Osam vrsta izveštaja](references/portfolio.md) na srpskom (latinica i ćirilica), engleskom, nemačkom, hrvatskom i bosanskom. Dashboard poredi ocene, okruženja, rokove i zajedničke rizike. Za klijenta koristi samo CLIENT_REPORT. Filteri u internom prikazu ne uklanjaju podatke iz fajla.

PDF, DOCX, XLSX, JUnit XML, HTML, Markdown, JSON, SARIF i CSV koriste isti izbor podataka. Primer sadrži i pasoš Magento ekstenzije sa odlukom HOLD. Instaliraj zavisnosti i fontove Arial i Times New Roman ili DejaVu Sans i Serif.

~~~sh
python scripts/portfolio.py --mode PORTFOLIO_REVIEW --manifest assets/portfolio/manifest.json --out ../mb-portfolio
python scripts/portfolio.py --mode CLIENT_REPORT --client Atlas --manifest assets/portfolio/manifest.json --language sr-Latn --out ../mb-atlas
python scripts/portfolio.py --mode EXECUTIVE_REPORT --manifest assets/portfolio/manifest.json --language en --out ../mb-executive
~~~

### Upravljanje rizicima

Tri režima koriste isti [registar rizika](assets/risk/review.json) i postojeće dokaze. Prikazuju ocenu 0–100, poslovni uticaj, rokove, odgovorne osobe, istoriju odobrenja i bezbednosni dug. [Vodič](references/risk.md) opisuje težine, rokove i lokalni uvoz CVSS, EPSS i CISA KEV podataka.

```sh
python scripts/risk.py --mode RISK_ASSESSMENT --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-risk
python scripts/risk.py --mode REMEDIATION_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-fixes
python scripts/risk.py --mode SLA_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-sla
```

Sintetički primer daje 62,5/100 uz pokrivenost od 66,67%. Ocena je nepotpuna, rok je prekoračen i CI odluka ostaje BLOCK. Svaka komanda piše risk.json i zaseban Markdown izveštaj. Ocena ne odobrava izdanje.

### Uvoz dokaza

EVIDENCE_IMPORT čita 20 formata postojećih izveštaja. DEPENDENCY_REVIEW upoređuje manifest, zaključane verzije, SBOM, Dependency Graph, instalirane verzije iz CI-ja i Dependabot upozorenja za istu reviziju. [Vodič za uvoz dokaza](references/evidence.md) opisuje ugovore, ograničenja i rad sa prethodnim registrom.

```sh
python scripts/evidence.py --plan assets/evidence/demo-plan.json --bundle assets/evidence/import.json --out ../mb-evidence
python scripts/evidence.py --plan assets/evidence/demo-plan.json --bundle assets/evidence/dependencies.json --out ../mb-dependencies
```

Prvi primer uvozi dva artefakta. Drugi prikazuje STALE za sintetičko upozorenje za pip. Pregledaj registry.json i REVIEW.txt pre prenosa dokaza. Režimi ne pokreću skenere, ne menjaju CI odluku i ne zatvaraju upozorenja.

### Integracije

Osam adaptera objedinjuje odobrene JSON izvode iz postojećih pregleda. [Ugovori i primeri](references/integrations.md) opisuju pripremu podataka za svaki izvor. Za probu sa tri sintetička izveštaja pokreni

```sh
python scripts/integrations.py --plan assets/integrations-plan.json --out ../mb-review assets/integrations/mage-review.json assets/integrations/mb-magento-marketplace-audit.json assets/integrations/php-testing.json
```

U REVIEW.txt vidi se jedno neslaganje oko sadržaja arhive. Datoteka integrations.json čuva sve tri reference, verzije, datume i ograničenja. Proveri ih pre prenosa dokaza u redovni izveštaj. Uvoz ne menja CI odluku.

### Dashboard

Preuzmi [interaktivni primer](docs/examples/dashboard.html) i otvori ga lokalno. Jedan HTML fajl sadrži oba jezika, obe teme i sve potrebne resurse. Primer koristi pet sintetičkih izdanja.

| Srpski · svetla tema | English · dark theme |
|---|---|
| ![Srpski prikaz sa grafikonima](docs/images/dashboard.png) | ![English dashboard in dark mode](docs/images/dashboard-dark.png) |

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-dashboard --organization "Atlas Group" --language sr --theme light
```

Za logotip dodaj --logo sa lokalnim PNG ili JPEG fajlom. Pomoću --history možeš uključiti prethodne final.json izveštaje. Pretraži i sortiraj registar, pregledaj rokove i prihvaćene rizike, pa izvezi filtrirani CSV ili upotrebi Štampa / PDF. Izmene plana čuvaju se samo do zatvaranja ili osvežavanja stranice. [Uputstvo za dashboard](references/dashboard.md) opisuje poređenje, pristupačnost, privatnost i oba izvoza.

### Compliance

Verzija 1.3.0 povezuje odabrane kontrole sa devet izvora. Uključeni su OWASP ASVS 5.0.0, OWASP Top 10 2025, API Security Top 10 2023, CWE 4.17, CIS Docker Benchmark 1.6.0, PCI DSS 4.0.1, GDPR (EU 2016/679), ISO/IEC 27001:2022 Annex A i NIST CSF 2.0.

[Obim i uputstvo](references/compliance.md) · [Registar mapiranja](standards/crosswalk.json) · [Šema izveštaja](schemas/compliance.schema.json)

```sh
python scripts/plan.py --project demo --env staging --revision v3 --scope "Pristup i oporavak" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard ALL --out ../mb-compliance
```

Popuni registar prema uputstvu pre generisanja izveštaja. Izaberi ALL ili podskup, na primer GDPR,NIST. Izlazi COMPLIANCE.md i compliance.json prikazuju dokaze, odstupanja i nepokrivene stavke. Registar sadrži 193 reference i 426 veza. Liste Web i API Top 10 uključuju svih deset kategorija. Za ostale izvore obuhvat je selektivan. CI odluka ne potvrđuje usklađenost ili sertifikaciju.

### Profili u izdanju 1.2.0

| Oblast | Nove oznake |
|---|---|
| Prodaja i integracije | MARKET · ERP · SAAS · PAY · ADOBE · HYVAC |
| Okviri i API | SYMFONY · LAMINAS · REST · GQL |
| Infrastruktura i aplikacije | EMAIL · S3 · CPANEL · SUPPLY · AI |

Za samostalnu proveru izaberi oznake preko --profiles. Za pregled projekta koristi [mapu platformi](references/catalog.md#metadata-selection) i [kombinovani primer](assets/commerce.json). Primeri ispod prave samo radni plan.

```sh
python scripts/plan.py --project integration --env staging --revision v3 --scope "ERP i REST" --profiles ERP REST --required ERP.01 --out ../erp-review
python scripts/plan.py --project store --env staging --revision v3 --scope "Adobe Commerce" --metadata assets/commerce.json --out ../store-review
```

### SELF_TEST

Posle instalacije zavisnosti pokreni `python scripts/self_test.py` ili pozovi `$mb-security-audit SELF_TEST`. Provera koristi interne profile, šeme, dokumentaciju i sintetičke podatke. Uspeh potvrđuje rad paketa u ovom okruženju.

Za automatski izbor profila i primer sa rokom dokaza od 90 dana pokreni sledeću komandu.

```sh
python scripts/plan.py --project shop --env staging --revision v2 --scope "Magento modul i tema" --metadata assets/metadata.json --max-age-days 90 --out ../mb-v2
```

Pre ocene odobri obim. Za provere sa rokom unesi observed_on. Ako želiš usaglašavanje izdanja dodaj --expected-commit sa punim Git identifikatorom i u registar upiši deployed_commit iz odobrenog zapisa. Za nastavak i migraciju pogledaj [ugovor verzije 1.1](references/upgrade.md).

### Poređenje

| Tema | [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill#readme) | MB Security Audit Skill |
|---|---|---|
| Ulaz | Izvorni kod, izmene i model pretnji | Odobren plan, redigovani dokazi i prethodni rezultati |
| Organizacija | Pregled delova repozitorijuma i izmena | Profili platformi, komponenti i poslovnih kontrola |
| Kontinuitet | Prethodni nalazi i pregled izmena | Verzije osnove, istorija ozbiljnosti, rokovi dokaza i potvrde ispravki |
| Rezultati | Izveštaj o nalazima i ograničenjima pregleda | Registar kontrola, pokrivenost, plan ispravki i odluke ALLOW, REVIEW ili BLOCK |

Izaberi MB kada je potrebno dokumentovati koje uslove ispunjava konkretno izdanje na osnovu već prikupljenih dokaza. Formati osnove nisu predviđeni za direktnu razmenu između projekata.

### Tehnologije

Python, jsonschema, PySide6 Essentials (Qt), python-docx, XlsxWriter, JSON Schema, Markdown, HTML, JSON i SARIF 2.1.0. [Primer GitHub Actions procesa](ci/github-actions.yml) zahteva posebno pripremljen privatni runner.

### Preduslovi i kompatibilnost

| Namena | Preduslov |
|---|---|
| Ručni rad | [SKILL.md](SKILL.md), odabrani profili i [šabloni](templates/REPORT.md) |
| Automatski izveštaji | Python 3.11 ili noviji i [zavisnosti](requirements.txt). Lokalno provereno na Windowsu sa Python 3.13 |
| Preuzimanje | Git i pristup privatnom repozitorijumu |
| Integracija | Okruženje koje čita SKILL.md ili direktno pokretanje Python skripti |

Profili opisuju kriterijume. Za ocenu određene verzije platforme potreban je dokaz za tu verziju. PHP, baza i pristup produkciji nisu potrebni za primer.

### Instalacija

Kloniraj repozitorijum u direktorijum pod imenom `mb-security-audit`. Ako već imaš instaliranu kopiju, koristi drugi radni direktorijum i uporedi verzije pre zamene. Za automatsko otkrivanje smesti direktorijum sa SKILL.md u korisničku kolekciju skills i otvori novu sesiju.

```sh
git clone https://github.com/marvikonvic/MB-Security-Audit-Skill.git mb-security-audit
cd mb-security-audit
python -m venv .venv
```

U PowerShellu aktiviraj okruženje sa `.\.venv\Scripts\Activate.ps1`, a na Linuxu i macOS-u sa `. .venv/bin/activate`. Zatim pokreni sledeće komande iz korena repozitorijuma.

```sh
python -m pip install -r requirements.txt
python scripts/self_test.py
```

### Upotreba

Prvo probaj sintetički primer u novom direktorijumu. Očekivani rezultat je **PARTIAL BLOCK** sa dve završene kontrole od tri. Potvrđena je propuštena vežba oporavka. To je namerno zadati ishod primera.

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-demo
```

Za stvarni pregled napravi plan, potvrdi obim i popuni privatni input.json prema [uputstvu](references/reporting.md). Početno stanje je INTERRUPTED. Tek po završetku obrade postavi stop na NONE. Za svaku novu obradu izaberi praznu putanju koja još ne postoji.

```sh
python scripts/plan.py --project store --env staging --revision v1.2 --scope "Magento modul" --profiles MEX APP DEP SEC CI --required CI.06 --out ../mb-plan
python scripts/report.py --plan ../mb-plan/plan.json --input ../mb-plan/input.json --out ../mb-result
```

Primer poziva u sesiji sa instaliranim skillom

> $mb-security-audit FULL — Pregledaj priložene dokaze za Magento ekstenziju. Izdvoji tri najvažnije odluke i kontrole za koje nedostaje potvrda.

### Izveštaji i CI

Kada je uključen, [GitHub CI](.github/workflows/ci.yml) proverava sam paket za PR prema main i nakon svakog ažuriranja main. Pokreće SELF_TEST i proverava izlaze sintetičkog primera na Linuxu (Python 3.11–3.14) i Windowsu (3.13). Dodatni Chrome test proverava interakcije, rad bez mreže, CSV, PDF i izabrane WCAG 2.1 A/AA kriterijume. CI proverava SHA-256 pre instalacije zaključanih paketa i za zavisnosti aplikacije primenjuje prag od sedam dana od objave. Odluka o dostavljenim dokazima računa se odvojeno kroz report.py.

Otvori `report.html` ili `FINAL-REPORT.md`. Datoteka `final.json` sadrži puni registar. Sačuvaj prethodni `baseline.json` tek nakon odobrenja vlasnika. Za poređenje navedi base_ref u planu i dodaj `--baseline` sa odgovarajućom putanjom. Pokrivenost opisuje količinu završenog rada. Ne predstavlja ocenu bezbednosti.

| Izlaz uz --ci | Tumačenje |
|---|---|
| 0 ALLOW | Politika dozvoljava prolaz za dati obim |
| 1 BLOCK | Obavezni kriterijum sprečava prolaz |
| 2 REVIEW | Potrebna je odluka recenzenta |
| Greška bez odluke | Obrada nije završena. Proveri argumente, ulazne šeme i izlazni direktorijum |

Bez --ci uspešno pisanje vraća 0 čak i kada je odluka BLOCK.

### Primeri izveštaja

Snimci prikazuju početak lokalnih HTML izveštaja. Oba primera koriste izmišljene zapise i po tri kontrole. Za ceo prikaz preuzmi HTML i otvori ga lokalno.

| Magento 2 · REVIEW | Laravel · ALLOW |
|---|---|
| [![Magento · dve od tri kontrole](docs/images/magento.png)](docs/examples/magento.md) | [![Laravel · tri potvrđene kontrole](docs/images/laravel.png)](docs/examples/laravel.md) |
| [Markdown](docs/examples/magento.md) · [HTML](docs/examples/magento.html) | [Markdown](docs/examples/laravel.md) · [HTML](docs/examples/laravel.html) |
| Nedostaje potvrda kompatibilnosti sa PHP 8.4. | Za sve tri planirane kontrole postoji dokaz. |

### Nadogradnja

1. Sačuvaj prethodnu instalaciju, odobreni baseline i privatne radne fajlove odvojeno.
2. Preuzmi [paket v2.0.0](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v2.0.0), proveri SHA-256 i raspakuj u novi direktorijum. Iz korena instaliraj zavisnosti i pokreni SELF_TEST.
3. U novom pregledu koristi osnovu v1 ili v2 i odgovarajući base_ref. Proveri [migraciju](references/upgrade.md) pre odobrenja snimka kataloga 1.2.
4. Zameni instalaciju tek nakon provere. Za povratak koristi sačuvanu kopiju i njenu izvornu osnovu. Verzija 1.4 zadržava postojeće formate osnove i planova.

### Česta pitanja

**Zašto test prolazi kada demo prijavi BLOCK?** Primer namerno sadrži propuštenu obaveznu vežbu oporavka. CI proverava da odluka ostane BLOCK.

**Kako otkloniti grešku pri pisanju izveštaja?** Izaberi novu putanju za --out. Prethodni izveštaj ostaje sačuvan.

**Šta ako nedostaje jsonschema?** Aktiviraj isto virtuelno okruženje za instalaciju i izvršavanje, pa pokreni `python -m pip install -r requirements.txt` i `python -m pip check`.

**Kako postupiti ako je dokaz istekao?** Priloži aktuelan dokaz ili zabeleži MANUAL sa razlogom. Zadrži odobreni prag važenja.

**Da li automatska redakcija pokriva sve podatke?** Prepoznaje ograničen skup obrazaca. Pregledaj ulaz i svaki izlaz pre deljenja.

### Privatnost

Koristi redigovane zapise i privatne direktorijume van Git stabla. Ne prilaži stvarne tajne, lične podatke ni kompletne logove. Program ne potvrđuje autentičnost dokaza. [Bezbednosna pravila](SECURITY.md) objašnjavaju granice i poverljivu prijavu problema.

### Razvoj

[Roadmap](ROADMAP.md) · [Specifikacija](PROJECT_SPECIFICATION.md) · [Changelog](CHANGELOG.md) · [Doprinosi](CONTRIBUTING.md)

### Zasluge

MB Security Audit Skill zasnovan je na [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare je izvor metodologije za model pretnji, odvojene preglede izmena, evidenciju pokrivenosti i nezavisnu potvrdu nalaza. MB ima sopstvene profile, pravila odlučivanja i lokalni generator izveštaja.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Originalna licenca u ovom repozitorijumu](licenses/Cloudflare-MIT.txt) · [Izvor licence](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Ostali izvori](references/sources.md)

Cloudflareova licenca odnosi se na njihov materijal. Za originalne delove MB projekta nije određena zasebna licenca za distribuciju.

---

## English

[Srpski](#srpski) · [Installation](#installation) · [Usage](#usage) · [Release review](#release-review) · [Roadmap](ROADMAP.md)

MB Security Audit Skill reviews security controls for PHP applications, extensions and infrastructure locally. It builds a register from approved evidence, tracks changes between releases and recommends a CI decision.

Based on [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill), MB adapts the methodology to existing evidence. The repository preserves the [original Cloudflare MIT license](licenses/Cloudflare-MIT.txt).

### Contents

[Platform](#platform) · [Features](#features) · [Release review](#release-review) · [Portfolio reporting](#portfolio-reporting) · [Risk management](#risk-management) · [Evidence automation](#evidence-automation) · [Integrations](#integrations) · [Offline dashboard](#offline-dashboard) · [Compliance mapping](#compliance-mapping) · [Profiles](#profiles) · [Self-test](#self-test) · [Comparison](#comparison) · [Technology](#technology) · [Requirements](#requirements) · [Installation](#installation) · [Usage](#usage) · [Reports and CI](#reports-and-ci) · [Sample reports](#sample-reports) · [Upgrading](#upgrading) · [FAQ](#faq) · [Privacy](#privacy) · [Development](#development) · [Credits](#credits)

### Platform

The [v2.0.0 guide](docs/platform.md) covers the unified CLI, nine policy presets, shared VPS review, audit history, integrations and v1.x migration. Local use requires no database, server or Docker. Install the pinned dependencies including PyYAML. Existing Python commands remain available.

Twenty new profiles add 140 controls and preserve prior IDs. The [21 frameworks](references/compliance.md) cover selected requirements. Store the printed TRAIL value separately. The first report intentionally returns BLOCK. Delivering a draft requires separate approval.

~~~sh
python mb-audit self-test
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --out ../demo-v2
python mb-audit shared --reviewer QA --source assets/shared-vps.json --out ../vps-v2
~~~

### Features

- [445 controls across 61 profiles](references/catalog.md) cover Magento 2, Hyvä, WordPress, WooCommerce, Laravel, PHP, commerce, CI and infrastructure.
- [Twenty modes](references/workflows.md) cover guidance, threat modeling, quick and full reviews, changes, PRs, incremental assessments, retests, compliance, reporting, release review, package testing, evidence import, dependency review, risk, remediation and SLA reviews.
- [Assessment rules](references/decisions.md) distinguish severity from confidence and track independent review.
- Compare with an approved baseline, track regressions and expiring exceptions and verify fixes.
- Generate local reports, coverage and CI decisions without executing the target application or transmitting data over the network.

### Release review

RELEASE_REVIEW brings together evidence for controls, dependencies, code quality, tests, documentation, Marketplace, backup, rollback and deployment. Each area lists an owner, rationale and condition. Release approval always requires a person.

```sh
python scripts/plan.py --mode RELEASE_REVIEW --project demo --env staging --revision release-2 --scope "Release review" --profiles CI DEP BACKUP --required CI.06 --out ../release-plan
python scripts/report.py --plan assets/release-plan.json --input assets/release-input.json --out ../release-demo
```

The first command prepares a plan. The second independently runs a completed synthetic example. Controls pass (ALLOW), but missing rollback evidence yields HOLD. Inspect RELEASE-REVIEW.md and release-review.json. See [rules and exit codes](references/release-review.md) for manual approval.

### Portfolio reporting

[Eight report types](references/portfolio.md) support Serbian (Latin and Cyrillic), English, German, Croatian and Bosnian. Compare scores, environments, overdue work and shared risks offline. Use CLIENT_REPORT for a single recipient. Internal dashboard filters retain hidden data.

PDF, DOCX, XLSX, JUnit XML, HTML, Markdown, JSON, SARIF and CSV share the selected scope. The sample includes a Magento extension passport with a HOLD recommendation. Install dependencies and Arial and Times New Roman or DejaVu Sans and Serif.

~~~sh
python scripts/portfolio.py --mode PORTFOLIO_REVIEW --manifest assets/portfolio/manifest.json --out ../mb-portfolio
python scripts/portfolio.py --mode CLIENT_REPORT --client Atlas --manifest assets/portfolio/manifest.json --language sr-Latn --out ../mb-atlas
python scripts/portfolio.py --mode EXECUTIVE_REPORT --manifest assets/portfolio/manifest.json --language en --out ../mb-executive
~~~

### Risk management

Three modes share a [risk register](assets/risk/review.json) and existing evidence. They report a 0–100 score, business impact, deadlines, owners, approval history and security debt. See the [guide](references/risk.md) for weights, deadlines and offline CVSS, EPSS and CISA KEV imports.

```sh
python scripts/risk.py --mode RISK_ASSESSMENT --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-risk
python scripts/risk.py --mode REMEDIATION_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-fixes
python scripts/risk.py --mode SLA_REVIEW --plan assets/plan.json --input assets/input.json --risk assets/risk/review.json --out ../mb-sla
```

The synthetic example scores 62.5/100 at 66.67% coverage. The score is incomplete, one item is overdue and the CI gate remains BLOCK. Each command writes risk.json and a mode-specific Markdown report. A score cannot authorize a release.

### Evidence automation

EVIDENCE_IMPORT reads 20 existing report formats. DEPENDENCY_REVIEW compares the manifest, lockfile, SBOM, Dependency Graph, installed CI versions and Dependabot alerts for one revision. The [evidence guide](references/evidence.md) covers contracts, limitations and previous registries.

```sh
python scripts/evidence.py --plan assets/evidence/demo-plan.json --bundle assets/evidence/import.json --out ../mb-evidence
python scripts/evidence.py --plan assets/evidence/demo-plan.json --bundle assets/evidence/dependencies.json --out ../mb-dependencies
```

The first example imports two artifacts. The second reports STALE for a synthetic pip alert. Review registry.json and REVIEW.txt before transferring evidence. Neither mode runs scanners, changes CI decisions or closes alerts.

### Integrations

Eight adapters consolidate approved JSON excerpts from existing reviews. Follow the [contracts and examples](references/integrations.md) to prepare each source. Try these three synthetic reports.

```sh
python scripts/integrations.py --plan assets/integrations-plan.json --out ../mb-review assets/integrations/mage-review.json assets/integrations/mb-magento-marketplace-audit.json assets/integrations/php-testing.json
```

REVIEW.txt shows one disagreement about archive contents. The integrations.json file preserves all three references, versions, dates and limitations. Check them before transferring evidence to the main report. Import leaves the CI decision unchanged.

### Offline dashboard

Download the [interactive example](docs/examples/dashboard.html) and open it locally. One HTML file bundles both languages, both themes and all resources. The example uses five synthetic releases.

| Serbian · light theme | English · dark theme |
|---|---|
| ![Serbian charts](docs/images/dashboard.png) | ![English dashboard in dark mode](docs/images/dashboard-dark.png) |

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-dashboard --organization "Atlas Group" --language en --theme light
```

Add a local PNG or JPEG with --logo. Include prior final.json reports with --history. Search and sort the register, review deadlines and accepted risks, export filtered CSV or choose Print / PDF. Draft changes last until reload or close. The [dashboard guide](references/dashboard.md) covers comparisons, accessibility, privacy and both exports.

### Compliance mapping

Since 1.3.0, selected controls map to OWASP ASVS 5.0.0, OWASP Top 10 2025, API Security Top 10 2023, CWE 4.17, CIS Docker Benchmark 1.6.0, PCI DSS 4.0.1, GDPR (EU 2016/679), ISO/IEC 27001:2022 Annex A and NIST CSF 2.0.

[Scope and instructions](references/compliance.md) · [Crosswalk](standards/crosswalk.json) · [Report schema](schemas/compliance.schema.json)

```sh
python scripts/plan.py --project demo --env staging --revision v3 --scope "Access and recovery" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard ALL --out ../mb-compliance
```

Complete the register before reporting. Choose ALL or a subset such as GDPR,NIST. COMPLIANCE.md and compliance.json show evidence, deviations and missing items. The register contains 193 references and 426 mappings. The Web and API Top 10 lists include every category. Other sources have selective coverage. A CI decision cannot establish compliance or certification.

### Profiles

| Area | Codes added in 1.2.0 |
|---|---|
| Commerce and integrations | MARKET · ERP · SAAS · PAY · ADOBE · HYVAC |
| Frameworks and APIs | SYMFONY · LAMINAS · REST · GQL |
| Infrastructure and applications | EMAIL · S3 · CPANEL · SUPPLY · AI |

Select individual profiles with --profiles. For a project review see the [platform map](references/catalog.md#metadata-selection) and [combined example](assets/commerce.json). The following commands only create working plans.

```sh
python scripts/plan.py --project integration --env staging --revision v3 --scope "ERP and REST" --profiles ERP REST --required ERP.01 --out ../erp-review
python scripts/plan.py --project store --env staging --revision v3 --scope "Adobe Commerce" --metadata assets/commerce.json --out ../store-review
```

### Self-test

After installing dependencies, run `python scripts/self_test.py` or invoke `$mb-security-audit SELF_TEST`. The check uses internal profiles, schemas, documentation and synthetic data. A pass confirms package operation in the current environment.

For automatic profile selection and a 90-day evidence limit, run the following command.

```sh
python scripts/plan.py --project shop --env staging --revision v2 --scope "Magento module and theme" --metadata assets/metadata.json --max-age-days 90 --out ../mb-v2
```

Approve the scope before assessment. Enter observed_on for time-limited evidence. For revision matching, add --expected-commit with the full Git identifier and record deployed_commit from approved evidence. See the [1.1 contract](references/upgrade.md) for resumption and migration.

### Comparison

| Topic | [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill#readme) | MB Security Audit Skill |
|---|---|---|
| Inputs | Source code, changes and threat model | Approved plan, redacted evidence and previous results |
| Organization | Repository units and changes | Platform, component and business control profiles |
| Continuity | Earlier findings and change reviews | Baseline versions, severity history, evidence deadlines and verified fixes |
| Results | Findings and review limitations | Control register, coverage, remediation plan and ALLOW, REVIEW or BLOCK |

Use MB to document which conditions a specific release meets based on existing evidence. Baseline formats are not directly interchangeable between projects.

### Technology

Python, jsonschema, PySide6 Essentials (Qt), python-docx, XlsxWriter, JSON Schema, Markdown, HTML, JSON and SARIF 2.1.0. The [GitHub Actions example](ci/github-actions.yml) requires a separately prepared private runner.

### Requirements

| Purpose | Requirement |
|---|---|
| Manual review | [SKILL.md](SKILL.md), selected profiles and [templates](templates/REPORT.md) |
| Automated reports | Python 3.11+ and [dependencies](requirements.txt). Locally tested on Windows with Python 3.13 |
| Cloning | Git and access to the private repository |
| Integration | An environment that reads SKILL.md or direct Python execution |

Profiles describe criteria. A platform version assessment requires evidence for that version. The example requires no PHP, database or production access.

### Installation

Clone into a directory named `mb-security-audit`. If a copy is already installed, work in a different directory and compare versions before replacement. For automatic discovery put the folder containing SKILL.md in your user skills collection and start a new session.

```sh
git clone https://github.com/marvikonvic/MB-Security-Audit-Skill.git mb-security-audit
cd mb-security-audit
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in PowerShell or `. .venv/bin/activate` on Linux and macOS. Run the following commands from the repository root.

```sh
python -m pip install -r requirements.txt
python scripts/self_test.py
```

### Usage

Start with the synthetic example in a new directory. Expect **PARTIAL BLOCK** with two of three controls evaluated. A required recovery drill was intentionally missed in this scenario.

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-demo
```

For a real review create a plan, approve scope and complete the private input.json following the [reporting guide](references/reporting.md). The initial state is INTERRUPTED. Set stop to NONE only after completing the review. Choose a new output path for each run. Complete the register between the two commands.

```sh
python scripts/plan.py --project store --env staging --revision v1.2 --scope "Magento module" --profiles MEX APP DEP SEC CI --required CI.06 --out ../mb-plan
python scripts/report.py --plan ../mb-plan/plan.json --input ../mb-plan/input.json --out ../mb-result
```

Example request in a session with the skill installed

> $mb-security-audit FULL — Review the supplied evidence for a Magento extension. Highlight the three most important decisions and controls missing confirmation.

### Reports and CI

When enabled, [GitHub CI](.github/workflows/ci.yml) checks the package on PRs targeting main and updates to main. It runs SELF_TEST and checks synthetic outputs on Linux (Python 3.11–3.14) and Windows (3.13). Chrome checks interactions, offline use, CSV, PDF and selected WCAG 2.1 A/AA criteria. CI verifies SHA-256 before installing pinned packages and applies a seven-day publication threshold to application dependencies. The report.py script evaluates supplied evidence independently.

Open `report.html` or `FINAL-REPORT.md`. The complete register is in `final.json`. Retain a previous `baseline.json` as a baseline only after owner approval. For comparison supply base_ref in the plan and the matching path with `--baseline`. Coverage measures completed work. It is not a security score.

| Ordinary --ci result | Interpretation |
|---|---|
| 0 ALLOW | Policy permits passage for the given scope |
| 1 BLOCK | A mandatory criterion blocks passage |
| 2 REVIEW | A reviewer must decide |
| Error without decision | Processing failed. Check arguments, schemas and output directory |

Without --ci a successful write returns 0 even for BLOCK.

### Sample reports

Screenshots show the start of local HTML reports. Each uses three synthetic controls. Download the HTML files and open locally for the full view.

| Magento 2 · REVIEW | Laravel · ALLOW |
|---|---|
| [![Magento with two controls evaluated](docs/images/magento.png)](docs/examples/magento.md) | [![Laravel with all three controls confirmed](docs/images/laravel.png)](docs/examples/laravel.md) |
| [Markdown](docs/examples/magento.md) · [HTML](docs/examples/magento.html) | [Markdown](docs/examples/laravel.md) · [HTML](docs/examples/laravel.html) |
| PHP 8.4 compatibility needs confirmation. | Evidence covers all three controls. |

### Upgrading

1. Store the prior installation, approved baseline and private work files separately.
2. Download the [v2.0.0 package](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v2.0.0), verify SHA-256 and extract into a new directory. Install dependencies and run SELF_TEST from the root.
3. Use a v1 or v2 baseline and matching base_ref. Check [migration](references/upgrade.md) before approving a catalog 1.2 snapshot.
4. Replace the installation only after verification. Restore the saved copy with its original baseline for rollback. Version 1.4 retained previous baseline and plan formats.

### FAQ

**Why does the test pass when the demo reports BLOCK?** The example deliberately omits a mandatory recovery drill. CI verifies that the result remains BLOCK.

**How do I fix a report write error?** Choose a new --out path. Previous reports remain intact.

**What if jsonschema is missing?** Use the same virtual environment for installation and execution. Run `python -m pip install -r requirements.txt` and `python -m pip check`.

**What if evidence has expired?** Supply current evidence or record MANUAL with a reason. Keep the approved age threshold.

**Does automatic redaction cover everything?** It recognizes limited patterns. Review inputs and every output before sharing.

### Privacy

Keep redacted records in private directories outside Git. Exclude real secrets, personal data and complete logs. The program cannot confirm authenticity. See [security rules](SECURITY.md) for boundaries and confidential reporting.

### Development

[Roadmap](ROADMAP.md) · [Specification](PROJECT_SPECIFICATION.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

### Credits

MB Security Audit Skill is based on [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare provided the methodology for threat modeling, separate change reviews, coverage tracking and independent verification. MB supplies its own profiles, decision rules and local report generator.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Original license in this repository](licenses/Cloudflare-MIT.txt) · [License source](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Other sources](references/sources.md)

Cloudflare's license applies to its material. No separate distribution license has been specified for original MB components.

[Srpski](#srpski) · [English](#english)
