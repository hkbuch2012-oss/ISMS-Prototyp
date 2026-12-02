# SPDX-FileCopyrightText: 2026 Heiko B.
# Alle Rechte vorbehalten. Siehe LICENSE.
"""Export des Maßnahmenplans und des Anforderungspakets als Excel-Arbeitsmappe."""
import io
from datetime import date

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from ..katalog import text_mit_parametern
from ..modelle import Parameter, Praktik

KOPF = PatternFill("solid", fgColor="1F4E8C")
FARBE = {"erfüllt": "E3F4EA", "nicht erfüllt": "FDE8E7", "nicht anwendbar": "EEF0F3", "offen": "FFF2DC"}


def _blatt(wb, titel, kopf, zeilen, breiten, erstes=False):
    ws = wb.active if erstes else wb.create_sheet()
    ws.title = titel
    ws.append(kopf)
    for z in zeilen:
        ws.append(z)
    for i, b in enumerate(breiten, start=1):
        ws.column_dimensions[get_column_letter(i)].width = b
    for zelle in ws[1]:
        zelle.font = Font(bold=True, color="FFFFFF")
        zelle.fill = KOPF
    for zeile in ws.iter_rows(min_row=2):
        for zelle in zeile:
            zelle.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    if zeilen:
        ref = f"A1:{get_column_letter(len(kopf))}{len(zeilen) + 1}"
        tab = Table(displayName="T_" + "".join(c for c in titel if c.isalnum()), ref=ref)
        tab.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showRowStripes=True)
        ws.add_table(tab)
    return ws


def erzeuge_excel(sitzung, v):
    wb = Workbook()
    werte = {pw.parameter_id: pw.wert for pw in v.parameterwerte if pw.wert}
    params = {p.id: p for p in sitzung.query(Parameter)}
    praktik_titel = {p.kuerzel: p.titel for p in sitzung.query(Praktik)}
    bew = sorted((b for b in v.bewertungen if b.anforderung),
                 key=lambda b: b.anforderung.reihenfolge)
    paket = [b for b in bew if b.im_paket]

    # 1 Maßnahmenplan
    massn = sorted(v.massnahmen, key=lambda m: (m.status in ("umgesetzt", "verworfen"), m.frist or date.max))
    _blatt(wb, "Maßnahmenplan",
           ["Nr.", "Maßnahme", "Beschreibung", "Priorität", "Status", "Frist", "Überfällig",
            "Zuständig (fachlich)", "Zuständig (operativ)", "Umgesetzt am", "Nachweis",
            "Anforderungen", "Geändert am", "Geändert von"],
           [[i, m.titel, m.beschreibung or "", m.prioritaet, m.status, m.frist,
             "ja" if m.ueberfaellig else "", m.zustaendig or "", m.zustaendig_operativ or "",
             m.umgesetzt_am, m.nachweis or "",
             ", ".join(b.anforderung_id for b in m.bewertungen),
             m.geaendert_am, m.geaendert_von or ""] for i, m in enumerate(massn, 1)],
           [5, 40, 50, 10, 13, 12, 10, 22, 22, 12, 30, 30, 16, 16], erstes=True)

    # 2 Handlungsbedarf
    offen = [b for b in paket if b.status in ("offen", "nicht erfüllt")]
    ws = _blatt(wb, "Handlungsbedarf",
                ["ID", "Titel", "Praktik", "Modalverb", "Status", "Nichterfüllung", "Zuständig",
                 "Begründung", "Maßnahmen", "Frist (früheste)"],
                [[b.anforderung_id, b.anforderung.titel, b.anforderung.praktik, b.anforderung.modalverb,
                  b.status, b.nichterfuellung or "", b.zustaendig or "", b.begruendung or "",
                  "; ".join(m.titel for m in b.massnahmen),
                  min((m.frist for m in b.massnahmen if m.frist), default=None)] for b in offen],
                [12, 45, 8, 10, 14, 14, 20, 50, 40, 14])

    # 3 Anforderungspaket
    ws = _blatt(wb, "Anforderungspaket",
                ["ID", "Titel", "Praktik", "Themenbereich", "Modalverb", "Niveau", "Aufwand",
                 "Anforderungstext", "Status", "Nichterfüllung", "Begründung / Umsetzung", "Nachweis",
                 "Zuständig", "Geprüft am", "Geprüft von", "Maßnahmen", "Zielobjektkategorien"],
                [[b.anforderung_id, b.anforderung.titel,
                  f"{b.anforderung.praktik} {praktik_titel.get(b.anforderung.praktik, '')}",
                  f"{b.anforderung.themenbereich} {b.anforderung.themenbereich_titel}",
                  b.anforderung.modalverb, b.anforderung.niveau, b.anforderung.aufwand,
                  text_mit_parametern(b.anforderung, werte, params), b.status, b.nichterfuellung or "",
                  b.begruendung or "", b.nachweis or "", b.zustaendig or "", b.geprueft_am,
                  b.geprueft_von or "", "; ".join(m.titel for m in b.massnahmen),
                  b.anforderung.zielobjektkategorien or ""] for b in paket],
                [12, 40, 22, 25, 10, 11, 8, 70, 14, 13, 50, 30, 20, 12, 16, 30, 30])
    for zeile in ws.iter_rows(min_row=2):
        farbe = FARBE.get(zeile[8].value)
        if farbe:
            zeile[8].fill = PatternFill("solid", fgColor=farbe)

    # 4 Assets
    _blatt(wb, "Assets", ["Asset", "Beschreibung", "Anzahl", "Verantwortlich", "Zielobjektkategorien"],
           [[a.name, a.beschreibung or "", a.anzahl or "", a.verantwortlich or "", a.zielobjektkategorien or ""]
            for a in v.assets], [35, 50, 8, 22, 60])

    # 5 Parameter
    im_paket = {b.anforderung_id for b in paket}
    _blatt(wb, "Parameter", ["Parameter-ID", "Anforderung", "Bezeichnung", "Vorgabe Katalog", "Festgelegter Wert"],
           [[p.id, p.anforderung_id, p.bezeichnung, p.vorgabe or "", werte.get(p.id, "")]
            for p in sorted(params.values(), key=lambda p: p.id) if p.anforderung_id in im_paket],
           [20, 14, 50, 25, 50])

    # 6 Auswahlprotokoll
    _blatt(wb, "Auswahlprotokoll", ["ID", "Titel", "Praktik", "Niveau", "Modalverb", "Zielobjektkategorien",
                                     "Im Paket", "Begründung"],
           [[b.anforderung_id, b.anforderung.titel, b.anforderung.praktik, b.anforderung.niveau,
             b.anforderung.modalverb, b.anforderung.zielobjektkategorien or "",
             "ja" if b.im_paket else "nein", b.auswahl_grund or ""] for b in bew],
           [12, 45, 8, 11, 10, 40, 9, 50])

    for ws in wb.worksheets:
        for zeile in ws.iter_rows(min_row=2):
            for zelle in zeile:
                if isinstance(zelle.value, date):
                    zelle.number_format = "DD.MM.YYYY"
    puffer = io.BytesIO()
    wb.save(puffer)
    return puffer.getvalue()
