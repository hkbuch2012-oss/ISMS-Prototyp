# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""ISMS-Prototyp GS++. Konfiguration über Umgebungsvariablen (siehe ANLEITUNG.md)."""
import getpass
import json
import os
import secrets
from datetime import date, datetime
from pathlib import Path

from flask import Flask, abort, g, request, session

from . import katalog as katalogmodul
from .modelle import KatalogInfo, Protokolleintrag, erzeuge_sitzungsfabrik

VERSION = "0.1.1 (Prototyp)"
BASIS = Path(__file__).resolve().parent.parent


def _geheimnis(datenordner: Path):
    datei = datenordner / "geheimnis.txt"
    if not datei.exists():
        datei.write_text(secrets.token_hex(32), encoding="utf-8")
    return datei.read_text(encoding="utf-8").strip()


def erzeuge_app(test_config=None):
    app = Flask(__name__)
    datenordner = Path(os.environ.get("ISMS_DATEN", BASIS / "daten"))
    datenordner.mkdir(parents=True, exist_ok=True)
    app.config.update(
        DATENORDNER=datenordner,
        KATALOGORDNER=BASIS / "katalog",
        DB_URL=os.environ.get("ISMS_DB_URL", f"sqlite:///{(datenordner / 'isms.db').as_posix()}"),
        SECRET_KEY=_geheimnis(datenordner),
        # Bis zur Einführung einer Anmeldung wird der Windows-Benutzername protokolliert.
        BENUTZER=os.environ.get("ISMS_BENUTZER") or getpass.getuser(),
        MAX_CONTENT_LENGTH=50 * 1024 * 1024,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_HTTPONLY=True,
    )
    if test_config:
        app.config.update(test_config)

    app.sitzungsfabrik = erzeuge_sitzungsfabrik(app.config["DB_URL"])

    @app.before_request
    def vor_anfrage():
        g.db = app.sitzungsfabrik()
        g.benutzer = app.config["BENUTZER"]
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)
        # Schutz gegen untergeschobene Formulare (CSRF)
        if request.method == "POST" and not app.config.get("TESTING_OHNE_CSRF"):
            if request.form.get("csrf") != session["csrf"]:
                abort(400, "Ungültiges Formular-Token. Bitte die Seite neu laden.")

    @app.teardown_request
    def nach_anfrage(fehler=None):
        db = g.pop("db", None)
        if db is not None:
            if fehler:
                db.rollback()
            db.close()

    @app.context_processor
    def vorlagenvariablen():
        return {
            "csrf_token": session.get("csrf", ""),
            "benutzer": g.get("benutzer", ""),
            "version": VERSION,
            "heute": date.today(),
        }

    @app.template_filter("datum")
    def datum_filter(wert):
        if not wert:
            return ""
        if isinstance(wert, datetime):
            return wert.strftime("%d.%m.%Y %H:%M")
        return wert.strftime("%d.%m.%Y")

    # Als globale Funktion, damit sie auch in importierten Makros verfügbar ist
    app.jinja_env.globals["csrf_wert"] = lambda: session.get("csrf", "")

    @app.template_filter("slug")
    def slug_filter(wert):
        return (wert or "").replace("ü", "ue").replace("ä", "ae").replace("ö", "oe").replace(" ", "-")

    # Beim ersten Start den mitgelieferten Katalog einlesen
    with app.app_context():
        db = app.sitzungsfabrik()
        try:
            if db.query(KatalogInfo).count() == 0:
                ordner = app.config["KATALOGORDNER"]
                datei = ordner / "Grundschutz++-resolved_catalog.json"
                if datei.exists():
                    katalogmodul.lies_zok(db, (ordner / "zielobjektkategorien.csv").read_text(encoding="utf-8-sig"))
                    n = katalogmodul.lies_katalog(db, json.loads(datei.read_text(encoding="utf-8")),
                                                  "Mitgelieferte Kopie der Stand-der-Technik-Bibliothek",
                                                  str(datei.name))
                    db.add(Protokolleintrag(benutzer=app.config["BENUTZER"], aktion="Katalog eingelesen",
                                            objekt="Grundschutz++", details=f"{n} Anforderungen (Erststart)"))
                    db.commit()
        finally:
            db.close()

    from .ansichten import bp
    app.register_blueprint(bp)
    return app
