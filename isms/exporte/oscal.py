# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""OSCAL-Export (1.1.3): Profil und SSP. GS++-spezifische Angaben als props im Namensraum ISMS_OSCAL_NS."""
import io
import json
import os
import uuid
import zipfile
from datetime import datetime, timezone

from flask import current_app

from ..modelle import Zielobjektkategorie

OSCAL_VERSION = "1.1.3"
KATALOG_URL = ("https://raw.githubusercontent.com/BSI-Bund/Stand-der-Technik-Bibliothek/main/"
               "control_layer/Grundschutz%2B%2B/Grundschutz%2B%2B-resolved_catalog.json")
KATALOG_DATEI = "Grundschutz++-resolved_catalog.json"

STATUS_OSCAL = {"erfüllt": "implemented", "nicht anwendbar": "not-applicable"}
TYP_KOMPONENTE = {"IT-Systeme": "hardware", "Anwendungen": "software", "Netze": "interconnection",
                  "Standorte": "physical", "Einkäufe": "service"}


def _ns():
    return os.environ.get("ISMS_OSCAL_NS", "https://example.org/ns/isms-prototyp-gspp")


def _uuid(*teile):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, _ns() + "/" + "/".join(str(t) for t in teile)))


def _jetzt():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _metadaten(v, titel, art, benutzer):
    org = _uuid(v.id, "organisation")
    return {
        "title": titel,
        "last-modified": _jetzt(),
        "version": datetime.now().strftime("%Y-%m-%d.%H%M"),
        "oscal-version": OSCAL_VERSION,
        "roles": [{"id": "creator", "title": "Erstellung"}],
        "parties": [{"uuid": org, "type": "organization", "name": v.institution or v.name}],
        "responsible-parties": [{"role-id": "creator", "party-uuids": [org]}],
        "remarks": f"{art}. Erstellt mit dem ISMS-Prototyp Grundschutz++ durch {benutzer}.",
    }


def erzeuge_profil(v, benutzer):
    paket = sorted((b for b in v.bewertungen if b.im_paket and b.anforderung),
                   key=lambda b: b.anforderung.reihenfolge)
    zok = sorted({z for a in v.assets for z in a.zok_liste()})
    res = _uuid(v.id, "katalog")
    meta = _metadaten(v, f"Anforderungspaket {v.name}", "Anforderungspaket nach BSI-Standard 300-1, Kap. 3.4",
                      benutzer)
    meta["props"] = ([{"name": "sicherheitsniveau", "ns": _ns(), "value": v.sicherheitsniveau}] +
                     [{"name": "zielobjektkategorie", "ns": _ns(), "value": z} for z in zok])
    werte = [pw for pw in v.parameterwerte if pw.wert]
    profil = {
        "uuid": _uuid(v.id, "profil"),
        "metadata": meta,
        "imports": [{"href": "#" + res,
                     "include-controls": [{"with-ids": [b.anforderung_id for b in paket],
                                           "with-child-controls": "no"}]}],
        "merge": {"as-is": True},
    }
    if werte:
        profil["modify"] = {"set-parameters": [{"param-id": pw.parameter_id, "values": [pw.wert]}
                                               for pw in sorted(werte, key=lambda p: p.parameter_id)]}
    profil["back-matter"] = {"resources": [{
        "uuid": res,
        "title": "Anwenderkatalog Grundschutz++ (BSI Stand-der-Technik-Bibliothek)",
        "rlinks": [{"href": KATALOG_DATEI, "media-type": "application/oscal.catalog+json"},
                   {"href": KATALOG_URL, "media-type": "application/oscal.catalog+json"}],
    }]}
    return {"profile": profil}


def erzeuge_ssp(sitzung, v, benutzer):
    ns = _ns()
    typ_von = {z.name: z.typ for z in sitzung.query(Zielobjektkategorie)}
    this_system = _uuid(v.id, "this-system")

    komponenten = [{
        "uuid": this_system, "type": "this-system", "title": v.name,
        "description": v.beschreibung or v.name, "status": {"state": "operational"},
    }]
    nutzende, informationen = [], []
    for a in v.assets:
        typen = {typ_von.get(z, "") for z in a.zok_liste()}
        props = [{"name": "zielobjektkategorie", "ns": ns, "value": z} for z in a.zok_liste()]
        if a.anzahl:
            props.append({"name": "anzahl", "ns": ns, "value": str(a.anzahl)})
        if a.verantwortlich:
            props.append({"name": "verantwortlich", "ns": ns, "value": a.verantwortlich})
        if typen and typen <= {"Nutzende"}:
            nutzende.append({"uuid": _uuid(v.id, "asset", a.id), "title": a.name,
                             "description": a.beschreibung or a.name, **({"props": props} if props else {})})
            continue
        if typen and typen <= {"Informationen"}:
            informationen.append({"uuid": _uuid(v.id, "asset", a.id), "title": a.name,
                                  "description": a.beschreibung or a.name})
            continue
        typ = next((TYP_KOMPONENTE[t] for t in TYP_KOMPONENTE if t in typen), "service")
        k = {"uuid": _uuid(v.id, "asset", a.id), "type": typ, "title": a.name,
             "description": a.beschreibung or a.name, "status": {"state": "operational"}}
        if props:
            k["props"] = props
        komponenten.append(k)
    if not nutzende:
        nutzende = [{"uuid": _uuid(v.id, "nutzende"), "title": "Nutzende des Informationsverbunds"}]
    if not informationen:
        informationen = [{"uuid": _uuid(v.id, "informationen"), "title": "Informationen des Informationsverbunds",
                          "description": "Im Prototyp nicht näher erfasst."}]

    ressourcen, mass_uuid = [], {}
    for m in v.massnahmen:
        mass_uuid[m.id] = _uuid(v.id, "massnahme", m.id)
        props = [{"name": "massnahmen-status", "ns": ns, "value": m.status},
                 {"name": "prioritaet", "ns": ns, "value": m.prioritaet or "mittel"}]
        for name, wert in (("frist", m.frist), ("umgesetzt-am", m.umgesetzt_am)):
            if wert:
                props.append({"name": name, "ns": ns, "value": wert.isoformat()})
        for name, wert in (("zustaendig", m.zustaendig), ("zustaendig-operativ", m.zustaendig_operativ),
                           ("nachweis", m.nachweis)):
            if wert:
                props.append({"name": name, "ns": ns, "value": wert})
        r = {"uuid": mass_uuid[m.id], "title": "Maßnahme: " + m.titel, "props": props}
        if m.beschreibung:
            r["description"] = m.beschreibung
        ressourcen.append(r)

    umsetzungen = []
    for b in sorted((b for b in v.bewertungen if b.im_paket and b.anforderung),
                    key=lambda b: b.anforderung.reihenfolge):
        props = [{"name": "umsetzungsstatus", "ns": ns, "value": b.status}]
        for name, wert in (("nichterfuellung", b.nichterfuellung), ("zustaendig", b.zustaendig),
                           ("geprueft-von", b.geprueft_von)):
            if wert:
                props.append({"name": name, "ns": ns, "value": wert})
        if b.geprueft_am:
            props.append({"name": "geprueft-am", "ns": ns, "value": b.geprueft_am.isoformat()})
        if b.manuell_aufgenommen:
            props.append({"name": "manuell-ergaenzt", "ns": ns, "value": "ja"})
        bc = {"component-uuid": this_system, "uuid": _uuid(v.id, "bc", b.anforderung_id),
              "description": b.begruendung or ("Noch nicht bewertet." if b.status == "offen" else b.status)}
        if b.status in STATUS_OSCAL:
            bc["implementation-status"] = {"state": STATUS_OSCAL[b.status]}
        elif b.status == "nicht erfüllt" and b.nichterfuellung == "temporär":
            bc["implementation-status"] = {"state": "planned"}
        ir = {"uuid": _uuid(v.id, "ir", b.anforderung_id), "control-id": b.anforderung_id,
              "props": props, "by-components": [bc]}
        if b.massnahmen:
            ir["links"] = [{"href": "#" + mass_uuid[m.id], "rel": "related", "text": m.titel}
                           for m in b.massnahmen if m.id in mass_uuid]
        if b.nachweis:
            ir["remarks"] = "Nachweis: " + b.nachweis
        umsetzungen.append(ir)

    ssp = {
        "uuid": _uuid(v.id, "ssp"),
        "metadata": _metadaten(v, f"Umsetzungsdokumentation {v.name}",
                               "System Security Plan mit Umsetzungsstatus nach BSI-Standard 300-1, Kap. 4",
                               benutzer),
        "import-profile": {"href": "anforderungspaket-profile.json"},
        "system-characteristics": {
            "system-ids": [{"identifier-type": "https://ietf.org/rfc/rfc4122", "id": _uuid(v.id, "system")}],
            "system-name": v.name,
            "description": v.beschreibung or v.name,
            "security-sensitivity-level": v.sicherheitsniveau,
            "system-information": {"information-types": [
                {"uuid": i["uuid"], "title": i["title"], "description": i["description"]} for i in informationen]},
            "status": {"state": "operational"},
            "authorization-boundary": {"description": v.beschreibung or
                                       "Geltungsbereich gemäß Festlegung des Informationsverbunds."},
        },
        "system-implementation": {"users": nutzende, "components": komponenten},
        "control-implementation": {
            "description": "Umsetzungsstatus der Anforderungen des Anforderungspakets.",
            "implemented-requirements": umsetzungen,
        },
    }
    werte = [pw for pw in v.parameterwerte if pw.wert]
    if werte:
        ssp["control-implementation"]["set-parameters"] = [
            {"param-id": pw.parameter_id, "values": [pw.wert]} for pw in sorted(werte, key=lambda p: p.parameter_id)]
    if ressourcen:
        ssp["back-matter"] = {"resources": ressourcen}
    return {"system-security-plan": ssp}


LIESMICH = """OSCAL-Export des ISMS-Prototyps Grundschutz++
=============================================

Inhalt
- anforderungspaket-profile.json: Das Anforderungspaket als OSCAL-Profil. Es
  wählt die Anforderungen aus dem Anwenderkatalog aus und setzt die festgelegten
  Parameter.
- umsetzung-ssp.json: Die Umsetzungsdokumentation als OSCAL System Security
  Plan (SSP). Je Anforderung sind Umsetzungsstatus, Begründung, Zuständigkeit
  und verknüpfte Maßnahmen enthalten. Die Maßnahmen stehen im Abschnitt
  back-matter.
- Grundschutz++-resolved_catalog.json: Der zugrunde liegende Anwenderkatalog
  (BSI Stand-der-Technik-Bibliothek, Lizenz CC BY-SA 4.0).

Abbildung des Umsetzungsstatus
- erfüllt -> implementation-status "implemented"
- nicht anwendbar -> "not-applicable"
- nicht erfüllt (temporär) -> "planned"
- nicht erfüllt (dauerhaft) und offen -> kein OSCAL-Status, nur prop umsetzungsstatus
Der GS++-Status steht immer zusätzlich als prop "umsetzungsstatus" im
Namensraum {ns}.

Prüfen und Auflösen, zum Beispiel mit der OSCAL CLI:
  oscal-cli validate anforderungspaket-profile.json
  oscal-cli resolve-profile --to=json anforderungspaket-profile.json paket-resolved.json
  oscal-cli validate umsetzung-ssp.json
"""


def erzeuge_oscal_zip(sitzung, v, benutzer):
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("anforderungspaket-profile.json",
                   json.dumps(erzeuge_profil(v, benutzer), ensure_ascii=False, indent=2))
        z.writestr("umsetzung-ssp.json",
                   json.dumps(erzeuge_ssp(sitzung, v, benutzer), ensure_ascii=False, indent=2))
        katalog = current_app.config["KATALOGORDNER"] / KATALOG_DATEI
        if katalog.exists():
            z.write(katalog, KATALOG_DATEI)
        z.writestr("LIESMICH.txt", LIESMICH.replace("{ns}", _ns()))
    return puffer.getvalue()
