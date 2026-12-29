# MB Security Audit Skill

**Srpski** · [English](README.md) · [Instalacija](#instalacija) · [Upotreba](#upotreba) · [Plan razvoja](ROADMAP.md)

[![MIT](https://img.shields.io/badge/license-MIT-08776c)](LICENSE)
![Windows macOS Linux](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-375779)
[![v3.0.5](https://img.shields.io/badge/release-v3.0.5-08776c)](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.0.5)
![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11–3.14-275880)
![702 tests](https://img.shields.io/badge/SELF__TEST-702_tests-08776c)

Lokalni pregled bezbednosnih kontrola za PHP aplikacije, ekstenzije i infrastrukturu. Iz odobrenih dokaza pravi registar, prati promene između izdanja i predlaže odluku za CI.

Zasnovan je na projektu [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill). MB prilagođava metodologiju radu sa prethodno prikupljenim dokazima. [Originalna Cloudflare MIT licenca](licenses/Cloudflare-MIT.txt) sačuvana je u repozitorijumu.

### Sadržaj

[Izbor načina rada](#izbor-načina-rada) · [Prvi pregled](#prvi-pregled) · [Pravila i evidencija](#pravila-i-evidencija) · [Ključne funkcije](#ključne-funkcije) · [RELEASE_REVIEW](#release_review) · [Portfolio](#portfolio) · [Upravljanje rizicima](#upravljanje-rizicima) · [Uvoz dokaza](#uvoz-dokaza) · [Integracije](#integracije) · [Dashboard](#dashboard) · [Compliance](#compliance) · [Profili](#profili) · [SELF_TEST](#self_test) · [Poređenje](#poređenje) · [Tehnologije](#tehnologije) · [Preduslovi i kompatibilnost](#preduslovi-i-kompatibilnost) · [Instalacija](#instalacija) · [Upotreba](#upotreba) · [Izveštaji i CI](#izveštaji-i-ci) · [Primeri izveštaja](#primeri-izveštaja) · [Nadogradnja](#nadogradnja) · [Česta pitanja](#česta-pitanja) · [Privatnost](#privatnost) · [Razvoj](#razvoj) · [Zasluge](#zasluge) · [Licenca](#licenca)

### Izbor načina rada

Ovaj repozitorijum sadrži **samostalni Skill v3.0.5**. Posle instalacije možeš da radiš lokalno, bez Docker okruženja, baze podataka i web servera. Za prvi primer dovoljni su priloženi sintetički podaci. Za pregled svog projekta pripremi odobreni obim, oznaku izdanja i dokaze koji se odnose na to izdanje.

| Želim da… | Odakle da krenem |
|---|---|
| Proverim da li je Skill ispravno instaliran | [Instalacija](#instalacija) i [SELF_TEST](#self_test) |
| Proverim jednu ekstenziju ili aplikaciju | [Izbor profila](#profili) i [radni plan](#upotreba) |
| Odlučim šta još treba uraditi pre objave | [RELEASE_REVIEW](#release_review) i uslovi za ručno odobrenje |
| Pregledam dokaze za više projekata | [Portfolio](#portfolio) za interni pregled i `CLIENT_REPORT` za jednog klijenta |
| Pokrenem CLI u kontejneru | Engine i Docker su u razvoju |

Komande za lokalnu proveru rade bez Docker-a i posebne Engine instalacije. Pogledaj [vodič za proveru i nadogradnju](docs/readiness.md) i [plan razvoja](ROADMAP.md).

Posle instalacije pokreni sledeće komande iz korena paketa. Komanda ci proverava instalaciju, probnu migraciju i SELF_TEST. Rezultat je odvojen od odluke o projektu.

~~~sh
python mb-audit version
python mb-audit doctor
python mb-audit engine-check
python mb-audit integrity
python mb-audit upgrade-check
python mb-audit ci
~~~

Skill v3.0.5 uključuje [provereni paket Engine modula](docs/engine.md) iz razvojnog snimka verzije 2.1.0. Komanda engine-check poredi odluke u osam sintetičkih scenarija bez pristupa registru. Postojeće komande i svih 455 kontrola ostaju dostupni.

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

1. SELF_TEST proverava paket. Očekuj 702 uspešnih testova.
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

Verzija 1.3.0 povezuje odabrane kontrole sa devet izvora. Uključeni su OWASP ASVS 5.0.0, OWASP Top 10 2025, API Security Top 10 2023, CWE 4.17, CIS Docker Benchmark 1.6.0, PCI DSS 4.0.1, GDPR (EU 2016/679), ISO/IEC 27001:2022 Annex A i NIST CSF 2.0.

[Obim i uputstvo](references/compliance.md) · [Registar mapiranja](standards/crosswalk.json) · [Šema izveštaja](schemas/compliance.schema.json)

```sh
python scripts/plan.py --project demo --env staging --revision v3 --scope "Pristup i oporavak" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard ALL --out ../mb-compliance
```

Popuni registar prema uputstvu pre generisanja izveštaja. Izaberi ALL ili podskup, na primer GDPR,NIST. Izlazi COMPLIANCE.md i compliance.json prikazuju dokaze, odstupanja i nepokrivene stavke. Registar sadrži 238 referenci i 546 veza. Liste Web i API Top 10 uključuju svih deset kategorija. Za ostale izvore obuhvat je selektivan. CI odluka ne potvrđuje usklađenost ili sertifikaciju.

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

Počni od [tabele sa 20 režima](SKILL.md#modes). Otvori uputstvo za odabrani zadatak i čuvaj detaljne dokaze u privatnim fajlovima. Za proveru paketa pokreni samo SELF_TEST. [Merenje potrošnje tokena](docs/context-budget.md) razlikuje dužinu uputstava od stvarne potrošnje tokom sesije.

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

Kada je uključen, [GitHub CI](.github/workflows/ci.yml) proverava sam paket za PR prema main i nakon svakog ažuriranja main. Pokreće SELF_TEST i proverava izlaze sintetičkog primera na Linuxu (Python 3.11–3.14) kao i na Windowsu i macOS-u (3.13). Sva tri sistema testiraju instalirani ZIP uz Python 3.13. Dodatni Chrome test proverava interakcije, rad bez mreže, CSV, PDF i izabrane WCAG 2.1 A/AA kriterijume. CI proverava SHA-256 pre instalacije zaključanih paketa i za zavisnosti aplikacije primenjuje prag od sedam dana od objave. Odluka o dostavljenim dokazima računa se odvojeno kroz report.py.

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
2. Preuzmi [paket v3.0.5](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.0.5), proveri SHA-256 i raspakuj u novi direktorijum. Iz korena instaliraj zavisnosti i pokreni SELF_TEST.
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

### Zašto koristiti ovaj Skill?

Tim može lokalno da pregleda odobrene dokaze i ponovi procenu izdanja sa istim kontrolama. [Bezbednosni model](SECURITY.md) podrazumeva pouzdana pravila i očišćene ulazne podatke. Skill ne testira aktivnu aplikaciju, ne sertifikuje usklađenost i ne odobrava puštanje u rad. Pogledaj [ograničenja](DISCLAIMER.md) i [privatnost pri lokalnom radu](PRIVACY.md).

### Podržane verzije i provera izdanja

Koristi najnoviju podržanu zakrpu iz serije 3.0.x. Preuzmi ZIP i potpisane kontrolne sume sa [stranice izdanja](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v3.0.5). Prvo [proveri ključ i potpis](docs/distribution.md). Pre raspakivanja uporedi celu SHA-256 vrednost ZIP paketa sa zapisom u SHA256SUMS.

- Windows PowerShell — `Get-FileHash .\mb-security-audit-3.0.5.zip -Algorithm SHA256`
- macOS — `shasum -a 256 mb-security-audit-3.0.5.zip`
- Linux — `sha256sum mb-security-audit-3.0.5.zip`

### Doprinos i podrška

Pročitaj [vodič za doprinose](CONTRIBUTING.md), [pravila ponašanja](CODE_OF_CONDUCT.md), [uputstvo za podršku](SUPPORT.md) i [spisak održavalaca](MAINTAINERS.md). U javnim prijavama koristi samo sintetičke primere. Pre redistribucije pogledaj [licence drugih autora](THIRD_PARTY_NOTICES.md).

### Zasluge

MB Security Audit Skill zasnovan je na [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare je izvor metodologije za model pretnji, odvojene preglede izmena, evidenciju pokrivenosti i nezavisnu potvrdu nalaza. MB ima sopstvene profile, pravila odlučivanja i lokalni generator izveštaja.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Originalna licenca u ovom repozitorijumu](licenses/Cloudflare-MIT.txt) · [Izvor licence](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Ostali izvori](references/sources.md)

### Licenca

MB Security Audit Skill se distribuira pod [MIT licencom](LICENSE). Pri daljoj distribuciji sačuvaj obaveštenja o autorskim pravima i tekst licence, uključujući [originalnu Cloudflare MIT licencu](licenses/Cloudflare-MIT.txt). Za zavisnosti i materijale trećih strana važe njihovi uslovi.
