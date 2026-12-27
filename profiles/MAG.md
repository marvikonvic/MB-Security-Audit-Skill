# Magento 2 instalacija

Predloženi dokazi — Redigovan zapis deploymenta, verzija, inventar modula i potvrda operatera. Za svaki kriterijum navedi zasebnu referencu, verziju i datum ili konkretnu prazninu.

| ID | Kriterijum za PASS |
|---|---|
| MAG.01 | Produkcija koristi production režim ili dokumentovan izuzetak |
| MAG.02 | Instalirano izdanje ima evidenciju primene Adobe biltena |
| MAG.03 | Administratorski MFA je primenjen i potvrđen |
| MAG.04 | Politika admin putanje je evidentirana odvojeno od MFA |
| MAG.05 | Checkout ima primenjenu CSP politiku uz odvojenu evidenciju report-only |
| MAG.06 | Web root je pub ili ekvivalent sa izolovanim privatnim direktorijumima |
| MAG.07 | env.php ima ograničene dozvole i odvojen životni ciklus |
| MAG.08 | auth.json i Composer kredencijali ostaju privatni |
| MAG.09 | Ključ šifrovanja zaštićen je i razdvojen između nezavisnih okruženja |
| MAG.10 | Integracije imaju minimalan ACL |
| MAG.11 | FPC i Varnish odvajaju privatne podatke |
| MAG.12 | Checkout skripte imaju vlasnika, poreklo i svrhu |
| MAG.13 | Postoji inventar nezavisnih modula i verzija |
| MAG.14 | Nekorišćene integracije i tokeni su opozvani |
| MAG.15 | Cron i consumers imaju minimalna sistemska prava |
| MAG.16 | Kritične administrativne izmene imaju audit trag |
| MAG.17 | Prateći servisi su u podržanoj matrici verzija |
