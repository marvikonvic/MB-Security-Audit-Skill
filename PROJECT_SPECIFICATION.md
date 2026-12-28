# Specifikacija

Cilj je ponovljiva ocena odobrenih dokaza. Ulaz čine nezavisno odobren plan, registar dokaza, opciona osnova i odluke vlasnika. Identitet određuju projekat, okruženje, revizija i stabilna oznaka kontrole. Izvori i prava pristupa ostaju odgovornost vlasnika.

## Ugovor

- [Šema plana](schemas/plan.schema.json) određuje obim. Svaka kontrola ima tačno jedan red u [registru](schemas/input.schema.json).
- Statusi izvršenja i odluka za CI su nezavisni. Nepotpun obavezni korak sprečava prolaz. Odsustvo stavke u novom obimu ne potvrđuje ispravku.
- [Osnova](schemas/baseline.schema.json) sadrži otvorene i potvrđeno zatvorene zapise. Ne sme se automatski promovisati.
- Izlazi su privatan paket u novom direktorijumu. [Pravila](references/reporting.md) opisuju interpretaciju.
- Rad je lokalan. Instalacija zavisnosti i Git transport su zasebni koraci.

[Uvoz](references/integrations.md) grupiše dokaze po kontroli i predmetu u okviru jednog plana. Izlaz je zaseban materijal za pregled.

[RELEASE_REVIEW](references/release-review.md) uz nepromenjenu odluku o kontrolama daje zasebnu preporuku. Nema operacije odobrenja ili objave.

## Prihvatanje

Potrebni su prolaz testova, validni sintetički primeri, očuvanje prethodne osnove i provereni izlazni kodovi. Svaka izmena politike zahteva primer odluke pre i posle promene.
