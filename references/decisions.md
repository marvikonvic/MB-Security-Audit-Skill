# Ocenjivanje

Plan je odvojeni registar sa jedinstvenim ID, projektom, okruženjem, revizijom i obaveznim kontrolama. Za svaki ID sačuvaj rezultat. Dokaz je redigovana referenca sa datumom, izdanjem i lokacijom u dokumentu, konfiguraciji ili testu. Za MANUAL, BLOCKED i SKIPPED opiši nedostatak, traženi dokaz i odgovorno lice. N/A zahteva obrazloženje neprimenljivosti. Ne pretvaraj odsustvo prijave alata u PASS.

| Status | Kriterijum |
|---|---|
| PASS | Dokaz potvrđuje celo pravilo u navedenom obimu |
| FAIL | Dokaz potvrđuje konkretno odstupanje sa uticajem |
| WARN | Dokumentovano poboljšanje uz ispunjen obavezni minimum |
| MANUAL | Potrebna procena vlasnika ili dodatna potvrda |
| BLOCKED | Nedostaje pristup, potreban zapis ili alat |
| SKIPPED | Planiran korak nije završen, navedi razlog |
| N/A | Opravdano neprimenljivo, izuzeto iz imenioca |

Pokrivenost je (PASS + FAIL + WARN) / (plan − N/A). Ako je imenilac nula, prikaži nedefinisano. Zaustavljanje ima prvenstvo nad procentom. COMPLETE opisuje izvršenje, ne odsustvo rizika.

## Uticaj i dokaz

Critical označava potvrđen sistemski uticaj na ključnu uslugu ili poverljive podatke. High je ozbiljna povreda važnog poslovnog uslova. Medium predstavlja ograničen uticaj, Low manji operativni nedostatak, Informational preporuku. Uzmi u obzir pogođeni obim, realno okruženje i kompenzacione kontrole. Ne izvodi ocenu samo iz kategorije ili CVE oznake.

High pouzdanost zahteva neposredan dokaz za tu verziju. Medium znači delimično potvrđeno tumačenje, Low pretpostavku. Uslovni zaključak upiši kao MANUAL sa CONDITIONAL i tačnom činjenicom koju vlasnik treba da potvrdi. Nezavisna ocena ima sopstveni zapis, recenzenta i razlog. Ako se ocene razlikuju, ostavi MANUAL. Odbačene tvrdnje evidentiraj sa razlogom, bez brisanja istorije. Ne računaj nezavisno čitanje kao test.

## Kontinuitet

Ključ je projekat + okruženje + stabilni ID komponente i kontrole. Kad jedan kriterijum ima više nezavisnih odstupanja, razdvoji ID već u planu. Promena teksta pravila ili vlasništva zahteva ručno usaglašavanje osnove. Čuvaj privatne snimke po izdanju. Poredi samo odobrene kompatibilne snimke. Odsustvo zapisa nije dokaz popravke. FIXED zahteva PASS i novu referencu za retest. REGRESSION prati ranije potvrđenu ispravku, WORSENED porast ozbiljnosti. Prenesi otvorene stavke čak i kad nisu u novom obimu.

Odobrenja ACCEPTED i FALSE_POSITIVE vodi u odvojenim evidencijama. Zabeleži vlasnika, razlog, kompenzaciju, tiket, datum odobrenja, istek i tačnu verziju. Obnovi ih samo nakon odluke vlasnika. Novi, pogoršani i ponovljeni problemi traže ponovnu procenu. Odluka ne briše originalni zapis.
