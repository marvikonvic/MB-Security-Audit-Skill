# Laminas

**Vlasnik kriterijuma** — Tim Laminas aplikacije

**Primenljivost** — Za Laminas MVC ili middleware aplikacije. Obuhvati samo korišćene komponente.

| ID | Kriterijum za PASS | Predloženi dokaz |
|---|---|---|
| LAMINAS.01 | Redosled spajanja konfiguracije je ponovljiv po okruženju | Manifest redosleda modula |
| LAMINAS.02 | Servisni aliasi vode ka odobrenim implementacijama | Izvod ServiceManager mape |
| LAMINAS.03 | Redosled middleware ili MVC događaja prati odobreni tok obrade | Dijagram životnog ciklusa zahteva |
| LAMINAS.04 | Rute imaju izričito imenovane ciljne kontrolere ili handlere | Evidencija registrovanih ruta |
| LAMINAS.05 | InputFilter grupe odgovaraju nameni obrasca | Ugovor polja i grupa validacije |
| LAMINAS.06 | Hydrator ima dokumentovanu mapu upisivih svojstava | Mapa prenosa u objekte |
| LAMINAS.07 | Generisana konfiguracija nosi oznaku odgovarajućeg izdanja | Zapis obnove konfiguracionog keša |
