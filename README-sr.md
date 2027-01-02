# MB Security Audit Skill

**Srpski** · [English](README.md) · [Instalacija](#instalacija) · [Upotreba](#upotreba)

[![MIT](https://img.shields.io/badge/license-MIT-08776c)](LICENSE)
![Windows macOS Linux](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-375779)
[![v3.2.0](https://img.shields.io/badge/release-v3.2.0-08776c)](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.2.0)
![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11–3.14-275880)
![1010 tests](https://img.shields.io/badge/SELF__TEST-1010_tests-08776c)

Lokalni pregled bezbednosnih kontrola na osnovu dokaza za Magento 2, WordPress, Laravel, PHP i infrastrukturu. Napravljen za Codex i Claude Code. Ne služi za skeniranje ranjivosti ili penetraciono testiranje.

Zasnovan je na projektu [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill). MB prilagođava metodologiju radu sa prethodno prikupljenim dokazima. [Originalna Cloudflare MIT licenca](licenses/Cloudflare-MIT.txt) sačuvana je u repozitorijumu.

### Sadržaj

[Ključne karakteristike](#ključne-karakteristike) · [Ukratko u brojkama](#ukratko-u-brojkama) · [Kako se koristi](#kako-se-koristi) · [Izbor načina rada](#izbor-načina-rada) · [Prvi pregled](#prvi-pregled) · [Pravila i evidencija](#pravila-i-evidencija) · [Ključne funkcije](#ključne-funkcije)

[RELEASE_REVIEW](#release_review) · [Portfolio](#portfolio) · [Upravljanje rizicima](#upravljanje-rizicima) · [Uvoz dokaza](#uvoz-dokaza) · [Integracije](#integracije) · [Dashboard](#dashboard) · [Compliance](#compliance) · [Profili](#profili) · [SELF_TEST](#self_test)

[Poređenje](#poređenje) · [Tehnologije](#tehnologije) · [Preduslovi i kompatibilnost](#preduslovi-i-kompatibilnost) · [Instalacija](#instalacija) · [Upotreba](#upotreba) · [Izveštaji i CI](#izveštaji-i-ci) · [Primeri izveštaja](#primeri-izveštaja) · [Nadogradnja](#nadogradnja) · [Česta pitanja](#česta-pitanja)

[Privatnost](#privatnost) · [Razvoj](#razvoj) · [Zašto koristiti ovaj Skill?](#zašto-koristiti-ovaj-skill) · [Podržane verzije i provera izdanja](#podržane-verzije-i-provera-izdanja) · [Doprinos i podrška](#doprinos-i-podrška) · [Zasluge](#zasluge) · [Licenca](#licenca)

### Ključne karakteristike

Koristi odobrene dokaze da utvrdiš šta nedostaje, odrediš odgovorne osobe i uporediš izdanja.

| Oblast | Mogućnosti |
|---|---|
| [Potrošnja tokena](docs/context-budget.md) | Učitaj samo procedure potrebne za izabrani režim. Python lokalno obrađuje dokaze. Rezultati se sažimaju uz ID kontrola i reference na fajlove umesto ponavljanja logova. Verifikovane rezultate koristi ponovo samo ako su klijent, obim, okruženje, revizija, pravila i dokazi isti. Ponovo proveri rokove i ovlašćenja. Merenje obuhvata svih 20 režima. |
| [Preciznost dokaza](docs/precision.md) | Pet nivoa pouzdanosti nezavisnih od ozbiljnosti nalaza. U precision.json proveri pojedinačne bodove, stope po kontroli i profilu i ponovo otvorene nalaze. Odluka vlasnika o lažno pozitivnom nalazu zahteva podudaranje dokaza, kriterijuma i revizije. |
| [Pouzdanost ocene](docs/scoring.md) | Uz ponderisanu ocenu vidiš pokrivenost, pouzdanost nalaza, obavezne provere koje nedostaju i preporuku za izdanje. Rezultat 100/100 uz 42% pokrivenosti i osam obaveznih provera bez dokaza ostaje INCOMPLETE uz preporuku HOLD. CI odluka ostaje zasebna. |
| [Kvalitet kontrola](docs/control-quality.md) | Svaka kontrola navodi potrebne dokaze. Za izabrani obim dobijaš korake za proveru, ispravku i ponovni test. Ishodi su PASS, FAIL, WARN, MANUAL, BLOCKED, SKIPPED i N/A. Povezani nalazi sa istom odlukom mogu da se grupišu. Jedan dokaz može da podrži više nezavisnih odluka. Skill sprečava dvostruko bodovanje, čuva ID i prethodne rezultate i otkriva obavezna polja koja nedostaju i nevažeće veze. |
| [Verzionisane specifikacije](docs/specifications.md) | Svih 455 kontrola ima pojedinačno pregledane i verzionisane specifikacije, uključujući 89 [P0 kontrola](docs/specifications.md#review-inventory), 49 [Magento i eCommerce kontrola](docs/specifications.md#commerce-review), 35 [kontrola za WordPress i PHP okvire](docs/specifications.md#framework-review), 32 [kontrole infrastrukture](docs/specifications.md#infrastructure-review) i 250 [specijalizovanih kontrola](docs/specifications.md#specialized-review). Za jednu kontrolu koristi `python mb-audit context QUICK --control APP.29 --context detailed`. |
| [Poverenje i privatnost](docs/evidence-trust.md) | Skill označava sumnjiva uputstva u logovima, izveštajima, komentarima i metapodacima. Maskira prepoznatljive obrasce pristupnih podataka, proverava integritet paketa i odvaja podatke klijenata. Pregled ostaje u odobrenom obimu. Važne odluke donose vlasnici. Lokalni zahtevi za odobrenje se odbijaju, a spoljno slanje je isključeno. |
| [Tehnologije](references/catalog.md) | Magento 2, Adobe Commerce, Hyvä, WordPress, WooCommerce, PHP, Laravel, Symfony, Laminas, REST, GraphQL, webhook integracije, AI aplikacije, MFA i pristupni ključevi. Infrastruktura obuhvata Linux, Docker, Kubernetes, Nginx, Apache, MySQL, MariaDB, Redis, OpenSearch, Elasticsearch, Cloudflare, OVH, GitHub Actions i GitLab CI/CD. Za Mage-OS proveri koje Magento kontrole važe jer nema zasebnog profila. |
| [Usklađenost i privatnost](#compliance) | Poveži kontrole sa odabranim zahtevima i utvrdi koji dokazi nedostaju. Pregledaj evidenciju obrade, čuvanja i brisanja podataka, starosna pravila pri registraciji, marketinške saglasnosti i odjavu sa liste. Uz GDPR postoje dodatne provere privatnosti za COPPA, CCPA/CPRA i švajcarski FADP. |
| [Automatizacija dokaza](#uvoz-dokaza) | Uvezi postojeće izveštaje i sačuvaj poreklo, SHA-256 otiske i istoriju. Pronađi duplikate, neslaganja i zastarele dokaze. Uporedi podatke o zavisnostima, pregledaj SBOM u formatima CycloneDX ili SPDX, odstupanja konfiguracije i rokove prestanka podrške. |
| [Rizici i sanacija](#upravljanje-rizicima) | Prati ponderisanu ocenu od 0 do 100 uz pokrivenost i kompletnost pregleda. Odredi prioritete prema ozbiljnosti i poslovnom uticaju. Evidentiraj kritične resurse, SLA rokove, kašnjenja, izuzetke, prihvaćene rizike i budžete. Uporedi napredak i proveri ispravke. |
| [Izveštavanje](#izveštaji-i-ci) | Pretražuj i filtriraj offline dashboard, pregledaj istoriju i poredi rezultate. Prilagodi logo i boje izveštaja za klijente, upravu i tehničke timove. Formati obuhvataju HTML, Markdown, PDF, DOCX, XLSX, CSV, JSON, SARIF i JUnit. Izveštaji i dashboard podrazumevano su na engleskom. Za svaki zasebno možeš izabrati srpsku latinicu. |
| [Magento Professional](references/commerce.md) | Pregledaj pasoše ekstenzija, Marketplace prijave, kompatibilnost verzija, zavisnosti, checkout, plaćanja, podatke kupaca, ACL, CSP, API dozvole i konfiguraciju. Uključi Hyvä i Hyvä Checkout gde se koriste i proceni spremnost za izdanje. |
| [Automatizacija i integracije](#integracije) | Koristi `mb-audit` CLI, Python SDK v1, verifikovani modularni Engine i pregledane opcione dodatke. Prati kalendar, raspored provera, lokalna obaveštenja i trendove. Pripremi nacrte za GitHub Issues, GitLab Issues, Jira, Slack i Teams. Odvojeno prikaži procenu, pravila, odluku CI-a i preporuku za izdanje. |
| [Portfolio](#portfolio) | Uporedi projekte i trendove kroz izdanja, pregledaj deljenu infrastrukturu i VPS resurse i izdvoji izveštaj za svakog klijenta. Prati promene kroz inkrementalne preglede i ponovne provere. |
| [Instalacija i pouzdanost](#instalacija) | Koristi Codex ili Claude Code na Windowsu, macOS-u ili Linuxu. Prenosivi paket radi bez Docker-a, baze podataka i web servera. Proveri potpisane kontrolne sume, ponovljivost builda i SELF_TEST. Sačuvaj rezervne kopije za migraciju i povratak na prethodnu verziju. Osnova je [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill) sa MIT licencom. |

### Ukratko u brojkama

| Karakteristika | Vrednost |
|---|---:|
| Bezbednosne kontrole | **455** |
| Profili i kombinovani obuhvati | **96** (61 osnovni + 15 za e-trgovinu + 20 za infrastrukturu) |
| Okviri i propisi za proveru usklađenosti | **36** |
| Odabrane reference | **238** |
| Veze između referenci i kontrola | **546** |
| Režimi rada | **20** |
| Tipovi profesionalnih izveštaja | **18** |
| Jezici profesionalnog izvoza | **13** |
| Automatizovani testovi | **1010** |
| Početne instrukcije u `SKILL.md` | **607 tokena** |
| Smanjenje početnih instrukcija od v3.0.0 | **63%** (1.644 → 607) |
| Smanjenje obima instrukcija u četiri česta režima | **54–71%** |
| Podržani operativni sistemi | **3** |
| Obavezni eksterni servisi tokom rada | **0** |
| Licenca | **MIT** |

[Merenje](docs/context-budget.md) obuhvata fajlove sa instrukcijama uz `o200k_base`. Raspon od 54–71% odnosi se na QUICK, COMPLIANCE, RELEASE_REVIEW i CLIENT_REPORT u poređenju sa v3.0.5. Stvarna potrošnja sesije zavisi i od dokaza, izlaza alata i razgovora.

### Kako se koristi

Posle [instalacije](#instalacija) otvori Codex ili Claude Code i navedi režim, odobreni obim i željeni rezultat. Za početak koristi priložene sintetičke podatke. Možeš da isprobaš neki od sledećih zahteva.

1. **Provera instalacije** — „Pokreni MB Security Audit Skill u režimu SELF_TEST. Prikaži verziju, broj testova i eventualne greške. Završi posle provere.“
2. **Probni pregled** — „Pokreni QUICK sa priloženim fajlovima `assets/plan.json` i `assets/input.json`. Evidentiraj QA kao recenzenta. Sačuvaj izveštaj u novom privatnom direktorijumu i objasni očekivani rezultat BLOCK.“
3. **Plan za Magento** — „Pripremi plan za demo izdanje r1 u staging okruženju sa profilima MAG, MEX i HYVA i opcijom `--guidance`. Navedi dokaze potrebne za checkout i administratorski pristup. Ostavi neproverene stavke otvorene i ne pokreći prodavnicu.“

Komande za terminal pronaći ćeš u odeljcima [Prvi pregled](#prvi-pregled) i [Upotreba](#upotreba).

### Izbor načina rada

Ovaj repozitorijum sadrži **samostalni Skill v3.2.0**. Posle instalacije možeš da radiš lokalno, bez Docker okruženja, baze podataka i web servera. Za prvi primer dovoljni su priloženi sintetički podaci. Za pregled svog projekta pripremi odobreni obim, oznaku izdanja i dokaze koji se odnose na to izdanje.

Koristi `--profiles BUILD API --guidance` za [20 produkcionih provera](docs/production.md). Svaka kontrola ima jedan red za dokaze. Za uži pregled izaberi pojedinačne provere poput `BUILD.01` ili `API.02`.

[Regresione provere](docs/regression.md) obuhvataju 12 nezavisno pregledanih sintetičkih scenarija. SELF_TEST proverava da li su obavezni testovi i dalje prisutni. CI zasebno proverava devet ciljanih mutacija.

[Provereni inkrementalni kontekst](docs/cache.md) prikazuje promenjene kontrole, zavisne rezultate i otvorene stavke. Za ponovno korišćenje potrebno je važeće odobrenje operatera. Na sintetičkom primeru sa 20 kontrola kontekst je smanjen sa 1.096 na 380 tokena (65,3%). Ušteda zavisi od pregleda.

Verzija v3.2.0 donosi [rezultate provera, ograničenja i uputstvo za ponavljanje testova](docs/validation.md).

Verzija v3.1.11 proširuje [provere kompatibilnosti i merenje performansi](docs/performance.md).

Verzija v3.1.10 uvodi [maskiranje podataka i proveru izvoza za klijenta](docs/redaction.md). Za dodatno maskiranje internih izveštaja koristi `--redaction strict`. Za jednog klijenta koristi `export --client Atlas` uz proveren manifest. Potpune zapise i trag provere čuvaj privatno.

Pogledaj [vođeni pregled](docs/workflows.md). Probaj `python mb-audit guide "Proveri Magento 2 ekstenziju"`. Potvrdi obim pre pravljenja plana. Koristi `checklist` za dokaze koji nedostaju, `explain APP.29` za objašnjenje odluke i `resume` za poređenje proverenih pregleda.

| Želim da… | Odakle da krenem |
|---|---|
| Proverim da li je Skill ispravno instaliran | [Instalacija](#instalacija) i [SELF_TEST](#self_test) |
| Proverim jednu ekstenziju ili aplikaciju | [Izbor profila](#profili) i [radni plan](#upotreba) |
| Odlučim šta još treba uraditi pre objave | [RELEASE_REVIEW](#release_review) i uslovi za ručno odobrenje |
| Pregledam dokaze za više projekata | [Portfolio](#portfolio) za interni pregled i `CLIENT_REPORT` za jednog klijenta |
| Pokrenem CLI u kontejneru | Engine i Docker su u razvoju |

Komande za lokalnu proveru rade bez Docker-a i posebne Engine instalacije. Pogledaj [vodič za proveru i nadogradnju](docs/readiness.md).

Posle instalacije pokreni sledeće komande iz korena paketa. Komanda ci proverava instalaciju, probnu migraciju i SELF_TEST. Rezultat je odvojen od odluke o projektu.

~~~sh
python mb-audit version
python mb-audit doctor
python mb-audit engine-check
python mb-audit integrity
python mb-audit upgrade-check
python mb-audit ci
~~~

Skill v3.2.0 uključuje [provereni paket Engine modula](docs/engine.md) iz razvojnog snimka verzije 2.1.0. Komanda engine-check poredi odluke u osam sintetičkih scenarija bez pristupa registru. Postojeće komande i svih 455 kontrola ostaju dostupni.

Komandom [evidence-review](references/evidence.md) proveri integritet uvoza, šest faktora kvaliteta, neslaganja i rokove važenja. Zabeleži nezavisne odluke o dokazima. Obavezno čuvanje važi za sve verzije dokaza. Fajlovi ostaju na svom mestu.

Komandom [business-review](references/risk.md) poveži nalaze sa resursima i dobavljačima, proveri odluke vlasnika rizika i vidi kako se računa preostali rizik. Izveštaj prikazuje koliko novca i radnih sati nedostaje za sanaciju. CI odluka ostaje nepromenjena.

Komandom [privacy-review](references/privacy.md) prati aktivnosti obrade, evidencije ROPA i procene uticaja DPIA uz izabrane kontrole. Izveštaj prikazuje istekle preglede, dokaze koji nedostaju i nerešene rizike obrade.

[Magento Professional](references/commerce.md) donosi 15 kombinovanih profila za trgovinu. Proveri Extension Passport uz tačan ZIP modul i pregledaj odobrene Marketplace dokaze odvojeno od odluke o izdanju. M2-ALL koristi 177 jedinstvenih kontrola.

[Cloud & Infrastructure](references/infrastructure.md) obuhvata 20 infrastrukturnih profila. Izaberi ih pomoću INFRA-ALL. Komanda infrastructure-review poredi odobrene lokalne inventare, konfiguraciju, SPDX ili CycloneDX, OpenVEX zapise, rokove podrške i poreklo paketa.

[Continuous Review](references/continuous-review.md) donosi lokalni kalendar, zakazivanje provera, praćenje trendova i upozorenja za propuštene provere, istek dokaza i rokove sanacije. Uvezi calendar.ics u kalendar i koristi prethodno provereno stanje da izbegneš ponovljena obaveštenja.

### Prvi pregled

Posle [instalacije](#instalacija) pokreni komande iz korena repozitorijuma. Za svako pokretanje izaberi nove izlazne putanje. U primeru je `QA` oznaka recenzenta. Za svoj pregled upiši oznaku osobe koja ga pokreće.

~~~sh
python mb-audit self-test
python mb-audit report --reviewer QA --plan assets/plan.json --input assets/input.json --out ../demo-v2
python mb-audit shared --reviewer QA --source assets/shared-vps.json --out ../vps-v2
~~~

Primer namerno daje `Assessment BLOCK Policy BLOCK`. [CLI vodič](docs/platform.md) objašnjava devet skupova pravila i migraciju sa v1.x. [Mapiranje 36 okvira](references/compliance.md) pokriva odabrane zahteve.

**Kako da pročitaš rezultat**

1. SELF_TEST proverava paket. Očekuj 1010 uspešnih testova.
2. Otvori `../demo-v2/report.html`. Kontrola `BACKUP.01` je prošla, `BACKUP.02` čeka ručnu proveru, a `BACKUP.03` beleži propuštenu vežbu oporavka. Dve od tri kontrole su ocenjene. Zato je pokrivenost 66,67%, iako je samo jedna kontrola prošla.
3. U `../demo-v2/REMEDIATION-PLAN.md` pronađi predloženu ispravku. Za ponovnu proveru pripremi novi zapis o uspešnom vraćanju podataka.
4. U `../vps-v2/shared.json` pogledaj zašto je odluka `REVIEW`. Aplikacije Shop i News dele isti obim rezervnih kopija, a prijavile su različite verzije PHP-a. Proveri sa administratorom da li je to planirano.

### Pravila i evidencija

`final.json` čuva rezultat pregleda. U `policy.json` uporedi `assessment` i `policy_gate`. Za svako provereno pravilo vidiš očekivanu i zabeleženu vrednost, izvor pravila i ishod. Stroža pravila mogu zaustaviti izdanje čak i kada su same kontrole prošle.

Pravila se primenjuju redom od podrazumevanih vrednosti preko [izabranog skupa](policies/presets.json), kompanije i projekta do okruženja. Kasniji sloj zamenjuje samo polja koja izričito navede. [Primer za produkciju](policies/example-commerce.json) prikazuje strukturu konfiguracije. Za sopstveni projekat prilagodi identifikatore i odobri pragove pre pregleda.

Sačuvaj vrednost `TRAIL` koju ispiše komanda `report` u odvojenom, pouzdanom zapisu. U sledećoj komandi zameni `SAVED_DIGEST` tom vrednošću. Komanda `shared` ispisuje sopstvenu vrednost za drugi direktorijum.

```sh
python mb-audit verify --folder ../demo-v2 --anchor SAVED_DIGEST --out ../demo-v2-trail.json
```

Rezultat `VERIFIED` potvrđuje da se fajlovi podudaraju sa sačuvanim otiskom. Identitet recenzenta i tačnost dostavljenih dokaza proveravaju se zasebno. Izvoz evidencije čuvaj van direktorijuma koji proveravaš.

### Ključne funkcije

- Za [registraciju, privatnost i e-poštu](references/privacy.md) koristi PRIV i EMAIL. U metapodacima postavi "sends_email": true da se EMAIL uključi automatski. Provera dokaza ne potvrđuje pravnu usklađenost.
- [455 kontrola u 61 profilu](references/catalog.md) za Magento 2, Hyvä, WordPress, WooCommerce, Laravel, PHP, trgovinu, CI i infrastrukturu.
- [20 režima rada](references/workflows.md) za savetovanje, model pretnji, brz ili potpun pregled, izmene, PR, inkrementalnu proveru, retest, usklađenost, izveštavanje, pregled izdanja i proveru paketa.
- [Pravila ocenjivanja](references/decisions.md) odvajaju ozbiljnost od pouzdanosti i prate status nezavisne provere.
- Poređenje sa odobrenom osnovom, regresije, istek izuzetaka i potvrda ispravki.
- Lokalni izveštaji, pokrivenost i odluka za CI. Pregled ne izvršava ciljnu aplikaciju i ne šalje podatke mrežom.

Uz `plan --guidance` dobijaš [uputstva za izabrane kontrole](docs/control-quality.md), potrebne dokaze, kriterijume i korake za ponovnu proveru. Jedan odobreni dokaz može da podrži više nezavisnih odluka.

[Poverenje u dokaze](docs/evidence-trust.md) obuhvata odluke vlasnika i nezavisnu potvrdu identiteta. Pregledaj `evidence-conflicts.json` kada postoji. Lokalni zahtevi za odobrenje se uvek odbijaju. Rezultat procene i odluka CI-a ostaju odvojeni.

### RELEASE_REVIEW

Pregled izdanja objedinjuje dokaze za kontrole, zavisnosti, kvalitet koda, testove, dokumentaciju, Marketplace, backup, rollback i deployment. Za svaku oblast prikazuje vlasnika, razlog i uslov. Izdanje uvek zahteva ručno odobrenje.

```sh
python scripts/plan.py --mode RELEASE_REVIEW --project demo --env staging --revision release-2 --scope "Provera izdanja" --profiles CI DEP BACKUP --required CI.06 --out ../release-plan
python scripts/report.py --plan assets/release-plan.json --input assets/release-input.json --out ../release-demo
```

Prva komanda priprema novi plan. Druga je zasebna proba sa već popunjenim sintetičkim primerom. Kontrole prolaze (ALLOW), ali zbog izostanka dokaza za rollback preporuka je HOLD. Pogledaj RELEASE-REVIEW.md i release-review.json. [Pravila i izlazni kodovi](references/release-review.md) opisuju ručno odobrenje.

### Portfolio

[18 vrsta izveštaja](references/portfolio.md) dostupno je u 13 jezičkih varijanti. Profil brenda klijenta može da zameni zajedničku naslovnu stranu i istoriju dokumenta. Široke HTML tabele možeš da pomeraš tastaturom. Dashboard poredi ocene, okruženja, rokove i zajedničke rizike. Za klijenta koristi samo CLIENT_REPORT. Filteri u internom prikazu ne uklanjaju podatke iz fajla.

PDF, DOCX, XLSX, JUnit XML, HTML, Markdown, JSON, SARIF i CSV koriste isti izbor podataka. Primer sadrži i pasoš Magento ekstenzije sa odlukom HOLD. Instaliraj zavisnosti i fontove Arial i Times New Roman ili DejaVu Sans i Serif.

~~~sh
python scripts/portfolio.py --mode PORTFOLIO_REVIEW --manifest assets/portfolio/manifest.json --out ../mb-portfolio
python scripts/portfolio.py --mode CLIENT_REPORT --client Atlas --manifest assets/portfolio/manifest.json --language sr-Latn --out ../mb-atlas
python scripts/portfolio.py --mode PORTFOLIO_REVIEW --client Atlas --type deadlines --manifest assets/portfolio/manifest.json --language sr-Latn --out ../mb-deadlines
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

Preuzmi [interaktivni primer](docs/examples/dashboard.html) i otvori ga lokalno. Jedan HTML fajl sadrži oba jezika, obe teme i sve potrebne resurse. Primer sa pet sintetičkih izdanja otvara se na engleskom. Izaberi **Serbian** za srpski prikaz ili **English** za povratak na engleski.

| v2.0.2 · svetla tema | v2.0.2 · tamna tema |
|---|---|
| [![Dashboard na engleskom u svetloj temi](docs/images/dashboard.png)](docs/examples/dashboard.html) | [![Dashboard na engleskom u tamnoj temi](docs/images/dashboard-dark.png)](docs/examples/dashboard.html) |

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-dashboard --organization "Atlas Group" --language sr-Latn --dashboard-language sr-Latn --theme light
```

Za logotip dodaj --logo sa lokalnim PNG ili JPEG fajlom. Pomoću --history možeš uključiti prethodne final.json izveštaje. Pretraži i sortiraj registar, pregledaj rokove i prihvaćene rizike, pa izvezi filtrirani CSV ili upotrebi Štampa / PDF. Izmene plana čuvaju se samo do zatvaranja ili osvežavanja stranice. [Uputstvo za dashboard](references/dashboard.md) opisuje poređenje, pristupačnost, privatnost i oba izvoza.

### Compliance

Katalog povezuje **36 okvira i propisa** sa bezbednosnim kontrolama kroz **238 odabranih referenci i 546 veza**. Tabela prikazuje oznake koje možeš da koristiš uz `--standard`. Tačna izdanja i ograničenja obuhvata nalaze se u [vodiču](references/compliance.md).

[Pregled mapiranja](references/compliance.md#mapping-trace) povezuje 313 od 455 lokalnih kontrola. Devet izabranih referenci nema mapiranje. Od 546 veza, 12 pruža samo kontekst. U `COMPLIANCE.md` su prikazane praznine, a u `compliance.json` verzije kontrola, obrazloženja, potrebni dokazi i promene u odnosu na prethodni pregled. Uspešan CI ne potvrđuje usklađenost.

| Oblast | Izvori i oznake za CLI |
|---|---|
| Aplikacije i kvalitet softvera | OWASP ASVS `ASVS`, OWASP Top 10 `TOP10`, OWASP API Security Top 10 `API10`, MITRE CWE `CWE`, OWASP SAMM `SAMM`, OWASP MASVS `MASVS`, OWASP Top 10 for LLM Applications `LLM10` |
| Razvoj i lanac isporuke | NIST SP 800-218 `SSDF`, `SLSA`, OpenSSF Scorecard `SCORECARD`, EU Cyber Resilience Act `CRA` |
| Infrastruktura i oblak | CIS Docker Benchmark `CIS`, CIS Critical Security Controls `CISCONTROLS`, CSA Cloud Controls Matrix `CSACCM`, ISO/IEC 27017 `ISO27017`, ISO/IEC 27018 `ISO27018` |
| Bezbednost i otpornost | ISO/IEC 27001 Annex A `ISO27001`, ISO/IEC 27002 `ISO27002`, ISO 22301 `ISO22301`, ISO/IEC 27005 `ISO27005`, ISO/IEC 27035-1 `ISO27035`, NIST CSF `NIST`, NIST SP 800-53 `SP80053`, NIST SP 800-171 `SP800171` |
| Privatnost | `GDPR`, ISO/IEC 27701 `ISO27701`, NIST Privacy Framework `NISTPF`, Zakon o zaštiti podataka o ličnosti Srbije `ZZPL` |
| Upravljanje veštačkom inteligencijom | ISO/IEC 42001 `ISO42001`, ISO/IEC 23894 `ISO23894`, NIST AI RMF `AIRMF`, EU AI Act `AIACT` |
| Plaćanja, revizija i regulativa | PCI DSS `PCI`, AICPA Trust Services Criteria `SOC2`, Direktiva EU 2022/2555 `NIS2`, Uredba EU 2022/2554 `DORA` |

[Obim i uputstvo](references/compliance.md) · [Registar mapiranja](standards/crosswalk.json) · [Šema izveštaja](schemas/compliance.schema.json)

```sh
python scripts/plan.py --project demo --env staging --revision v3 --scope "Pristup i oporavak" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard ALL --out ../mb-compliance
```

Izaberi `ALL` ili uži skup kao što je `--standard GDPR,NIST`. Pre izrade izveštaja popuni registar. Fajlovi `COMPLIANCE.md` i `compliance.json` prikazuju dokaze, odstupanja i nepokrivene stavke. OWASP Top 10 i API Security Top 10 obuhvataju svih deset kategorija. Ostali izvori su delimično pokriveni. Odluka CI-a ne potvrđuje usklađenost niti predstavlja sertifikat.

### Profili

| Oblast | Primeri oznaka |
|---|---|
| Prodaja i integracije | MARKET · ERP · SAAS · PAY · ADOBE · HYVAC |
| Okviri i API | SYMFONY · LAMINAS · REST · GQL |
| Infrastruktura i aplikacije | EMAIL · S3 · CPANEL · SUPPLY · AI |
| Magento i WordPress | MEX · MAG · HYVA · WPL · WP · WOO |
| VPS i web serveri | OVH · FPM · NGPOL · HTTPD · EDGE |
| Baze, keš i pretraga | MYSQL · MARIA · KV · OSIDX · ELASTIC |
| Isporuka i identitet | GHA · GLCI · OIDC · MFA · HOOK |
| Privatnost i oporavak | PRIV · RET · BACKUP · DR |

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
| Automatski izveštaji | Python 3.11–3.14 i [zavisnosti](requirements.txt). Lokalno provereno na Windowsu sa Python 3.13 |
| Preuzimanje | [ZIP arhiva](https://github.com/marvikonvic/MB-Security-Audit-Skill/archive/refs/heads/main.zip) ili Git za kloniranje |
| Integracija | Okruženje koje čita SKILL.md ili direktno pokretanje Python skripti |

Profili opisuju kriterijume. Za ocenu određene verzije platforme potreban je dokaz za tu verziju. PHP, baza i pristup produkciji nisu potrebni za primer.

### Instalacija

[Vodič za bezbednost i poreklo dokaza](docs/hardening.md) obuhvata privatni izvoz, proveru instalacije i nezavisnu proveru otisaka ulaznih fajlova. Opcioni režim `--offline-strict` za procene zahteva provereno Linux okruženje sa izolacijom na nivou kernela i potpisanim dokazom o izdanju. Uobičajen offline rad ostaje dostupan na sve tri platforme.

Izaberi instalaciju pomoću asistenta ili ručnu instalaciju. Za rad u terminalu dovoljan je ručni postupak. Instaliraj ceo paket sa skriptama, profilima i šemama. Fajl `SKILL.md` treba da se nalazi direktno u direktorijumu `mb-security-audit`.

#### Codex

U lokalnoj sesiji sa pristupom fajlovima i terminalu pošalji sledeći zahtev.

> Instaliraj mi MB Security Audit Skill iz https://github.com/marvikonvic/MB-Security-Audit-Skill u `~/.agents/skills/mb-security-audit/`. Preuzmi ceo sadržaj grane main. Ako već postoji instalacija, sačuvaj je i izbegni duplikat. Pripremi zasebno Python okruženje, instaliraj zaključane zavisnosti iz requirements.txt uz proveru heševa, pokreni `python -m pip check` i `python scripts/self_test.py`. Prikaži putanju, verziju i rezultat.

U novoj sesiji pozovi `$mb-security-audit SELF_TEST`. [Uputstvo za Codex](https://developers.openai.com/codex/skills/)

#### Claude Code

U terminalu otvori Claude Code i pošalji sledeći zahtev.

> Instaliraj mi MB Security Audit Skill iz https://github.com/marvikonvic/MB-Security-Audit-Skill u `~/.claude/skills/mb-security-audit/` za sve moje projekte. Preuzmi ceo sadržaj grane main i sačuvaj eventualnu prethodnu instalaciju. Pripremi zasebno Python okruženje, instaliraj zaključane zavisnosti iz requirements.txt uz proveru heševa, pokreni `python -m pip check` i `python scripts/self_test.py`. Prikaži putanju, verziju i rezultat.

U novoj sesiji pozovi `/mb-security-audit SELF_TEST`. [Uputstvo za Claude Code](https://code.claude.com/docs/en/skills)

Za instalaciju samo u jednom projektu koristi `.agents/skills/mb-security-audit/` za Codex ili `.claude/skills/mb-security-audit/` za Claude Code u korenu projekta. Znak `~` označava korisnički direktorijum.

#### Ručna instalacija

Raspakuj ZIP, preimenuj direktorijum koji sadrži `SKILL.md` u `mb-security-audit` i preskoči prvi red ispod. Ako koristiš Git, pokreni sve tri komande iz roditeljskog direktorijuma.

```sh
git clone https://github.com/marvikonvic/MB-Security-Audit-Skill.git mb-security-audit
cd mb-security-audit
python -m venv .venv
```

U PowerShellu aktiviraj okruženje sa `.\.venv\Scripts\Activate.ps1`, a na Linuxu i macOS-u sa `. .venv/bin/activate`. Zatim pokreni sledeće komande iz korena repozitorijuma.

```sh
python -m pip install --require-hashes --only-binary=:all: -r requirements.txt
python -m pip check
python scripts/self_test.py
```

### Upotreba

**Jezik izveštaja.** Izveštaji i dashboard se podrazumevano otvaraju na engleskom. Za izveštaje na srpskoj latinici koristi `--language sr-Latn`, a za dashboard procene `--dashboard-language sr-Latn`. Razgovor prati tvoj jezik. Izvorni dokazi ostaju neizmenjeni. [Podešavanja i migracija](docs/languages.md).

**Samo lokalni nacrti.** Opcija `--preview` prikazuje sažetak, a `--out` čuva privatni nacrt i zapis o proveri. Podržani su formati za GitHub, GitLab, Jira, Slack i Teams. Zastarela komanda `send` odbija slanje čak i kada se kontrolna suma poklapa. [Prilagođavanje postojeće automatizacije](docs/draft-only.md).

```sh
python mb-audit draft --provider github --reviewer QA --source assets/portfolio/Atlas/sample-1.json --preview
python mb-audit draft --provider github --reviewer QA --source assets/portfolio/Atlas/sample-1.json --out ../private-draft
```

Počni od [tabele sa 20 režima](references/routes.md#modes). Otvori uputstvo za odabrani zadatak i čuvaj detaljne dokaze u privatnim fajlovima. Za proveru paketa pokreni samo SELF_TEST. [Merenje potrošnje tokena](docs/context-budget.md) razlikuje dužinu uputstava od stvarne potrošnje tokom sesije.

Pokreni `python mb-audit context QUICK` za izbor uputstava. Za pregled izaberi `--context minimal`, `standard` ili `detailed`. Sačuvaj TRAIL vrednost odvojeno i koristi `python mb-audit summary --folder RUN --anchor ANCHOR` za provereni sažetak. [Filtriraj nalaze, izmene i izuzetke](docs/context-budget.md#private-results) uz prikaz svih blokada.

[Python SDK v1 i prenosivi instalater](docs/sdk.md) koriste isti provereni ZIP na Windowsu, macOS-u i Linuxu. Pokreni `python mb-audit sdk-info` za spisak pregledanih dodataka. Dodaj `--plugin status-summary` komandi za izveštaj da dobiješ broj kontrola po statusu. Dodatke uključuješ po izboru i oni ne mogu da promene odluke procene ili politike.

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

Kada je uključen, [GitHub CI](.github/workflows/ci.yml) proverava sam paket za PR prema main i nakon svakog ažuriranja main. Pokreće SELF_TEST i proverava izlaze sintetičkog primera na Linuxu, Windowsu i macOS-u. Sva tri sistema testiraju izvorni kod i instalirani ZIP uz Python 3.11–3.14. Dodatni Chrome test proverava interakcije, rad bez mreže, CSV, PDF i izabrane WCAG 2.1 A/AA kriterijume. CI proverava SHA-256 pre instalacije zaključanih paketa i za zavisnosti aplikacije primenjuje prag od sedam dana od objave. Odluka o dostavljenim dokazima računa se odvojeno kroz report.py.

Otvori `report.html` ili `FINAL-REPORT.md`. Datoteka `final.json` sadrži puni registar. Sačuvaj prethodni `baseline.json` tek nakon odobrenja vlasnika. Za poređenje navedi base_ref u planu i dodaj `--baseline` sa odgovarajućom putanjom. Pokrivenost opisuje količinu završenog rada. Ne predstavlja ocenu bezbednosti.

| Izlaz uz --ci | Tumačenje |
|---|---|
| 0 ALLOW | Politika dozvoljava prolaz za dati obim |
| 1 BLOCK | Obavezni kriterijum sprečava prolaz |
| 2 REVIEW | Potrebna je odluka recenzenta |
| Greška bez odluke | Obrada nije završena. Proveri argumente, ulazne šeme i izlazni direktorijum |

Bez --ci uspešno pisanje vraća 0 čak i kada je odluka BLOCK.

### Primeri izveštaja

Oba interaktivna izveštaja su generisana verzijom v2.0.2. Svaki prikazuje tri sintetičke kontrole. Preuzmi HTML i otvori ga lokalno da pregledaš dokaze, filtriraš rezultate ili promeniš jezik.

| Magento 2 · REVIEW | Laravel · ALLOW |
|---|---|
| [![Magento · dve od tri kontrole](docs/images/magento.png)](docs/examples/magento.html) | [![Laravel · tri potvrđene kontrole](docs/images/laravel.png)](docs/examples/laravel.html) |
| [Markdown](docs/examples/magento.md) · [HTML](docs/examples/magento.html) | [Markdown](docs/examples/laravel.md) · [HTML](docs/examples/laravel.html) |
| Nedostaje potvrda kompatibilnosti sa PHP 8.4. | Za sve tri planirane kontrole postoji dokaz. |

### Nadogradnja

1. Sačuvaj prethodnu instalaciju, odobreni baseline i privatne radne fajlove odvojeno.
2. Preuzmi [paket v3.2.0](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.2.0), proveri SHA-256 i raspakuj u novi direktorijum. Iz korena instaliraj zavisnosti i pokreni SELF_TEST.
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

[Specifikacija](PROJECT_SPECIFICATION.md) · [Changelog](CHANGELOG.md) · [Doprinosi](CONTRIBUTING.md)

### Zašto koristiti ovaj Skill?

Tim može lokalno da pregleda odobrene dokaze i ponovi procenu izdanja sa istim kontrolama. [Bezbednosni model](SECURITY.md) podrazumeva pouzdana pravila i očišćene ulazne podatke. Skill ne testira aktivnu aplikaciju, ne sertifikuje usklađenost i ne odobrava puštanje u rad. Pogledaj [ograničenja](DISCLAIMER.md) i [privatnost pri lokalnom radu](PRIVACY.md).

### Podržane verzije i provera izdanja

Koristi najnoviju podržanu zakrpu iz serije 3.1.x. Preuzmi ZIP i potpisane kontrolne sume sa [stranice izdanja](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.2.0). Prvo [proveri ključ i potpis](docs/distribution.md). Pre raspakivanja uporedi celu SHA-256 vrednost ZIP paketa sa zapisom u SHA256SUMS.

- Windows PowerShell — `Get-FileHash .\mb-security-audit-3.2.0.zip -Algorithm SHA256`
- macOS — `shasum -a 256 mb-security-audit-3.2.0.zip`
- Linux — `sha256sum mb-security-audit-3.2.0.zip`

### Doprinos i podrška

Pročitaj [vodič za doprinose](CONTRIBUTING.md), [pravila ponašanja](CODE_OF_CONDUCT.md), [uputstvo za podršku](SUPPORT.md) i [spisak održavalaca](MAINTAINERS.md). U javnim prijavama koristi samo sintetičke primere. Pre redistribucije pogledaj [licence drugih autora](THIRD_PARTY_NOTICES.md).

### Zasluge

MB Security Audit Skill zasnovan je na [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare je izvor metodologije za model pretnji, odvojene preglede izmena, evidenciju pokrivenosti i nezavisnu potvrdu nalaza. MB ima sopstvene profile, pravila odlučivanja i lokalni generator izveštaja.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Originalna licenca u ovom repozitorijumu](licenses/Cloudflare-MIT.txt) · [Izvor licence](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Ostali izvori](references/sources.md)

### Licenca

MB Security Audit Skill se distribuira pod [MIT licencom](LICENSE). Pri daljoj distribuciji sačuvaj obaveštenja o autorskim pravima i tekst licence, uključujući [originalnu Cloudflare MIT licencu](licenses/Cloudflare-MIT.txt). Za zavisnosti i materijale trećih strana važe njihovi uslovi.
