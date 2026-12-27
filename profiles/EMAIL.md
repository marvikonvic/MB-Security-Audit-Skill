# Email

**Vlasnik kriterijuma** — Administrator domena

**Primenljivost** — Za domene koji šalju poštu. Ocenjuj redigovane zapise vlasnika bez slanja poruka ili pristupa DNS-u.

| ID | Kriterijum za PASS | Predloženi dokaz |
|---|---|---|
| EMAIL.01 | Odobren je popis domena i servisa za slanje | Inventar pošiljalaca |
| EMAIL.02 | SPF politika usaglašena je sa odobrenim izvorima | Potvrda vlasnika SPF zapisa |
| EMAIL.03 | DKIM potpisivanje ima imenovane selektore i rokove zamene | Registar selektora bez ključeva |
| EMAIL.04 | DMARC politika odgovara odobrenom režimu za svaki domen | Izvod politike za domene i poddomene |
| EMAIL.05 | Poravnanje domena pošiljaoca ima potvrdu za svaki kanal | Redigovani Authentication-Results |
| EMAIL.06 | Zbirni izveštaji imaju imenovanog primaoca i rok pregleda | Dnevnik pregleda DMARC izveštaja |
| EMAIL.07 | Gašenje servisa povlači njegove dozvole za slanje | Potvrda uklanjanja pošiljaoca |
