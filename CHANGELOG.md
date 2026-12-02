<!-- SPDX-FileCopyrightText: 2026 Heiko B. · Alle Rechte vorbehalten. Siehe LICENSE. -->

# Versionshinweise

Diese Datei hält alle nennenswerten Änderungen am ISMS-Prototyp fest. Der Aufbau folgt dem verbreiteten Format [Keep a Changelog](https://keepachangelog.com/de/1.1.0/). Die Versionsnummern folgen dem Schema Hauptversion.Nebenversion.Korrektur: Die letzte Stelle steigt bei Korrekturen und Ergänzungen der Dokumentation, die mittlere bei neuen Funktionen, die erste bei Änderungen, die eine Umstellung bestehender Daten erfordern.

Die jeweils laufende Version steht unten in der Fußzeile jeder Seite des Programms.

## Unveröffentlicht

Noch keine Änderungen.

## 0.1.1 (2026-12-02)

### Hinzugefügt
* Schritt-für-Schritt-Erklärung zum Anlegen eines eigenen Informationsverbunds (`docs/EIGENER-VERBUND.md`)
* Glossar der Grundschutz++-Begriffe (`docs/GLOSSAR.md`)
* Hinweise zu Datenschutz und Betrieb (`docs/DATENSCHUTZ-UND-BETRIEB.md`)
* Kurzanleitung zum OSCAL-Export (`docs/OSCAL-EXPORT.md`)
* Diese Versionshinweise
* Urheberrechtsvermerk in allen eigenen Dateien, Datei `LICENSE` und Hinweis in der Fußzeile des Programms
* README für das Repository

### Geändert
* Die Zielobjektkategorien im Asset-Formular sind jetzt nach den sieben Obergruppen des BSI sortiert (Anwendungen, Einkäufe, Informationen, IT-Systeme, Netze, Nutzende, Standorte). Zuvor erschienen einzelne Kategorien wie „Externe Netzanschlüsse“ in einer eigenen Gruppe.

### Hinweis zum Update
Die Datenbank bleibt unverändert. Es genügt, die Programmdateien zu ersetzen. Der Ordner `daten` bleibt dabei unberührt.

## 0.1.0 (2026-11-27)

Erste lauffähige Fassung zum Lernen und Erproben.

### Hinzugefügt
* Einlesen des GS++-Anwenderkatalogs (OSCAL) aus der mitgelieferten Kopie, von GitHub oder als hochgeladene Datei
* Anlegen von Informationsverbünden mit Sicherheitsniveau normal-SdT oder erhöht
* Erfassung von Assets und Zuordnung von Zielobjektkategorien einschließlich der übergeordneten Kategorien
* Automatische Ableitung des Anforderungspakets nach BSI-Standard 300-1, Kap. 3.4, mit Auswahlprotokoll und manueller Ergänzung
* Erfassung des Umsetzungsstatus nach Kap. 4.1 mit Hinweisen auf unvollständige Angaben
* Parameter (Gestaltungsentscheidungen nach Kap. 3.5)
* Maßnahmenplanung mit Zuständigkeiten, Fristen und Prioritäten, verknüpfbar mit mehreren Anforderungen
* Änderungsprotokoll
* Export als Excel-Arbeitsmappe, PDF-Statusbericht und OSCAL (Profil und System Security Plan)
* Lehrbeispiel „Gemeindeverwaltung Musterstadt“
* Start per Doppelklick unter Windows (`start.bat`) sowie unter Linux und macOS (`start.sh`)
