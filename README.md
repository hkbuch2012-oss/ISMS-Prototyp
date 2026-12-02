# ISMS-Prototyp für BSI Grundschutz++

Prototyp eines ISMS-Werkzeugs nach der Methodik Grundschutz++ (BSI-Standard 300-1). Die Anwendung läuft lokal im Browser und dient dem Lernen und Erproben.

## Funktionen

* GS++-Anwenderkatalog (OSCAL) einlesen, mitgeliefert, von GitHub oder als Datei
* Informationsverbund mit Sicherheitsniveau anlegen
* Assets erfassen und Zielobjektkategorien zuordnen
* Anforderungspaket nach Kap. 3.4 automatisch ableiten
* Umsetzungsstatus nach Kap. 4.1 mit Vollständigkeitsprüfung
* Maßnahmen mit Zuständigkeit, Frist und Priorität, Parameter, Änderungsprotokoll
* Export als Excel-Maßnahmenplan, PDF-Statusbericht und OSCAL (Profil und SSP)

## Start

Unter Windows genügt ein Doppelklick auf `start.bat`. Voraussetzung ist Python 3.10 oder neuer. Unter Linux und macOS übernimmt `start.sh` dieselbe Aufgabe. Danach ist die Anwendung unter http://127.0.0.1:8080/ erreichbar.

## Dokumentation

| Dokument | Inhalt |
|---|---|
| [ANLEITUNG.md](ANLEITUNG.md) | Installation, Bedienung, Auswahlregeln, Datensicherung, Grenzen, Technik, Fehlerbehebung |
| [Eigenen Informationsverbund anlegen](docs/EIGENER-VERBUND.md) | Schritt-für-Schritt-Erklärung vom Geltungsbereich bis zum Bericht |
| [Glossar](docs/GLOSSAR.md) | Die wichtigsten Begriffe von Grundschutz++ für Einsteigerinnen und Einsteiger |
| [Datenschutz und Betrieb](docs/DATENSCHUTZ-UND-BETRIEB.md) | Welche Daten wo liegen und was vor einem Behördeneinsatz zu klären ist |
| [OSCAL-Export](docs/OSCAL-EXPORT.md) | Aufbau der Exportdateien, Prüfung und Weiterverwendung |
| [Versionshinweise](CHANGELOG.md) | Änderungen je Version |

## Hinweis

Der Prototyp ist nicht für den Echtbetrieb mit realen Daten einer Behörde freigegeben. Es fehlen unter anderem Anmeldung und Rollen, ein revisionssicheres Protokoll und eine Verschlüsselung der Datenbank.

## Autor und Rechte

Copyright (c) 2026 Heiko B. Alle Rechte vorbehalten, Einzelheiten in der Datei [LICENSE](LICENSE).

## Lizenz des Katalogs

Der Ordner `katalog` enthält eine unveränderte Kopie des Anwenderkatalogs aus der [Stand-der-Technik-Bibliothek](https://github.com/BSI-Bund/Stand-der-Technik-Bibliothek) des BSI. Er steht unter der Lizenz CC BY-SA 4.0.
