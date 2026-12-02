# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Einlesen des Grundschutz++-Anwenderkatalogs (OSCAL) und der Zielobjektkategorien."""
import csv
import io
import json
import re
import shutil
import urllib.request
from datetime import datetime
from pathlib import Path

from .modelle import Anforderung, KatalogInfo, Parameter, Praktik, Zielobjektkategorie

GITHUB_RAW = "https://raw.githubusercontent.com/BSI-Bund/Stand-der-Technik-Bibliothek/main/"
URL_KATALOG = GITHUB_RAW + "control_layer/Grundschutz%2B%2B/Grundschutz%2B%2B-resolved_catalog.json"
URL_ZOK = GITHUB_RAW + "documentation/namespaces/target_object_categories.csv"

PARAM_MUSTER = re.compile(r"\{\{\s*insert:\s*param,\s*([^\s}]+)\s*\}\}")


def _prop(objekt, name):
    for p in objekt.get("props", []) or []:
        if p.get("name") == name:
            return p.get("value")
    return None


def _part(ctrl, name):
    for part in ctrl.get("parts", []) or []:
        if part.get("name") == name:
            return part
    return None


def lade_herunter(zielordner: Path):
    """Lädt die aktuelle Fassung von Katalog und Zielobjektkategorien von GitHub."""
    zielordner.mkdir(parents=True, exist_ok=True)
    ergebnisse = {}
    for url, name in ((URL_KATALOG, "Grundschutz++-resolved_catalog.json"),
                      (URL_ZOK, "zielobjektkategorien.csv")):
        anfrage = urllib.request.Request(url, headers={"User-Agent": "ISMS-Prototyp"})
        with urllib.request.urlopen(anfrage, timeout=60) as antwort:
            daten = antwort.read()
        tmp = zielordner / (name + ".neu")
        tmp.write_bytes(daten)
        if name.endswith(".json"):
            json.loads(daten.decode("utf-8"))["catalog"]  # Plausibilitätsprüfung
        shutil.move(str(tmp), str(zielordner / name))
        ergebnisse[name] = len(daten)
    return ergebnisse


def lies_zok(sitzung, csv_text: str):
    zeilen = list(csv.DictReader(io.StringIO(csv_text)))
    if not zeilen or "Zielobjekt" not in zeilen[0]:
        raise ValueError("Die Datei enthält keine Spalte 'Zielobjekt'.")
    uuid_name = {z["UUID"]: z["Zielobjekt"] for z in zeilen}
    sitzung.query(Zielobjektkategorie).delete()
    for z in zeilen:
        sitzung.add(Zielobjektkategorie(
            name=z["Zielobjekt"].strip(),
            eltern=uuid_name.get(z.get("ChildOfUUID", ""), ""),
            typ=z.get("Typ", "") or z["Zielobjekt"],
            definition=z.get("Definition", ""),
            beispiel=z.get("Beispiel", ""),
        ))
    return len(zeilen)


def lies_katalog(sitzung, katalog_json: dict, quelle: str, datei: str = ""):
    """Überträgt den OSCAL-Katalog in die Datenbanktabellen."""
    katalog = katalog_json["catalog"]
    meta = katalog["metadata"]
    sitzung.query(Anforderung).delete()
    sitzung.query(Parameter).delete()
    sitzung.query(Praktik).delete()

    zaehler = {"n": 0}

    def controls(liste, eltern, praktik, themenbereich):
        for c in liste:
            zaehler["n"] += 1
            stm = _part(c, "statement") or {}
            gdn = _part(c, "guidance") or {}
            # Bezug zu den Schutzzielen, im Katalog als Stufe 0 bis 2 angegeben
            schutzziele = [f"{k} {_prop(c, n)}" for k, n in (
                ("Vertraulichkeit", "confidentiality"), ("Integrität", "integrity"),
                ("Verfügbarkeit", "availability"), ("Authentizität", "authenticity"))
                if _prop(c, n) is not None]
            sitzung.add(Anforderung(
                id=c["id"], titel=c.get("title", ""), praktik=praktik,
                themenbereich=themenbereich[0], themenbereich_titel=themenbereich[1],
                eltern_id=eltern, klasse=c.get("class", ""),
                methodik=c.get("class") != "BSI-Stand-der-Technik-Kernel",
                niveau=_prop(c, "sec_level") or "", modalverb=_prop(stm, "modal_verb") or "",
                zielobjektkategorien=_prop(stm, "target_object_categories") or "",
                aufwand=_prop(c, "effort_level") or "", schutzziele=", ".join(schutzziele),
                gefaehrdungen=_prop(c, "threats") or "", tags=_prop(c, "tags") or "",
                text_roh=stm.get("prose", ""), hinweis=gdn.get("prose", ""),
                reihenfolge=zaehler["n"],
            ))
            for p in c.get("params", []) or []:
                werte = p.get("values") or []
                sitzung.add(Parameter(id=p["id"], anforderung_id=c["id"],
                                      bezeichnung=p.get("label", ""),
                                      vorgabe=werte[0] if werte else ""))
            controls(c.get("controls", []) or [], c["id"], praktik, themenbereich)

    def gruppen(objekt, praktik=None, ebene=0):
        for i, g in enumerate(objekt.get("groups", []) or []):
            if ebene == 0:
                sitzung.add(Praktik(kuerzel=g["id"], titel=g.get("title", ""), reihenfolge=i))
            pk = praktik or g["id"]
            controls(g.get("controls", []) or [], None, pk, (g["id"], g.get("title", "")))
            gruppen(g, pk, ebene + 1)

    gruppen(katalog)
    sitzung.query(KatalogInfo).delete()
    sitzung.add(KatalogInfo(titel=meta.get("title", ""), version=meta.get("version", ""),
                            oscal_version=meta.get("oscal-version", ""), quelle=quelle,
                            datei=datei, importiert_am=datetime.now(), anzahl=zaehler["n"]))
    return zaehler["n"]


def text_mit_parametern(anf: Anforderung, werte: dict, parameter: dict, html=False):
    """Ersetzt die Platzhalter im Anforderungstext durch Werte oder Bezeichnungen."""
    from markupsafe import escape

    def ersetze(m):
        pid = m.group(1)
        wert = werte.get(pid)
        p = parameter.get(pid)
        if wert:
            text, klasse = wert, "param gesetzt"
        elif p and p.vorgabe:
            text, klasse = p.vorgabe, "param gesetzt"
        else:
            text, klasse = (p.bezeichnung if p else pid), "param offen"
        if html:
            return f'<span class="{klasse}" title="{escape(pid)}">{escape(text)}</span>'
        return text if wert or (p and p.vorgabe) else f"[{text}]"

    roh = anf.text_roh or ""
    if html:
        teile = PARAM_MUSTER.split(roh)
        aus = []
        for i, t in enumerate(teile):
            aus.append(str(escape(t)) if i % 2 == 0 else ersetze(re.match(r"(.*)", t)))
        return "".join(aus)
    return PARAM_MUSTER.sub(ersetze, roh)
