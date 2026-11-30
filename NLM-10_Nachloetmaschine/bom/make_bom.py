#!/usr/bin/env python3
"""
NLM-10 - Stueckliste (BOM) erzeugen: Kaufteile mit Lieferant, Link, Preis + Eigenfertigungsteile aus dem CAD.

  /home/user/venvs/cad/bin/python bom/make_bom.py

Quellen:
  - CAD-Registry (cad/src/nlm10/machine.py): Stueckzahlen der modellierten Kaufteile (Feld 'bom') und aller
    Eigenfertigungsteile (NLM-xxx).
  - bom/research/bom_research.json: recherchierte Produkte/Links/Preise (Stand 2026-11-30).
  - Tabelle LINES unten: kuratierte Endauswahl, Mengen, Korrekturen.
Ausgabe: bom/NLM-10_Stueckliste.xlsx, bom/NLM-10_Stueckliste_Kaufteile.csv, bom/NLM-10_Stueckliste_Eigenfertigung.csv,
         bom/Zusammenfassung.md
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "cad", "src"))
from nlm10 import machine as M  # noqa: E402

RES = {r["id"]: r for r in json.load(open(os.path.join(HERE, "research", "bom_research.json")))}

SUPPLIER = {"A": "Ooznest (UK) – V-Slot/Bewegung", "B": "RS Components DE", "C": "Gemmel Metalle",
            "S": "Sonstige (Amazon/Fachhandel/Werkstatt)"}

# ------------------------------------------------------------------------------------------------
# Kuratierte Endauswahl. Felder: id, Benennung, Menge (Zahl oder 'cad:<bomid>'), Einheit, Gruppe(A/B/C/S),
#   optional (bool), override (dict mit product/article/url/unit/order_qty/total/note/status)
# Preise netto in EUR. status: 'Seite' (auf Produktseite/Suchtreffer gelesen) | 'Schaetzung'
# ------------------------------------------------------------------------------------------------
LINES = [
    # ---------------- Rahmen / Bewegung (A)
    ("F01", "V-Slot 20x40 L=2000, beide Enden M5 (Laufschienen)", 2, "Stk", "A", False, {}),
    ("F29", "V-Slot 20x40 L=2000, beide Enden M5 (Kettenauflage)", 1, "Stk", "A", False, {}),
    ("F02", "V-Slot 20x40 L=256 (Rahmen-Quertraeger)", 5, "Stk", "A", False, {}),
    ("F03", "V-Slot 20x40 L=300, beide Enden M5 (Portal-Quertraeger)", 2, "Stk", "A", False, {}),
    ("F04", "Solid V-Wheel POM inkl. 2x 625-2RS (+ Motion Set)", "cad:F04", "Stk", "A", False, {}),
    ("F05", "Exzenter-Distanzhuelse 6 mm", 4, "Stk", "A", False, {}),
    ("F06", "Alu-Distanzhuelse 5x10x6", 4, "Stk", "A", False, {}),
    ("F07", "Passscheibe 5x10x1 (Rollen + Niederhalterlager)", 20, "Stk", "A", False,
     {"order_qty": 20, "total": 6.8}),
    ("F08", "Eckwinkel 20er Nut inkl. Schrauben/Nutensteine", 20, "Stk", "A", False, {}),
    ("F09", "Nutenstein M5 Drop-In fuer 20er V-Slot", 100, "Stk", "A", False, {}),
    ("F11", "Schrittmotor NEMA17 1,68 A 0,54 Nm", 1, "Stk", "A", False, {}),
    ("F12", "GT2 Zahnscheibe 20Z fuer 9/10-mm-Riemen, Bohrung 5", 1, "Stk", "A", False, {}),
    ("F13", "GT2 Umlenkrolle glatt 20Z 10 mm, Bohrung 5", 1, "Stk", "A", False, {}),
    ("F14", "GT2 Zahnriemen 9 mm PU Stahlcord, offen, Zuschnitt 4,2 m", 1, "Stk", "A", False,
     {"note": "Konstruktion auf 9-mm-Riemen ausgelegt (Ooznest fuehrt kein 10-mm-Stahlcord)"}),
    ("F16", "Welle Ø8 h6 gehaertet, Zuschnitt 6x100 (auf 80 kuerzen) + 1x210 (auf 204)", 7, "Stk", "A", False, {}),
    ("F18", "Gelenkstellfuss M8x35, Teller Ø80", 6, "Stk", "A", False, {}),
    ("F19", "Energiekette 15x30, 1 m, mit Endstuecken", 1, "Stk", "A", False, {}),
    # ---------------- Normteile / Mechanik (B)
    ("F17", "Flanschgleitlager igus iglidur GFM-0812-16 (8x12x16)", 12, "Stk", "B", False,
     {"note": "statt Sinterbronze; iglidur G bis ca. +130 °C Dauer – fuer Hubeinheit unkritisch (< 80 °C)"}),
    ("F21", "Zugfeder Gewichtsausgleich (L0 ~50, Rate 0,2-0,4 N/mm)", 6, "Stk", "B", False,
     {"note": "3 Stueck + 3 Reserve; Kraft ueber Augenschraube einstellbar, ggf. 2 Federn parallel"}),
    ("F22", "Druckfeder-Sortiment (Ø6-7 x 16-20 mm fuer Niederhalter)", 1, "Satz", "B", False,
     {"product": "RS PRO Druckfedern-Sortiment (Auswahl Ø6–7 x 16–20 mm, 0,2–0,4 N/mm)", "article": "280-149",
      "url": "https://de.rs-online.com/web/p/druckfedern/0280149", "unit": 35.0, "order_qty": 1, "total": 35.0,
      "status": "Schaetzung", "note": "Pass-1-Feder (L 54 mm) passt nicht; Sortiment (Artikel lt. Recherche Pass 2 pruefen)"}),
    ("F20", "Mikroschalter mit Rollenhebel (Endschalter)", 2, "Stk", "B", False, {}),
    ("F24", "Rillenkugellager 625-2Z (Niederhalterrollen)", 15, "Stk", "B", False,
     {"note": "10 + 5 Reserve; wenn erhaeltlich Hochtemperaturfett"}),
    ("F25", "Passschulterschraube ISO 7379 Ø6x20 M5 (Pendelachsen)", 3, "Stk", "B", False, {}),
    ("F28", "Gewindestifte M4x6 DIN 913 (Wellenklemmung) / M3 Sortiment", 1, "Pack", "B", False, {}),
    ("F30", "Kugellager 623-2Z (Hubhebel)", 3, "Stk", "B", False, {}),
    ("F31", "Flachtopfmagnet NdFeB Ø16x4,5 mit Innengewinde M4", 2, "Stk", "B", False, {}),
    ("F32", "Abstandsbolzen M4 innen/innen Edelstahl (Hitzeschild)", 2, "Stk", "B", False, {}),
    ("F34", "Zellstoffschwamm (Dochtkappe)", 1, "Stk", "B", False, {}),
    ("F37", "Einschmelzmutter Messing M5 (Tankdeckel)", 1, "Pack", "B", False, {}),
    ("F38", "Silikon-Rundschnur Ø2 mm (Tankdichtung)", 1, "Rolle", "B", False, {}),
    ("F10", "Schraubensortiment Linsenkopf ISO 7380 A2 M3-M6 + Muttern/Scheiben", 1, "Satz", "B", False, {}),
    ("N01", "Senkschraube DIN 7991 M5x16 A2 (Bettplatte)", 15, "Stk", "B", False,
     {"product": "RS PRO Senkschraube Innensechskant M5x16 A2 (Pack)", "article": "-", "url":
      "https://de.rs-online.com/web/c/schrauben-befestigungselemente/schrauben/senkschrauben/", "unit": 0.25,
      "order_qty": 25, "total": 6.25, "status": "Schaetzung"}),
    ("N02", "Zylinderschraube M5x35 + Sicherungsmutter (Rollenachsen)", 8, "Stk", "B", False,
     {"product": "ISO 4762 M5x35 A2 + DIN 985 M5", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 0.4, "order_qty": 10, "total": 4.0, "status": "Schaetzung"}),
    ("N03", "Zylinderschraube M3x8/M3x12 + Muttern (Motor, Servos, Hebel)", 1, "Satz", "B", False,
     {"product": "ISO 4762 M3 A2 Sortiment", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 12.0, "order_qty": 1, "total": 12.0, "status": "Schaetzung"}),
    ("N04", "Augenschraube/Ringoese M4 (Federaufhaengung Schlitten)", 3, "Stk", "B", False,
     {"product": "Ringschraube/Oesenschraube M4 A2", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 1.5, "order_qty": 3, "total": 4.5, "status": "Schaetzung"}),
    ("F23", "Augenschraube M5 DIN 444 (Federvorspannung) + Raendelmutter M5", 3, "Stk", "S", False, {}),
    # ---------------- Waerme / Loeten (B)
    ("H01", "Heizpatrone Ø12,5x200 230 V 800 W, Litze 250 mm", 2, "Stk", "B", False,
     {"note": "1 + 1 Reserve. Bohrung in der Walze auf Istmass reiben"}),
    ("H02", "Mantelthermoelement Typ K Ø3, biegbar, mit Stecker", 2, "Stk", "B", False, {"note": "1 + 1 Reserve"}),
    ("H03", "Miniatur-Thermoelementkupplung Typ K", 1, "Stk", "B", False, {}),
    ("H13", "Ausgleichsleitung Typ K, 5 m", 1, "Stk", "B", False,
     {"product": "RS PRO Thermoelement-Ausgleichsleitung Typ K", "url": "https://de.rs-online.com/web/c/automation-steuerung/temperaturregelung/thermoelement-kabel/",
      "unit": 15.0, "order_qty": 1, "total": 15.0, "status": "Schaetzung"}),
    ("H04", "PID-Regler Omron E5CC-QX2ABM-000 (SSR-Ausgang, 2 Alarme)", 1, "Stk", "B", False, {}),
    ("H05", "Halbleiterrelais 25 A Nulldurchgang 3-32 V DC", 1, "Stk", "B", False, {}),
    ("H05b", "Kuehlkoerper SSR fuer Hutschiene", 1, "Stk", "B", False, {}),
    ("H06", "Keramik-Klemmblock 3-polig (Klemmenkasten Portal)", 1, "Stk", "B", False, {}),
    ("H07", "Silikon-Einzelader 1 mm², je 5 m br/bl/gnge", 3, "Rolle", "B", False, {}),
    ("H08", "Messingwolle (Reinigungswanne)", 2, "Stk", "B", False, {}),
    ("H09", "Loetspitzen-Aktivator (Tip-Tinner)", 1, "Dose", "B", False, {}),
    ("H12", "Edelstahlblech 0,5 mm 500x300 (Hitzeschild)", 1, "Pack", "B", False, {}),
    ("H10", "PTFE-Glasgewebe selbstklebend 0,13-0,25 mm, Breite 250-300, 1,6 m", 1, "Stk", "S", False,
     {"note": "Angebot einholen (Fachhandel); alternativ mehrere Bahnen 100 mm stossen"}),
    ("H14", "Filzplatte 5 mm Polyester/Wolle (Dochte) + Polyesterwatte", 1, "Satz", "B", False,
     {"product": "RS PRO Filzplatte (5 mm waehlen) + Polyesterwatte (Bastelbedarf)", "article": "733-6775 (3 mm, Variante 5 mm suchen)",
      "url": "https://de.rs-online.com/web/p/filzplatten/7336775", "unit": 45.0, "order_qty": 1, "total": 45.0,
      "status": "Schaetzung"}),
    ("M07", "FR4-Platte 4 mm (Isolierkloetze)", 1, "Stk", "B", False, {}),
    # ---------------- Elektrik (B)
    ("E01", "Netzteil 24 V 150 W Hutschiene (Mean Well HDR-150-24)", 1, "Stk", "B", False, {}),
    ("E02", "DC/DC 24->5 V 10 A (Mean Well DDR-60G-5)", 1, "Stk", "B", False, {}),
    ("E04", "Schrittmotortreiber TMC2209 Breakout", 1, "Stk", "B", False, {}),
    ("E05", "OLED 128x64 I2C SSD1306", 1, "Stk", "B", False, {}),
    ("E06", "Drehgeber mit Taster + Knopf", 1, "Satz", "B", False, {}),
    ("E07", "Hauptschalter (Lasttrennschalter) abschliessbar", 1, "Stk", "B", False, {}),
    ("E08", "FI/LS-Schalter 1P+N C10 30 mA", 1, "Stk", "B", False,
     {"note": "Bei Option Heissluft (3x700 W) C16 waehlen"}),
    ("E09", "NOT-HALT Pilztaster 22 mm, 2 Oeffner", 1, "Stk", "B", False, {}),
    ("E10", "Schuetz K1 24 V DC (Heizung) + Relais K2 (Antrieb)", 1, "Satz", "B", False, {}),
    ("E11", "Drucktaster 22 mm: START, STOP, 2x TIPP, HEIZUNG EIN/AUS", 1, "Satz", "B", False, {}),
    ("E12", "Schaltschrank Stahl 300x300x150 mit Montageplatte", 1, "Stk", "B", False, {}),
    ("E13", "Gehaeuse Bedienpult (≥ 260x120x75)", 1, "Stk", "B", False,
     {"note": "Recherchiert 200x120: fuer 8 Bedienelemente ≥ 260 mm Laenge waehlen"}),
    ("E14", "Reihenklemmen 2,5 mm² + Endplatten + Hutschiene", 1, "Satz", "B", False, {}),
    ("E15", "Kabelverschraubungen M16/M20", 1, "Satz", "B", False, {}),
    ("E16", "Netzkabel Schuko 3 m", 1, "Stk", "B", False, {"unit": 12.0, "total": 12.0, "status": "Schaetzung"}),
    ("E17", "Sicherungshalter + Feinsicherungen 6,3 A T / 2 A T / 1 A T", 1, "Satz", "B", False, {}),
    ("E18", "Leuchtmelder 24 V 'Heizung aktiv'", 1, "Stk", "B", False, {}),
    ("E19", "Steuerleitung LiYY 4x0,5 / LiYCY 7x0,25, je 10 m; Servoverlaengerungen 3x2 m", 1, "Satz", "B", False,
     {"unit": 45.0, "order_qty": 1, "total": 45.0, "status": "Schaetzung",
      "note": "RS liefert nur 100-m-Ringe; Meterware beim Elektrogrosshandel/Werkstattbestand"}),
    ("E20", "Alu-Druckgussgehaeuse Hammond 1590B (Klemmenkasten Portal)", 1, "Stk", "B", False, {}),
    ("E21", "Kantenschutzprofil 1 m (Kabeldurchbruch Portalplatte)", 1, "Stk", "S", False,
     {"product": "Kantenschutz/Keder fuer 6-8 mm Blech, 1 m", "url": "", "unit": 5.0, "order_qty": 1, "total": 5.0,
      "status": "Schaetzung", "note": "RS nur 20-m-Rolle (94 EUR) – Werkstattbestand/Baumarkt"}),
    ("E03", "ESP32-DevKitC-32E", 1, "Stk", "S", False, {}),
    ("F26", "Servo 20 kg*cm Metallgetriebe (DS3218)", 3, "Stk", "S", False, {}),
    ("F33", "Silikonstopfen Ø10 (Tank-Einfuelloeffnung)", 1, "Stk", "S", False, {}),
    ("M08", "Filament PC Blend 1 kg + PETG 1 kg", 2, "Spule", "S", False, {}),
    # ---------------- Halbzeug (C)
    ("M01", "Alu-Gussplatte 5083 plangefraest 8 mm, Zuschnitt 1700x250 (Bettplatte)", 1, "Stk", "C", False, {}),
    ("M02", "Alu-Gussplatte 5083 8 mm, Zuschnitt 600x500 (Portal-, Stirn-, HE-Platten)", 1, "Stk", "C", False, {}),
    ("M10", "Alu-Platte 6082 6 mm, ca. 300x200 (Wangen, Seitenplatten, Wippen)", 1, "Stk", "C", False, {}),
    ("M03", "Alu-Flachstange 30x25, 1 m (HE-Bloecke, Schlitten, Kopfleisten, Pendelboecke)", 1, "Stk", "C", False, {}),
    ("M04", "Alu-Flachstange 40x8, 1 m (Walzen-/Niederhaltertraeger)", 1, "Stk", "C", False, {}),
    ("M09", "Alu-Flachstange 12x10, 0,5 m (Federleiste)", 1, "Stk", "C", False, {}),
    ("M05", "Kupfer CW004A Ø35 x 250 + Stahl S235/C15 Ø35 x 250 (Loetwalze + Variante)", 1, "Satz", "C", False, {}),
    # ---------------- Optionen
    ("O01", "OPTION Vorwaermung Heissluft: Heissluftstation 700 W", 3, "Stk", "B", True, {}),
    ("O02", "OPTION Heizbett: Silikon-Heizmatte 380x230 250 W (Sonderanfertigung)", 4, "Stk", "S", True, {}),
    ("O05", "OPTION Heizbett: PID-Regler #2 + SSR #2 + Bimetall 130 °C + TC", 1, "Satz", "B", True,
     {"product": "wie H04/H05/H05b + Klixon 130 °C + TC Typ K Anlegefuehler", "url": "", "unit": 260.0,
      "order_qty": 1, "total": 260.0, "status": "Schaetzung"}),
    ("H11", "OPTION nachgiebige Bettauflage: Silikonschwamm 2 mm", 1, "Stk", "B", True, {}),
    ("O04", "OPTION Wendebretter: Alublech 3 mm 1500x250 (2x) + PE-Schaum", 2, "Stk", "C", True, {}),
]


def fnum(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ".").split()[0])
    except Exception:
        return None


def build_rows():
    R = M.build()
    cad_counts = {}
    for inst in R.insts:
        b = inst.pdef.bom
        if inst.pdef.kind == "kauf" and b and b != "-":
            cad_counts[b] = cad_counts.get(b, 0) + 1
    rows = []
    for pos, (rid, name, qty, unit, grp, opt, ov) in enumerate(LINES, start=1):
        if isinstance(qty, str) and qty.startswith("cad:"):
            qty = cad_counts.get(qty[4:], 0)
        r = RES.get(rid, {})
        unit_price = ov.get("unit", fnum(r.get("unit_price_eur")))
        order_qty = ov.get("order_qty", r.get("qty_to_order") or qty)
        total = ov.get("total", fnum(r.get("line_total_eur")))
        if total is None and unit_price is not None:
            total = unit_price * (order_qty if isinstance(order_qty, (int, float)) else qty)
        basis = str(r.get("price_basis") or "")
        status = ov.get("status") or ("Schaetzung" if ("Schaetzung" in basis or "Schätzung" in basis or
                                                       not r.get("verified", False)) else "Seite")
        if "brutto" in basis and "netto" not in basis and total is not None and "unit" not in ov:
            unit_price = unit_price / 1.19 if unit_price else unit_price
            total = total / 1.19
            status += " (aus brutto)"
        rows.append({
            "Pos": pos, "ID": rid, "Benennung": name, "Menge": qty, "Einheit": unit,
            "Lieferant": SUPPLIER[grp], "Gruppe": grp, "Option": "ja" if opt else "",
            "Produkt": ov.get("product", r.get("product_name", "")), "Artikel-Nr.": ov.get("article", r.get("article_no", "")),
            "Link": ov.get("url", r.get("url", "")) or "", "Packung": r.get("pack_size", ""),
            "Bestellmenge": order_qty, "Preis/Einheit netto EUR": round(unit_price, 2) if unit_price else None,
            "Summe netto EUR": round(total, 2) if total is not None else None, "Preisstatus": status,
            "Hinweis": ov.get("note", r.get("note", "")) or "",
        })
    own = []
    counts = R.counts()
    for pn, pd in sorted(R.parts.items()):
        if pd.kind in ("kauf",) or pn.startswith("S-"):
            continue
        own.append({"Teilenummer": pn, "Benennung": pd.name, "Art": {"fert": "CNC/Drehteil", "druck": "3D-Druck",
                    "blech": "Blechteil", "halbzeug": "Halbzeug"}.get(pd.kind, pd.kind), "Werkstoff": pd.material,
                    "Verfahren": pd.process, "Menge": counts.get(pn, 0),
                    "STEP": f"cad/step/teile/{pn}_*.step", "Zeichnung": f"cad/drawings/{pn}_*.pdf" if pd.drawing else "-",
                    "Hinweis": pd.notes})
    return rows, own


def write_outputs(rows, own):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    hdr_fill = PatternFill("solid", fgColor="1F4E78")
    hdr_font = Font(bold=True, color="FFFFFF")

    def sheet(ws, data, cols, widths):
        ws.append(cols)
        for c in range(1, len(cols) + 1):
            ws.cell(1, c).fill = hdr_fill
            ws.cell(1, c).font = hdr_font
            ws.cell(1, c).alignment = Alignment(wrap_text=True, vertical="top")
        for d in data:
            ws.append([d.get(c) for c in cols])
        for i, w in enumerate(widths, start=1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        if "Link" in cols:
            li = cols.index("Link") + 1
            for r in range(2, ws.max_row + 1):
                v = ws.cell(r, li).value
                if v and str(v).startswith("http"):
                    ws.cell(r, li).hyperlink = v
                    ws.cell(r, li).style = "Hyperlink"
        for r in ws.iter_rows(min_row=2):
            for c in r:
                c.alignment = Alignment(wrap_text=True, vertical="top")

    cols = ["Pos", "ID", "Benennung", "Menge", "Einheit", "Lieferant", "Option", "Produkt", "Artikel-Nr.", "Link",
            "Packung", "Bestellmenge", "Preis/Einheit netto EUR", "Summe netto EUR", "Preisstatus", "Hinweis"]
    widths = [5, 6, 42, 7, 7, 22, 7, 40, 18, 45, 14, 10, 12, 12, 14, 45]

    # Uebersicht
    ws = wb.active
    ws.title = "Uebersicht"
    ws.append(["NLM-10 Nachloetmaschine – Stueckliste (Stand 2026-11-30)"])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append(["Preise netto EUR; 'Schaetzung' = nicht auf Produktseite gelesen bzw. Konfigurator/Angebot. "
               "Ooznest: GBP->EUR 1,15, ohne Einfuhrumsatzsteuer/Versand. Preise vor Bestellung pruefen."])
    ws.append([])
    ws.append(["Lieferant", "Grundmaschine netto EUR", "davon Schaetzung EUR", "Optionen netto EUR", "Positionen"])
    for c in range(1, 6):
        ws.cell(4, c).font = Font(bold=True)
    tot_b = tot_o = 0.0
    for g, gname in SUPPLIER.items():
        base = sum(r["Summe netto EUR"] or 0 for r in rows if r["Gruppe"] == g and not r["Option"])
        est = sum(r["Summe netto EUR"] or 0 for r in rows if r["Gruppe"] == g and not r["Option"] and
                  r["Preisstatus"].startswith("Schaetzung"))
        opt = sum(r["Summe netto EUR"] or 0 for r in rows if r["Gruppe"] == g and r["Option"])
        n = sum(1 for r in rows if r["Gruppe"] == g)
        ws.append([gname, round(base, 2), round(est, 2), round(opt, 2), n])
        tot_b += base
        tot_o += opt
    ws.append(["Summe", round(tot_b, 2), "", round(tot_o, 2), len(rows)])
    ws.cell(ws.max_row, 1).font = Font(bold=True)
    ws.append([])
    ws.append(["Zusaetzlich: Einfuhrumsatzsteuer/Versand Ooznest, Versand RS/Gemmel, Zuschnittkosten, "
               "Flussmittel und Lot (Soltrac-Bestand), Werkstattverbrauch."])
    ws.column_dimensions["A"].width = 44
    for c in "BCDE":
        ws.column_dimensions[c].width = 22

    sheet(wb.create_sheet("Kaufteile gesamt"), rows, cols, widths)
    for g, gname in SUPPLIER.items():
        sheet(wb.create_sheet(f"Lieferant {g}"), [r for r in rows if r["Gruppe"] == g], cols, widths)
    ocols = ["Teilenummer", "Benennung", "Art", "Werkstoff", "Verfahren", "Menge", "STEP", "Zeichnung", "Hinweis"]
    sheet(wb.create_sheet("Eigenfertigung"), own, ocols, [11, 40, 14, 30, 30, 7, 30, 28, 70])
    out = os.path.join(HERE, "NLM-10_Stueckliste.xlsx")
    wb.save(out)

    with open(os.path.join(HERE, "NLM-10_Stueckliste_Kaufteile.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["Gruppe"], delimiter=";")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    with open(os.path.join(HERE, "NLM-10_Stueckliste_Eigenfertigung.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ocols, delimiter=";")
        w.writeheader()
        for r in own:
            w.writerow(r)

    # Zusammenfassung
    with open(os.path.join(HERE, "Zusammenfassung.md"), "w") as f:
        f.write("# NLM-10 – Stückliste: Zusammenfassung\n\n")
        f.write("Vollständige Liste mit Links: [`NLM-10_Stueckliste.xlsx`](NLM-10_Stueckliste.xlsx) "
                "(Blätter je Lieferant, Eigenfertigung). Erzeugt mit `bom/make_bom.py`.\n\n")
        f.write("| Lieferant | Grundmaschine netto € | davon geschätzt € | Optionen netto € | Positionen |\n|---|---|---|---|---|\n")
        for g, gname in SUPPLIER.items():
            base = sum(r["Summe netto EUR"] or 0 for r in rows if r["Gruppe"] == g and not r["Option"])
            est = sum(r["Summe netto EUR"] or 0 for r in rows if r["Gruppe"] == g and not r["Option"] and
                      r["Preisstatus"].startswith("Schaetzung"))
            opt = sum(r["Summe netto EUR"] or 0 for r in rows if r["Gruppe"] == g and r["Option"])
            n = sum(1 for r in rows if r["Gruppe"] == g)
            f.write(f"| {gname} | {base:,.0f} | {est:,.0f} | {opt:,.0f} | {n} |\n")
        f.write(f"| **Summe** | **{tot_b:,.0f}** | | **{tot_o:,.0f}** | {len(rows)} |\n\n")
        f.write("Nicht enthalten: Einfuhrumsatzsteuer und Versand Ooznest (UK), Versand/Zuschnitt RS und Gemmel, "
                "Flussmittel/Lot, Werkstattverbrauch, Arbeitszeit.\n\n")
        f.write(f"Eigenfertigungsteile: {len(own)} Positionen / {sum(o['Menge'] for o in own)} Stück "
                "(Zeichnungen: `cad/drawings/NLM-10_Fertigungszeichnungen.pdf`).\n")
    print("BOM ->", out, f"Grundmaschine {tot_b:.0f} EUR, Optionen {tot_o:.0f} EUR netto")


if __name__ == "__main__":
    rows, own = build_rows()
    write_outputs(rows, own)
