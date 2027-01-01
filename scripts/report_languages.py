"""Localized presentation labels. Control identifiers and machine states stay stable."""
import argparse

NARRATIVE = ("en", "sr-Latn")
LANGUAGES = ("en", "sr-Latn", "de", "hr", "bs", "fr", "es", "it", "pt", "nl", "pl", "cs", "ro")
LABELS = """
portfolio|Portfolio report|Portfolio izveštaj|Portfoliobericht|Izvješće o portfelju|Izvještaj o portfoliju|Rapport de portefeuille|Informe de cartera|Rapporto di portafoglio|Relatório de portfólio|Portefeuilleverslag|Raport portfelowy|Zpráva o portfoliu|Raport de portofoliu
client|Client report|Izveštaj za klijenta|Kundenbericht|Izvješće za klijenta|Izvještaj za klijenta|Rapport client|Informe del cliente|Rapporto cliente|Relatório do cliente|Klantverslag|Raport klienta|Zpráva pro klienta|Raport pentru client
executive|Executive report|Izveštaj za upravu|Managementbericht|Izvješće za upravu|Izvještaj za upravu|Synthèse de direction|Resumen ejecutivo|Sintesi direzionale|Resumo executivo|Managementsamenvatting|Raport dla zarządu|Zpráva pro vedení|Rezumat executiv
technical|Technical report|Tehnički izveštaj|Technischer Bericht|Tehničko izvješće|Tehnički izvještaj|Rapport technique|Informe técnico|Rapporto tecnico|Relatório técnico|Technisch verslag|Raport techniczny|Technická zpráva|Raport tehnic
infrastructure|Infrastructure priorities|Prioriteti infrastrukture|Infrastrukturprioritäten|Prioriteti infrastrukture|Prioriteti infrastrukture|Priorités infrastructure|Prioridades de infraestructura|Priorità infrastrutturali|Prioridades de infraestrutura|Infrastructuurprioriteiten|Priorytety infrastruktury|Priority infrastruktury|Priorități de infrastructură
compliance|Compliance report|Izveštaj o usklađenosti|Konformitätsbericht|Izvješće o usklađenosti|Izvještaj o usklađenosti|Rapport de conformité|Informe de cumplimiento|Rapporto di conformità|Relatório de conformidade|Nalevingsverslag|Raport zgodności|Zpráva o souladu|Raport de conformitate
developer|Developer action plan|Plan ispravki|Maßnahmenplan|Plan ispravaka|Plan ispravki|Plan de correction|Plan de corrección|Piano di correzione|Plano de correção|Herstelplan|Plan naprawczy|Plán oprav|Plan de remediere
release|Release readiness|Spremnost izdanja|Freigabereife|Spremnost izdanja|Spremnost izdanja|Aptitude à la mise en ligne|Preparación del lanzamiento|Prontezza al rilascio|Prontidão para lançamento|Gereedheid voor release|Gotowość do wydania|Připravenost k vydání|Pregătire pentru lansare
account|Client|Klijent|Kunde|Klijent|Klijent|Client|Cliente|Cliente|Cliente|Klant|Klient|Klient|Client
project|Project|Projekat|Projekt|Projekt|Projekt|Projet|Proyecto|Progetto|Projeto|Project|Projekt|Projekt|Proiect
technology|Technology|Tehnologija|Technologie|Tehnologija|Tehnologija|Technologie|Tecnología|Tecnologia|Tecnologia|Technologie|Technologia|Technologie|Tehnologie
all|All|Sve|Alle|Sve|Sve|Tous|Todos|Tutti|Todos|Alle|Wszystkie|Vše|Toate
env|Environment|Okruženje|Umgebung|Okruženje|Okruženje|Environnement|Entorno|Ambiente|Ambiente|Omgeving|Środowisko|Prostředí|Mediu
revision|Revision|Revizija|Revision|Revizija|Revizija|Révision|Revisión|Revisione|Revisão|Revisie|Rewizja|Revize|Revizie
date|Date|Datum|Datum|Datum|Datum|Date|Fecha|Data|Data|Datum|Data|Datum|Dată
history|Score history|Istorija ocena|Bewertungsverlauf|Povijest ocjena|Historija ocjena|Historique des scores|Historial de puntuación|Storico punteggi|Histórico de pontuação|Scoreverloop|Historia ocen|Historie skóre|Istoric scor
score|Score|Ocena|Bewertung|Ocjena|Ocjena|Score|Puntuación|Punteggio|Pontuação|Score|Ocena|Skóre|Scor
coverage|Coverage %|Pokrivenost %|Abdeckung %|Pokrivenost %|Pokrivenost %|Couverture %|Cobertura %|Copertura %|Cobertura %|Dekking %|Pokrycie %|Pokrytí %|Acoperire %
severity|Severity|Ozbiljnost|Schweregrad|Ozbiljnost|Ozbiljnost|Gravité|Gravedad|Gravità|Gravidade|Ernst|Waga|Závažnost|Severitate
critical|Critical|Kritično|Kritisch|Kritično|Kritično|Critique|Crítica|Critica|Crítica|Kritiek|Krytyczna|Kritická|Critică
high|High|Visoko|Hoch|Visoko|Visoko|Élevée|Alta|Alta|Alta|Hoog|Wysoka|Vysoká|Ridicată
medium|Medium|Srednje|Mittel|Srednje|Srednje|Moyenne|Media|Media|Média|Gemiddeld|Średnia|Střední|Medie
low|Low|Nisko|Niedrig|Nisko|Nisko|Faible|Baja|Bassa|Baixa|Laag|Niska|Nízká|Redusă
informational|Info|Info|Info|Info|Info|Info|Info|Info|Info|Info|Info|Info|Info
overdue|Overdue SLA|Probijen rok|SLA überfällig|Prekoračen rok|Prekoračen rok|SLA dépassé|SLA vencido|SLA scaduto|SLA vencido|SLA verstreken|Przekroczone SLA|Překročené SLA|SLA depășit
shared|Shared risks|Zajednički rizici|Gemeinsame Risiken|Zajednički rizici|Zajednički rizici|Risques communs|Riesgos comunes|Rischi comuni|Riscos comuns|Gedeelde risico’s|Wspólne ryzyka|Společná rizika|Riscuri comune
component|Component|Komponenta|Komponente|Komponenta|Komponenta|Composant|Componente|Componente|Componente|Onderdeel|Komponent|Komponenta|Componentă
comparison|Environment comparison|Poređenje okruženja|Umgebungsvergleich|Usporedba okruženja|Poređenje okruženja|Comparaison des environnements|Comparación de entornos|Confronto ambienti|Comparação de ambientes|Omgevingsvergelijking|Porównanie środowisk|Porovnání prostředí|Comparația mediilor
register|Register|Registar|Register|Registar|Registar|Registre|Registro|Registro|Registo|Register|Rejestr|Registr|Registru
status|Status|Status|Status|Status|Status|État|Estado|Stato|Estado|Status|Stan|Stav|Stare
impact|Business impact|Poslovni uticaj|Geschäftsfolgen|Poslovni utjecaj|Poslovni utjecaj|Impact métier|Impacto empresarial|Impatto aziendale|Impacto empresarial|Bedrijfsimpact|Wpływ na biznes|Dopad na podnikání|Impact asupra afacerii
limits|Limitations|Ograničenja|Einschränkungen|Ograničenja|Ograničenja|Limites|Limitaciones|Limitazioni|Limitações|Beperkingen|Ograniczenia|Omezení|Limitări
decision|Decision|Odluka|Entscheidung|Odluka|Odluka|Décision|Decisión|Decisione|Decisão|Besluit|Decyzja|Rozhodnutí|Decizie
owner|Owner|Odgovorna osoba|Verantwortung|Odgovorna osoba|Odgovorna osoba|Responsable|Responsable|Responsabile|Responsável|Verantwoordelijke|Osoba odpowiedzialna|Odpovědná osoba|Responsabil
deadline|Deadline|Rok|Frist|Rok|Rok|Échéance|Fecha límite|Scadenza|Prazo|Uiterste datum|Termin|Termín|Termen
fix|Remediation|Ispravka|Maßnahme|Ispravak|Ispravka|Correction|Corrección|Correzione|Correção|Herstel|Naprawa|Náprava|Remediere
evidence|Evidence|Dokaz|Nachweis|Dokaz|Dokaz|Preuves|Evidencia|Evidenza|Evidência|Bewijs|Dowody|Důkazy|Dovezi
retest|Retest|Ponovna provera|Nachprüfung|Ponovna provjera|Ponovna provjera|Nouveau test|Nueva prueba|Nuovo test|Novo teste|Hertest|Ponowny test|Opakovaný test|Retestare
missing|Missing controls|Nedostajuće kontrole|Fehlende Kontrollen|Nedostajuće kontrole|Nedostajuće kontrole|Contrôles manquants|Controles ausentes|Controlli mancanti|Controlos em falta|Ontbrekende controles|Brakujące kontrole|Chybějící kontroly|Controale lipsă
condition|Manual approval conditions|Uslovi za ručno odobrenje|Bedingungen für manuelle Freigabe|Uvjeti za ručno odobrenje|Uvjeti za ručno odobrenje|Conditions de validation|Condiciones de aprobación|Condizioni di approvazione|Condições de aprovação|Goedkeuringsvoorwaarden|Warunki zatwierdzenia|Podmínky schválení|Condiții de aprobare
reviewer|Reviewed by|Pregledao|Geprüft von|Pregledao|Pregledao|Vérifié par|Revisado por|Verificato da|Revisto por|Gecontroleerd door|Weryfikacja|Zkontroloval|Verificat de
number|Report number|Broj izveštaja|Berichtsnummer|Broj izvješća|Broj izvještaja|Numéro du rapport|Número de informe|Numero rapporto|Número do relatório|Rapportnummer|Numer raportu|Číslo zprávy|Număr raport
classification|Classification|Poverljivost|Vertraulichkeit|Povjerljivost|Povjerljivost|Classification|Clasificación|Classificazione|Classificação|Classificatie|Klasyfikacja|Klasifikace|Clasificare
signature|Signature|Potpis|Unterschrift|Potpis|Potpis|Signature|Firma|Firma|Assinatura|Handtekening|Podpis|Podpis|Semnătură
versions|Document history|Istorija dokumenta|Dokumentverlauf|Povijest dokumenta|Historija dokumenta|Historique du document|Historial del documento|Cronologia documento|Histórico do documento|Documentgeschiedenis|Historia dokumentu|Historie dokumentu|Istoric document
passport|Extension release passport|Pasoš izdanja ekstenzije|Erweiterungspass|Putovnica izdanja proširenja|Pasoš izdanja ekstenzije|Passeport de l’extension|Pasaporte de extensión|Passaporto estensione|Passaporte da extensão|Extensiepaspoort|Paszport rozszerzenia|Pas rozšíření|Pașaportul extensiei
module|Module|Modul|Modul|Modul|Modul|Module|Módulo|Modulo|Módulo|Module|Moduł|Modul|Modul
title|Finding|Nalaz|Befund|Nalaz|Nalaz|Constat|Hallazgo|Rilievo|Constatação|Bevinding|Ustalenie|Zjištění|Constatare
gaps|Assessment gaps|Praznine u proveri|Prüflücken|Praznine u provjeri|Praznine u provjeri|Lacunes|Evaluaciones pendientes|Verifiche mancanti|Avaliações pendentes|Ontbrekende beoordelingen|Luki w ocenie|Mezery v hodnocení|Lacune de evaluare
remediation|Remediation plan|Plan sanacije|Behebungsplan|Plan sanacije|Plan sanacije|Plan de remédiation|Plan de remediación|Piano di rimedio|Plano de remediação|Actieplan|Plan działań|Plán nápravy|Plan de acțiune
owners|Assignments|Zaduženja|Zuständigkeiten|Zaduženja|Zaduženja|Attributions|Asignaciones|Assegnazioni|Atribuições|Toewijzingen|Przydziały|Přiřazení|Responsabilități
deadlines|Deadlines|Rokovi|Fristen|Rokovi|Rokovi|Échéances|Plazos|Scadenze|Prazos|Termijnen|Terminy|Termíny|Termene
components|Affected components|Pogođene komponente|Betroffene Komponenten|Pogođene komponente|Pogođene komponente|Composants affectés|Componentes afectados|Componenti interessati|Componentes afetados|Getroffen onderdelen|Dotknięte komponenty|Dotčené komponenty|Componente afectate
changes|Changes|Promene|Änderungen|Promjene|Promjene|Changements|Cambios|Modifiche|Alterações|Wijzigingen|Zmiany|Změny|Modificări
priority|Critical and high risks|Kritični i visoki rizici|Kritische und hohe Risiken|Kritični i visoki rizici|Kritični i visoki rizici|Risques critiques et élevés|Riesgos críticos y altos|Rischi critici e alti|Riscos críticos e elevados|Kritieke en hoge risico’s|Krytyczne i wysokie ryzyka|Kritická a vysoká rizika|Riscuri critice și ridicate
warnings|Warnings|Upozorenja|Warnungen|Upozorenja|Upozorenja|Avertissements|Advertencias|Avvisi|Avisos|Waarschuwingen|Ostrzeżenia|Varování|Avertismente
empty|No matching records|Nema odgovarajućih zapisa|Keine passenden Einträge|Nema odgovarajućih zapisa|Nema odgovarajućih zapisa|Aucun résultat|Sin resultados|Nessun risultato|Sem resultados|Geen resultaten|Brak wyników|Žádné výsledky|Niciun rezultat
"""


def labels(language):
    column = LANGUAGES.index(language)
    result = {key: key for key in ("ID", "SLA", "CI", "Magento", "PHP", "Δ", "production", "staging")}
    for line in LABELS.strip().splitlines():
        key, *values = line.split("|")
        result[key] = values[column]
    return result

def locale(value):
    if value in ("sr", "sr-Cyrl"):
        raise argparse.ArgumentTypeError("Use sr-Latn for Serbian Latin or en for English.")
    return value


def language_option(parser, *, portfolio=False, default="en", dashboard=False):
    parser.add_argument("--dashboard-language" if dashboard else "--language",
                        choices=LANGUAGES if portfolio else NARRATIVE, type=locale, default=default,
                        help=("Initial dashboard language" if dashboard else "Report language")
                        + (" (default en)" if default else " (overrides policy, default en)"))


def translator(language):
    if language not in NARRATIVE:
        raise ValueError("Use en or sr-Latn")
    return lambda english, serbian: serbian if language == "sr-Latn" else english
