# Roadmap

Početno stanje 1.0.0 obuhvata 200 kontrola, 26 profila, 10 režima i 18 testova. Cilj je 300–350 kontrola, više od 40 profila i 12 režima, uz proveru kvaliteta svake nove kontrole. Redosled je predlog razvoja. Objavljena izdanja prati [changelog](CHANGELOG.md).

## 1.1.0 · Pouzdanost i SELF_TEST

- [x] Izbor profila po odobrenim metapodacima projekta, uz ručni izbor.
- [x] Starost i validnost dokaza, prag po kontroli, datum i razlog odbijanja.
- [x] Poređenje očekivanog Git commita sa evidencijom deploymenta.
- [x] Objedinjavanje istog nalaza kroz više profila bez gubitka kontrola.
- [x] Automatsko maskiranje poverljivih podataka u svim izlaznim formatima i sintetički testovi.
- [x] Istorija ozbiljnosti i potvrđenih promena po stabilnom ID.
- [x] Nastavak prekinutog rada uz isti projekat, okruženje, plan, politiku i reviziju.
- [x] Verzija kataloga i migracija stare osnove bez menjanja originala.
- [x] SELF_TEST proverava duplirane ID, interne veze, JSON šeme, učitavanje svih profila, kompatibilnost osnove, pokrivenost, CI za nepotpune rezultate, redakciju i usaglašenost dokumentacije sa kodom.
- [x] Najmanje 50 smislenih testova, uključujući neuspešne scenarije i regresije.

## 1.2.0 · Novi profili

Ukupno 305 kontrola u 41 profilu. [Izbor profila](references/catalog.md#izbor-preko-metapodataka).

- [x] Prvi prioritet imaju Magento Marketplace, ERP Integration, SaaS i Payment Gateway.
- [x] Adobe Commerce, Hyvä Checkout, Symfony i Laminas.
- [x] REST API, GraphQL, Email (SPF, DKIM, DMARC), Object Storage (S3 i kompatibilni servisi), cPanel, Supply Chain i AI Application (privatnost, dozvole, podaci).
- [x] Svaki profil ima vlasnika kriterijuma, primenljivost, dokaze, jedinstvene ID i testove bez dupliranja odgovornosti.

## 1.3.0 · Usklađenost

[Obim i ograničenja](references/compliance.md) — 157 odabranih referenci, 355 veza, CIS profil za Docker.

- [x] Proveriti mapiranja prema tačnim izdanjima OWASP ASVS, OWASP Top 10, OWASP API Security Top 10, CWE, CIS Benchmarks, PCI DSS, GDPR, ISO 27001 i NIST Cybersecurity Framework.
- [x] Metapodaci po kontroli obuhvataju naziv, kategoriju, obaveznost, okruženje, ozbiljnost, vrstu i rok dokaza, izdanje i oznaku zahteva.
- [x] Evidentirati nepokrivene zahteve i izuzetke. Mapiranje ne potvrđuje sertifikaciju.

## 1.4.0 · Offline HTML dashboard

[Upotreba i ograničenja](references/dashboard.md)

- [x] Svetla i tamna tema, logo i naziv organizacije, engleski i srpski jezik, bez CDN-a.
- [x] Grafikoni ozbiljnosti, istorijski trendovi, pokrivenost po komponentama i poređenje izdanja.
- [x] Pretraga i filteri nalaza, prihvaćeni rizici, rokovi i interaktivni plan ispravki.
- [x] PDF i CSV izvoz uz proveru redakcije i pristupačnosti.

## 1.5.0 · Integracije (završeno)

- [x] Potvrditi ugovore za uvoz postojećih rezultata mage-review, mb-magento-marketplace-audit, magento2-performance-audit, magento2-linter i hyva-module-compatibility.
- [x] Dodati php-testing, wp-security-review i devops-warden.
- [x] Očuvati izvor, verziju, datum i ograničenja. Objediniti duplikate i posebno prikazati neslaganja. Svaki adapter dobija sintetičku probu kompatibilnosti.

## 1.6.0 · RELEASE_REVIEW (završeno)

- [x] Pregledati dokaze o kontrolama, zavisnostima, kvalitetu koda, testovima, dokumentaciji, Marketplace kriterijumima, backupu, rollbacku i deploymentu.
- [x] Prikazati odluku, razloge, odgovorna lica i uslove za ručno odobrenje. Ne objavljivati izdanje automatski.
