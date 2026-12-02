# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Seiten und Formulare der Web-Oberfläche."""
import io
import json
import traceback
from collections import Counter, defaultdict
from datetime import date, datetime

from flask import (Blueprint, current_app, flash, g, redirect, render_template, request,
                   send_file, url_for)

from . import katalog as katalogmodul
from .beispiel import lege_beispiel_an
from .modelle import (Anforderung, Asset, Bewertung, Informationsverbund, KatalogInfo, Massnahme,
                      Parameter, Parameterwert, Praktik, Protokolleintrag, Zielobjektkategorie)
from .paket import berechne_paket, hinweise

bp = Blueprint("isms", __name__)

STATUS_WERTE = ["offen", "erfüllt", "nicht erfüllt", "nicht anwendbar"]
MASSNAHMEN_STATUS = ["geplant", "in Umsetzung", "umgesetzt", "verworfen"]
PRIORITAETEN = ["hoch", "mittel", "niedrig"]


# Hilfsfunktionen
def protokoll(aktion, objekt="", details="", verbund_id=None):
    g.db.add(Protokolleintrag(benutzer=g.benutzer, aktion=aktion, objekt=objekt,
                              details=details, verbund_id=verbund_id))


def verbund_oder_404(vid):
    v = g.db.get(Informationsverbund, vid)
    if v is None:
        from flask import abort
        abort(404)
    return v


def datum_aus_formular(name):
    wert = (request.form.get(name) or "").strip()
    if not wert:
        return None
    try:
        return date.fromisoformat(wert)
    except ValueError:
        return None


def parameter_dicts(verbund):
    werte = {pw.parameter_id: pw.wert for pw in verbund.parameterwerte if pw.wert}
    params = {p.id: p for p in g.db.query(Parameter)}
    return werte, params


def praktiken():
    return g.db.query(Praktik).order_by(Praktik.reihenfolge).all()


def zok_gruppiert():
    """Gruppiert die Zielobjektkategorien nach ihrer obersten Kategorie (z. B. Standorte, Netze)."""
    alle = g.db.query(Zielobjektkategorie).order_by(Zielobjektkategorie.name).all()
    eltern = {z.name: z.eltern for z in alle}

    def wurzel(name):
        gesehen = set()
        while eltern.get(name) and name not in gesehen:
            gesehen.add(name)
            name = eltern[name]
        return name

    gruppen = defaultdict(list)
    for z in alle:
        gruppen[wurzel(z.name)].append(z)
    return dict(sorted(gruppen.items()))


def kennzahlen(verbund):
    paket = [b for b in verbund.bewertungen if b.im_paket]
    status = Counter(b.status for b in paket)
    nach_praktik = defaultdict(Counter)
    for b in paket:
        if b.anforderung:
            nach_praktik[b.anforderung.praktik][b.status] += 1
    offen_hinweise = sum(1 for b in paket if hinweise(b))
    bearbeitet = sum(v for k, v in status.items() if k != "offen")
    return {
        "paket": len(paket),
        "status": status,
        "bearbeitet": bearbeitet,
        "quote": round(100 * bearbeitet / len(paket)) if paket else 0,
        "erfuellt_quote": round(100 * status.get("erfüllt", 0) /
                                max(1, len(paket) - status.get("nicht anwendbar", 0))),
        "nach_praktik": nach_praktik,
        "offen_hinweise": offen_hinweise,
        "modal": Counter(b.anforderung.modalverb for b in paket if b.anforderung),
    }


# Startseite und Katalog
@bp.route("/")
def start():
    verbuende = g.db.query(Informationsverbund).order_by(Informationsverbund.name).all()
    info = g.db.query(KatalogInfo).first()
    return render_template("start.html", verbuende=verbuende, info=info,
                           zahlen={v.id: kennzahlen(v) for v in verbuende})


@bp.route("/katalog")
def katalog():
    info = g.db.query(KatalogInfo).first()
    anforderungen = g.db.query(Anforderung).order_by(Anforderung.reihenfolge).all()
    statistik = {
        "niveau": Counter(a.niveau for a in anforderungen),
        "modal": Counter(a.modalverb for a in anforderungen),
        "ohne_zok": sum(1 for a in anforderungen if not a.zok_liste()),
        "zok": g.db.query(Zielobjektkategorie).count(),
        "parameter": g.db.query(Parameter).count(),
    }
    return render_template("katalog.html", info=info, anforderungen=anforderungen,
                           praktiken=praktiken(), statistik=statistik, zok=zok_gruppiert())


@bp.route("/katalog/anforderung/<aid>")
def katalog_anforderung(aid):
    anf = g.db.get(Anforderung, aid)
    if anf is None:
        return redirect(url_for("isms.katalog"))
    params = {p.id: p for p in g.db.query(Parameter).filter_by(anforderung_id=aid)}
    kinder = g.db.query(Anforderung).filter_by(eltern_id=aid).order_by(Anforderung.reihenfolge).all()
    return render_template("anforderung_katalog.html", anf=anf, params=params, kinder=kinder,
                           text=katalogmodul.text_mit_parametern(anf, {}, params, html=True))


def _nach_katalogwechsel(quelle):
    for v in g.db.query(Informationsverbund):
        berechne_paket(g.db, v)
    protokoll("Katalog eingelesen", "Grundschutz++", quelle)
    g.db.commit()


@bp.post("/katalog/aktualisieren")
def katalog_aktualisieren():
    ordner = current_app.config["KATALOGORDNER"]
    try:
        katalogmodul.lade_herunter(ordner)
        katalogmodul.lies_zok(g.db, (ordner / "zielobjektkategorien.csv").read_text(encoding="utf-8-sig"))
        n = katalogmodul.lies_katalog(g.db, json.loads((ordner / "Grundschutz++-resolved_catalog.json")
                                                       .read_text(encoding="utf-8")),
                                      "GitHub: BSI-Bund/Stand-der-Technik-Bibliothek (main)",
                                      "Grundschutz++-resolved_catalog.json")
        _nach_katalogwechsel(f"Download von GitHub, {n} Anforderungen")
        flash(f"Katalog aktualisiert: {n} Anforderungen eingelesen. Alle Anforderungspakete wurden neu berechnet.", "ok")
    except Exception as fehler:
        g.db.rollback()
        flash(f"Download nicht möglich ({fehler}). In Netzen ohne Internetzugang kann der Katalog "
              f"stattdessen als Datei hochgeladen werden.", "fehler")
    return redirect(url_for("isms.katalog"))


@bp.post("/katalog/hochladen")
def katalog_hochladen():
    datei = request.files.get("katalog")
    zok = request.files.get("zok")
    try:
        if zok and zok.filename:
            katalogmodul.lies_zok(g.db, zok.read().decode("utf-8-sig"))
        if not datei or not datei.filename:
            raise ValueError("Keine Katalogdatei ausgewählt.")
        roh = datei.read()
        daten = json.loads(roh.decode("utf-8"))
        n = katalogmodul.lies_katalog(g.db, daten, f"Hochgeladene Datei {datei.filename}", datei.filename)
        # Kopie ablegen, damit der OSCAL-Export den passenden Katalog mitliefert
        (current_app.config["KATALOGORDNER"] / "Grundschutz++-resolved_catalog.json").write_bytes(roh)
        _nach_katalogwechsel(f"Datei {datei.filename}, {n} Anforderungen")
        flash(f"Katalog eingelesen: {n} Anforderungen.", "ok")
    except Exception as fehler:
        g.db.rollback()
        flash(f"Die Datei konnte nicht eingelesen werden: {fehler}", "fehler")
    return redirect(url_for("isms.katalog"))


# Informationsverbund
@bp.post("/verbund/neu")
def verbund_neu():
    name = (request.form.get("name") or "").strip()
    if not name:
        flash("Bitte einen Namen angeben.", "fehler")
        return redirect(url_for("isms.start"))
    v = Informationsverbund(name=name, institution=request.form.get("institution", ""),
                            beschreibung=request.form.get("beschreibung", ""),
                            sicherheitsniveau=request.form.get("sicherheitsniveau", "normal-SdT"))
    g.db.add(v)
    g.db.flush()
    berechne_paket(g.db, v)
    protokoll("Informationsverbund angelegt", name, verbund_id=v.id)
    g.db.commit()
    flash("Informationsverbund angelegt. Als Nächstes die Assets erfassen.", "ok")
    return redirect(url_for("isms.assets", vid=v.id))


@bp.post("/verbund/beispiel")
def verbund_beispiel():
    v = lege_beispiel_an(g.db)
    g.db.flush()
    berechne_paket(g.db, v)
    protokoll("Beispiel angelegt", v.name, verbund_id=v.id)
    g.db.commit()
    flash("Das Lehrbeispiel Musterstadt wurde angelegt.", "ok")
    return redirect(url_for("isms.verbund", vid=v.id))


@bp.route("/verbund/<int:vid>")
def verbund(vid):
    v = verbund_oder_404(vid)
    massnahmen = sorted(v.massnahmen, key=lambda m: (m.frist or date.max))
    return render_template("verbund.html", v=v, k=kennzahlen(v), praktiken=praktiken(),
                           ueberfaellig=[m for m in massnahmen if m.ueberfaellig],
                           naechste=[m for m in massnahmen if m.status in ("geplant", "in Umsetzung")][:8],
                           STATUS_WERTE=STATUS_WERTE)


@bp.route("/verbund/<int:vid>/bearbeiten", methods=["GET", "POST"])
def verbund_bearbeiten(vid):
    v = verbund_oder_404(vid)
    if request.method == "POST":
        alt = v.sicherheitsniveau
        v.name = request.form.get("name", v.name).strip() or v.name
        v.institution = request.form.get("institution", "")
        v.beschreibung = request.form.get("beschreibung", "")
        v.sicherheitsniveau = request.form.get("sicherheitsniveau", v.sicherheitsniveau)
        details = ""
        if alt != v.sicherheitsniveau:
            z = berechne_paket(g.db, v)
            details = f"Sicherheitsniveau {alt} -> {v.sicherheitsniveau}, Paket: {z['im_paket']}"
        protokoll("Informationsverbund geändert", v.name, details, v.id)
        g.db.commit()
        flash("Gespeichert.", "ok")
        return redirect(url_for("isms.verbund", vid=vid))
    return render_template("verbund_bearbeiten.html", v=v)


@bp.post("/verbund/<int:vid>/loeschen")
def verbund_loeschen(vid):
    v = verbund_oder_404(vid)
    if request.form.get("bestaetigung", "").strip() != v.name:
        flash("Zum Löschen bitte den Namen exakt eingeben.", "fehler")
        return redirect(url_for("isms.verbund_bearbeiten", vid=vid))
    protokoll("Informationsverbund gelöscht", v.name, verbund_id=vid)
    g.db.delete(v)
    g.db.commit()
    flash("Informationsverbund gelöscht.", "ok")
    return redirect(url_for("isms.start"))


# Assets
@bp.route("/verbund/<int:vid>/assets")
def assets(vid):
    v = verbund_oder_404(vid)
    return render_template("assets.html", v=v, zok=zok_gruppiert(), asset=None)


def _asset_speichern(v, a):
    a.name = (request.form.get("name") or "").strip()
    a.beschreibung = request.form.get("beschreibung", "")
    a.verantwortlich = request.form.get("verantwortlich", "")
    a.anzahl = request.form.get("anzahl", "")
    a.zielobjektkategorien = ", ".join(request.form.getlist("zok"))


@bp.post("/verbund/<int:vid>/assets/neu")
def asset_neu(vid):
    v = verbund_oder_404(vid)
    a = Asset()
    _asset_speichern(v, a)
    if not a.name:
        flash("Bitte einen Namen für das Asset angeben.", "fehler")
        return redirect(url_for("isms.assets", vid=vid))
    v.assets.append(a)
    z = berechne_paket(g.db, v)
    protokoll("Asset angelegt", a.name, a.zielobjektkategorien, vid)
    g.db.commit()
    flash(f"Asset angelegt. Das Anforderungspaket umfasst jetzt {z['im_paket']} Anforderungen "
          f"({z['neu']} neu hinzugekommen).", "ok")
    return redirect(url_for("isms.assets", vid=vid))


@bp.route("/verbund/<int:vid>/assets/<int:aid>", methods=["GET", "POST"])
def asset_bearbeiten(vid, aid):
    v = verbund_oder_404(vid)
    a = g.db.get(Asset, aid)
    if a is None or a.verbund_id != vid:
        return redirect(url_for("isms.assets", vid=vid))
    if request.method == "POST":
        _asset_speichern(v, a)
        z = berechne_paket(g.db, v)
        protokoll("Asset geändert", a.name, a.zielobjektkategorien, vid)
        g.db.commit()
        flash(f"Gespeichert. Paket: {z['im_paket']} Anforderungen, {z['neu']} neu, {z['entfallen']} entfallen.", "ok")
        return redirect(url_for("isms.assets", vid=vid))
    return render_template("assets.html", v=v, zok=zok_gruppiert(), asset=a)


@bp.post("/verbund/<int:vid>/assets/<int:aid>/loeschen")
def asset_loeschen(vid, aid):
    v = verbund_oder_404(vid)
    a = g.db.get(Asset, aid)
    if a is not None and a.verbund_id == vid:
        v.assets.remove(a)
        g.db.delete(a)
        g.db.flush()
        z = berechne_paket(g.db, v)
        protokoll("Asset gelöscht", a.name, verbund_id=vid)
        g.db.commit()
        flash(f"Asset gelöscht. {z['entfallen']} Anforderungen sind aus dem Paket entfallen.", "ok")
    return redirect(url_for("isms.assets", vid=vid))


# Anforderungspaket und Bewertung
@bp.route("/verbund/<int:vid>/paket")
def paket(vid):
    v = verbund_oder_404(vid)
    bewertungen = sorted(v.bewertungen, key=lambda b: b.anforderung.reihenfolge if b.anforderung else 0)
    hinweis_ids = {b.id for b in bewertungen if b.im_paket and hinweise(b)}
    return render_template("paket.html", v=v, bewertungen=bewertungen, praktiken=praktiken(),
                           STATUS_WERTE=STATUS_WERTE, hinweis_ids=hinweis_ids,
                           anzahl_paket=sum(1 for b in bewertungen if b.im_paket))


@bp.post("/verbund/<int:vid>/schnellstatus")
def schnellstatus(vid):
    verbund_oder_404(vid)
    aid, neu = request.form.get("aid", ""), request.form.get("status", "")
    b = g.db.query(Bewertung).filter_by(verbund_id=vid, anforderung_id=aid).first()
    if b is None or neu not in STATUS_WERTE or not b.im_paket:
        return ("", 400)
    alt = b.status
    b.status = neu
    if neu != "nicht erfüllt":
        b.nichterfuellung = None
    b.geprueft_am = date.today() if neu != "offen" else None
    b.geprueft_von = g.benutzer if neu != "offen" else None
    b.geaendert_am, b.geaendert_von = datetime.now(), g.benutzer
    protokoll("Bewertung geändert", aid, f"{alt} -> {neu} (Schnellerfassung)", vid)
    g.db.commit()
    return ("", 204)


@bp.route("/verbund/<int:vid>/anforderung/<aid>", methods=["GET", "POST"])
def anforderung(vid, aid):
    v = verbund_oder_404(vid)
    b = g.db.query(Bewertung).filter_by(verbund_id=vid, anforderung_id=aid).first()
    if b is None or b.anforderung is None:
        flash("Anforderung nicht gefunden.", "fehler")
        return redirect(url_for("isms.paket", vid=vid))
    if request.method == "POST":
        aktion = request.form.get("aktion", "bewertung")
        if aktion == "aufnehmen":
            grund = (request.form.get("manuell_grund") or "").strip()
            if not grund:
                flash("Für eine manuelle Ergänzung ist eine Begründung erforderlich.", "fehler")
            else:
                b.manuell_aufgenommen, b.manuell_grund = True, grund
                berechne_paket(g.db, v)
                protokoll("Anforderung manuell ergänzt", aid, grund, vid)
        elif aktion == "entfernen":
            b.manuell_aufgenommen = False
            berechne_paket(g.db, v)
            protokoll("Manuelle Ergänzung zurückgenommen", aid, verbund_id=vid)
        else:
            alt = (b.status, b.nichterfuellung)
            b.status = request.form.get("status", "offen")
            if b.status not in STATUS_WERTE:
                b.status = "offen"
            b.nichterfuellung = request.form.get("nichterfuellung") or None
            if b.status != "nicht erfüllt":
                b.nichterfuellung = None
            b.begruendung = request.form.get("begruendung", "")
            b.nachweis = request.form.get("nachweis", "")
            b.zustaendig = request.form.get("zustaendig", "")
            b.geprueft_am = datum_aus_formular("geprueft_am") or (date.today() if b.status != "offen" else None)
            b.geprueft_von = request.form.get("geprueft_von", "") or g.benutzer
            b.geaendert_am, b.geaendert_von = datetime.now(), g.benutzer
            protokoll("Bewertung geändert", aid,
                      f"{alt[0]}{' / ' + alt[1] if alt[1] else ''} -> {b.status}"
                      f"{' / ' + b.nichterfuellung if b.nichterfuellung else ''}", vid)
            for pid in request.form.getlist("param_id"):
                wert = (request.form.get("param_" + pid) or "").strip()
                _setze_parameter(v, pid, wert)
        g.db.commit()
        flash("Gespeichert.", "ok")
        if request.form.get("weiter"):
            return redirect(request.form["weiter"])
        return redirect(url_for("isms.anforderung", vid=vid, aid=aid))

    werte, params = parameter_dicts(v)
    eigene_params = [p for p in params.values() if p.anforderung_id == aid]
    anf = b.anforderung
    kinder = g.db.query(Anforderung).filter_by(eltern_id=aid).order_by(Anforderung.reihenfolge).all()
    eltern = g.db.get(Anforderung, anf.eltern_id) if anf.eltern_id else None
    # Navigation zur nächsten Anforderung im Paket
    paket_ids = [x.anforderung_id for x in sorted(v.bewertungen, key=lambda x: x.anforderung.reihenfolge
                                                  if x.anforderung else 0) if x.im_paket]
    naechste = None
    if aid in paket_ids and paket_ids.index(aid) + 1 < len(paket_ids):
        naechste = paket_ids[paket_ids.index(aid) + 1]
    alle_massnahmen = sorted(v.massnahmen, key=lambda m: m.titel.lower())
    return render_template("anforderung.html", v=v, b=b, anf=anf, kinder=kinder, eltern=eltern,
                           text=katalogmodul.text_mit_parametern(anf, werte, params, html=True),
                           eigene_params=eigene_params, werte=werte, hinweise=hinweise(b),
                           STATUS_WERTE=STATUS_WERTE, naechste=naechste,
                           alle_massnahmen=alle_massnahmen)


@bp.post("/verbund/<int:vid>/anforderung/<aid>/massnahme")
def anforderung_massnahme_verknuepfen(vid, aid):
    v = verbund_oder_404(vid)
    b = g.db.query(Bewertung).filter_by(verbund_id=vid, anforderung_id=aid).first()
    m = g.db.get(Massnahme, int(request.form.get("massnahme_id", 0) or 0))
    if b and m and m.verbund_id == vid:
        if request.form.get("aktion") == "loesen":
            if m in b.massnahmen:
                b.massnahmen.remove(m)
                protokoll("Maßnahme gelöst", aid, m.titel, vid)
        elif m not in b.massnahmen:
            b.massnahmen.append(m)
            protokoll("Maßnahme verknüpft", aid, m.titel, vid)
        g.db.commit()
    return redirect(url_for("isms.anforderung", vid=v.id, aid=aid))


# Maßnahmen (Umsetzungsplanung)
@bp.route("/verbund/<int:vid>/massnahmen")
def massnahmen(vid):
    v = verbund_oder_404(vid)
    liste = sorted(v.massnahmen, key=lambda m: (m.status in ("umgesetzt", "verworfen"),
                                                 PRIORITAETEN.index(m.prioritaet) if m.prioritaet in PRIORITAETEN else 9,
                                                 m.frist or date.max))
    offene_anf = [b for b in v.bewertungen if b.im_paket and b.status == "nicht erfüllt" and not b.massnahmen]
    return render_template("massnahmen.html", v=v, liste=liste, offene_anf=offene_anf)


def _massnahme_speichern(v, m):
    m.titel = (request.form.get("titel") or "").strip()
    m.beschreibung = request.form.get("beschreibung", "")
    m.zustaendig = request.form.get("zustaendig", "")
    m.zustaendig_operativ = request.form.get("zustaendig_operativ", "")
    m.frist = datum_aus_formular("frist")
    m.prioritaet = request.form.get("prioritaet", "mittel")
    m.status = request.form.get("status", "geplant")
    m.umgesetzt_am = datum_aus_formular("umgesetzt_am")
    if m.status == "umgesetzt" and not m.umgesetzt_am:
        m.umgesetzt_am = date.today()
    m.nachweis = request.form.get("nachweis", "")
    m.geaendert_am, m.geaendert_von = datetime.now(), g.benutzer
    ids = set(request.form.getlist("anforderungen"))
    m.bewertungen = [b for b in v.bewertungen if b.anforderung_id in ids]


@bp.route("/verbund/<int:vid>/massnahmen/neu", methods=["GET", "POST"])
@bp.route("/verbund/<int:vid>/massnahmen/<int:mid>", methods=["GET", "POST"])
def massnahme(vid, mid=None):
    v = verbund_oder_404(vid)
    m = g.db.get(Massnahme, mid) if mid else None
    if mid and (m is None or m.verbund_id != vid):
        return redirect(url_for("isms.massnahmen", vid=vid))
    if request.method == "POST":
        neu = m is None
        if not (request.form.get("titel") or "").strip():
            flash("Bitte einen Titel angeben.", "fehler")
            return redirect(request.url)
        if neu:
            m = Massnahme(verbund_id=v.id)
        with g.db.no_autoflush:
            _massnahme_speichern(v, m)
        if neu:
            g.db.add(m)
        protokoll("Maßnahme angelegt" if neu else "Maßnahme geändert", m.titel,
                  f"Status {m.status}, Frist {m.frist or '-'}, Anforderungen: "
                  + ", ".join(b.anforderung_id for b in m.bewertungen), vid)
        g.db.commit()
        flash("Maßnahme gespeichert.", "ok")
        if request.form.get("weiter"):
            return redirect(request.form["weiter"])
        return redirect(url_for("isms.massnahmen", vid=vid))
    vorauswahl = set(request.args.getlist("anf"))
    if m:
        vorauswahl |= {b.anforderung_id for b in m.bewertungen}
    paket = sorted((b for b in v.bewertungen if b.im_paket or b.anforderung_id in vorauswahl),
                   key=lambda b: b.anforderung.reihenfolge if b.anforderung else 0)
    titel_vorschlag = ""
    if not m and len(vorauswahl) == 1:
        a = g.db.get(Anforderung, next(iter(vorauswahl)))
        titel_vorschlag = a.titel if a else ""
    return render_template("massnahme.html", v=v, m=m, paket=paket, vorauswahl=vorauswahl,
                           MASSNAHMEN_STATUS=MASSNAHMEN_STATUS, PRIORITAETEN=PRIORITAETEN,
                           titel_vorschlag=titel_vorschlag, weiter=request.args.get("weiter", ""))


@bp.post("/verbund/<int:vid>/massnahmen/<int:mid>/loeschen")
def massnahme_loeschen(vid, mid):
    verbund_oder_404(vid)
    m = g.db.get(Massnahme, mid)
    if m and m.verbund_id == vid:
        protokoll("Maßnahme gelöscht", m.titel, verbund_id=vid)
        g.db.delete(m)
        g.db.commit()
        flash("Maßnahme gelöscht.", "ok")
    return redirect(url_for("isms.massnahmen", vid=vid))


# Parameter (Gestaltungsentscheidungen)
def _setze_parameter(v, pid, wert):
    pw = next((x for x in v.parameterwerte if x.parameter_id == pid), None)
    alt = pw.wert if pw else ""
    if (alt or "") == wert:
        return
    if pw is None:
        pw = Parameterwert(parameter_id=pid)
        v.parameterwerte.append(pw)
    pw.wert = wert
    protokoll("Parameter gesetzt", pid, f"{alt or '-'} -> {wert or '-'}", v.id)


@bp.route("/verbund/<int:vid>/parameter", methods=["GET", "POST"])
def parameter(vid):
    v = verbund_oder_404(vid)
    if request.method == "POST":
        for pid in request.form.getlist("param_id"):
            _setze_parameter(v, pid, (request.form.get("param_" + pid) or "").strip())
        g.db.commit()
        flash("Parameter gespeichert.", "ok")
        return redirect(url_for("isms.parameter", vid=vid))
    werte, params = parameter_dicts(v)
    im_paket = {b.anforderung_id: b for b in v.bewertungen if b.im_paket}
    liste = sorted((p for p in params.values() if p.anforderung_id in im_paket),
                   key=lambda p: im_paket[p.anforderung_id].anforderung.reihenfolge)
    return render_template("parameter.html", v=v, liste=liste, werte=werte, im_paket=im_paket)


# Exporte und Protokoll
@bp.route("/verbund/<int:vid>/export")
def export(vid):
    v = verbund_oder_404(vid)
    return render_template("export.html", v=v, k=kennzahlen(v))


def _dateiname(v, endung):
    sicher = "".join(c if c.isalnum() or c in "-_" else "_" for c in v.name)[:60]
    return f"{sicher}_{date.today().isoformat()}.{endung}"


@bp.route("/verbund/<int:vid>/export/excel")
def export_excel(vid):
    from .exporte.excel import erzeuge_excel
    v = verbund_oder_404(vid)
    daten = erzeuge_excel(g.db, v)
    protokoll("Export", "Excel", verbund_id=vid)
    g.db.commit()
    return send_file(io.BytesIO(daten), as_attachment=True, download_name=_dateiname(v, "xlsx"),
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@bp.route("/verbund/<int:vid>/export/pdf")
def export_pdf(vid):
    from .exporte.pdf import erzeuge_pdf
    v = verbund_oder_404(vid)
    daten = erzeuge_pdf(g.db, v, kennzahlen(v), g.benutzer)
    protokoll("Export", "PDF-Bericht", verbund_id=vid)
    g.db.commit()
    return send_file(io.BytesIO(daten), as_attachment=True, download_name=_dateiname(v, "pdf"),
                     mimetype="application/pdf")


@bp.route("/verbund/<int:vid>/export/oscal")
def export_oscal(vid):
    from .exporte.oscal import erzeuge_oscal_zip
    v = verbund_oder_404(vid)
    daten = erzeuge_oscal_zip(g.db, v, g.benutzer)
    protokoll("Export", "OSCAL (Profil und SSP)", verbund_id=vid)
    g.db.commit()
    return send_file(io.BytesIO(daten), as_attachment=True, download_name=_dateiname(v, "oscal.zip"),
                     mimetype="application/zip")


@bp.route("/verbund/<int:vid>/protokoll")
def protokollseite(vid):
    v = verbund_oder_404(vid)
    eintraege = (g.db.query(Protokolleintrag).filter_by(verbund_id=vid)
                 .order_by(Protokolleintrag.zeitpunkt.desc()).limit(1000).all())
    return render_template("protokoll.html", v=v, eintraege=eintraege)


@bp.app_errorhandler(500)
def serverfehler(fehler):
    current_app.logger.error(traceback.format_exc())
    return render_template("fehler.html", meldung="Ein interner Fehler ist aufgetreten. "
                           "Details stehen im Fenster, in dem das Programm läuft."), 500
