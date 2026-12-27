# Identitet i pristup

Predloženi dokazi — Matrica uloga, redigovana politika sesije i zapis testova identiteta. Za svaki kriterijum navedi zasebnu referencu, verziju i datum ili konkretnu prazninu.

| ID | Kriterijum za PASS |
|---|---|
| AUTH.01 | Javni i privatni API imaju odobrenu politiku identiteta |
| AUTH.02 | Sesijski kolačići koriste Secure, HttpOnly i opravdan SameSite |
| AUTH.03 | Prijava, OTP, reset, registracija i skupi pozivi imaju definisana ograničenja učestalosti |
| AUTH.04 | Lozinke prati odobrena politika dužine i bezbednog skladištenja ili upravljani identitet |
| AUTH.05 | Administracija zahteva odgovarajuću ulogu |
| AUTH.06 | Prava na objekte poštuju vlasništvo ili izričitu delegaciju |
| AUTH.07 | Promene stanja koriste odgovarajuće metode i zaštitu od CSRF za sesije sa kolačićima |
| AUTH.08 | Oporavak koristi jednokratnu vremenski ograničenu potvrdu koja se poništava promenom lozinke |
| AUTH.09 | Izdavanje tokena koristi standardni bezbedni generator |
| AUTH.10 | Neuspešne prijave poštuju kontrolisano usporavanje |
| AUTH.11 | Identifikator sesije se obnavlja posle prijave i promene privilegija |
| AUTH.12 | Odjava opoziva serversku sesiju |
| AUTH.13 | Postoje apsolutni rok i rok neaktivnosti sesije |
| AUTH.14 | Promena lozinke omogućava odjavu ostalih sesija |
| AUTH.15 | Privilegovani nalozi imaju obavezan MFA |
| AUTH.16 | Promene MFA, lozinke i primarnog kontakta zahtevaju ponovnu potvrdu identiteta |
| AUTH.17 | Odgovori za oporavak čuvaju privatnost naloga |
| AUTH.18 | API tokeni imaju ograničen opseg, trajanje i opoziv |
| AUTH.19 | Podaci organizacija su međusobno izolovani |
| AUTH.20 | Administratorske privilegije su minimalne i periodično odobrene |
| AUTH.21 | JWT politika definiše dozvoljene algoritme, izdavaoca, publiku, rok i rotaciju |
