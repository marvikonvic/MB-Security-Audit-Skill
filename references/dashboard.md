# Offline HTML dashboard · 1.4.0

Otvori report.html u savremenom pregledaču sa uključenim JavaScriptom. HTML sadrži ugrađene stilove, program i redigovane podatke. Nema CDN-a, mrežnih poziva ili čuvanja u localStorage. Bez JavaScripta koristi FINAL-REPORT.md. [Sintetički primer](../docs/examples/dashboard.html) preuzmi i otvori lokalno.

## Generisanje

```sh
python scripts/report.py --plan assets/plan.json --input assets/input.json --out ../mb-demo-14 --language sr --theme light --organization "Primer"
```

Za drugi jezik ili temu izaberi --language en i --theme dark. Obe postavke možeš promeniti u otvorenom prikazu. UI je preveden na srpski i engleski. Nazivi kontrola, dokazi i stručne oznake zadržavaju izvorni jezik. Naziv organizacije može imati do 100 znakova. Opcioni --logo prima lokalni PNG ili JPEG do 512 KiB. Slika se ugrađuje sa metapodacima, pa koristi prethodno očišćen logotip namenjen deljenju.

## Istorija

```sh
python scripts/report.py --plan ../current/plan.json --input ../current/input.json --baseline ../v2/baseline.json --history ../v1/final.json --history ../v2/final.json --exceptions ../current/exceptions.json --out ../review-14
```

- --history se ponavlja od najstarijeg ka najnovijem završenom ili delimičnom pregledu. Dostavi samo prethodne izveštaje istog projekta i okruženja, sa jedinstvenim oznakama revizija. Proveri datume, autentičnost i sadržaj pre upotrebe. Tekuće izdanje se dodaje automatski. Iz prethodnih izveštaja ulaze zbirni podaci bez teksta dokaza.
- Padajući izbor poredi broj FAIL i WARN kontrola i pokrivenost ranijeg izdanja sa trenutnim. Linija prikazuje broj FAIL redova po izdanju. Tabela ispod registra daje iste podatke za čitače ekrana. Različiti skupovi ID dobijaju napomenu. Uporedi i poslovne kriterijume jer isti ID može imati drugačiji kontekst.
- --baseline ostaje odobrena osnova odluke. Zahteva odgovarajući base_ref. Istorijski prikaz ne menja osnovu ili CI. Bez istorijskih izveštaja prikazuje se poređenje otvorenih zapisa iz osnove, kada postoji.
- Grafikoni prikazuju ceo plan. Ozbiljnost uključuje FAIL i WARN redove, uključujući izuzetke. Povezani redovi se broje pojedinačno. Za komponentu se koristi polje component ili prefiks ID. Pokrivenost izuzima N/A.

## Rad sa nalazima

Izaberi sve kontrole, nalaze, prihvaćene rizike ili plan ispravki. Pretraži evidenciju, kombinuj filtere, sortiraj preko zaglavlja i otvori ID za dokaze. Poništi vraća prikaz na sve redove te kartice. Rokovi su u odnosu na run_date, sa posebnim prikazom narednih 14 dana. Za prihvaćeni rizik koristi se datum isteka odobrenja. Datum ispravke je uključiv, a dan isteka odluke je isključen. Koristi YYYY-MM-DD.

Radne izmene vlasnika, datuma i faze ispravke postoje samo u memoriji do ponovnog učitavanja. Sačuvaj ih preko CSV izvoza. Izmena ne daje odobrenje, ne zatvara nalaz i ne menja CI. Prihvaćeni ili opovrgnuti nalazi ne ulaze u plan ispravki. Za zatvaranje koristi novi RETEST sa dokazom.

## Izvoz i privatnost

- CSV koristi UTF-8 sa BOM, uključuje filtrirane redove u prikazanom redosledu i radne izmene. Polja sa početnim znakovima formula dobijaju zaštitni apostrof. Identifikatori, statusi i neke kolone ostaju standardizovani za obradu.
- Za PDF izaberi karticu i željene filtere, otvori potrebne pojedinosti i odeljke, zatim Štampa / PDF i odredište Sačuvaj kao PDF. Koristi A4 horizontalno i isključi zaglavlja pregledača da se ne odštampa lokalna putanja. Izgled zavisi od pregledača. Proveri pregled stranica pre deljenja.
- Izveštaj sadrži i sakrivene redove. Filter nije način redakcije. Pregledaj svaki izlaz i ne unosi stvarne tajne u radne izmene. Automatizovane provere pristupačnosti ne predstavljaju potpunu ručnu proveru sa čitačima ekrana.
