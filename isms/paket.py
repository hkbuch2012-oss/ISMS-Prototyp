# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Anforderungspaket nach BSI-Standard 300-1, Kap. 3.4 (Regeln siehe ANLEITUNG.md, Abschnitt 4)."""
from datetime import datetime

from .modelle import Anforderung, Bewertung, Zielobjektkategorie


def zok_mit_eltern(sitzung, kategorien):
    """Ergänzt eine Menge von Zielobjektkategorien um alle übergeordneten Kategorien."""
    eltern = {z.name: z.eltern for z in sitzung.query(Zielobjektkategorie)}
    ergebnis = set()
    for k in kategorien:
        while k and k not in ergebnis:
            ergebnis.add(k)
            k = eltern.get(k)
    return ergebnis


def berechne_paket(sitzung, verbund):
    """Paket neu berechnen; vorhandene Bewertungen bleiben erhalten."""
    zugeordnet = set()
    for a in verbund.assets:
        zugeordnet.update(a.zok_liste())
    wirksam = zok_mit_eltern(sitzung, zugeordnet)
    niveaus = {"normal-SdT"} if verbund.sicherheitsniveau == "normal-SdT" else {"normal-SdT", "erhöht"}

    vorhanden = {b.anforderung_id: b for b in verbund.bewertungen}
    status = {}
    zahlen = {"im_paket": 0, "gesamt": 0, "neu": 0, "entfallen": 0}
    for anf in sitzung.query(Anforderung).order_by(Anforderung.reihenfolge):
        zahlen["gesamt"] += 1
        zok = anf.zok_liste()
        if anf.niveau not in niveaus:
            ok, grund = False, f"Sicherheitsniveau {anf.niveau} nicht gewählt"
        elif not anf.methodik and zok and not set(zok) & wirksam:
            ok, grund = False, "Zielobjektkategorie nicht im Informationsverbund"
        elif anf.eltern_id and not status.get(anf.eltern_id, False):
            ok, grund = False, "Übergeordnete Anforderung nicht im Paket"
        elif anf.methodik:
            ok, grund = True, "Methodik-Anforderung (gilt immer)"
        elif not zok:
            ok, grund = True, "Ohne Zielobjektkategorie (gilt immer)"
        else:
            treffer = sorted(set(zok) & wirksam)
            ok, grund = True, "Zielobjektkategorie vorhanden: " + ", ".join(treffer)

        b = vorhanden.get(anf.id)
        if b is None:
            b = Bewertung(verbund=verbund, anforderung_id=anf.id, status="offen")
            sitzung.add(b)
            vorhanden[anf.id] = b
        if not ok and b.manuell_aufgenommen:
            ok, grund = True, "Manuell ergänzt"
        if b.im_paket and not ok:
            zahlen["entfallen"] += 1
        if ok and not b.im_paket:
            zahlen["neu"] += 1
        b.im_paket = ok
        b.auswahl_grund = grund
        status[anf.id] = ok
        if ok:
            zahlen["im_paket"] += 1

    verbund.berechnet_am = datetime.now()
    return zahlen


def hinweise(bewertung):
    """Liefert Hinweise zur Vollständigkeit einer Bewertung (Kap. 4.1.1 und 4.1.2)."""
    anf = bewertung.anforderung
    h = []
    if not bewertung.im_paket:
        return h
    if bewertung.status == "nicht anwendbar" and not (bewertung.begruendung or "").strip():
        h.append("Für „nicht anwendbar“ ist eine Begründung zu dokumentieren (Kap. 4.1.1).")
    if bewertung.status == "nicht erfüllt":
        if anf and anf.modalverb == "MUSS":
            if bewertung.nichterfuellung == "dauerhaft":
                h.append("Eine MUSS-Anforderung kann nicht dauerhaft unerfüllt bleiben. "
                         "Eine Risikoakzeptanz ist nicht möglich (Kap. 4.1.2).")
            if not bewertung.massnahmen:
                h.append("Für eine nicht erfüllte MUSS-Anforderung ist eine Maßnahme festzulegen (Kap. 4.1.2).")
        if anf and anf.modalverb == "SOLLTE" and not bewertung.nichterfuellung:
            h.append("Bitte einordnen, ob die Nichterfüllung temporär oder dauerhaft ist (Kap. 4.1.2).")
        if bewertung.nichterfuellung == "temporär" and not (bewertung.begruendung or "").strip():
            h.append("Die temporäre Nichterfüllung ist mit einer Begründung zu dokumentieren (Kap. 4.1.2).")
        if bewertung.nichterfuellung == "dauerhaft":
            h.append("Dauerhafte Nichterfüllung: Eine Risikobetrachtung ist erforderlich (Kap. 4.2).")
        if bewertung.nichterfuellung == "temporär" and not bewertung.massnahmen:
            h.append("Die geplante Erfüllung sollte als Maßnahme mit Frist erfasst werden (Kap. 4.3).")
    return h
