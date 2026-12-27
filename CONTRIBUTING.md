# Doprinosi

Otvori kratku radnu granu. U PR-u opiši poslovni uslov, ponašanje pre i posle, kompatibilnost sa starim ulazima, rezultate testova i ograničenja. Koristi sintetičke primere.

Iz korena pokreni `python -m unittest discover -s scripts -p "test_*.py"`. Za promenu kontrole uskladi katalog i navedi razlog promene ID. Za promenu formata dodaj test prethodne verzije. Ne uključuj privatne zapise i generisane rezultate.

## Provera dashboarda

Iz korena projekta sa aktivnim Python okruženjem, Node.js 24 i lokalnim Chrome pregledačem pokreni sledeće komande. Za Edge postavi MB_BROWSER na msedge. Koristi nov izlazni direktorijum. Node zavisnosti služe samo za test.

```sh
npm ci --prefix ci/browser --ignore-scripts --no-audit --no-fund
python ci/browser/fixture.py ../mb-browser-test
node ci/browser/test.cjs ../mb-browser-test
```
