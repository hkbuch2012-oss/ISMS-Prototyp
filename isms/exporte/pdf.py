# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Statusbericht als PDF (für Leitung und Gremien)."""
import io
from datetime import date, datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from ..modelle import KatalogInfo, Praktik

BLAU = colors.HexColor("#1F4E8C")
STATUS = ["erfüllt", "nicht erfüllt", "nicht anwendbar", "offen"]


def _stile():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("Klein", parent=s["Normal"], fontSize=8.5, leading=10.5, alignment=TA_LEFT))
    s.add(ParagraphStyle("Text", parent=s["Normal"], fontSize=10, leading=14))
    s["Title"].textColor = BLAU
    s["Heading1"].textColor = BLAU
    s["Heading1"].fontSize = 15
    s["Heading2"].fontSize = 12
    return s


def _tabelle(daten, breiten, stile, kopf=True):
    zeilen = [[Paragraph(escape(str(z if z is not None else "")), stile["Klein"]) for z in r] for r in daten]
    t = Table(zeilen, colWidths=breiten, repeatRows=1 if kopf else 0)
    stil = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#C4CAD4")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F6F8")])]
    if kopf:
        stil += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6EEF9"))]
    t.setStyle(TableStyle(stil))
    return t


def _datum(d):
    return d.strftime("%d.%m.%Y") if d else ""


def erzeuge_pdf(sitzung, v, k, benutzer):
    stile = _stile()
    puffer = io.BytesIO()
    info = sitzung.query(KatalogInfo).first()

    def seitenrahmen(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(20 * mm, 12 * mm, f"Statusbericht Informationssicherheit · {v.name}")
        canvas.drawRightString(190 * mm, 12 * mm, f"Seite {doc.page}")
        canvas.drawString(20 * mm, 287 * mm, "Erstellt mit dem ISMS-Prototyp Grundschutz++ (Lernversion)")
        canvas.restoreState()

    doc = SimpleDocTemplate(puffer, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=20 * mm,
                            title=f"Statusbericht {v.name}", author=benutzer)
    e = []
    e.append(Paragraph("Statusbericht Informationssicherheit", stile["Title"]))
    e.append(Paragraph(escape(v.name), stile["Heading2"]))
    e.append(Paragraph(f"Stand: {datetime.now().strftime('%d.%m.%Y')} · erstellt von {escape(benutzer)}",
                       stile["Text"]))
    e.append(Spacer(1, 8))

    e.append(Paragraph("1 Geltungsbereich", stile["Heading1"]))
    e.append(_tabelle([
        ["Institution", v.institution or ""],
        ["Informationsverbund", v.name],
        ["Beschreibung", v.beschreibung or ""],
        ["Sicherheitsniveau", v.sicherheitsniveau],
        ["Grundlage", f"{info.titel if info else ''}, Version {info.version if info else ''}; "
                      "Vorgehen nach BSI-Standard 300-1"],
    ], [45 * mm, 125 * mm], stile, kopf=False))

    e.append(Paragraph("2 Zusammenfassung", stile["Heading1"]))
    st = k["status"]
    e.append(Paragraph(
        f"Das Anforderungspaket umfasst <b>{k['paket']}</b> Anforderungen "
        f"({k['modal']['MUSS']} MUSS, {k['modal']['SOLLTE']} SOLLTE, {k['modal']['KANN']} KANN). "
        f"Davon sind {k['bearbeitet']} bewertet ({k['quote']} %). "
        f"Erfüllt sind {st['erfüllt']}, nicht erfüllt {st['nicht erfüllt']}, nicht anwendbar "
        f"{st['nicht anwendbar']}. Noch nicht bewertet sind {st['offen']} Anforderungen. "
        f"Bezogen auf die anwendbaren Anforderungen beträgt der Erfüllungsgrad {k['erfuellt_quote']} %.",
        stile["Text"]))
    muss_offen = [b for b in v.bewertungen if b.im_paket and b.anforderung and b.anforderung.modalverb == "MUSS"
                  and b.status == "nicht erfüllt"]
    dauerhaft = [b for b in v.bewertungen if b.im_paket and b.nichterfuellung == "dauerhaft"]
    ueberf = [m for m in v.massnahmen if m.ueberfaellig]
    e.append(Spacer(1, 4))
    punkte = [f"{len(muss_offen)} nicht erfüllte MUSS-Anforderungen (Maßnahmen zwingend erforderlich)",
              f"{len(dauerhaft)} dauerhaft nicht erfüllte Anforderungen (Risikobetrachtung erforderlich)",
              f"{len(v.massnahmen)} Maßnahmen geplant, davon {len(ueberf)} überfällig"]
    for p in punkte:
        e.append(Paragraph("• " + p, stile["Text"]))

    e.append(Paragraph("3 Umsetzungsstand nach Praktiken", stile["Heading1"]))
    zeilen = [["Praktik", "Im Paket"] + STATUS + ["erfüllt in %"]]
    for p in sitzung.query(Praktik).order_by(Praktik.reihenfolge):
        c = k["nach_praktik"].get(p.kuerzel)
        if not c:
            continue
        n = sum(c.values())
        anwendbar = n - c["nicht anwendbar"]
        zeilen.append([f"{p.kuerzel} {p.titel}", n] + [c[s] for s in STATUS]
                      + [f"{round(100 * c['erfüllt'] / anwendbar) if anwendbar else 0} %"])
    e.append(_tabelle(zeilen, [52 * mm, 16 * mm, 17 * mm, 20 * mm, 22 * mm, 15 * mm, 22 * mm], stile))

    e.append(Paragraph("4 Assets", stile["Heading1"]))
    e.append(_tabelle([["Asset", "Anzahl", "Verantwortlich", "Zielobjektkategorien"]] +
                      [[a.name, a.anzahl or "", a.verantwortlich or "", a.zielobjektkategorien or ""]
                       for a in v.assets], [48 * mm, 15 * mm, 35 * mm, 72 * mm], stile))

    e.append(PageBreak())
    e.append(Paragraph("5 Maßnahmenplan", stile["Heading1"]))
    massn = sorted((m for m in v.massnahmen if m.status not in ("verworfen",)),
                   key=lambda m: (m.status == "umgesetzt", m.frist or date.max))
    if massn:
        e.append(_tabelle([["Maßnahme", "Prio.", "Status", "Frist", "Zuständig", "Anforderungen"]] +
                          [[m.titel + (" (überfällig)" if m.ueberfaellig else ""), m.prioritaet, m.status,
                            _datum(m.frist), m.zustaendig or "",
                            ", ".join(b.anforderung_id for b in m.bewertungen)] for m in massn],
                          [55 * mm, 13 * mm, 20 * mm, 18 * mm, 30 * mm, 34 * mm], stile))
    else:
        e.append(Paragraph("Es sind noch keine Maßnahmen erfasst.", stile["Text"]))

    e.append(Paragraph("6 Nicht erfüllte Anforderungen", stile["Heading1"]))
    nicht = sorted((b for b in v.bewertungen if b.im_paket and b.status == "nicht erfüllt" and b.anforderung),
                   key=lambda b: ({"MUSS": 0, "SOLLTE": 1}.get(b.anforderung.modalverb, 2), b.anforderung.reihenfolge))
    if nicht:
        e.append(_tabelle([["ID", "Titel", "Modalverb", "Art", "Begründung"]] +
                          [[b.anforderung_id, b.anforderung.titel, b.anforderung.modalverb,
                            b.nichterfuellung or "", b.begruendung or ""] for b in nicht],
                          [20 * mm, 50 * mm, 18 * mm, 18 * mm, 64 * mm], stile))
    else:
        e.append(Paragraph("Keine.", stile["Text"]))

    e.append(Spacer(1, 12))
    e.append(KeepTogether([
        Paragraph("Hinweis", stile["Heading2"]),
        Paragraph("Dieser Bericht wurde mit einem Prototyp erstellt, der dem Lernen und der Erprobung der "
                  "Grundschutz++-Methodik dient. Die Angaben beruhen auf den Eingaben im Werkzeug und sind "
                  "vor einer Weitergabe fachlich zu prüfen.", stile["Klein"])]))
    doc.build(e, onFirstPage=seitenrahmen, onLaterPages=seitenrahmen)
    return puffer.getvalue()
