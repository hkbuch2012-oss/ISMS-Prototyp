<!-- SPDX-FileCopyrightText: 2026 Heiko B. · Alle Rechte vorbehalten. Siehe LICENSE. -->

# Hinweise zu Datenschutz und Betrieb

Dieses Dokument beschreibt, welche Daten der ISMS-Prototyp verarbeitet, wo sie liegen und wie das Programm technisch abgesichert ist. Der zweite Teil nennt die Punkte, die vor einem Einsatz in einer Behörde zu klären sind. Die Hinweise ersetzen keine Prüfung durch den behördlichen Datenschutz, den Personalrat oder die Rechtsabteilung.

## 1 Welche Daten das Programm verarbeitet

| Daten | Beispiele | Schutzbedürftig, weil |
|---|---|---|
| Beschreibung des Informationsverbunds und der Assets | Gebäude, Serverräume, eingesetzte Anwendungen, Netzanschlüsse, Dienstleister | Die Angaben zeigen den Aufbau der IT und damit mögliche Angriffsziele. |
| Umsetzungsstatus und Begründungen | „nicht erfüllt“, Begründungen, Nachweise | Nicht erfüllte Anforderungen beschreiben bekannte Schwachstellen. |
| Maßnahmen und Fristen | Geplante Änderungen, Zuständigkeiten | Lassen Rückschlüsse auf offene Lücken und deren Zeitplan zu. |
| Personenbezogene Daten | Namen in Feldern wie „Zuständig“, „Verantwortlich“ und „Geprüft von“, Benutzername im Änderungsprotokoll | Es handelt sich um Daten von Beschäftigten im Sinne der DSGVO. |

Die Gesamtheit dieser Angaben ist in einer Behörde in der Regel als Verschlusssache mindestens „VS-NUR FÜR DEN DIENSTGEBRAUCH“ oder als vergleichbar schutzbedürftig einzustufen. Maßgeblich ist die jeweilige Einstufungspraxis der Behörde.

## 2 Wo die Daten liegen

Alle Eingaben liegen ausschließlich auf dem Rechner, auf dem das Programm läuft, im Unterordner `daten`:

| Datei | Inhalt |
|---|---|
| `daten/isms.db` | Datenbank (SQLite) mit allen Verbünden, Assets, Bewertungen, Maßnahmen, Parametern und dem Änderungsprotokoll |
| `daten/geheimnis.txt` | Zufälliger Schlüssel, mit dem das Programm seine Formulare gegen untergeschobene Anfragen schützt |

Die Datenbank ist **nicht verschlüsselt**. Wer Zugriff auf die Datei hat, kann alle Inhalte lesen und verändern. Der Ordner `daten` ist über die Datei `.gitignore` vom Repository ausgeschlossen und gelangt deshalb nicht auf GitHub.

Daneben entstehen Daten an zwei weiteren Stellen:

* **Exporte:** Excel-, PDF- und OSCAL-Dateien enthalten dieselben schutzbedürftigen Angaben. Sie landen im Download-Ordner des Browsers und sind wie die Datenbank zu behandeln.
* **Browser:** Der Browser kann angezeigte Seiten zwischenspeichern. Er speichert außerdem ein Sitzungs-Cookie, das nur den Formularschutz enthält.

## 3 Verbindungen nach außen

Das Programm sendet keine Nutzungsdaten und keine Inhalte an Dritte. Verbindungen ins Internet entstehen nur in zwei Fällen:

* **Beim ersten Start** lädt `start.bat` die benötigten Python-Pakete vom Python Package Index (pypi.org).
* **Auf ausdrücklichen Klick** auf „Jetzt herunterladen“ im Bereich „Katalog“ lädt das Programm die aktuelle Fassung des Katalogs von GitHub.

Beide Schritte lassen sich vermeiden. Die Pakete können vorab auf einem anderen Rechner heruntergeladen werden (siehe ANLEITUNG, Abschnitt 10), der Katalog lässt sich als Datei hochladen.

## 4 Technische Absicherung im Prototyp

| Vorhanden | Fehlt |
|---|---|
| Das Programm ist nur auf dem eigenen Rechner erreichbar (Adresse 127.0.0.1), nicht aus dem Netz. | Keine Anmeldung. Jede Person, die den Rechner bedienen kann, während das Programm läuft, hat vollen Zugriff. Das gilt auch für andere angemeldete Benutzerkonten auf demselben Rechner. |
| Schutz der Formulare gegen untergeschobene Anfragen (CSRF-Schutz). | Keine Rollen und Rechte, alle Funktionen stehen allen offen. |
| Änderungsprotokoll mit Zeitpunkt und Benutzername, in der Oberfläche nicht änderbar. | Das Protokoll ist nicht manipulationssicher. Wer die Datenbankdatei bearbeiten kann, kann auch das Protokoll ändern. |
| Löschen eines Verbunds nur nach Eingabe seines Namens. | Keine Verschlüsselung der Datenbank. |
| | Keine Löschfristen und keine automatische Löschung, insbesondere nicht für das Protokoll. |
| | Kein Sicherheitstest und keine formale Freigabe des Programms. |

**Empfehlungen für den Lern- und Testbetrieb:**

* Nur fiktive oder bereinigte Daten verwenden, keine echten Schwachstellen einer Behörde.
* Den Rechner mit einer Festplattenverschlüsselung betreiben, zum Beispiel BitLocker.
* Das Programm beenden, wenn es nicht benutzt wird.
* Den Ordner `daten` regelmäßig sichern und die Sicherungen ebenso schützen wie das Original.
* Exportierte Dateien nach Gebrauch löschen.

## 5 Vor einem Einsatz in einer Behörde zu klären

Der Prototyp ist für den Einsatz mit realen Daten einer Behörde nicht freigegeben. Vor einem solchen Einsatz sind mindestens die folgenden Punkte zu klären.

### 5.1 Datenschutz

* **Verzeichnis von Verarbeitungstätigkeiten:** Die Verarbeitung von Beschäftigtendaten (Namen, Zuständigkeiten, Protokoll) ist nach Art. 30 DSGVO in das Verzeichnis der Behörde aufzunehmen.
* **Rechtsgrundlage und Zweckbindung:** Festzulegen ist, auf welcher Grundlage die Namen verarbeitet werden und dass das Protokoll nur der Nachvollziehbarkeit des ISMS dient.
* **Löschkonzept:** Festzulegen ist, wie lange Protokolleinträge und personenbezogene Angaben aufbewahrt werden. Der Prototyp bietet dafür noch keine Funktion.
* **Datenschutzbeauftragte:** Sie sind frühzeitig zu beteiligen.

### 5.2 Personalvertretung

Das Änderungsprotokoll hält fest, wer wann welche Bewertung geändert hat. Eine solche technische Einrichtung kann geeignet sein, Verhalten oder Leistung von Beschäftigten zu überwachen. Ihre Einführung unterliegt deshalb in der Regel der Mitbestimmung des Personalrats, im Bund nach § 80 Abs. 1 Nr. 21 BPersVG, in den Ländern nach dem jeweiligen Landespersonalvertretungsgesetz. Eine Dienstvereinbarung kann Zweck und Grenzen der Auswertung festlegen.

### 5.3 Informationssicherheit des Werkzeugs selbst

Ein ISMS-Werkzeug enthält eine verdichtete Übersicht über die Schwachstellen der Institution. Es gehört deshalb selbst in den Informationsverbund und muss die Anforderungen des eigenen Anforderungspakets erfüllen. Zu klären sind insbesondere:

* **Einstufung:** Schutzbedarf und gegebenenfalls VS-Einstufung der gespeicherten Daten, mit den daraus folgenden Vorgaben der Verschlusssachenanweisung.
* **Betriebsform:** Einzelplatz oder Server. Für einen Mehrbenutzerbetrieb sind eine Anmeldung, bevorzugt über den Verzeichnisdienst der Behörde, ein Rollen- und Rechtekonzept sowie eine verschlüsselte Verbindung über HTTPS hinter einem Reverse Proxy erforderlich.
* **Datenbank:** Für einen Serverbetrieb ist ein Wechsel von SQLite auf einen Datenbankserver wie PostgreSQL vorgesehen (Umgebungsvariable `ISMS_DB_URL`).
* **Verschlüsselung:** Verschlüsselung der Datenträger oder der Datenbank, Schutz der Datensicherungen.
* **Protokollierung:** Revisionssichere Ablage des Änderungsprotokolls, etwa in einem getrennten Protokollsystem.
* **Softwarepflege:** Zuständigkeit für Updates des Programms und der verwendeten Python-Pakete, Umgang mit Sicherheitslücken in diesen Paketen.
* **Freigabe:** Sicherheitstest, Prüfung der Barrierefreiheit nach BITV 2.0 und formale Betriebsfreigabe nach den Regeln der Behörde.
* **Betrieb und Unterstützung:** Wer betreibt das System, wer sichert die Daten, wer beantwortet Fragen der Anwenderinnen und Anwender?

## 6 Kurzfassung

Im Lernbetrieb auf dem eigenen Rechner mit fiktiven Daten ist das Programm unkritisch. Mit echten Daten einer Behörde wird es zu einem schutzbedürftigen System, für das Anmeldung, Verschlüsselung, revisionssichere Protokollierung und eine Beteiligung von Datenschutz und Personalrat Voraussetzung sind.
