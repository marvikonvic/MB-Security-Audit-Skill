# Web i produkcija

Predloženi dokazi — Redigovan zapis efektivne politike na aplikaciji i posrednicima. Za svaki kriterijum navedi zasebnu referencu, verziju i datum ili konkretnu prazninu.

| ID | Kriterijum za PASS |
|---|---|
| WEB.01 | HTTP prelazi na HTTPS trajnom redirekcijom 301 ili 308 uz sadržaj preko HTTPS |
| WEB.02 | Potvrđeni su lanac, domen, obnova sertifikata i politika TLS 1.2 ili novijeg |
| WEB.03 | HSTS trajanje prati politiku sa potvrdom spremnosti poddomena |
| WEB.04 | CSP ograničava skripte uz dokumentovane izuzetke i razlikuje režime primene |
| WEB.05 | Ugrađivanje stranica ograničeno je politikom frame-ancestors ili X-Frame-Options |
| WEB.06 | MIME politika uključuje nosniff |
| WEB.07 | Referrer politika ograničava prenos privatnih putanja |
| WEB.08 | Permissions Policy ograničava nepotrebne funkcije |
| WEB.09 | Odgovori minimizuju nepotrebne podatke o tehnologiji |
| WEB.10 | Debug i detaljne poruke su isključeni u produkciji |
| WEB.11 | Produkcija odvaja test naloge, demo podatke, kopije, metapodatke i interne mape izvora |
| WEB.12 | Neuspele prijave i odbijene privilegije imaju redigovan zapis i alarmiranje |
