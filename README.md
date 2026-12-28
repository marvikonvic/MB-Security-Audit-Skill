# MB Security Audit Skill

[![CI](https://github.com/marvikonvic/MB-Security-Audit-Skill/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/marvikonvic/MB-Security-Audit-Skill/actions/workflows/ci.yml)
[![Verzija 1.6.0](https://img.shields.io/badge/release-v1.6.0-08776c)](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v1.6.0)
![Python 3.11–3.14](https://img.shields.io/badge/Python-3.11–3.14-275880)
![152 testova](https://img.shields.io/badge/SELF__TEST-152_testova-08776c)

Lokalni pregled bezbednosnih kontrola za PHP aplikacije, ekstenzije i infrastrukturu. Iz odobrenih dokaza pravi registar, prati promene između izdanja i predlaže odluku za CI.

Zasnovan je na projektu [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill). MB prilagođava metodologiju radu sa prethodno prikupljenim dokazima. [Originalna Cloudflare MIT licenca](licenses/Cloudflare-MIT.txt) sačuvana je u repozitorijumu.

## Sadržaj

[Ključne funkcije](#ključne-funkcije) · [RELEASE_REVIEW](#release_review) · [Integracije](#integracije) · [Dashboard](#dashboard) · [Compliance](#compliance) · [Profili](#profili-u-izdanju-120) · [SELF_TEST](#self_test) · [Poređenje](#poređenje) · [Tehnologije](#tehnologije) · [Preduslovi i kompatibilnost](#preduslovi-i-kompatibilnost) · [Instalacija](#instalacija) · [Upotreba](#upotreba) · [Izveštaji i CI](#izveštaji-i-ci) · [Primeri izveštaja](#primeri-izveštaja) · [Nadogradnja](#nadogradnja) · [FAQ](#faq) · [Privatnost](#privatnost) · [Razvoj](#razvoj) · [Credits](#credits)

## Ključne funkcije

- [305 kontrola u 41 profilu](references/catalog.md) za Magento 2, Hyvä, WordPress, WooCommerce, Laravel, PHP, trgovinu, CI i infrastrukturu.
- [Režimi rada](references/workflows.md) za savetovanje, model pretnji, brz ili potpun pregled, izmene, PR, inkrementalnu proveru, retest, usklađenost i izveštavanje.
- [Pravila ocenjivanja](references/decisions.md) odvajaju ozbiljnost od pouzdanosti i prate status nezavisne provere.
- Poređenje sa odobrenom osnovom, regresije, istek izuzetaka i potvrda ispravki.
- Lokalni izveštaji, pokrivenost i odluka za CI. Pregled ne izvršava ciljnu aplikaciju i ne šalje podatke mrežom.

## RELEASE_REVIEW

Pregled izdanja objedinjuje dokaze za kontrole, zavisnosti, kvalitet koda, testove, dokumentaciju, Marketplace, backup, rollback i deployment. Za svaku oblast prikazuje vlasnika, razlog i uslov. Izdanje uvek zahteva ručno odobrenje.

```sh
python scripts/plan.py --mode RELEASE_REVIEW --project demo --env staging --revision release-2 --scope "Provera izdanja" --profiles CI DEP BACKUP --required CI.06 --out ../release-plan
python scripts/report.py --plan assets/release-plan.json --input assets/release-input.json --out ../release-demo
```

Prva komanda priprema novi plan. Druga je zasebna proba sa već popunjenim sintetičkim primerom. Kontrole prolaze (ALLOW), ali zbog izostanka dokaza za rollback preporuka je HOLD. Pogledaj RELEASE-REVIEW.md i release-review.json. [Pravila i izlazni kodovi](references/release-review.md) opisuju ručno odobrenje.

## Integracije

Osam adaptera objedinjuje odobrene JSON izvode iz postojećih pregleda. [Ugovori i primeri](references/integrations.md) opisuju pripremu podataka za svaki izvor. Za probu sa tri sintetička izveštaja pokreni

```sh
python scripts/integrations.py --plan assets/integrations-plan.json --out ../mb-review assets/integrations/mage-review.json assets/integrations/mb-magento-marketplace-audit.json assets/integrations/php-testing.json
```

U REVIEW.txt vidi se jedno neslaganje oko sadržaja arhive. Datoteka integrations.json čuva sve tri reference, verzije, datume i ograničenja. Proveri ih pre prenosa dokaza u redovni izveštaj. Uvoz ne menja CI odluku.

## Dashboard

Preuzmi [interaktivni primer](docs/examples/dashboard.html) i otvori ga lokalno. Jedan HTML fajl sadrži oba jezika, obe teme i sve potrebne resurse. Primer koristi pet sintetičkih izdanja.

| Srpski · svetla tema | English · dark theme |
|---|---|
| ![Srpski prikaz sa grafikonima](docs/images/dashboard.png) | ![English dashboard in dark mode](docs/images/dashboard-dark.png) |

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-dashboard --organization "Atlas Group" --language sr --theme light
```

Za logotip dodaj --logo sa lokalnim PNG ili JPEG fajlom. Pomoću --history možeš uključiti prethodne final.json izveštaje. Pretraži i sortiraj registar, pregledaj rokove i prihvaćene rizike, pa izvezi filtrirani CSV ili upotrebi Štampa / PDF. Izmene plana čuvaju se samo do zatvaranja ili osvežavanja stranice. [Uputstvo za dashboard](references/dashboard.md) opisuje poređenje, pristupačnost, privatnost i oba izvoza.

## Compliance

Verzija 1.3.0 povezuje odabrane kontrole sa devet izvora. Uključeni su OWASP ASVS 5.0.0, OWASP Top 10 2025, API Security Top 10 2023, CWE 4.17, CIS Docker Benchmark 1.6.0, PCI DSS 4.0.1, GDPR (EU 2016/679), ISO/IEC 27001:2022 Annex A i NIST CSF 2.0.

[Obim i uputstvo](references/compliance.md) · [Registar mapiranja](standards/crosswalk.json) · [Šema izveštaja](schemas/compliance.schema.json)

```sh
python scripts/plan.py --project demo --env staging --revision v3 --scope "Pristup i oporavak" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard ALL --out ../mb-compliance
```

Popuni registar prema uputstvu pre generisanja izveštaja. Izaberi ALL ili podskup, na primer GDPR,NIST. Izlazi COMPLIANCE.md i compliance.json prikazuju dokaze, odstupanja i nepokrivene stavke. Registar sadrži 157 referenci i 355 veza. Obe Top 10 liste uključuju svih deset kategorija. Za ostale izvore obuhvat je selektivan. CI odluka ne potvrđuje usklađenost ili sertifikaciju.

## Profili u izdanju 1.2.0

| Oblast | Nove oznake |
|---|---|
| Prodaja i integracije | MARKET · ERP · SAAS · PAY · ADOBE · HYVAC |
| Okviri i API | SYMFONY · LAMINAS · REST · GQL |
| Infrastruktura i aplikacije | EMAIL · S3 · CPANEL · SUPPLY · AI |

Za samostalnu proveru izaberi oznake preko --profiles. Za pregled projekta koristi [mapu platformi](references/catalog.md#izbor-preko-metapodataka) i [kombinovani primer](assets/commerce.json). Primeri ispod prave samo radni plan.

```sh
python scripts/plan.py --project integration --env staging --revision v3 --scope "ERP i REST" --profiles ERP REST --required ERP.01 --out ../erp-review
python scripts/plan.py --project store --env staging --revision v3 --scope "Adobe Commerce" --metadata assets/commerce.json --out ../store-review
```

## SELF_TEST

Posle instalacije zavisnosti pokreni `python scripts/self_test.py` ili pozovi `$mb-security-audit SELF_TEST`. Provera koristi interne profile, šeme, dokumentaciju i sintetičke podatke. Uspeh potvrđuje rad paketa u ovom okruženju.

Za automatski izbor profila i primer sa rokom dokaza od 90 dana pokreni sledeću komandu.

```sh
python scripts/plan.py --project shop --env staging --revision v2 --scope "Magento modul i tema" --metadata assets/metadata.json --max-age-days 90 --out ../mb-v2
```

Pre ocene odobri obim. Za provere sa rokom unesi observed_on. Ako želiš usaglašavanje izdanja dodaj --expected-commit sa punim Git identifikatorom i u registar upiši deployed_commit iz odobrenog zapisa. Za nastavak i migraciju pogledaj [ugovor verzije 1.1](references/upgrade.md).

## Poređenje

| Tema | [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill#readme) | MB Security Audit Skill |
|---|---|---|
| Ulaz | Izvorni kod, izmene i model pretnji | Odobren plan, redigovani dokazi i prethodni rezultati |
| Organizacija | Pregled delova repozitorijuma i izmena | Profili platformi, komponenti i poslovnih kontrola |
| Kontinuitet | Prethodni nalazi i pregled izmena | Verzije osnove, istorija ozbiljnosti, rokovi dokaza i potvrde ispravki |
| Rezultati | Izveštaj o nalazima i ograničenjima pregleda | Registar kontrola, pokrivenost, plan ispravki i odluke ALLOW, REVIEW ili BLOCK |

Izaberi MB kada je potrebno dokumentovati koje uslove ispunjava konkretno izdanje na osnovu već prikupljenih dokaza. Formati osnove nisu predviđeni za direktnu razmenu između projekata.

## Tehnologije

Python, jsonschema, JSON Schema, Markdown, HTML, JSON i SARIF 2.1.0. [Primer GitHub Actions procesa](ci/github-actions.yml) zahteva posebno pripremljen privatni runner.

## Preduslovi i kompatibilnost

| Namena | Preduslov |
|---|---|
| Ručni rad | [SKILL.md](SKILL.md), odabrani profili i [šabloni](templates/REPORT.md) |
| Automatski izveštaji | Python 3.11 ili noviji i [zavisnosti](requirements.txt). Lokalno provereno na Windowsu sa Python 3.13 |
| Preuzimanje | Git i pristup privatnom repozitorijumu |
| Integracija | Okruženje koje čita SKILL.md ili direktno pokretanje Python skripti |

Profili opisuju kriterijume. Za ocenu određene verzije platforme potreban je dokaz za tu verziju. PHP, baza i pristup produkciji nisu potrebni za primer.

## Instalacija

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

## Upotreba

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

## Izveštaji i CI

[GitHub CI](.github/workflows/ci.yml) proverava sam paket za PR prema main i nakon svakog ažuriranja main. Pokreće SELF_TEST i proverava izlaze sintetičkog primera na Linuxu (Python 3.11–3.14) i Windowsu (3.13). Dodatni Chrome test proverava interakcije, rad bez mreže, CSV, PDF i izabrane WCAG 2.1 A/AA kriterijume. CI proverava SHA-256 pre instalacije zaključanih paketa i za zavisnosti aplikacije primenjuje prag od sedam dana od objave. Odluka o dostavljenim dokazima računa se odvojeno kroz report.py.

Otvori `report.html` ili `FINAL-REPORT.md`. Datoteka `final.json` sadrži puni registar. Sačuvaj prethodni `baseline.json` tek nakon odobrenja vlasnika. Za poređenje navedi base_ref u planu i dodaj `--baseline` sa odgovarajućom putanjom. Pokrivenost opisuje količinu završenog rada. Ne predstavlja ocenu bezbednosti.

| Izlaz uz --ci | Tumačenje |
|---|---|
| 0 ALLOW | Politika dozvoljava prolaz za dati obim |
| 1 BLOCK | Obavezni kriterijum sprečava prolaz |
| 2 REVIEW | Potrebna je odluka recenzenta |
| Greška bez odluke | Obrada nije završena. Proveri argumente, ulazne šeme i izlazni direktorijum |

Bez --ci uspešno pisanje vraća 0 čak i kada je odluka BLOCK.

## Primeri izveštaja

Snimci prikazuju početak lokalnih HTML izveštaja. Oba primera koriste izmišljene zapise i po tri kontrole. Za ceo prikaz preuzmi HTML i otvori ga lokalno.

| Magento 2 · REVIEW | Laravel · ALLOW |
|---|---|
| [![Magento · dve od tri kontrole](docs/images/magento.png)](docs/examples/magento.md) | [![Laravel · tri potvrđene kontrole](docs/images/laravel.png)](docs/examples/laravel.md) |
| [Markdown](docs/examples/magento.md) · [HTML](docs/examples/magento.html) | [Markdown](docs/examples/laravel.md) · [HTML](docs/examples/laravel.html) |
| Nedostaje potvrda kompatibilnosti sa PHP 8.4. | Za sve tri planirane kontrole postoji dokaz. |

## Nadogradnja

1. Sačuvaj prethodnu instalaciju, odobreni baseline i privatne radne fajlove odvojeno.
2. Preuzmi [paket v1.6.0](https://github.com/marvikonvic/MB-Security-Audit-Skill/releases/tag/v1.6.0), proveri SHA-256 i raspakuj u novi direktorijum. Iz korena instaliraj zavisnosti i pokreni SELF_TEST.
3. U novom pregledu koristi osnovu v1 ili v2 i odgovarajući base_ref. Proveri [migraciju](references/upgrade.md) pre odobrenja snimka kataloga 1.2.
4. Zameni instalaciju tek nakon provere. Za povratak koristi sačuvanu kopiju i njenu izvornu osnovu. Verzija 1.4 zadržava postojeće formate osnove i planova.

## FAQ

**Zašto test prolazi kada demo prijavi BLOCK?** Primer namerno sadrži propuštenu obaveznu vežbu oporavka. CI proverava da odluka ostane BLOCK.

**Kako otkloniti grešku pri pisanju izveštaja?** Izaberi novu putanju za --out. Prethodni izveštaj ostaje sačuvan.

**Šta ako nedostaje jsonschema?** Aktiviraj isto virtuelno okruženje za instalaciju i izvršavanje, pa pokreni `python -m pip install -r requirements.txt` i `python -m pip check`.

**Kako postupiti ako je dokaz istekao?** Priloži aktuelan dokaz ili zabeleži MANUAL sa razlogom. Zadrži odobreni prag važenja.

**Da li automatska redakcija pokriva sve podatke?** Prepoznaje ograničen skup obrazaca. Pregledaj ulaz i svaki izlaz pre deljenja.

## Privatnost

Koristi redigovane zapise i privatne direktorijume van Git stabla. Ne prilaži stvarne tajne, lične podatke ni kompletne logove. Program ne potvrđuje autentičnost dokaza. [Bezbednosna pravila](SECURITY.md) objašnjavaju granice i poverljivu prijavu problema.

## Razvoj

[Roadmap](ROADMAP.md) · [Specifikacija](PROJECT_SPECIFICATION.md) · [Changelog](CHANGELOG.md) · [Doprinosi](CONTRIBUTING.md)

## Credits

MB Security Audit Skill zasnovan je na [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare je izvor metodologije za model pretnji, odvojene preglede izmena, evidenciju pokrivenosti i nezavisnu potvrdu nalaza. MB ima sopstvene profile, pravila odlučivanja i lokalni generator izveštaja.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Originalna licenca u ovom repozitorijumu](licenses/Cloudflare-MIT.txt) · [Izvor licence](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Ostali izvori](references/sources.md)

Cloudflareova licenca odnosi se na njihov materijal. Za originalne delove MB projekta nije određena zasebna licenca za distribuciju.
