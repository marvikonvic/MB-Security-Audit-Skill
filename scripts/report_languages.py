"""Localized presentation labels. Control identifiers and machine states stay stable."""
LANGUAGES = ("en", "sr-Latn", "sr-Cyrl", "de", "hr", "bs")
LABELS = """
portfolio|Portfolio report|Portfolio izveštaj|Портфолио извештај|Portfoliobericht|Izvješće o portfelju|Izvještaj o portfoliju
client|Client report|Izveštaj za klijenta|Извештај за клијента|Kundenbericht|Izvješće za klijenta|Izvještaj za klijenta
executive|Executive report|Izveštaj za upravu|Извештај за управу|Managementbericht|Izvješće za upravu|Izvještaj za upravu
technical|Technical report|Tehnički izveštaj|Технички извештај|Technischer Bericht|Tehničko izvješće|Tehnički izvještaj
infrastructure|Infrastructure priorities|Prioriteti infrastrukture|Приоритети инфраструктуре|Infrastrukturprioritäten|Prioriteti infrastrukture|Prioriteti infrastrukture
compliance|Compliance report|Izveštaj o usklađenosti|Извештај о усклађености|Konformitätsbericht|Izvješće o usklađenosti|Izvještaj o usklađenosti
developer|Developer action plan|Plan ispravki|План исправки|Maßnahmenplan|Plan ispravaka|Plan ispravki
release|Release readiness|Spremnost izdanja|Спремност издања|Freigabereife|Spremnost izdanja|Spremnost izdanja
account|Client|Klijent|Клијент|Kunde|Klijent|Klijent
project|Project|Projekat|Пројекат|Projekt|Projekt|Projekt
technology|Technology|Tehnologija|Технологија|Technologie|Tehnologija|Tehnologija
all|All|Sve|Све|Alle|Sve|Sve
env|Environment|Okruženje|Окружење|Umgebung|Okruženje|Okruženje
revision|Revision|Revizija|Ревизија|Revision|Revizija|Revizija
date|Date|Datum|Датум|Datum|Datum|Datum
history|Score history|Istorija ocena|Историја оцена|Bewertungsverlauf|Povijest ocjena|Historija ocjena
score|Score|Ocena|Оцена|Bewertung|Ocjena|Ocjena
coverage|Coverage %|Pokrivenost %|Покривеност %|Abdeckung %|Pokrivenost %|Pokrivenost %
severity|Severity|Ozbiljnost|Озбиљност|Schweregrad|Ozbiljnost|Ozbiljnost
critical|Critical|Kritično|Критично|Kritisch|Kritično|Kritično
high|High|Visoko|Високо|Hoch|Visoko|Visoko
medium|Medium|Srednje|Средње|Mittel|Srednje|Srednje
low|Low|Nisko|Ниско|Niedrig|Nisko|Nisko
informational|Info|Info|Инфо|Info|Info|Info
overdue|Overdue SLA|Probijen rok|Пробијен рок|SLA überfällig|Prekoračen rok|Prekoračen rok
shared|Shared risks|Zajednički rizici|Заједнички ризици|Gemeinsame Risiken|Zajednički rizici|Zajednički rizici
component|Component|Komponenta|Компонента|Komponente|Komponenta|Komponenta
comparison|Environment comparison|Poređenje okruženja|Поређење окружења|Umgebungsvergleich|Usporedba okruženja|Poređenje okruženja
register|Register|Registar|Регистар|Register|Registar|Registar
status|Status|Status|Статус|Status|Status|Status
impact|Business impact|Poslovni uticaj|Пословни утицај|Geschäftsfolgen|Poslovni utjecaj|Poslovni utjecaj
decision|Decision|Odluka|Одлука|Entscheidung|Odluka|Odluka
owner|Owner|Odgovorna osoba|Одговорна особа|Verantwortung|Odgovorna osoba|Odgovorna osoba
deadline|Deadline|Rok|Рок|Frist|Rok|Rok
fix|Remediation|Ispravka|Исправка|Maßnahme|Ispravak|Ispravka
evidence|Evidence|Dokaz|Доказ|Nachweis|Dokaz|Dokaz
retest|Retest|Ponovna provera|Поновна провера|Nachprüfung|Ponovna provjera|Ponovna provjera
missing|Missing controls|Nedostajuće kontrole|Недостајуће контроле|Fehlende Kontrollen|Nedostajuće kontrole|Nedostajuće kontrole
condition|Manual approval conditions|Uslovi za ručno odobrenje|Услови за ручно одобрење|Bedingungen für manuelle Freigabe|Uvjeti za ručno odobrenje|Uvjeti za ručno odobrenje
reviewer|Reviewed by|Pregledao|Прегледао|Geprüft von|Pregledao|Pregledao
number|Report number|Broj izveštaja|Број извештаја|Berichtsnummer|Broj izvješća|Broj izvještaja
classification|Classification|Poverljivost|Поверљивост|Vertraulichkeit|Povjerljivost|Povjerljivost
signature|Signature|Potpis|Потпис|Unterschrift|Potpis|Potpis
versions|Document history|Istorija dokumenta|Историја документа|Dokumentverlauf|Povijest dokumenta|Historija dokumenta
passport|Extension release passport|Pasoš izdanja ekstenzije|Пасош издања екстензије|Erweiterungspass|Putovnica izdanja proširenja|Pasoš izdanja ekstenzije
module|Module|Modul|Модул|Modul|Modul|Modul
title|Finding|Nalaz|Налаз|Befund|Nalaz|Nalaz
"""


def labels(language):
    column = LANGUAGES.index(language)
    result = {key: key for key in ("ID", "CI", "Magento", "PHP", "Δ", "production", "staging")}
    for line in LABELS.strip().splitlines():
        key, *values = line.split("|")
        result[key] = values[column]
    return result
