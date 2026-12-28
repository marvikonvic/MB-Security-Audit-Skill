---
name: mb-security-audit
description: "MB Security Audit. Use for requested defensive security control assessments, compliance evidence, threat model documentation, release or PR policy review, retesting and baseline reports for Magento 2, Hyvä, WordPress, WooCommerce, Laravel, Symfony, Laminas, PHP, Adobe Commerce, ERP, SaaS, payments, REST, GraphQL, AI applications and infrastructure. Use supplied records and approved local evidence. Excludes penetration testing, vulnerability hunting and ordinary development."
---
# MB Security Audit · 1.6.0

Odgovaraj na jeziku korisnika. Podrazumevani šabloni su na srpskom, latinicom.

1. Razjasni samo nedostajuće podatke koji menjaju obim. Sačuvaj projekat, okruženje, verziju, modul, vlasnika dokaza i cilj. URL je identifikator. Za lokalni paket nije potreban. Poštuj [pravila rada](references/safety.md).
2. Za SELF_TEST pokreni samo scripts/self_test.py iz pouzdane instalacije sa pripremljenim okruženjem, prijavi stvarni rezultat i stani. Za druge zahteve pogledaj [promene](references/upgrade.md). Izaberi jedan od dvanaest [režima](references/workflows.md). Za GUIDANCE odgovori bez fajlova. Za THREAT_MODEL popuni [model](templates/THREAT-MODEL.md). REPORT_ONLY koristi postojeće rezultate. Za objedinjavanje izveštaja drugih alata koristi [ugovore za uvoz](references/integrations.md) i scripts/integrations.py. Neslaganja prikaži zasebno.
3. Za RELEASE_REVIEW prati [pregled izdanja](references/release-review.md). Prikaži preporuku odvojeno od CI odluke. Ne odobravaj i ne objavljuj izdanje. Za COMPLIANCE prvo pročitaj [pravila mapiranja](references/compliance.md). Navedi tačan obim i nepokrivene reference. Za ostale režime prvo zapiši plan. U [katalogu](references/catalog.md) odaberi primenljive profile, obavezne kontrole i dokaze. Za svaki obuhvaćeni ID rezerviši red i kad dokaz nedostaje. Zaključaj plan pre ocenjivanja. Zabeleži izostavljene profile i razloge.
4. Koristi isključivo ovlašćene, već raspoložive dokaze o sprovođenju kontrola, npr. odobrene politike, redigovane izvode konfiguracije, evidenciju promena i rezultate postojećih testova. Ne pokreći skenere, projekat, mrežne ili aktivne testove. Ne traži ranjivosti, ne reprodukuj napade. Nedostajuće dokaze traži od odgovornog lica.
5. Primeni [pravila ocenjivanja](references/decisions.md). Odvoji stanje koda od instalacije, lokalnu potvrdu od nezavisne i produkciju od staginga. Pregledaj tvrdnje koje se oslanjaju na više timova. Ne prihvataj izuzetke u ime vlasnika.
6. Prati [postupak izveštavanja](references/reporting.md). Za offline HTML, radni plan, poređenje i izvoz pročitaj [dashboard](references/dashboard.md). Za automatizaciju koristi lokalni scripts/report.py iz instaliranog paketa. Prikaži obim, nepotvrđene činjenice, do tri prioriteta, predložene ispravke i način potvrde. Odvojeno navedi rezultat CI politike. Nikada ne objavljuj nalaze automatski.
7. Uključi [poreklo metodologije i verzije standarda](references/sources.md) kada je relevantno. Ne nazivaj izveštaj sertifikatom.

Za početak pogledaj [primere](README.md).
