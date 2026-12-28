# Pregled kandidata za izdanje

Generiši plan prema [README-u](../README.md#release_review). Odaberi profile i obavezne kontrole pre ocenjivanja. Potvrdi projekat, okruženje i tačnu reviziju paketa. U input.json popuni redove po [pravilima izveštavanja](reporting.md), zapiši datum i ograničenja. Postavi stop na NONE tek po završetku pregleda. Za release koristi [šemu](../schemas/release.schema.json) i [primer](../assets/release-input.json).

| Oblast | Šta potvrditi za isti paket |
|---|---|
| controls | Dogovoreni obim, otvorene stavke, izuzeci i nezavisni pregled |
| dependencies | Zaključane verzije, spisak komponenti, rezultat provere zavisnosti |
| quality | Pregled promena, statička analiza i obrazloženja odstupanja |
| tests | Rezultati obaveznih testova i pokrivenost podržanih okruženja |
| documentation | Beleške izdanja, nadogradnja, migracije i poznata ograničenja |
| marketplace | Zahtevi kanala distribucije, manifest i pregled sadržaja paketa |
| backup | Identitet kopije, obim, vreme i potvrda uspešne obnove |
| rollback | Odgovorno lice, okidač, probno vraćanje koda i kompatibilnost podataka |
| deployment | Tačan artefakt, termin, odgovornosti, nadzor i kriterijumi za prekid |

Za svaku oblast navedi owner, reason i condition. Za PASS ili FAIL priloži redigovanu referencu evidence i datum observed_on do dana pregleda. Samo marketplace može biti N/A uz isto dokumentovanje i obrazloženje. Nepoznat ishod ostavi kao PENDING. Ne pretpostavljaj prolaz iz odsustva podataka. Izvode iz [integracija](integrations.md) pregledaj ručno i razreši neslaganja. U approver upiši odgovornu osobu ili ovlašćenu ulogu, a u condition završni uslov za njen potpis.

```sh
python scripts/report.py --plan ../release-plan/plan.json --input ../release-plan/input.json --ci --out ../release-review
```

## Odluka

Prvo pročitaj razloge u RELEASE-REVIEW.md i strukturirane podatke u release-review.json. Polje gate ostaje rezultat politike kontrola. U ovom režimu --ci koristi sledeći redosled.

| Kod | Preporuka | Značenje |
|---|---|---|
| 1 | BLOCK | CI blokira, obavezna kontrola je FAIL ili je bar jedna oblast FAIL. |
| 2 | HOLD | Nema blokade, ali pregled nije potpun, CI traži pregled, kontrola nije PASS ili N/A, postoji ranije otvoren nalaz izvan plana, oblast čeka potvrdu ili nedostaje završni uslov ili odobravalac. |
| 0 | READY_FOR_MANUAL_APPROVAL | Svi primenljivi uslovi su potvrđeni. Ovlašćena osoba mora zasebno doneti i evidentirati odluku za taj paket. |
| 3 | Greška | Nevažeći ulaz ili greška fajla. Ispravi uzrok i ponovi pregled u novom direktorijumu. |

Bez --ci uspešno generisanje vraća 0 za sve preporuke. Nikada ne povezuj izlazni kod direktno sa objavom. Skripta proverava strukturu i doslednost dostavljenih tvrdnji. Autentičnost dokaza, identitet potpisnika i izvršenje ostaju odgovornost tima. Ovaj režim ne pokreće ciljni projekat, testove, backup, rollback ili deployment.
