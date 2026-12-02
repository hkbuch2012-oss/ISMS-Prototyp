# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Fiktives Lehrbeispiel: Gemeindeverwaltung Musterstadt.

Alle Angaben sind Annahmen für Übungszwecke und keine Empfehlung des BSI.
"""
from .modelle import Asset, Informationsverbund, Parameter, Parameterwert

ASSETS = [
    ("Rathaus", "Bürogebäude mit Büros, Serverraum und Aktenarchiv", "Hauptamt", "1",
     ["Gebäude", "Räume", "Serverräume", "Archiv"]),
    ("Beschäftigte der Verwaltung", "Bürgermeisterin, Amtsleitungen, Sachbearbeitung", "Personalamt", "40",
     ["Mitarbeitende", "Führungskräfte", "Institutionsleitung"]),
    ("IT-Administration", "Zwei Administrierende", "Hauptamt", "2", ["Administrierende"]),
    ("Melde-, Personal- und Finanzdaten", "Fachdaten und Akten der Verwaltung", "Fachämter", "",
     ["Daten"]),
    ("Virtualisierungshosts", "Zwei Hosts mit Hypervisor", "IT-Administration", "2",
     ["Hostsysteme", "Virtualisierungslösungen"]),
    ("Verzeichnisdienst und Dateiserver", "Verzeichnisdienst mit DNS, zentraler Dateiserver",
     "IT-Administration", "2", ["Verzeichnisdienste", "DNS-Server", "Dateiserver"]),
    ("Fachanwendung Einwohnerwesen", "Client-Server-Anwendung", "Bürgeramt", "1", ["Anwendungen"]),
    ("Arbeitsplatz-PCs und Notebooks", "40 PCs und 8 Notebooks", "IT-Administration", "48",
     ["IT-Systeme", "Mobile Endgeräte"]),
    ("Office, Browser und E-Mail-Client", "Standardsoftware am Arbeitsplatz", "IT-Administration", "",
     ["Office-Anwendungen", "Webbrowser", "E-Mail"]),
    ("Netze", "Internes LAN, Anschluss an kommunales Rechenzentrum und Internet",
     "IT-Administration", "", ["Interne Netzsegmente", "Externe Netzanschlüsse"]),
    ("Kommunales Rechenzentrum", "Betrieb E-Mail-Server und Fachverfahren", "Hauptamt", "1",
     ["Outsourcing"]),
    ("Beschaffung von Hard- und Software", "Einkauf von IT-Produkten", "Hauptamt", "", ["IT-Produkte"]),
]

PARAMETER = {
    "gc.9.1.1.1-prm1": "einer oder einem Informationssicherheitsbeauftragten (ISB) mit 0,5 Stellenanteil",
    "ums.1.1-prm1": "mindestens jährlich",
    "ums.5.1-prm1": "die Bürgermeisterin oder den Bürgermeister",
    "perf.4.2-prm1": "mindestens jährlich",
    "risk.1.1-prm1": "ISO/IEC 27005",
    "ber.3.10-prm1": "10",
    "ber.3.12-prm1": "15 Minuten",
    "ber.3.13-prm1": "15 Minuten",
    "ber.4.4-prm1": "jährlich",
    "not.4.2-prm1": "täglich",
    "not.4.3-prm1": "täglich",
    "not.4.14-prm1": "wöchentlich",
    "not.4.16.1-prm1": "halbjährlich",
    "det.3.1-prm1": "90 Tage",
    "det.3.2-prm1": "90 Tage",
}


def lege_beispiel_an(sitzung):
    v = Informationsverbund(
        name="Gemeindeverwaltung Musterstadt (Beispiel)",
        institution="Gemeinde Musterstadt (fiktiv)",
        beschreibung="Lehrbeispiel: rund 40 Beschäftigte an einem Standort, normaler Schutzbedarf. "
                     "WLAN, Cloud-Dienste, Telefonanlage, Videokonferenz, Fax und eigener Webserver "
                     "gehören bewusst nicht zum Verbund.",
        sicherheitsniveau="normal-SdT",
    )
    sitzung.add(v)
    for name, beschr, verantw, anzahl, zok in ASSETS:
        v.assets.append(Asset(name=name, beschreibung=beschr, verantwortlich=verantw, anzahl=anzahl,
                              zielobjektkategorien=", ".join(zok)))
    bekannte = {p.id for p in sitzung.query(Parameter)}
    for pid, wert in PARAMETER.items():
        if pid in bekannte:
            v.parameterwerte.append(Parameterwert(parameter_id=pid, wert=wert))
    return v
