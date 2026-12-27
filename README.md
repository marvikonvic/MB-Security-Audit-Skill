# MB Security Audit 1.0.0

Lokalni pregled odobrenih dokaza o bezbednosnim kontrolama. Paket sadrži 200 kontrola u 26 profila. Izaberi opseg prema [katalogu](references/catalog.md). Skill može da radi kroz uputstva i šablone. Pomoćni programi prave registar i izveštaje iz redigovanih podataka. Ne povezuju se sa sistemom koji se ocenjuje.

## Primeri poziva

- `$mb-security-audit FULL — za Magento 2 ekstenziju napravi pregled na osnovu priložene dokumentacije izdanja. Prikaži gde nedostaju dokazi.`
- `$mb-security-audit THREAT_MODEL — pripremi model za Laravel aplikaciju na osnovu opisa uloga, podataka i integracija.`
- `$mb-security-audit PR_REVIEW — uporedi priloženi odobreni plan, nalaze i prethodnu osnovu za ovu reviziju. Bez objave komentara.`
- `$mb-security-audit RETEST — poveži potvrde ispravki sa prethodnim izveštajem i izdvoji još otvorene obaveze.`

## Instalacija i lokalni primer

Direktorijum mb-security-audit sa SKILL.md ide u korisnički direktorijum skills. U novoj sesiji pozovi ga kao `$mb-security-audit`. Python 3.11+ i jsonschema 4.26.0 su potrebni samo za automatizovane izveštaje. Za prenos na drugu mašinu pripremi zasebno okruženje sa requirements.txt po lokalnoj politici. Skripte ne instaliraju pakete.

PowerShell primer za lokalnu instalaciju u ovom korisničkom profilu. Izaberi nov odredišni direktorijum za svako pokretanje.

```powershell
$skill = Join-Path $HOME '.codex/skills/mb-security-audit'
$python = Join-Path $env:LOCALAPPDATA 'MB-Security-Audit/1.0.0/Scripts/python.exe'
$dest = Join-Path $env:TEMP ("mb-demo-" + [guid]::NewGuid())
& $python "$skill/scripts/report.py" --plan "$skill/assets/plan.json" --input "$skill/assets/input.json" --out $dest
```

Primer je sintetički. Očekuj PARTIAL, BLOCK i 66,67% pokrivenosti. Za sopstveni plan iz istog okruženja upotrebi sledeći primer.

```powershell
$draft = Join-Path $env:TEMP ("mb-plan-" + [guid]::NewGuid())
& $python "$skill/scripts/plan.py" --project store-module --env staging --revision v1.0.0 --scope "Magento modul" --profiles MEX APP DEP SEC CI --required CI.06 --out $draft
```

Prilagodi obim, potvrdi obavezne kontrole i popuni input.json prema [pravilima izveštavanja](references/reporting.md). Prazan plan ostaje INTERRUPTED. Za poređenje dodaj --baseline i --exceptions sa odobrenim putanjama. Za CI koristi --ci. Za proveru paketa pokreni scripts/test_report.py istim interpreterom.

[Režimi](references/workflows.md) · [Ocenjivanje](references/decisions.md) · [Izvori](references/sources.md) · [Bezbednost](references/safety.md)
