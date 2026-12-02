<!-- SPDX-FileCopyrightText: 2026 Heiko B. · Alle Rechte vorbehalten. Siehe LICENSE. -->

# Einen eigenen Informationsverbund anlegen

Schritt-für-Schritt-Erklärung für den ISMS-Prototyp Grundschutz++, ab Version 0.1

Diese Erklärung beschreibt, wie eine Institution ihren eigenen Informationsverbund im Prototyp abbildet. Sie richtet sich an Personen, die ein ISMS nach BSI-Standard 300-1 aufbauen möchten, und setzt kein vertieftes technisches Wissen voraus. Wer das Programm zunächst kennenlernen möchte, beginnt mit dem Lehrbeispiel „Gemeindeverwaltung Musterstadt“ auf der Startseite und kehrt anschließend zu dieser Anleitung zurück.

## Überblick

Der Ablauf folgt den Prozessschritten des Standards. Im Programm entspricht jeder Schritt einem Reiter des Informationsverbunds.

| Schritt | Reiter im Programm | Ergebnis | Bezug im BSI-Standard 300-1 |
|---|---|---|---|
| 0 | (Vorbereitung außerhalb des Programms) | Abgegrenzter Geltungsbereich, Liste der Bestandteile | Prozessschritt 1 |
| 1 | Startseite | Angelegter Informationsverbund mit Sicherheitsniveau | Kap. 2, Geltungsbereich und Informationssicherheitseinstufung |
| 2 | 1 Assets | Assets mit zugeordneten Zielobjektkategorien | Kap. 3.3, Strukturmodellierung |
| 3 | 2 Anforderungspaket | Geprüftes Anforderungspaket | Kap. 3.4 |
| 4 | 3 Parameter | Festgelegte Gestaltungsspielräume | Kap. 3.5 |
| 5 | 2 Anforderungspaket | Dokumentierter Umsetzungsstatus | Kap. 4.1 |
| 6 | 4 Maßnahmen | Umsetzungsplan mit Zuständigkeiten und Fristen | Kap. 4.3 bis 4.5 |
| 7 | 5 Berichte und Export | Bericht, Maßnahmenplan, OSCAL-Dateien | Berichtswesen |

## Schritt 0: Vorbereitung

Bevor die ersten Daten in das Programm gelangen, lohnt sich eine kurze Vorarbeit auf Papier oder in einer Tabelle. Drei Fragen stehen dabei im Mittelpunkt.

**Was gehört zum Informationsverbund?** Der Informationsverbund ist der Bereich, für den das ISMS gilt. Das kann eine ganze Behörde sein, ein einzelnes Amt oder ein bestimmter Standort. Ebenso wichtig ist die Abgrenzung: Was gehört ausdrücklich nicht dazu, etwa weil ein Dienstleister es betreibt oder weil es zu einem anderen Verbund gehört?

**Welche Bestandteile gibt es?** Gemeint sind alle Dinge, Personen und Leistungen, auf die sich Sicherheitsanforderungen beziehen können: Gebäude und Räume, Beschäftigte und Rollen, Informationen, Anwendungen, IT-Systeme, Netze sowie eingekaufte Produkte und Dienstleistungen. Eine einfache Liste mit Bezeichnung, Anzahl und verantwortlicher Stelle genügt.

**Welcher Schutzbedarf liegt vor?** Für die meisten Institutionen reicht das Sicherheitsniveau „normal-SdT“, also der normale Schutzbedarf nach dem Stand der Technik. Das Niveau „erhöht“ kommt in Betracht, wenn Geschäftsprozesse oder Informationen einen deutlich höheren Schutz benötigen, zum Beispiel bei besonders sensiblen personenbezogenen Daten oder bei kritischen Dienstleistungen.

## Schritt 1: Informationsverbund anlegen

Auf der Startseite befindet sich der Bereich **„Neuen Informationsverbund anlegen“**. Er enthält vier Felder:

| Feld | Inhalt | Beispiel |
|---|---|---|
| Name | Kurze, eindeutige Bezeichnung | Stadtverwaltung Beispielstadt, Hauptstandort |
| Institution | Name der Behörde oder des Unternehmens | Stadt Beispielstadt |
| Beschreibung und Abgrenzung | Was gehört dazu, was ausdrücklich nicht | Rathaus mit allen Ämtern. Nicht enthalten: Bauhof, Schulen, Rechenzentrum des Zweckverbands |
| Sicherheitsniveau | normal-SdT oder erhöht | normal-SdT |

Ein Klick auf **„Anlegen“** erzeugt den Verbund und öffnet direkt den Reiter **„1 Assets“**. Schon jetzt enthält das Anforderungspaket alle Anforderungen, die unabhängig von den Assets immer gelten, etwa die Methodik-Anforderungen zur Steuerung des ISMS.

Name, Beschreibung und Sicherheitsniveau lassen sich später über **„Angaben bearbeiten“** auf der Übersichtsseite ändern. Eine Änderung des Sicherheitsniveaus berechnet das Anforderungspaket neu, bereits erfasste Bewertungen bleiben dabei erhalten.

## Schritt 2: Assets erfassen und Zielobjektkategorien zuordnen

Dieser Schritt ist der wichtigste, denn aus den Zuordnungen leitet das Programm das Anforderungspaket ab.

### Was eine Zielobjektkategorie ist

Das BSI ordnet viele Anforderungen sogenannten Zielobjektkategorien zu. Eine Anforderung zur Verschlüsselung von Notebooks betrifft zum Beispiel die Kategorie „Mobile Endgeräte“. Sobald ein Asset dieser Kategorie zugeordnet ist, gelangt die Anforderung in das Paket. Die Kategorien sind hierarchisch aufgebaut. Das Programm zeigt sie in sieben Gruppen:

| Gruppe | Enthaltene Zielobjektkategorien |
|---|---|
| Standorte | Standorte, Gebäude, Räume, Räume für technische Infrastruktur, Serverräume, Archiv |
| Nutzende | Nutzende, Mitarbeitende, Führungskräfte, Institutionsleitung, Administrierende |
| Informationen | Informationen, Daten |
| Anwendungen | Anwendungen, Office-Anwendungen, Webbrowser, Interpersonelle Kommunikation, E-Mail, TK-Anwendungen, VK-Anwendungen, Faxanwendungen, Verzeichnisdienste, DNS-Server, Dateiserver, Virtualisierungslösungen, Webserver, Webanwendungen |
| IT-Systeme | IT-Systeme, Hostsysteme, Mobile Endgeräte |
| Netze | Netze, Interne Netzsegmente, WLANs, Externe Netzanschlüsse |
| Einkäufe | Einkäufe, IT-Produkte, Dienstleistungen, Outsourcing, Cloud-Dienste |

Übergeordnete Kategorien gelten automatisch mit. Wer einem Asset die Kategorie „Serverräume“ zuordnet, erhält also auch die Anforderungen für „Räume für technische Infrastruktur“, „Räume“ und „Standorte“. Es genügt daher, jeweils die genaueste passende Kategorie anzukreuzen.

### Ein Asset anlegen

Im Reiter **„1 Assets“** steht unten das Formular **„Neues Asset“**:

1. **Bezeichnung** eintragen, zum Beispiel „Dateiserver“.
2. Optional **Anzahl**, **Verantwortlich** und eine kurze **Beschreibung** ergänzen.
3. Unter **Zielobjektkategorien** die passenden Kästchen ankreuzen. Fährt man mit der Maus über eine Kategorie, erscheinen die Definition und Beispiele des BSI. In Klammern steht die jeweils übergeordnete Kategorie.
4. Auf **„Asset hinzufügen“** klicken.

Nach dem Speichern meldet das Programm, wie viele Anforderungen das Paket nun umfasst und wie viele neu hinzugekommen sind. Bestehende Assets lassen sich über **„bearbeiten“** ändern oder über **„löschen“** entfernen.

### Wie genau die Assets sein sollten

Gleichartige Bestandteile werden zusammengefasst. Statt 40 einzelner Arbeitsplatzrechner genügt ein Asset „Arbeitsplatz-PCs“ mit der Anzahl 40. Ein eigenes Asset lohnt sich, wenn sich Bestandteile in Zuständigkeit, Zweck oder Schutzbedarf unterscheiden. Für das Anforderungspaket zählt allein, welche Kategorien insgesamt vorhanden sind. Die Aufteilung in Assets dient vor allem der Übersicht und der späteren Zuordnung von Verantwortlichkeiten.

### Beispiele aus einer typischen Verwaltung

| Asset | Zielobjektkategorien |
|---|---|
| Verwaltungsgebäude mit Serverraum und Aktenarchiv | Gebäude, Serverräume, Archiv |
| Beschäftigte mit Leitung | Mitarbeitende, Führungskräfte, Institutionsleitung |
| IT-Administration | Administrierende |
| Personal-, Finanz- und Bürgerdaten | Daten |
| Server mit Virtualisierung | Hostsysteme, Virtualisierungslösungen |
| Verzeichnisdienst und Dateiablage | Verzeichnisdienste, DNS-Server, Dateiserver |
| Fachverfahren | Anwendungen (bei Webzugriff zusätzlich Webanwendungen) |
| Arbeitsplatzrechner und Notebooks | IT-Systeme, Mobile Endgeräte |
| Büro-Software, Browser, E-Mail | Office-Anwendungen, Webbrowser, E-Mail |
| Telefonanlage, Videokonferenz | TK-Anwendungen, VK-Anwendungen |
| Hausnetz, Gäste-WLAN, Internetanschluss | Interne Netzsegmente, WLANs, Externe Netzanschlüsse |
| Externer IT-Dienstleister, Cloud-Speicher | Outsourcing, Cloud-Dienste |
| Beschaffung von Hard- und Software | IT-Produkte |

Was es in der Institution nicht gibt, wird nicht angekreuzt. Fehlt zum Beispiel ein WLAN, entfallen die WLAN-Anforderungen aus dem Paket. Diese Entscheidung sollte allerdings bewusst fallen und in der Beschreibung des Verbunds festgehalten werden.

## Schritt 3: Anforderungspaket prüfen

Im Reiter **„2 Anforderungspaket“** erscheinen alle ausgewählten Anforderungen, gegliedert nach Praktiken. Die Spalte **„Begründung der Auswahl“** zeigt, warum eine Anforderung enthalten ist, zum Beispiel „Methodik-Anforderung (gilt immer)“ oder „Zielobjektkategorie vorhanden: Serverräume“.

Für eine Plausibilitätsprüfung eignet sich der Filter **„Umfang“** mit der Einstellung **„nicht im Paket (mit Grund)“**. Er zeigt die Anforderungen, die das Programm nicht übernommen hat, und den Grund dafür. Fällt dabei eine Anforderung auf, die für die Institution doch relevant ist, gibt es zwei Wege:

* Fehlt eine Zielobjektkategorie, wird sie im Reiter „1 Assets“ nachgetragen.
* Gilt eine einzelne Anforderung trotz fehlender Kategorie, etwa als Ergebnis einer Risikobetrachtung, öffnet ein Klick auf ihre ID die Detailansicht. Dort lässt sie sich mit einer Begründung über **„In das Paket aufnehmen“** ergänzen.

## Schritt 4: Parameter festlegen

Viele Anforderungen enthalten Gestaltungsspielräume, etwa „nach einer Frist“ oder „regelmäßig“. Im Reiter **„3 Parameter“** legt die Institution diese Werte fest, zum Beispiel „15 Minuten“ für die Bildschirmsperre oder „täglich“ für die Datensicherung. Ein Klick auf **„Alle speichern“** übernimmt die Eingaben. Noch offene Parameter erscheinen im Anforderungstext gelb markiert, festgelegte grün.

Es ist nicht nötig, alle Parameter auf einmal festzulegen. Sinnvoll ist es, mit den Werten zu beginnen, die bereits in Richtlinien oder Dienstanweisungen der Institution stehen.

## Schritt 5: Umsetzungsstatus erfassen

Für jede Anforderung im Paket wird festgehalten, ob sie erfüllt ist. Der Standard kennt drei Werte, das Programm ergänzt einen vierten für noch nicht geprüfte Anforderungen:

| Status | Bedeutung |
|---|---|
| offen | Noch nicht geprüft |
| erfüllt | Die Anforderung ist umgesetzt |
| nicht erfüllt | Die Anforderung ist nicht oder nicht vollständig umgesetzt. Zusätzlich ist anzugeben, ob dies temporär (Umsetzung geplant) oder dauerhaft (Risikobetrachtung erforderlich) gilt |
| nicht anwendbar | Die Anforderung kann funktional nicht erfüllt werden oder die betroffene Komponente fehlt. Eine Begründung ist Pflicht |

Es gibt zwei Arten der Erfassung:

* **Schnellerfassung:** In der Liste des Anforderungspakets lässt sich der Status direkt über das Auswahlfeld setzen. Die Änderung wird sofort gespeichert.
* **Detailerfassung:** Ein Klick auf die ID öffnet die Anforderung mit Text, Umsetzungshinweisen des BSI und Eingabefeldern für Begründung, Nachweis, Zuständigkeit und Prüfdatum. Die Schaltfläche **„Speichern und weiter“** führt direkt zur nächsten Anforderung.

Unvollständige Angaben markiert das Programm mit einem Warnzeichen, etwa wenn eine nicht erfüllte MUSS-Anforderung noch keine Maßnahme hat. Der Filter **„nur mit Hinweisen“** zeigt alle betroffenen Anforderungen auf einen Blick.

## Schritt 6: Maßnahmen planen

Für Anforderungen, die noch nicht erfüllt sind, werden im Reiter **„4 Maßnahmen“** konkrete Maßnahmen angelegt. Jede Maßnahme erhält einen Titel, eine Beschreibung, eine fachliche und eine operative Zuständigkeit, eine Frist, eine Priorität und einen Status. Eine Maßnahme kann mehrere Anforderungen abdecken. Die Zuordnung erfolgt über die Liste **„Adressierte Anforderungen“**.

Schneller geht es aus der Detailansicht einer Anforderung heraus: Die Schaltfläche **„Neue Maßnahme“** legt eine Maßnahme an, die bereits mit dieser Anforderung verknüpft ist.

Überfällige Maßnahmen hebt das Programm rot hervor. Die Übersichtsseite des Verbunds zeigt zudem die nächsten anstehenden Maßnahmen.

## Schritt 7: Berichte und Export

Im Reiter **„5 Berichte und Export“** stehen drei Ausgaben bereit:

* **Excel:** Maßnahmenplan, Handlungsbedarf, vollständiges Anforderungspaket, Assets, Parameter und Auswahlprotokoll in einer Arbeitsmappe.
* **PDF:** Statusbericht für Leitung und Gremien.
* **OSCAL:** Anforderungspaket und Umsetzungsdokumentation im maschinenlesbaren Format für andere Werkzeuge.

## Checkliste

* Geltungsbereich und Abgrenzung sind in der Beschreibung des Verbunds festgehalten.
* Das Sicherheitsniveau ist begründet gewählt.
* Alle Bestandteile des Verbunds sind als Assets erfasst und mit der genauesten passenden Zielobjektkategorie versehen.
* Die nicht übernommenen Anforderungen sind auf Plausibilität geprüft.
* Die wichtigsten Parameter sind festgelegt.
* Jede Anforderung hat einen Status, „nicht anwendbar“ ist stets begründet.
* Für jede nicht erfüllte MUSS-Anforderung existiert eine Maßnahme mit Frist und Zuständigkeit.
* Die Daten im Ordner `daten` werden regelmäßig gesichert.

## Hinweis

Der Prototyp dient dem Lernen und der Erprobung der Methodik. Für den Einsatz mit realen Daten einer Behörde sind die in der [ANLEITUNG.md](../ANLEITUNG.md), Abschnitt 8, beschriebenen Voraussetzungen zu schaffen.
