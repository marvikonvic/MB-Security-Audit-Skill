# 1.6.0

- RELEASE_REVIEW za devet oblasti, razloge, odgovornosti i uslove za ručno odobrenje.
- Novi JSON i Markdown izveštaji, preporuka na dashboardu i posebni izlazni kodovi za novi režim. Bez automatskog objavljivanja.
- 152 testa, uključujući 15 provera režima za izdanje.

# 1.5.0

- Osam adaptera za odobrene JSON izvode uz očuvanje izvora, verzije, datuma i ograničenja.
- Grupisanje ponavljanja, zaseban pregled neslaganja i nepotpunih dokaza u REVIEW.txt i integrations.json.
- Osam sintetičkih primera, validacija ugovora i 137 testova. Bez promene CI politike.

# 1.4.0

- [Offline dashboard](references/dashboard.md) za srpski i engleski, teme, logotip i naziv organizacije.
- Grafikoni kontrola, pregled rokova i izuzetaka, poređenje izdanja i radni plan bez izmene ocene.
- CSV izvoz filtriranog prikaza i prilagođena štampa za PDF.
- 130 Python testova i zasebna provera u Chrome-u sa sintetičkim podacima.

# 1.3.0

- COMPLIANCE ima izbor devet izvora i njihovih izdanja, pojedinačno ili zajedno. [Obim](references/compliance.md) pokriva 157 referenci i 355 lokalnih veza.
- Dodati su metapodaci kontrola, prikaz praznina i izuzetaka, izvozi u JSON i Markdown i odeljak u HTML izveštaju.
- Katalog kontrola i obračun CI odluke ostaju kompatibilni sa 1.2. Prethodni ručni planovi se ne tumače automatski.
- SELF_TEST uključuje 110 testova i proveru šeme matrice.

# 1.2.0

- Dodato je 15 [specijalizovanih profila](references/catalog.md) sa 105 kontrola, vlasnicima, uslovima primene i primerima dokaza.
- Novi izbor preko metapodataka i ručni izbor koriste isti čitač kontrola. Ponovljene oznake profila ulaze jednom u plan.
- Podržane su prethodne osnove i nastavak neizmenjenih planova iz 1.1. Izlazna osnova koristi katalog 1.2.
- SELF_TEST sada ima 79 testova. [Uputstvo za nadogradnju](references/upgrade.md).

# 1.1.0

SELF_TEST, odabir po metapodacima, rok dokaza, potvrda deploymenta, objedinjavanje nalaza, redakcija izvoza, istorija, nastavak i migracija. [Detalji](references/upgrade.md).

# 1.0.0

Prvo izdanje. Obuhvata profile za PHP, trgovinu, infrastrukturu i CI, deset režima vođenog pregleda, lokalne JSON šeme, evidenciju prethodnog stanja i generator izveštaja. Cloudflare metodologija je prilagođena radu sa odobrenim dokazima. Nema pristupa mreži, skeniranja ni automatskog objavljivanja.
