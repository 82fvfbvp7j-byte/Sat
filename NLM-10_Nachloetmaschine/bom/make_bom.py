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
_RB = os.path.join(HERE, "research", "bom_research_revB.json")
if os.path.exists(_RB):
    RES.update({r["id"]: r for r in json.load(open(_RB))})

SUPPLIER = {"A": "Ooznest (UK) – V-Slot/Bewegung", "B": "RS Components DE", "C": "Gemmel Metalle",
            "S": "Sonstige (Amazon/Fachhandel/Werkstatt)"}
# Ausgabe-Konfiguration (wird von lite/bom/make_bom_lite.py ueberschrieben)
NAME = "NLM-10"
TITLE = "NLM-10 Nachloetmaschine"
GENERATOR = "bom/make_bom.py"
DRAW_PDF = "cad/drawings/NLM-10_Fertigungszeichnungen.pdf"
KIND_LABEL = {"fert": "CNC/Drehteil", "druck": "3D-Druck", "blech": "Blechteil", "halbzeug": "Halbzeug"}

# ------------------------------------------------------------------------------------------------
# Kuratierte Endauswahl. Felder: id, Benennung, Menge (Zahl oder 'cad:<bomid>'), Einheit, Gruppe(A/B/C/S),
#   optional (bool), override (dict mit product/article/url/unit/order_qty/total/note/status)
# Preise netto in EUR. status: 'Seite' (auf Produktseite/Suchtreffer gelesen) | 'Schaetzung'
# ------------------------------------------------------------------------------------------------
LINES = [
    # ---------------- Rahmen / Bewegung (A)
    ("F01", "V-Slot 20x40 L=2000, beide Enden M5 (Laufschienen)", 2, "Stk", "A", False, {}),
    ("F29", "V-Slot 20x40 L=2000, beide Enden M5 (Kettenauflage)", 1, "Stk", "A", False, {}),
    ("F02", "V-Slot 20x40 L=270 (Rahmen-Quertraeger)", 5, "Stk", "A", False,
     {"product": "20x40mm 20 Series T/V-Slot Cut To Size, 270 mm, ohne Gewinde"}),
    ("F03", "V-Slot 20x40 L=314, beide Enden M5 (Portal-Quertraeger)", 2, "Stk", "A", False, {}),
    ("F04", "Solid V-Wheel POM inkl. 2x 625-2RS (+ Motion Set)", "cad:F04", "Stk", "A", False, {}),
    ("F05", "Exzenter-Distanzhuelse 6 mm", 4, "Stk", "A", False, {}),
    ("F06", "Alu-Distanzhuelse 5x10x6", 4, "Stk", "A", False, {}),
    ("F07", "Passscheibe 5x10x1 (Rollen)", 10, "Stk", "A", False, {}),
    ("F08", "Eckwinkel 20er Nut inkl. Schrauben/Nutensteine", 20, "Stk", "A", False, {}),
    ("F09", "Nutenstein M5 Drop-In fuer 20er V-Slot", 100, "Stk", "A", False, {}),
    ("F11", "Schrittmotor NEMA17 1,68 A 0,54 Nm", 1, "Stk", "A", False, {}),
    ("F12", "GT2 Zahnscheibe 20Z fuer 9/10-mm-Riemen, Bohrung 5", 1, "Stk", "A", False, {}),
    ("F13", "GT2 Umlenkrolle glatt 20Z 10 mm, Bohrung 5", 1, "Stk", "A", False, {}),
    ("F14", "GT2 Zahnriemen 9 mm PU Stahlcord, offen, Zuschnitt 4,2 m", 1, "Stk", "A", False, {}),
    ("F18", "Gelenkstellfuss M8x35, Teller Ø80", 6, "Stk", "A", False, {}),
    ("F19", "Energiekette 15x30, 1,2 m, mit Endstuecken", 1, "Stk", "A", False,
     {"order_qty": 2, "total": 14.0, "status": "Schaetzung",
      "note": "Kette wird als 1-m-Stueck verkauft; 1,15 m noetig (R2-36) -> 2 Stueck, Glieder verbinden"}),
    # ---------------- Hubeinheit MGN12 (B)
    ("F42", "Profilschiene MGN12 (RS PRO 120 mm, auf 100 mm kuerzen)", 2, "Stk", "B", False,
     {"note": "Guenstige Alternative: MGN12H-Sets 100 mm aus dem 3D-Drucker-Handel (ca. 20 EUR/Satz)"}),
    ("F43", "Fuehrungswagen MGN12H", 2, "Stk", "B", False, {}),
    ("F25", "Zylinderstift ISO 8734 Ø6 m6 x 24 gehaertet (Pendelachse)", 4, "Stk", "B", False,
     {"unit": 0.6, "order_qty": 4, "total": 2.4, "status": "Schaetzung",
      "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/passstifte-sicherungsstifte/zylinderstifte/"}),
    ("F21", "Zugfeder RS PRO L 44,6 / AD 9 / 0,19 N/mm, 2 parallel je Loetmodul", 6, "Stk", "B", False,
     {"unit": 1.2, "order_qty": 6, "total": 7.2, "status": "Schaetzung",
      "note": "2 Federn parallel = 0,38 N/mm (10,5 N bei 28 mm) + Reserve; Flussmodul ohne Feder"}),
    ("F23", "Augenschraube M5 DIN 444 + Raendelmutter M5", 2, "Stk", "S", False, {}),
    ("F26", "Servo DS3218 20 kg*cm Metallgetriebe, 180-Grad-Version", 3, "Stk", "S", False,
     {"note": "2 + 1 Reserve. NICHT die 270-Grad-Version bestellen"}),
    ("E22", "Servoverlaengerung 300 mm (JR)", 1, "Satz", "S", False,
     {"unit": 6.0, "total": 6.0, "status": "Schaetzung"}),
    ("F30", "Kugellager 623-2Z (Hubhebel)", 3, "Stk", "B", False, {}),
    ("F40", "Abstandsbolzen M5x45 innen/innen (Haube)", 4, "Stk", "B", False,
     {"unit": 1.5, "total": 6.0, "status": "Schaetzung", "note": "ggf. L50 (RS 205-2995) und Scheiben"}),
    ("F39", "Abstandsbolzen M5x15 innen/innen (Tank)", 2, "Stk", "B", False,
     {"unit": 0.5, "order_qty": 2, "total": 1.0, "status": "Schaetzung", "note": "Einzelstueck/kleine Packung waehlen"}),
    ("F32", "Distanzhuelsen M4 Ø8: 2x 3 mm + 2x 5,5 mm (Hitzeschilde)", 1, "Satz", "B", False,
     {"unit": 4.0, "total": 4.0, "status": "Schaetzung"}),
    # ---------------- Normteile (B)
    ("F20", "Endschalter Omron SS-5GL2 (Rollenhebel)", 2, "Stk", "B", False,
     {"unit": 4.5, "total": 9.0, "status": "Schaetzung"}),
    ("N05", "Schraube M2x12 + Mutter (Endschalter)", 1, "Pack", "B", False, {"unit": 5.0, "total": 5.0, "status": "Schaetzung"}),
    ("F28", "Gewindestifte M3/M4 (Sortiment)", 1, "Pack", "B", False, {}),
    ("F31", "Flachtopfmagnet NdFeB Ø16x4,5 mit Innengewinde M4", 2, "Stk", "B", False, {}),
    ("F34", "Zellstoffschwamm (Dochtkappe)", 1, "Stk", "B", False, {}),
    ("F38", "Silikon-Rundschnur Ø2 mm (Tankdichtung)", 1, "Rolle", "B", False, {}),
    ("F10", "Schraubensortiment ISO 7380 A2 M3-M6 + Muttern/Scheiben", 1, "Satz", "B", False, {}),
    ("N01", "Senkschraube DIN 7991 M5x16 A2 (Bettplatte, Kettenauflage)", 15, "Stk", "B", False,
     {"product": "Senkschraube Innensechskant M5x16 A2", "url":
      "https://de.rs-online.com/web/c/schrauben-befestigungselemente/schrauben/senkschrauben/", "unit": 0.25,
      "order_qty": 25, "total": 6.25, "status": "Schaetzung"}),
    ("N02", "Zylinderschraube M5x35 + Sicherungsmutter (Rollenachsen)", 8, "Stk", "B", False,
     {"product": "ISO 4762 M5x35 A2 + DIN 985 M5", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 0.4, "order_qty": 10, "total": 4.0, "status": "Schaetzung"}),
    ("N03", "Zylinderschraube M3x8/M3x10 + Muttern (Motor, Schiene, Wagen, Hebel)", 1, "Satz", "B", False,
     {"product": "ISO 4762 M3 A2 Sortiment", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 12.0, "order_qty": 1, "total": 12.0, "status": "Schaetzung"}),
    ("N04", "Ringoese M4 + Gewindestifte M5x16 (Federoese, Bett-Stellschrauben)", 1, "Satz", "B", False,
     {"product": "Ringschraube M4 A2 + DIN 916 M5x16", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 6.0, "order_qty": 1, "total": 6.0, "status": "Schaetzung"}),
    ("F44", "Helicoil-Satz M4 (Edelstahl-Gewindeeinsaetze + Werkzeug)", 1, "Satz", "S", False, {}),
    # ---------------- Waerme / Loeten (B)
    ("H01", "Heizpatrone Ø12,5x200 230 V 800 W, Litze 250 mm", 2, "Stk", "B", False,
     {"note": "1 + 1 Reserve. Unbeheizte Endzone <= 8 mm pruefen. Bohrung auf Istmass reiben"}),
    ("H02", "Mantelthermoelement Typ K Ø3, biegbar, flexible Leitung", 2, "Stk", "B", False, {"note": "1 + 1 Reserve"}),
    ("H15", "Miniatur-TC-Kupplung Typ K (Walzentraeger)", 1, "Stk", "B", False, {}),
    ("H03", "Miniatur-Thermoelementstecker Typ K", 1, "Stk", "B", False, {}),
    ("H13", "Ausgleichsleitung Typ K, 5 m", 1, "Stk", "B", False,
     {"product": "Thermoelement-Ausgleichsleitung Typ K", "url": "https://de.rs-online.com/web/c/automation-steuerung/temperaturregelung/thermoelement-kabel/",
      "unit": 15.0, "order_qty": 1, "total": 15.0, "status": "Schaetzung"}),
    ("H04", "PID-Regler Omron E5CC-QX2ABM-000 / -QX2ASM-800 (SSR-Ausgang, 2 Alarme)", 1, "Stk", "B", False,
     {"note": "NICHT CX (Strom) oder RX (Relais) bestellen"}),
    ("H05", "Halbleiterrelais 25 A Nulldurchgang 3-32 V DC", 1, "Stk", "B", False, {}),
    ("H05b", "Kuehlkoerper SSR fuer Hutschiene", 1, "Stk", "B", False, {}),
    ("H06", "Keramik-Klemmblock 2-polig (Walzentraeger, Klemmenkasten)", 3, "Stk", "B", False,
     {"unit": 4.0, "total": 12.0, "status": "Schaetzung"}),
    ("F41", "Bimetall-Temperaturschalter OEFFNER (NC) 160 °C, z. B. KSD301 (Zweitschutz)", 2, "Stk", "S", False,
     {"product": "KSD301 NC 160 °C 10 A (Oeffner)", "url": "", "unit": 2.0, "order_qty": 2, "total": 4.0,
      "status": "Schaetzung", "note": "Typ ‚oeffnet bei 160 °C‘ (NC). Recherchierter Honeywell 228-2541 ist Schliesser – nicht geeignet"}),
    ("F45", "Nickellitze 1 mm² Glasseide ≥ 400 °C (PE an Walze), 1 m", 1, "Stk", "S", False,
     {"unit": 8.0, "total": 8.0, "status": "Schaetzung"}),
    ("H07", "Silikon-Einzelader 1 mm², je 5 m br/bl/gnge", 3, "Rolle", "B", False, {}),
    ("H08", "Messingwolle (Reinigungswanne)", 2, "Stk", "B", False, {}),
    ("H09", "Loetspitzen-Aktivator (Tip-Tinner)", 1, "Dose", "B", False, {}),
    ("H12", "Edelstahlblech 0,5 mm 500x300 (Hitzeschilde)", 1, "Pack", "B", False, {}),
    ("H17", "Edelstahlblech 1,5 mm 500x300 (Lagerschellen)", 1, "Stk", "B", False,
     {"unit": 35.0, "total": 35.0, "status": "Schaetzung"}),
    ("H10", "PTFE-Glasgewebe selbstklebend 0,13-0,25 mm, Breite 250-300, 1,6 m (Silikonkleber)", 1, "Stk", "S", False,
     {"note": "Angebot einholen; Silikonkleber (Acrylkleber nur ~180 °C)"}),
    ("H16", "Vollsilikon 1 mm, 60 Shore A, hitzebest. (Klemmleiste; Versuchs-Bettauflage)", 1, "Stk", "B", False,
     {"unit": 60.0, "total": 60.0, "status": "Schaetzung", "note": "Haerte/Temperatur im Datenblatt pruefen"}),
    ("M11", "FR4-Streifen 1,2-1,5 mm, 2x 650x10 (Seitenanschlag)", 1, "Satz", "S", False,
     {"unit": 10.0, "total": 10.0, "status": "Schaetzung"}),
    ("H14", "Filzplatte 5 mm Polyester/Wolle (Dochte) + Faserspeicher", 1, "Satz", "B", False,
     {"product": "Filzplatte 5 mm + Polyesterfaser/Markerkern", "article": "733-6775 (3 mm, 5-mm-Variante waehlen)",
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
    ("E08", "FI/LS-Schalter 1P+N C16 30 mA **Typ A**", 1, "Stk", "B", False,
     {"product": "FI/LS 1P+N C16 30 mA Typ A (z. B. ABB DSE201 M C16 A30)", "article": "RS 136-7785 (Typ A)",
      "url": "https://de.rs-online.com/web/c/?searchTerm=1367785", "unit": 65.0, "total": 65.0,
      "status": "Schaetzung", "note": "Typ A (nicht AC), R2-18. Recherchierter Artikel RS 914-4042 ist Typ AC C10 - nicht bestellen"}),
    ("E09", "NOT-HALT Pilztaster 22 mm, 2 Oeffner", 1, "Stk", "B", False, {}),
    ("E10", "Schuetz K1 3-polig 24 V DC (Heizung L+N) + Relais K2 (Antrieb)", 1, "Satz", "B", False, {}),
    ("E11", "Drucktaster 22 mm: START, STOP, 2x TIPP, HEIZUNG EIN/AUS", 1, "Satz", "B", False, {}),
    ("E12", "Schaltschrank Stahl 300x300x150 mit Montageplatte", 1, "Stk", "B", False, {}),
    ("E13", "Gehaeuse Bedienpult (≥ 260x120x75)", 1, "Stk", "B", False, {}),
    ("E14", "Reihenklemmen 2,5 mm² + Endplatten + Hutschiene", 1, "Satz", "B", False, {}),
    ("E15", "Kabelverschraubungen M16/M20", 1, "Satz", "B", False, {}),
    ("E16", "Netzleitung Schuko 16 A, 3G1,5, 3 m", 1, "Stk", "B", False,
     {"unit": 15.0, "total": 15.0, "status": "Schaetzung", "note": "3G1,5 (nicht 3x1,0), R2-18"}),
    ("E17", "Sicherungshalter + Feinsicherungen 6,3 A T / 2 A T / 1 A T", 1, "Satz", "B", False, {}),
    ("E18", "Leuchtmelder 24 V 'Heizung aktiv'", 1, "Stk", "B", False, {}),
    ("E19", "Steuerleitung LiYY 4x0,5 / LiYCY 7x0,25, je 10 m; hochflexible Silikonleitung 3x0,75 2 m", 1, "Satz", "B", False,
     {"unit": 55.0, "order_qty": 1, "total": 55.0, "status": "Schaetzung",
      "note": "RS liefert nur 100-m-Ringe; Meterware beim Elektrogrosshandel/Werkstattbestand"}),
    ("E20", "Alu-Druckgussgehaeuse Hammond 1590B (Klemmenkasten Portal)", 1, "Stk", "B", False, {}),
    ("E21", "Kantenschutzprofil 1 m (Kabeldurchfuehrung Portalplatte)", 1, "Stk", "S", False,
     {"product": "Kantenschutz/Keder fuer 6-8 mm Blech, 1 m", "url": "", "unit": 5.0, "order_qty": 1, "total": 5.0,
      "status": "Schaetzung"}),
    ("E03", "ESP32-DevKitC-32E", 1, "Stk", "S", False, {}),
    ("F33", "Silikonstopfen Ø10 (Tank-Einfuelloeffnung)", 1, "Stk", "S", False, {}),
    ("M08", "Filament PC Blend 1 kg + PETG 1 kg (falls nicht im Bestand)", 2, "Spule", "S", False, {}),
    # ---------------- Halbzeug (C)
    ("M01", "Alu-Gussplatte 5083 plangefraest 8 mm, Zuschnitt 1700x250 (Bettplatte)", 1, "Stk", "C", False, {}),
    ("M02", "Alu-Gussplatte 5083 8 mm, Zuschnitt 600x500 (Portal-, Stirn-, HE-Platten)", 1, "Stk", "C", False, {}),
    ("M10", "Alu-Platte 6082 6 mm, ca. 300x200 (Kleinteile)", 1, "Stk", "C", False, {}),
    ("M03", "Alu-Flachstange 30x25, 1 m (Schlitten, Pendelboecke, Anschlagkloetze)", 1, "Stk", "C", False, {}),
    ("M13", "Alu-Flachstange 40x25, 250 mm (Flussmitteltank)", 1, "Stk", "C", False, {}),
    ("M04", "Alu-Flachstange 40x8, 1 m (Walzen-/Tanktraeger)", 1, "Stk", "C", False, {}),
    ("M12", "Alublech 5754 2 mm, 250x350 (Haube) + 3 mm 50x250 (Tankdeckel)", 1, "Satz", "C", False, {}),
    ("M05", "Kupfer CuTeP (CW118C) oder Cu-ETP Ø35 x 250 + Stahl C15 Ø35 x 250 (Loetwalze + Variante)", 1, "Satz", "C", False,
     {"note": "CuTeP bevorzugt (zerspanbar, R2-16) – Verfuegbarkeit bei Gemmel anfragen"}),
    # ---------------- Optionen
    ("O01", "OPTION Vorwaermung Heissluft: Heissluftstation 700 W", 3, "Stk", "B", True, {}),
    ("O02", "OPTION Heizbett: Silikon-Heizmatte 380x230 250 W (Sonderanfertigung)", 4, "Stk", "S", True, {}),
    ("O05", "OPTION Heizbett: PID #2 + SSR #2 + Schuetz K3 + Bimetall 130 °C + TC", 1, "Satz", "B", True,
     {"product": "wie H04/H05/H05b/E10 + Klixon 130 °C + TC Typ K Anlegefuehler", "url": "", "unit": 300.0,
      "order_qty": 1, "total": 300.0, "status": "Schaetzung"}),
    ("O06", "OPTION Plan B: 10 T12-Loetspitzen + Regler + Netzteil 24 V 750 W", 1, "Satz", "S", True,
     {"product": "T12-Spitzen (Meissel 3,2) + T12-Reglerplatinen + Mean Well 24 V 750 W", "url": "", "unit": 450.0,
      "order_qty": 1, "total": 450.0, "status": "Schaetzung"}),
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
        own.append({"Teilenummer": pn, "Benennung": pd.name, "Art": KIND_LABEL.get(pd.kind, pd.kind), "Werkstoff": pd.material,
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
    ws.append([f"{TITLE} – Stueckliste (Stand 2026-11-30)"])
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
    out = os.path.join(HERE, f"{NAME}_Stueckliste.xlsx")
    wb.save(out)

    with open(os.path.join(HERE, f"{NAME}_Stueckliste_Kaufteile.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["Gruppe"], delimiter=";")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    with open(os.path.join(HERE, f"{NAME}_Stueckliste_Eigenfertigung.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ocols, delimiter=";")
        w.writeheader()
        for r in own:
            w.writerow(r)

    # Zusammenfassung
    with open(os.path.join(HERE, "Zusammenfassung.md"), "w") as f:
        f.write(f"# {NAME} – Stückliste: Zusammenfassung\n\n")
        f.write(f"Vollständige Liste mit Links: [`{NAME}_Stueckliste.xlsx`]({NAME}_Stueckliste.xlsx) "
                f"(Blätter je Lieferant, Eigenfertigung). Erzeugt mit `{GENERATOR}`.\n\n")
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
                f"(Zeichnungen: `{DRAW_PDF}`).\n")
    print("BOM ->", out, f"Grundmaschine {tot_b:.0f} EUR, Optionen {tot_o:.0f} EUR netto")


if __name__ == "__main__":
    rows, own = build_rows()
    write_outputs(rows, own)
