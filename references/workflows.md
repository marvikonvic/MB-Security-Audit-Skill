# Izbor režima

Ulazi prema potrebi su PROJECT, ENV, PROJECT_TYPE, PLATFORM, REPO_PATH, TARGET_URL, BASE_REF, HEAD_REF, BASELINE_PATH, AUDIT_PROFILE, REPORT_LANGUAGE, REPORT_FORMATS i ograničenja vremena i troška. Podrazumevano READ_ONLY=true, NETWORK_ACCESS=false, INCLUDE_VENDOR=false, INCLUDE_GENERATED=false, INCLUDE_TESTS=true i INCLUDE_INFRASTRUCTURE samo za postavljene sisteme. Zavisnosti pokriva evidencija paketa. Ove opcije tumači voditelj pregleda.

| Režim | Opseg i rezultat |
|---|---|
| SELF_TEST | Iz korena instalacije pokreni python scripts/self_test.py. Prijavi verziju, broj testova, ograničenja ili neuspeh. Bez projekta i njegove dokumentacije. |
| GUIDANCE | Odgovori na konkretno pitanje na osnovu pravila. Bez artefakata. |
| QUICK | Odaberi osnovne dokaze o pristupu, izdanju, privatnosti i oporavku. Navedi ograničen obim. |
| FULL | Uključi sve primenljive profile. Organizuj rad po komponentama, usaglasi zajedničke odgovornosti i proveri pokrivenost. |
| DIFF | Zabeleži obe revizije i odobren spisak promenjenih kontrola, uključujući zajedničke ugovore. Izvesti samo o tom obimu. |
| PR_REVIEW | DIFF uz PR identifikator, pouzdan plan iz ciljne grane i odluku CI. Ne šalji komentar i ne spajaj grane. |
| INCREMENTAL | Koristi poslednju odobrenu osnovu i evidenciju promena. Osveži dokaze za promenjene komponente i zavisne odgovornosti. Ostatak ostaje bez nove potvrde. |
| RETEST | Poveži prethodni ID sa potvrdom ispravke i novim rezultatom za istu kontrolu. Razdvoji ispravljen kod od dokaza primene na okruženju. |
| COMPLIANCE | Koristi [registar izvora](compliance.md). Navedi izdanje, nivo, zahtev, lokalni ID, dokaz i odstupanje. Nepokrivene zahteve prikaži eksplicitno. |
| THREAT_MODEL | Popuni šablon sa vlasnikom. Odvoji pretpostavke i potvrđene poslovne uslove. |
| RELEASE_REVIEW | [Proveri devet oblasti](release-review.md) i prikaži odluku, razloge, odgovornosti i uslove za ručno odobrenje. Bez objave. |
| REPORT_ONLY | Preračunaj postojeći redigovani zapis, sačuvaj originalni režim, datum i obim. Bez novog ocenjivanja. |

## Organizacija i nastavak

Pre početka proceni trošak po komponenti. MAX_DURATION_MINUTES, MAX_COST_USD i maksimalan broj kontrola su organizaciona ograničenja. Ako nema telemetrije, ne obećavaj novčani limit. Postavi spoljašnji limit ili ostani na raspoloživim podacima. Posle svake komponente sačuvaj radnu kopiju registra, vreme, otvorena pitanja i sledeći ID. Na prekid označi INTERRUPTED, preostale redove SKIPPED uz razlog. Nastavi samo za isti plan, verziju, politiku i okruženje u novom direktorijumu. Tehnička greška je FAILED.

Za veće preglede usaglasi odgovornosti između komponenti, npr. tim koji arhivira podatke i tim koji potvrđuje povraćaj. Zabeleži razlike u verzijama dokaza. Ne delegiraj bez odobrenja. Za nezavisnu proveru daj drugom ovlašćenom recenzentu kriterijum i redigovan dokaz bez prve presude, zatim evidentiraj neslaganje i obrazloženje. Ako nije dostupan, ostavi oznaku NOT_REVIEWED.
