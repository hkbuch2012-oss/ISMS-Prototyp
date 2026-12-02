# ISMS-Prototyp für BSI Grundschutz++

Version 0.1.1, Stand 02.12.2026 · © 2026 Heiko B. Alle Rechte vorbehalten.

Dieser Prototyp bildet die Kernschritte der Grundschutz++-Methodik (BSI-Standard 300-1) in einer kleinen Web-Anwendung ab. Er dient zunächst dem Lernen und Erproben. Die Architektur ist so gewählt, dass sie später zu einer Lösung für den Behördenbetrieb ausgebaut werden kann. Was dafür noch fehlt, beschreibt Abschnitt 8.

Ergänzende Dokumente: [Eigenen Informationsverbund anlegen](docs/EIGENER-VERBUND.md), [Glossar](docs/GLOSSAR.md), [Datenschutz und Betrieb](docs/DATENSCHUTZ-UND-BETRIEB.md), [OSCAL-Export](docs/OSCAL-EXPORT.md) und [Versionshinweise](CHANGELOG.md).

## 1 Was das Programm kann

| Schritt im Programm | Entspricht im BSI-Standard 300-1 |
|---|---|
| Katalog laden (aus dem Internet oder als Datei) | Anwenderkatalog der Stand-der-Technik-Bibliothek |
| Informationsverbund anlegen, Sicherheitsniveau wählen | Prozessschritt 1, Geltungsbereich und Informationssicherheitseinstufung |
| 1 Assets erfassen und Zielobjektkategorien zuordnen | Prozessschritt 2, Kap. 3.3 Strukturmodellierung |
| 2 Anforderungspaket (wird automatisch abgeleitet) | Kap. 3.4 Erstellung des Anforderungspakets |
| 3 Parameter festlegen | Kap. 3.5 Gestaltungsentscheidungen |
| 2 Umsetzungsstatus je Anforderung erfassen | Prozessschritt 3, Kap. 4.1 |
| 4 Maßnahmen mit Zuständigkeit und Frist planen | Kap. 4.3 bis 4.5 Umsetzungsplanung und Fortschrittsverfolgung |
| 5 Bericht (PDF), Maßnahmenplan (Excel), OSCAL-Export | Berichtswesen, Datenaustausch mit anderen Werkzeugen |
| Protokoll | Historie nach Kap. 4.3 (Zeitpunkt, Person, Werkzeug) |

## 2 Installation und Start unter Windows

**Voraussetzung:** Python 3.10 oder neuer. Ob Python installiert ist, zeigt sich beim ersten Start. Fehlt es, lässt es sich von https://www.python.org installieren. Bei der Installation das Kästchen „Add python.exe to PATH“ ankreuzen.

1. Den Ordner `isms-prototyp` an einen beliebigen Ort kopieren, zum Beispiel nach `Dokumente`.
2. Doppelklick auf **`start.bat`**.
3. Beim ersten Start richtet das Programm seine Umgebung ein und lädt dafür einmalig fünf Python-Pakete aus dem Internet. Das dauert etwa eine Minute.
4. Danach öffnet sich der Browser mit der Adresse `http://127.0.0.1:8080/`.

Das schwarze Fenster muss geöffnet bleiben, solange mit dem Programm gearbeitet wird. Zum Beenden wird es einfach geschlossen. Die Daten bleiben erhalten.

Unter Linux oder macOS übernimmt `start.sh` dieselbe Aufgabe.

## 3 Erste Schritte mit dem Lehrbeispiel

Auf der Startseite legt die Schaltfläche **„Lehrbeispiel anlegen“** die fiktive Gemeindeverwaltung Musterstadt an. Sie enthält zwölf Assets und einige gesetzte Parameter. Das Programm leitet daraus 745 Anforderungen ab. Dieses Ergebnis wurde unabhängig mit der OSCAL CLI des NIST nachgerechnet.

Zum Kennenlernen eignet sich folgende Reihenfolge:

1. **Assets:** Ein Asset bearbeiten und eine Zielobjektkategorie hinzufügen oder entfernen, etwa „WLANs“. Die Meldung zeigt, wie viele Anforderungen hinzukommen oder entfallen.
2. **Anforderungspaket:** Mit den Filtern oben die Liste eingrenzen, zum Beispiel auf die Praktik BER und das Modalverb MUSS. Den Status direkt in der Liste setzen oder auf die ID klicken.
3. **Detailansicht einer Anforderung:** Status „nicht erfüllt“ wählen. Das Programm fragt dann, ob die Nichterfüllung temporär oder dauerhaft ist, und zeigt Hinweise aus Kap. 4.1.2 an, etwa dass für eine MUSS-Anforderung eine Maßnahme festzulegen ist. Mit „Speichern und weiter“ geht es zur nächsten Anforderung.
4. **Maßnahmen:** Eine Maßnahme anlegen und mehreren Anforderungen zuordnen.
5. **Berichte und Export:** PDF-Bericht und Excel-Maßnahmenplan herunterladen.

Eine ausführliche Schritt-für-Schritt-Erklärung für den eigenen Informationsverbund steht in [docs/EIGENER-VERBUND.md](docs/EIGENER-VERBUND.md).

## 4 Wie das Anforderungspaket entsteht

Das Programm wendet die Regeln aus Kap. 3.4 des Standards an:

1. Methodik-Anforderungen (Praktiken GC, STM, UMS, VRB, PERF, RISK) gelten immer.
2. Technisch-organisatorische Anforderungen ohne Zielobjektkategorie gelten ebenfalls immer.
3. Anforderungen mit Zielobjektkategorie gelten, wenn mindestens eine ihrer Kategorien einem Asset zugeordnet ist. Übergeordnete Kategorien gelten dabei automatisch mit. Wer einem Asset die Kategorie „Serverräume“ zuordnet, erhält also auch die Anforderungen für „Räume für technische Infrastruktur“, „Räume“ und „Standorte“.
4. Beim Sicherheitsniveau „normal-SdT“ werden nur Anforderungen dieses Niveaus übernommen. Beim Niveau „erhöht“ kommen die Anforderungen für erhöhten Schutzbedarf hinzu.
5. Eine vertiefende Anforderung entfällt, wenn ihre übergeordnete Anforderung nicht im Paket ist. Diese Regel ist eine eigene Gestaltungsentscheidung. Sie betrifft im aktuellen Katalog BES.1.4.1 und REA.2.5.1, die das Niveau normal-SdT tragen, deren Elternanforderungen aber das Niveau erhöht.
6. Einzelne Anforderungen lassen sich in der Detailansicht mit Begründung manuell ergänzen, etwa als Ergebnis einer Risikobetrachtung.

Bei jeder Änderung an Assets oder am Sicherheitsniveau wird das Paket neu berechnet. Bereits erfasste Bewertungen gehen dabei nicht verloren. Fällt eine Anforderung aus dem Paket, bleibt ihre Bewertung gespeichert und erscheint wieder, sobald die Anforderung zurückkehrt.

Die Begründung für jede Auswahlentscheidung steht in der Liste in der Spalte „Begründung der Auswahl“ und im Excel-Export auf dem Blatt „Auswahlprotokoll“. Über den Filter „Umfang“ lassen sich auch die nicht ausgewählten Anforderungen anzeigen.

## 5 Umsetzungsstatus

Die Statuswerte folgen Kap. 4.1.1: **erfüllt**, **nicht erfüllt** und **nicht anwendbar**. Hinzu kommt **offen** für noch nicht geprüfte Anforderungen. Bei „nicht erfüllt“ wird nach Kap. 4.1.2 zwischen temporärer Nichterfüllung (Erfüllung ist geplant) und dauerhafter Nichterfüllung (Risikobetrachtung erforderlich) unterschieden.

Das Programm prüft die Vollständigkeit und markiert Lücken mit einem Warnzeichen, zum Beispiel:

* „nicht anwendbar“ ohne Begründung,
* nicht erfüllte MUSS-Anforderung ohne Maßnahme,
* dauerhaft nicht erfüllte MUSS-Anforderung (nach dem Standard nicht zulässig),
* SOLLTE-Anforderung ohne Einordnung als temporär oder dauerhaft.

Im Paket lassen sich mit dem Filter „nur mit Hinweisen“ alle betroffenen Anforderungen anzeigen.

## 6 Exporte

* **Excel:** Arbeitsmappe mit den Blättern Maßnahmenplan, Handlungsbedarf, Anforderungspaket (mit eingesetzten Parametern), Assets, Parameter und Auswahlprotokoll.
* **PDF:** Statusbericht für Leitung und Gremien mit Geltungsbereich, Zusammenfassung, Stand nach Praktiken, Assets, Maßnahmenplan und nicht erfüllten Anforderungen.
* **OSCAL:** ZIP-Archiv mit dem Anforderungspaket als OSCAL-Profil, der Umsetzungsdokumentation als OSCAL System Security Plan (SSP) und dem zugrunde liegenden Katalog. Beide Dateien wurden mit der OSCAL CLI 3.2.0 gegen OSCAL 1.1.3 geprüft und sind gültig. Beim SSP meldet die Prüfung einen Hinweis (Warnung, kein Fehler), weil die Maßnahmen im Abschnitt `back-matter` ohne Dateiverweis abgelegt sind. OSCAL kennt für geplante Maßnahmen eigentlich ein eigenes Format, den Plan of Action and Milestones (POA&M). Dessen Export wäre ein sinnvoller nächster Schritt.

## 7 Daten, Sicherung und Katalogaktualisierung

Alle Daten liegen im Unterordner `daten`:

* `isms.db` ist die Datenbank mit allen Eingaben.
* `geheimnis.txt` ist ein zufälliger Schlüssel zum Schutz der Formulare. Er wird beim ersten Start erzeugt.

**Sicherung:** Programm beenden und den Ordner `daten` kopieren. Zum Wiederherstellen wird er zurückkopiert.

**Katalog aktualisieren:** Auf der Seite „Katalog“ unter „Katalog aktualisieren“ lädt „Jetzt herunterladen“ die aktuelle Fassung von GitHub. In Netzen ohne Internetzugang lässt sich die Datei `Grundschutz++-resolved_catalog.json` aus der Stand-der-Technik-Bibliothek stattdessen hochladen. Alle Anforderungspakete werden danach neu berechnet, Bewertungen bleiben erhalten. Das Programm verwaltet immer genau einen aktiven Katalog.

## 8 Grenzen des Prototyps und Weg in den Behördenbetrieb

Der Prototyp ist **nicht für den Echtbetrieb mit realen Daten einer Behörde freigegeben**. Die folgenden Lücken sind bekannt. Die Spalte rechts beschreibt, was die gewählte Architektur dafür bereits vorbereitet.

| Lücke | Bereits vorbereitet |
|---|---|
| Keine Anmeldung und keine Rollen. Im Protokoll steht der Windows-Benutzername. | Jede Änderung läuft über eine zentrale Stelle, an der später Anmeldung (zum Beispiel per Active Directory oder Keycloak) und Rechteprüfung ergänzt werden können. |
| Nur für einen Rechner gedacht. Das Programm ist nur lokal unter 127.0.0.1 erreichbar. | Ein produktionstauglicher Webserver (waitress) ist bereits eingebunden. Mit `ISMS_HOST` und `ISMS_PORT` ist ein Serverbetrieb möglich, dann aber nur mit Anmeldung und HTTPS hinter einem Reverse Proxy. |
| Datenbank als lokale Datei (SQLite). | Der Datenbankzugriff läuft über SQLAlchemy. Ein Wechsel auf PostgreSQL erfolgt über die Umgebungsvariable `ISMS_DB_URL`. |
| Protokoll ist nicht manipulationssicher. Wer Zugriff auf die Datenbankdatei hat, kann Einträge ändern. | Protokolleinträge entstehen zentral und können über die Oberfläche nicht geändert werden. Für Revisionssicherheit wären ein separater Protokollspeicher oder Prüfsummenketten nötig. |
| Keine Verschlüsselung der Datenbank. Die Ergebnisse einer Sicherheitsanalyse sind schutzbedürftig, oft als VS-NUR FÜR DEN DIENSTGEBRAUCH. | Betrieb auf einem verschlüsselten Laufwerk (BitLocker) ist ohne Änderung möglich. |
| Keine Geschäftsprozesse, kein Schutzbedarf je Prozess, keine Risikobetrachtung und kein Risikoregister. | Das Datenmodell ist um weitere Tabellen erweiterbar. |
| Nachweise nur als Textverweis, kein Hochladen von Dokumenten. | |
| Kein Import eigener Ergänzungsanforderungen als OSCAL-Katalog (Kap. 3.4.3), keine Vererbung zwischen Assets. | |
| Keine Versionierung von Katalogständen und keine Migration von Bewertungen bei geänderten Anforderungs-IDs. | Bewertungen sind an die Anforderungs-ID gebunden und bleiben bei Katalogwechseln erhalten. |
| Keine automatisierten Tests, kein Sicherheitstest, keine Barrierefreiheitsprüfung (BITV 2.0). | Die Funktionen wurden manuell und mit einem Durchlauf aller Seiten geprüft. |
| Keine Datenschutzprüfung. Personenbezogen sind vor allem Namen in Zuständigkeiten und im Protokoll. | Daten verlassen den Rechner nicht. Verbindungen nach außen entstehen nur bei der Paketinstallation beim ersten Start und beim freiwilligen Katalogdownload von GitHub. |

Für den Einsatz in einer Behörde wäre außerdem zu klären, wer das Programm betreibt, aktualisiert und unterstützt. Vor einem Echtbetrieb gehört das Werkzeug selbst in den Informationsverbund und muss die Anforderungen des Anforderungspakets erfüllen.

## 9 Technischer Aufbau (für die IT)

```
isms-prototyp/
├── start.bat / start.sh      Start per Doppelklick, richtet beim ersten Mal die Umgebung ein
├── starte.py                 Startet den Webserver und öffnet den Browser
├── requirements.txt          Flask, SQLAlchemy, openpyxl, reportlab, waitress
├── katalog/                  Mitgelieferter GS++-Katalog und Zielobjektkategorien (CSV)
├── daten/                    Datenbank und Formularschlüssel (wird beim Start angelegt)
└── isms/
    ├── __init__.py           Konfiguration, Sitzungen, Formularschutz (CSRF)
    ├── modelle.py            Datenmodell
    ├── katalog.py            Einlesen des OSCAL-Katalogs
    ├── paket.py              Auswahlregeln und Vollständigkeitsprüfung
    ├── ansichten.py          Seiten und Formulare
    ├── beispiel.py           Lehrbeispiel Musterstadt
    ├── exporte/              Excel, PDF, OSCAL
    ├── templates/            HTML-Vorlagen
    └── static/               Stylesheet
```

Einstellungen über Umgebungsvariablen:

| Variable | Bedeutung | Standard |
|---|---|---|
| `ISMS_DATEN` | Ordner für Datenbank und Schlüssel | `daten` im Programmordner |
| `ISMS_DB_URL` | Datenbankverbindung (SQLAlchemy-URL) | SQLite-Datei `daten/isms.db` |
| `ISMS_HOST`, `ISMS_PORT` | Adresse und Port | `127.0.0.1`, `8080` |
| `ISMS_BENUTZER` | Name für das Protokoll | Windows-Benutzername |
| `ISMS_OSCAL_NS` | Namensraum für eigene OSCAL-Eigenschaften | `https://example.org/ns/isms-prototyp-gspp` |

## 10 Fehlerbehebung

* **„Python wurde nicht gefunden“:** Python installieren (siehe Abschnitt 2) und `start.bat` erneut starten.
* **Pakete lassen sich nicht installieren:** In Behördennetzen blockiert häufig ein Proxy den Zugriff auf pypi.org. Dann hilft die IT, zum Beispiel mit der Proxy-Einstellung für pip oder indem sie die Pakete vorab auf einem Rechner mit Internetzugang mit `pip download -r requirements.txt -d pakete` herunterlädt. Auf dem Zielrechner werden sie dann mit `pip install --no-index --find-links pakete -r requirements.txt` installiert.
* **Port 8080 ist belegt:** Vor dem Start die Umgebungsvariable `ISMS_PORT` auf einen anderen Wert setzen, zum Beispiel 8081.
* **Programm neu einrichten:** Den Unterordner `.venv` löschen und `start.bat` erneut starten. Die Daten bleiben erhalten.
* **Ganz von vorne beginnen:** Programm beenden und die Datei `daten/isms.db` löschen. Beim nächsten Start wird der Katalog neu eingelesen.

## 11 Quellen und Lizenz

* BSI: BSI-Standard 300-1, insbesondere Kap. 3.3 bis 3.5 und 4.1 bis 4.5.
* BSI: Leitfaden zur Methodik Grundschutz++, Stand 16.03.2026.
* BSI: Stand-der-Technik-Bibliothek, https://github.com/BSI-Bund/Stand-der-Technik-Bibliothek. Der mitgelieferte Katalog ist eine unveränderte Kopie (Commit `dc44ea4` vom 23.11.2026, Katalogversion vom 19.11.2026) und steht unter der Lizenz CC BY-SA 4.0.
* NIST: OSCAL 1.1.3, https://pages.nist.gov/OSCAL/
