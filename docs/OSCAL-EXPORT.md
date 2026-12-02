<!-- SPDX-FileCopyrightText: 2026 Heiko B. · Alle Rechte vorbehalten. Siehe LICENSE. -->

# Kurzanleitung zum OSCAL-Export

Dieses Dokument erklärt, was der OSCAL-Export des ISMS-Prototyps enthält, wie sich die Dateien prüfen lassen und wie sie in anderen Werkzeugen weiterverwendet werden können.

## 1 Was OSCAL ist

OSCAL (Open Security Controls Assessment Language) ist ein offenes Datenformat des US-amerikanischen National Institute of Standards and Technology (NIST). Es beschreibt Sicherheitsanforderungen und deren Umsetzung so, dass Programme sie ohne Abschreiben austauschen können. Das BSI veröffentlicht den Grundschutz++-Katalog in diesem Format und setzt darauf, dass ISMS-Werkzeuge verschiedener Hersteller ihn einlesen. Der Prototyp verwendet OSCAL in der Version 1.1.3 und das Dateiformat JSON.

OSCAL kennt mehrere Dokumenttypen, die aufeinander aufbauen:

| Dokumenttyp | Frage, die er beantwortet | Im Prototyp |
|---|---|---|
| Katalog (catalog) | Welche Anforderungen gibt es? | Anwenderkatalog des BSI, wird mitgeliefert |
| Profil (profile) | Welche davon gelten für uns, mit welchen Parametern? | Anforderungspaket |
| System Security Plan (SSP) | Wie setzen wir die geltenden Anforderungen um? | Umsetzungsstatus, Assets, Maßnahmen |
| Plan of Action and Milestones (POA&M) | Was ist bis wann noch zu tun? | Noch nicht enthalten |

## 2 Export erstellen

Im Informationsverbund den Reiter **„5 Berichte und Export“** öffnen und **„OSCAL-Paket herunterladen“** wählen. Das Programm erzeugt ein ZIP-Archiv mit folgendem Inhalt:

| Datei | Inhalt |
|---|---|
| `anforderungspaket-profile.json` | Das Anforderungspaket als OSCAL-Profil |
| `umsetzung-ssp.json` | Die Umsetzungsdokumentation als System Security Plan |
| `Grundschutz++-resolved_catalog.json` | Der zugrunde liegende Anwenderkatalog des BSI |
| `LIESMICH.txt` | Kurzbeschreibung des Inhalts |

Die drei JSON-Dateien verweisen aufeinander. Sie sollten deshalb im selben Ordner bleiben.

## 3 Aufbau der Dateien

### 3.1 Profil (Anforderungspaket)

Das Profil enthält drei Teile:

* **Auswahl** (`imports`): die Kennungen aller Anforderungen im Paket, zum Beispiel `GC.1.1` oder `KONF.8.1`.
* **Parameter** (`modify`): die im Reiter „3 Parameter“ festgelegten Werte.
* **Verweis auf den Katalog** (`back-matter`): zuerst auf die mitgelieferte Datei im selben Ordner, zusätzlich auf die Fassung im GitHub-Repository des BSI.

In den Metadaten stehen außerdem das Sicherheitsniveau und alle zugeordneten Zielobjektkategorien. So bleibt nachvollziehbar, wie die Auswahl zustande kam.

### 3.2 System Security Plan

Der SSP bildet den Informationsverbund und den Umsetzungsstand ab:

| Angabe im Prototyp | Ort im SSP |
|---|---|
| Name, Beschreibung, Sicherheitsniveau des Verbunds | `system-characteristics` |
| Assets der Gruppe „Nutzende“ | `system-implementation/users` |
| Assets der Gruppe „Informationen“ | `system-characteristics/system-information` |
| Alle übrigen Assets | `system-implementation/components`, mit Typ hardware, software, interconnection, physical oder service |
| Bewertung je Anforderung | `control-implementation/implemented-requirements` |
| Parameter | `control-implementation/set-parameters` |
| Maßnahmen | `back-matter/resources`, mit Verweis aus der jeweiligen Anforderung |

Der Umsetzungsstatus wird so übertragen:

| Status im Prototyp | OSCAL-Feld `implementation-status` |
|---|---|
| erfüllt | `implemented` |
| nicht anwendbar | `not-applicable` |
| nicht erfüllt, temporär | `planned` |
| nicht erfüllt, dauerhaft | kein Wert (OSCAL kennt keine passende Entsprechung) |
| offen | kein Wert |

Unabhängig davon steht der Status nach Grundschutz++ immer zusätzlich als Eigenschaft `umsetzungsstatus` an der Anforderung. Dort finden sich auch die Art der Nichterfüllung, die Zuständigkeit und das Prüfdatum. Ein Auszug:

```json
{
  "control-id": "GC.1.1",
  "props": [
    { "name": "umsetzungsstatus", "ns": "https://example.org/ns/isms-prototyp-gspp", "value": "nicht erfüllt" },
    { "name": "nichterfuellung", "ns": "https://example.org/ns/isms-prototyp-gspp", "value": "temporär" },
    { "name": "zustaendig", "ns": "https://example.org/ns/isms-prototyp-gspp", "value": "ISB" }
  ],
  "by-components": [{
    "description": "ISMS im Aufbau",
    "implementation-status": { "state": "planned" }
  }]
}
```

### 3.3 Namensraum für eigene Angaben

Angaben, für die OSCAL kein eigenes Feld vorsieht, kennzeichnet der Prototyp mit einem eigenen Namensraum (`ns`). Voreingestellt ist die Platzhalteradresse `https://example.org/ns/isms-prototyp-gspp`. Für einen dauerhaften Einsatz sollte die Institution eine eigene Adresse festlegen, etwa unter ihrer Internetdomain, und sie über die Umgebungsvariable `ISMS_OSCAL_NS` setzen.

### 3.4 Gleichbleibende Kennungen

Alle Kennungen (UUIDs) werden aus dem Verbund und dem jeweiligen Objekt berechnet. Ein erneuter Export desselben Verbunds erzeugt deshalb dieselben Kennungen. Zwei Exporte zu verschiedenen Zeitpunkten lassen sich so zuverlässig vergleichen, etwa mit einem Vergleichswerkzeug oder in einem Git-Repository.

## 4 Dateien prüfen

Das NIST stellt mit der OSCAL CLI ein kostenloses Prüfwerkzeug bereit. Es benötigt Java 11 oder neuer und steht im Maven-Central-Repository als Paket `dev.metaschema.oscal:oscal-cli-enhanced` bereit, zum Beispiel in der Version 3.2.0 als Datei `oscal-cli-enhanced-3.2.0-oscal-cli.zip`. Nach dem Entpacken liegt im Unterordner `bin` das Programm `oscal-cli` (unter Windows `oscal-cli.bat`).

Im Ordner mit den entpackten Exportdateien:

```
oscal-cli validate anforderungspaket-profile.json
oscal-cli validate umsetzung-ssp.json
```

Beide Dateien sind gültig gegen OSCAL 1.1.3. Beim SSP erscheint ein Hinweis mit der Stufe WARNING, weil die Maßnahmen im Abschnitt `back-matter` ohne Dateiverweis abgelegt sind. Das ist kein Fehler, sondern eine Folge davon, dass OSCAL für geplante Maßnahmen eigentlich den Dokumenttyp POA&M vorsieht.

## 5 Anforderungspaket auflösen

Ein Profil enthält nur die Auswahl, nicht die Anforderungstexte selbst. Mit dem Befehl `resolve-profile` entsteht daraus ein eigenständiger Katalog mit allen Texten und eingesetzten Parametern:

```
oscal-cli resolve-profile --to=json anforderungspaket-profile.json anforderungspaket-aufgeloest.json
```

Die entstandene Datei enthält nur noch die Anforderungen des eigenen Pakets. Viele Werkzeuge können einen solchen Katalog direkt anzeigen oder weiterverarbeiten.

Alternativ leistet das Python-Werkzeug compliance-trestle (`pip install compliance-trestle`) dasselbe mit dem Befehl `trestle author profile-resolve`. Es erwartet allerdings einen eigenen Arbeitsbereich, in den Katalog und Profil zuvor mit `trestle import` übernommen werden, und Verweise im Format `trestle://`.

## 6 Weiterverwendung in anderen Werkzeugen

* **ISMS- und GRC-Werkzeuge:** Werkzeuge, die OSCAL einlesen, können in der Regel Kataloge und Profile importieren, manche auch SSPs. Die Standardfelder wie Anforderungskennung, Parameter und `implementation-status` verstehen sie ohne weiteres. Die Grundschutz++-spezifischen Eigenschaften im eigenen Namensraum wertet ein fremdes Werkzeug dagegen nur aus, wenn sein Hersteller dies vorsieht. Vor einem Wechsel lohnt sich deshalb ein Test mit einem Beispielexport.
* **Eigene Auswertungen:** JSON lässt sich mit gängigen Programmiersprachen einlesen. In Excel öffnet der Befehl „Daten“, „Daten abrufen“, „Aus Datei“, „Aus JSON“ die Dateien über Power Query. Für einfache Auswertungen ist allerdings der Excel-Export des Prototyps bequemer.
* **Versionierung:** Wegen der gleichbleibenden Kennungen eignen sich die Exporte gut, um den Stand des ISMS in einem Git-Repository nachzuhalten. Da sie schutzbedürftige Angaben enthalten, gehört ein solches Repository nur in eine geschützte Umgebung und keinesfalls auf einen öffentlichen Dienst.

## 7 Grenzen

* Der Prototyp kann OSCAL-Dateien bisher nur ausgeben, nicht wieder einlesen. Einzige Ausnahme ist der Anwenderkatalog.
* Ein Export als POA&M für die Maßnahmenplanung fehlt noch.
* Eigene Ergänzungsanforderungen nach Kap. 3.4.3 des BSI-Standards 300-1 lassen sich noch nicht als eigener OSCAL-Katalog einbinden.
* Die OSCAL-Dateien enthalten dieselben schutzbedürftigen Angaben wie die Datenbank. Die Hinweise in [Datenschutz und Betrieb](DATENSCHUTZ-UND-BETRIEB.md) gelten entsprechend.
