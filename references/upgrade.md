# Prelazak na 1.6.0

Prethodni planovi i osnove ostaju čitljivi. Za [pregled izdanja](release-review.md) generiši nov plan. Stara verzija ne prihvata novi režim. Sačuvaj prethodnu instalaciju i pokreni SELF_TEST.

## Prelazak na 1.5.0

[Integracije](integrations.md) su opcione. Plan, input.json, baseline i dashboard ostaju kompatibilni sa 1.4.0. Sačuvaj prethodnu instalaciju, instaliraj paket zasebno i pokreni SELF_TEST.

## Prelazak na 1.4.0

Sačuvaj lokalne izveštaje i prethodnu instalaciju. Nema promene formata plana, osnove ili matrice iz 1.3.0. Stari HTML fajlovi se ne menjaju. Za [novi prikaz](dashboard.md) generiši izveštaj u zaseban direktorijum sa odgovarajućim odobrenim podacima. Pokreni SELF_TEST sa 130 testova.

## Prelazak na 1.3.0

Katalog kontrola ostaje 1.2 sa 305 oznaka i 41 profilom. [Registar veza](compliance.md) ima zasebnu verziju 1.3.0. Raniji planovi sa ručnim oznakama ostaju čitljivi. Za novu matricu generiši novi plan i odobri eventualni prenos dokaza. Prethodna verzija ne učitava planove sa mapping_version. Sačuvaj prethodni plan i instalaciju za povratak. SELF_TEST obuhvata 110 testova.

## Prelazak na 1.2.0

Novi planovi i snimci koriste katalog 1.2. Svih 200 prethodnih oznaka je sačuvano. Postojeći izbori platformi zadržavaju raniji obim. Za 105 dodatnih kontrola odaberi [nove profile](catalog.md#izbor-preko-metapodataka) i potvrdi proširenje plana.

- Učitavanje stare osnove v1 ili v2 sa katalogom 1.1 prenosi otvorene i zaključene zapise u novi snimak v2 sa katalogom 1.2. Sačuvaj original za povratak na prethodnu instalaciju.
- Za prekinut pregled iz verzije 1.1 koristi neizmenjen plan i odgovarajući final.json. Nastavak čuva verziju plana. Za povećani obim napravi nov plan.
- Za proveru instalacije pokreni python scripts/self_test.py. Očekuj 41 profil, 305 kontrola i najmanje 79 testova.

## Opcije uvedene u 1.1.0

Nove opcije su dobrovoljne. Planovi bez njih zadržavaju prethodna pravila. Ne koristi stvarne tajne u registru. Katalog 1.1 zadržava ID verzije 1.0.

## Plan i dokazi

Umesto --profiles prosledi --metadata sa JSON objektom poput [primera](../assets/metadata.json). Platforme su php, magento2, magento2-extension, wordpress, wordpress-plugin, woocommerce i laravel. Dodaj eksplicitne oznake profila u services. deployed dodaje WEB. Odabir koristi samo unete metapodatke. Odobri plan nezavisno.

--max-age-days postavlja mapu max_age_days za sve ID. Vlasnik može pojedinačno podesiti dane pre odobrenja. Za PASS, FAIL i WARN pod tom politikom unesi observed_on u formatu YYYY-MM-DD. Granica je uključiva. Gleda se i datum trenutne obrade, tako da naknadno preračunavanje može odbiti stari dokaz. Za istorijske rezultate čuvaj original. Datum iz budućnosti ili istekao dokaz prekidaju ocenjivanje. Kada nema potvrde upiši MANUAL i razlog.

--expected-commit postavlja expected_commit u plan. U registar dodaj deployed_commit iz odobrene evidencije. Porede se pune 40 ili 64 heksadecimalne oznake. Razlika prekida obradu. Autentičnost zapisa i veza sa stvarnim deploymentom ostaju odgovornost vlasnika.

## Grupisanje i čuvanje

Za zajednički uzrok unesi isti issue_ref na više redova. Izveštaj zadržava najozbiljniji nalaz i niz controls u findings.json za istu odluku i status. Detalji svih redova ostaju u final.json. Pokrivenost, trend i odluka i dalje računaju pojedinačne kontrole.

Učitavanje prethodne osnove verzije 1 automatski pravi kopiju u formatu 2 sa početnim stanjem istorije. Izvorni fajl ostaje netaknut. Verzija 2 sadrži catalog i history za svaki zapis. Stara instalacija ne može čitati novi format. Kontroliši kompatibilnost pre odobravanja nove osnove.

Pre generisanja izlaza maskiraju se prepoznati obrasci e-pošte, autorizacije, kolačića, imenovanih lozinki i pojedinih tokena. Ne postoji garancija da su svi podaci uklonjeni. Ulaz, plan i radni direktorijum moraju već biti privatni i redigovani.

## Nastavak

Sačuvaj izveštaj sa stop postavljenim na INTERRUPTED. Koristi prethodno odobreni plan iz iste verzije kataloga i proverenu privatnu kopiju final.json.

```sh
python scripts/resume.py --plan ../mb-plan/plan.json --report ../mb-result/final.json --out ../mb-continued
```

Uporedi pending.json, nastavi unos u novom input.json i ponovo priloži važeću osnovu i izuzetke pri oceni. Zadrži iste verzije pravila i plana. Skripta potvrđuje jednakost plana i kataloga, ne autentičnost fajlova. Završi unos pre postavljanja stop na NONE.
