# Uvoz rezultata · ugovor 1

Prihvati samo odobrene, redigovane izvode postojećih izveštaja. Za svaki izvor prepiši relevantne stavke u zaseban JSON prema [šemi](../schemas/integration.schema.json). Ovo su oznake za razmenu u MB. Izvori nemaju zajednički izvorni format. Adapteri ne pokreću alate, ne tumače slobodan tekst i ne čitaju sirove logove.

| Izvor i primer | Šta preneti | PASS | WARN | FAIL | UNKNOWN |
|---|---|---|---|---|---|
| [mage-review](../assets/integrations/mage-review.json) | nalaz, lokacija i potvrda pregleda | verified | finding | blocker | — |
| [mb-magento-marketplace-audit](../assets/integrations/mb-magento-marketplace-audit.json) | stavka iz odgovarajuće JSON liste | — | review | errors | excluded |
| [magento2-performance-audit](../assets/integrations/magento2-performance-audit.json) | kriterijum iz kontrolne liste i merenje | met | — | missed | skipped |
| [magento2-linter](../assets/integrations/magento2-linter.json) | pravilo, alat i lokacija | clean | warning | error | — |
| [hyva-module-compatibility](../assets/integrations/hyva-module-compatibility.json) | komponenta i potvrda kompatibilnosti | compatible | partial | incompatible | — |
| [php-testing](../assets/integrations/php-testing.json) | naziv testa i ishod | passed | — | failed, error | skipped |
| [wp-security-review](../assets/integrations/wp-security-review.json) | ocena, lokacija i kontrola | — | WARNING | CRITICAL | INFO |
| [devops-warden](../assets/integrations/devops-warden.json) | provereni uslov i rezultat dijagnostike | ok | warning | failed | unchecked |

Postavi contract na 1. Kopiraj project, env i revision iz zaključanog plana. Zapiši source iz tabele, verziju izvora u version, datum dokaza u date (YYYY-MM-DD) i stvarna ograničenja u limits. Bez tih podataka zatraži dopunu. Za svaku stavku u items upiši control iz plana, stabilnu oznaku predmeta u subject, izvornu referencu u reference, sažetak u evidence i oznaku iz odgovarajućeg reda u label. Izostanak greške nije dokaz prolaza.

Pokreni [primer iz README](../README.md#integracije). Dozvoljeno je 1–64 fajla, ukupno 8 MiB i 5000 stavki. Nevažeći ugovor zaustavlja uvoz. Koristi nov, privatan izlazni direktorijum. Pre deljenja ručno proveri redakciju.

Za isti control i subject objedini samo dokaze o istoj tvrdnji. Za različite module ili kriterijume koristi različite oznake. Identičan zapis se prikazuje jednom. Različite reference, verzije i datumi ostaju vidljivi. Dve različite poznate ocene idu u conflicts. UNKNOWN bez takvog sukoba ide u unresolved. Ostalo ulazi u agreements, čak i pojedinačan nalaz. Broj observations uključuje ponavljanja.

Pročitaj REVIEW.txt i proveri originalne reference. Za neslaganja zabeleži odgovornu osobu i traži dodatni dokaz. Tek posle pregleda prenesi potvrđene činjenice u input.json prema [pravilima izveštavanja](reporting.md). Izlazni kod 0 označava uspešan uvoz. Nema automatskog menjanja statusa kontrola, osnove ili CI odluke.
