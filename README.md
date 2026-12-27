# MB Security Audit Skill

Lokalni pregled bezbednosnih kontrola za PHP aplikacije, ekstenzije i infrastrukturu. Iz odobrenih dokaza pravi registar, prati promene između izdanja i predlaže odluku za CI.

Zasnovan je na projektu [Cloudflare Security Audit Skill](https://github.com/cloudflare/security-audit-skill). MB prilagođava metodologiju radu sa prethodno prikupljenim dokazima. [Originalna Cloudflare MIT licenca](licenses/Cloudflare-MIT.txt) sačuvana je u repozitorijumu.

## Sadržaj

[Ključne funkcije](#ključne-funkcije) · [Tehnologije](#tehnologije) · [Preduslovi i kompatibilnost](#preduslovi-i-kompatibilnost) · [Instalacija](#instalacija) · [Upotreba](#upotreba) · [Izveštaji i CI](#izveštaji-i-ci) · [Privatnost](#privatnost) · [Razvoj](#razvoj) · [Credits](#credits)

## Ključne funkcije

- [200 kontrola u 26 profila](references/catalog.md) za Magento 2, Hyvä, WordPress, WooCommerce, Laravel, PHP, trgovinu, CI i infrastrukturu.
- [Režimi rada](references/workflows.md) za savetovanje, model pretnji, brz ili potpun pregled, izmene, PR, inkrementalnu proveru, retest, usklađenost i izveštavanje.
- [Pravila ocenjivanja](references/decisions.md) odvajaju ozbiljnost od pouzdanosti i prate status nezavisne provere.
- Poređenje sa odobrenom osnovom, regresije, istek izuzetaka i potvrda ispravki.
- Lokalni izveštaji, pokrivenost i odluka za CI. Pregled ne izvršava ciljnu aplikaciju i ne šalje podatke mrežom.

## 1.1.0-dev · SELF_TEST

Razvojna verzija. Posle instalacije zavisnosti pokreni `python scripts/self_test.py` ili pozovi `$mb-security-audit SELF_TEST`. Provera koristi interne profile, šeme, dokumentaciju i sintetičke podatke. Uspeh potvrđuje rad paketa u ovom okruženju.

Za automatski izbor profila i primer sa rokom dokaza od 90 dana pokreni sledeću komandu.

```sh
python scripts/plan.py --project shop --env staging --revision v2 --scope "Magento modul i tema" --metadata assets/metadata.json --max-age-days 90 --out ../mb-v2
```

Pre ocene odobri obim. Za provere sa rokom unesi observed_on. Ako želiš usaglašavanje izdanja dodaj --expected-commit sa punim Git identifikatorom i u registar upiši deployed_commit iz odobrenog zapisa. Za nastavak i migraciju pogledaj [ugovor verzije 1.1](references/upgrade.md).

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

Otvori `report.html` ili `FINAL-REPORT.md`. Datoteka `final.json` sadrži puni registar. Sačuvaj prethodni `baseline.json` tek nakon odobrenja vlasnika. Za poređenje navedi base_ref u planu i dodaj `--baseline` sa odgovarajućom putanjom. Pokrivenost opisuje količinu završenog rada. Ne predstavlja ocenu bezbednosti.

| Izlaz uz --ci | Tumačenje |
|---|---|
| 0 ALLOW | Politika dozvoljava prolaz za dati obim |
| 1 BLOCK | Obavezni kriterijum sprečava prolaz |
| 2 REVIEW | Potrebna je odluka recenzenta |
| Greška bez odluke | Obrada nije završena. Proveri argumente, ulazne šeme i izlazni direktorijum |

Bez --ci uspešno pisanje vraća 0 čak i kada je odluka BLOCK.

## Privatnost

Koristi redigovane zapise i privatne direktorijume van Git stabla. Ne prilaži stvarne tajne, lične podatke ni kompletne logove. Program ne potvrđuje autentičnost dokaza. [Bezbednosna pravila](SECURITY.md) objašnjavaju granice i poverljivu prijavu problema.

## Razvoj

[Roadmap](ROADMAP.md) · [Specifikacija](PROJECT_SPECIFICATION.md) · [Changelog](CHANGELOG.md) · [Doprinosi](CONTRIBUTING.md)

## Credits

MB Security Audit Skill zasnovan je na [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill). Cloudflare je izvor metodologije za model pretnji, odvojene preglede izmena, evidenciju pokrivenosti i nezavisnu potvrdu nalaza. MB ima sopstvene profile, pravila odlučivanja i lokalni generator izveštaja.

Copyright (c) 2025-2026 Cloudflare, Inc. · [Originalna licenca u ovom repozitorijumu](licenses/Cloudflare-MIT.txt) · [Izvor licence](https://github.com/cloudflare/security-audit-skill/blob/ff8913ca900023b4b50b7d0db54fb9c321d7d29f/LICENSE) · [Ostali izvori](references/sources.md)

Cloudflareova licenca odnosi se na njihov materijal. Za originalne delove MB projekta nije određena zasebna licenca za distribuciju.
