# COMPLIANCE · 1.3.0

## Šta se meri

MB povezuje lokalne zapise sa odabranim oznakama devet izvora. Veze pokazuju gde postoji relevantan dokaz. Procenu primenljivosti i adekvatnosti prepuštaju vlasniku kontrole. Nema sertifikacije, pravnog mišljenja ni procenta ispunjenosti celog standarda. Koristi izdanje iz plana i odobrenu kopiju izvora. Ako je potrebno drugo izdanje, nemoj prenositi zaključke po sličnosti oznaka.

## Obim izdanja

| Ključ | Izvor | Stavke | Tumačenje |
|---|---|---:|---|
| ASVS | [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | 66 | Odabrani zahtevi. L1, L2 i L3 predstavljaju nivo pojedine reference. Ne potvrđuju nivo aplikacije. |
| TOP10 | [OWASP Top 10 2025](https://top10.owasp.org/2025/) | 10 | Svih deset kategorija rizika |
| API10 | [OWASP API Security Top 10 2023](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) | 10 | Svih deset API kategorija |
| CWE | [MITRE CWE 4.17](https://cwe.mitre.org/data/archive/) | 18 | Izbor oznaka klasifikacije. Oznaka ne potvrđuje slabost. |
| CIS | [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker) [1.6.0](https://github.com/docker/docker-bench-security/tree/154869da6418089decf7e1ab0cfca0e1cdfc5c49) | 7 | Samo Docker. Uporedi sa odobrenim profilom i izdanjem benchmarka. |
| PCI | [PCI DSS 4.0.1](https://www.pcisecuritystandards.org/document_library/) | 8 | Izbor za softver, plaćanja i pristup. Potvrdi obim kartičnog okruženja. |
| GDPR | [Uredba EU 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng) | 13 | Izbor članova i stavova. Vlasnik obrade utvrđuje relevantne obaveze. |
| ISO27001 | [ISO/IEC 27001:2022](https://www.iso.org/standard/27001) | 14 | Izbor iz Aneksa A. Uporedi sa izjavom o primenljivosti organizacije i licenciranim izdanjem. |
| NIST | [NIST CSF 2.0](https://doi.org/10.6028/NIST.CSWP.29) | 11 | Odabrani ishodi okvira |

[Registar](../standards/crosswalk.json) ima 157 referenci i 355 veza. Veze pokrivaju 220 od 305 lokalnih kontrola u svim profilima (41). Preostalih 85 nema dodeljenu referencu. Veze iz različitih platformi ne podrazumevaju da su sve platforme obavezne. Za svaki OUT_OF_SCOPE ili REVIEW utvrdi koje veze stvarno pripadaju obimu. Naslovi tema su kratki opisi za lokalnu upotrebu. Veze su procena relevantnosti koju održava projekat MB. Izvan navedenog obima nema pretpostavke da su ostali zahtevi pregledani. CIS i ISO sadržaj proveri prema primerku koji organizacija koristi pre formalnog izveštavanja.

## Priprema

Iz korena paketa izaberi jedan ključ, više ključeva razdvojenih zarezom ili ALL. Za dodatne zahteve koristi ponovljivu opciju --reference sa odobrenim identifikatorom. Dodatni ID ulazi kao UNMAPPED. Program ne proverava da li ta oznaka postoji u spoljnjem izdanju. Dopuni sve relevantne oznake iz svog registra, posebno za formalni pregled.

```sh
python scripts/plan.py --project store --env staging --revision v3 --scope "Pristup i privatnost" --profiles AUTH PRIV BACKUP --mode COMPLIANCE --standard GDPR,NIST --reference "GDPR:15(1)" --required AUTH.15 --max-age-days 90 --out ../mb-plan-13
python scripts/report.py --plan ../mb-plan-13/plan.json --input ../mb-plan-13/input.json --out ../mb-result-13
```

Pre druge komande popuni redigovane reference dokaza, datume observed_on i statuse. Ne menjaj automatski upisane vrednosti standard u redovima. Za starost dokaza primenjuje se odobreni prag plana. Po završetku unosa postavi stop na NONE. Nezavršen primer ostaje INTERRUPTED i blokira prolaz. Nadogradnja postojećeg ručnog plana na novi režim zahteva nov odobreni plan.

## Izlazi i odluke

- COMPLIANCE.md i odeljak u FINAL-REPORT.md i report.html navode izvor, izdanje, stavku, nivo kada postoji, lokalne oznake, dokaz i odluku o izuzetku.
- compliance.json i polje compliance u final.json sadrže [istu strukturu](../schemas/compliance.schema.json). U controls se za svaki odabrani ID nalaze naziv, kategorija, obaveznost, okruženje, predložena ozbiljnost, vrsta i opis dokaza, rok i oznake izvora.
- [Lokalna politika](../standards/policy.json) daje orijentacionu ozbiljnost i vrstu dokaza prema profilu. Odobreni plan određuje obaveznost i rok. Null označava da prag nije postavljen. Ozbiljnost stvarnog nalaza određuje recenzent. Ove vrednosti nisu zahtevi izdavača.
- Jedan lokalni dokaz može biti relevantan za više stavki. Osnovna pokrivenost i CI računaju kontrolu jednom. ALLOW se odnosi na plan, čak i kada postoje stavke van plana. Pregledaj ih pre bilo kakve odluke o usklađenosti.

| Status reference | Značenje |
|---|---|
| UNMAPPED | Nije određena lokalna kontrola. Traži odluku vlasnika. |
| OUT_OF_SCOPE | Postoji veza, ali nijedna od vezanih kontrola nije izabrana. |
| FINDING | Najmanje jedna vezana kontrola ima otvoren FAIL. |
| EXCEPTION | Postoji važeće izuzeće uz FAIL i nema drugog otvorenog FAIL. |
| NOT_APPLICABLE | Sve vezane kontrole su u planu i obrazloženo N/A. |
| REVIEW | Veza je delimična, statusi mešoviti ili postoji nepotvrđen dokaz ili WARN. |
| EVIDENCED | Sve lokalno povezane kontrole imaju PASS. Preostali uslovi izvora mogu i dalje biti neprovereni. |

Lista missing čuva neizabrane lokalne oznake i kada je druga kontrola već dala FINDING ili EXCEPTION. Lista unmapped_controls prikazuje suprotan smer, lokalne kontrole bez veze sa odabranim izvorima.
