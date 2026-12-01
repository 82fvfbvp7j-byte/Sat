#!/usr/bin/env python3
"""
NLM-10 Lite - Stueckliste erzeugen (nutzt den Generator des Hauptmodells bom/make_bom.py).

  /home/user/venvs/cad/bin/python lite/bom/make_bom_lite.py
Quellen: Lite-CAD (lite/cad/src/nlm10l), Recherche Hauptmodell (bom/research/*.json) fuer gleiche Kaufteile,
lite/bom/research/bom_research_lite.json fuer neue Kaufteile, Tabelle LINES unten (kuratiert).
Ausgabe: lite/bom/NLM-10L_Stueckliste.xlsx, *_Kaufteile.csv, *_Eigenfertigung.csv, Zusammenfassung.md
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BOM_MAIN = os.path.abspath(os.path.join(HERE, "..", "..", "bom"))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "cad", "src")))
sys.path.insert(1, BOM_MAIN)

import make_bom as MB  # noqa: E402  (importiert auch das Hauptmodell - nur fuer Normteile)
from nlm10l import machine as LM  # noqa: E402

MB.M = LM
MB.HERE = HERE
MB.NAME = "NLM-10L"
MB.TITLE = "NLM-10 Lite (vereinfachte Variante)"
MB.GENERATOR = "lite/bom/make_bom_lite.py"
MB.DRAW_PDF = "lite/cad/drawings/NLM-10L_Fertigungszeichnungen.pdf"
MB.KIND_LABEL = {"hand": "Handfertigung (Saegen/Bohren)", "druck": "3D-Druck"}
MB.RES.update({r["id"]: r for r in json.load(open(os.path.join(HERE, "research", "bom_research_lite.json")))})

AMZ = "https://www.amazon.de/s?k="
S_ = "Schaetzung"

MB.LINES = [
    # ---------------- Rahmen / Bewegung (A) - wie NLM-10, Portal aus Kaufplatten
    ("F01", "V-Slot 20x40 L=2000 (Laufschienen, Standardlaenge)", 2, "Stk", "A", False, {}),
    ("F02", "V-Slot 20x40 L=270 (Rahmen-Quertraeger)", 4, "Stk", "A", False,
     {"product": "20x40mm 20 Series T/V-Slot Cut To Size, 270 mm, ohne Gewinde", "note": "4 statt 5 Stueck (Lite-Rahmen)"}),
    ("L05", "V-Slot Zuschnitte: 2x 20x40 L=120 (Saeulen), 1x 20x40 L=360 (Portal-Quertraeger), "
            "1x 20x20 L=110 (Hubtraeger)", 4, "Stk", "A", False,
     {"unit": 2.5, "order_qty": 4, "total": 10.0, "status": S_,
      "note": "Ooznest Cut-To-Size; Hubtraeger oben M5 (Servohalter-Klemmung nicht noetig, nur Option)"}),
    ("L04", "V-Slot Gantry Plate Large 127x88x3 (Portalplatten)", 2, "Stk", "A", False,
     {"unit": 14.2, "order_qty": 2, "total": 28.4, "status": "Seite",
      "note": "GBP 14,70 inkl. UK-MwSt. = ca. 14,2 EUR netto. Lochbild fuer 20x40 (Rollenabstand 59,7 mm senkrecht) "
              "vor Bestellung in der Zeichnung pruefen"}),
    ("F04", "Solid V-Wheel POM inkl. 2x 625-2RS", "cad:F04", "Stk", "A", False, {}),
    ("F05", "Exzenter-Distanzhuelse 6 mm", 4, "Stk", "A", False, {}),
    ("F06", "Alu-Distanzhuelse 5x10x6", 4, "Stk", "A", False, {}),
    ("F07", "Passscheibe 5x10x1 (Rollen)", 10, "Stk", "A", False, {}),
    ("F08", "Eckwinkel 20er Nut inkl. Schrauben/Nutensteine", 30, "Stk", "A", False,
     {"note": "22 verbaut (16 Rahmen, 4 Portal, 2 Hubtraeger) + Reserve"}),
    ("F09", "Nutenstein M5 Drop-In fuer 20er V-Slot", 100, "Stk", "A", False, {}),
    ("L06", "Nutenstein M3 Drop-In fuer 20er V-Slot (MGN-Schienen)", 10, "Stk", "A", False, {}),
    ("L17", "Gelenkfuss M6 Ø30 + Nutenstein M6 (je 8)", 1, "Satz", "A", False, {}),
    ("F11", "Schrittmotor NEMA17 1,68 A 0,54 Nm", 1, "Stk", "A", False, {}),
    ("F12", "GT2 Zahnscheibe 20Z fuer 9/10-mm-Riemen, Bohrung 5", 1, "Stk", "A", False, {}),
    ("F13", "GT2 Umlenkrolle glatt 20Z 10 mm, Bohrung 5", 1, "Stk", "A", False, {}),
    ("F14", "GT2 Zahnriemen 9 mm PU Stahlcord, offen, Zuschnitt 4,2 m", 1, "Stk", "A", False, {}),
    ("F19", "Energiekette 15x30, 2 x 1 m, mit Endstuecken", 1, "Stk", "A", False,
     {"order_qty": 2, "total": 14.0, "status": S_, "note": "1,15 m noetig, Kette als 1-m-Stueck -> 2 Stueck verbinden; liegt lose auf der Werkbank"}),
    # ---------------- Hubeinheiten (B/S)
    ("F42", "Linearfuehrung MGN12H-Set 100 mm (Schiene + Wagen montiert), 3D-Drucker-Handel", 2, "Satz", "S", False,
     {"product": "MGN12H Linearfuehrung 100 mm mit Wagen", "url": AMZ + "MGN12H+100mm+Linearf%C3%BChrung", "unit": 18.0,
      "order_qty": 2, "total": 36.0, "status": S_,
      "note": "1 + 1 Reserve. Fertige Laenge kaufen - gehaertete Schiene nicht kuerzen (RL-21)"}),
    ("F26", "Servo DS3218 20 kg*cm Metallgetriebe, 180-Grad-Version (mit Alu-Rundhorn 25T)", 3, "Stk", "S", False,
     {"note": "2 + 1 Reserve. NICHT die 270-Grad-Version bestellen"}),
    ("E22", "Servoverlaengerung 300 mm (JR)", 1, "Satz", "S", False, {"unit": 6.0, "total": 6.0, "status": S_}),
    ("F30", "Kugellager 623-2Z (Laufrolle Hubhebel)", 2, "Stk", "B", False, {}),
    ("L21", "Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, mit Fuegekleber eingeklebt)", 2, "Stk", "B", False,
     {"product": "Zylinderstift ISO 8734 6x20 gehaertet", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/passstifte-sicherungsstifte/zylinderstifte/",
      "unit": 0.5, "order_qty": 4, "total": 2.0, "status": S_}),
    ("L23", "Fuegeklebstoff hochfest (z. B. Loctite 648), 5 ml", 1, "Stk", "S", False,
     {"product": "Loctite 648 Fuegeprodukt 5 ml", "url": AMZ + "Loctite+648", "unit": 12.0, "total": 12.0, "status": S_}),
    ("L15", "Passschulterschraube ISO 7379 Ø6x10 M5 (Pendelachse) + PTFE-Scheiben 6,2x12x1 + Passscheiben 6x12 (0,1-1 mm)", 2, "Satz", "S", False,
     {"unit": 4.0, "order_qty": 2, "total": 8.0, "status": S_,
      "note": "1 + 1 Reserve. Axialspiel mit Passscheiben auf 0,2-0,3 mm einstellen (RL-18)"}),
    ("L20", "OPTION Druckfeder ~0,3 N/mm, AD 9, L0 35 (Feinabstimmung Anpresskraft)", 2, "Stk", "S", True, {}),
    # ---------------- Loetwerkzeug (S/B)
    ("L01", "Heizpatrone Ø10 x 250 mm, 230 V, 500 W, Edelstahlmantel, Standardware", 3, "Stk", "S", False,
     {"product": "Heizpatrone 10x250 mm 230 V 500 W (Formheizpatrone, Edelstahl 304/321/Incoloy)", "article": "-",
      "url": AMZ + "Heizpatrone+10x250+230V+500W", "unit": 20.0, "order_qty": 3, "total": 60.0, "status": S_,
      "note": "1 Betrieb + 1 Reserve + 1 fuer Verzinnungsversuche. Ist-Durchmesser (9,8-10,0), beheizte Laenge (>= 200) "
              "und Leistung im Angebot pruefen; Datenblatt anfordern (Mantelwerkstoff, Toleranz, Endverschluss). "
              "500 W als Standard (RL-08), 400 W moeglich. Upgrade: Ausfuehrung mit eingebautem Thermoelement und "
              "Schutzleiter als Sonderanfertigung (ca. 65 EUR, hs-heizelemente u. a.) - dann entfaellt die TC-Klemmung."}),
    ("L22", "Mantelthermoelement Typ K Ø1,5 Inconel, 1 m (mit Schelle auf den Patronenmantel geklemmt)", 2, "Stk", "B", False,
     {"product": "Mantelthermoelement Typ K Ø1,5 Inconel, biegbar", "url":
      "https://de.rs-online.com/web/c/automation-steuerung/temperaturregelung/thermoelemente/", "unit": 18.0, "order_qty": 2,
      "total": 36.0, "status": S_, "note": "1 + 1 Reserve (RL-12: geklemmt statt geklebt)"}),
    ("L02", "Flussmittel zum Verzinnen von Edelstahl (Loetwasser, saeurehaltig, Phosphorsaeure-Basis bevorzugt)", 1, "Stk", "S", False,
     {"note": "NUR zum Verzinnen der Baender, ausserhalb der Maschine; danach neutralisieren, waschen, trocknen, "
              "Isolation messen (RL-05). Phosphorsaeure-Basis statt Zinkchlorid bevorzugen (keine Chloridreste)"}),
    ("L26", "Chlorid-Teststreifen (Wischtest Patrone nach dem Waschen)", 1, "Pack", "S", False,
     {"product": "Chlorid-Teststreifen 0-3000 mg/l", "url": AMZ + "Chlorid+Teststreifen", "unit": 15.0, "total": 15.0,
      "status": S_, "note": "nur bei Zinkchlorid-Loetwasser noetig"}),
    ("L03", "Polyimid-Klebeband (Kapton) 10 mm, Silikonkleber (Maskierung beim Verzinnen)", 1, "Rolle", "B", False, {}),
    ("L14", "Stellring DIN 705 A10 Edelstahl (Festpunkt; Stirnseite M3 bohren/schneiden)", 2, "Stk", "S", False,
     {"note": "1 + 1 Reserve. Stirnseitig M3 fuer die Schraube durch den Halter (Festpunkt, Verdrehsicherung, PE)"}),
    ("L18", "Mini-Schlauchschelle Edelstahl W4 8-12 mm (Thermoelement-Klemmung)", 2, "Stk", "B", False,
     {"unit": 1.6, "order_qty": 2, "total": 3.2, "status": S_}),
    ("F45", "Schutzleiter Patrone: Nickel-Glasseide 1 mm² (>= 400 °C), 1 m + Nickel-Ringkabelschuh M3 + Faecherscheibe", 1, "Satz", "S", False,
     {"product": "Nickellitze Glasseide 1 mm² + Ni-Ringkabelschuh", "url": AMZ + "Nickel+Litze+Glasseide+1mm2",
      "unit": 12.0, "total": 12.0, "status": S_, "note": "RL-13: kein verzinnter Cu-Kabelschuh, keine Silikonader an der Patrone"}),
    ("F41", "Bimetall-Temperaturschalter OEFFNER (NC) Keramikgehaeuse, z. B. KSD301 (Zweitschutz am Buegeltraeger)", 2, "Stk", "S", False,
     {"product": "KSD301 NC 10 A Keramik (Schalttemperatur nach Messung waehlen, typ. 120-150 °C)", "url": AMZ + "KSD301+Keramik+NC",
      "unit": 2.0, "order_qty": 2, "total": 4.0, "status": S_}),
    ("H06", "Keramik-Klemmblock 2-polig (Klemmenkasten Portal)", 1, "Stk", "B", False,
     {"unit": 4.0, "total": 4.0, "status": S_}),
    ("H07", "Silikon-Einzelader 1 mm², je 5 m br/bl/gnge", 3, "Rolle", "B", False, {}),
    ("H08", "Messingwolle (Reinigungswanne)", 2, "Stk", "B", False, {}),
    ("H09", "Loetspitzen-Aktivator (Tip-Tinner)", 1, "Dose", "B", False, {}),
    ("H03", "Miniatur-Thermoelementstecker Typ K", 1, "Stk", "B", False, {}),
    ("H13", "Ausgleichsleitung Typ K, 5 m", 1, "Stk", "B", False,
     {"product": "Thermoelement-Ausgleichsleitung Typ K", "url": "https://de.rs-online.com/web/c/automation-steuerung/temperaturregelung/thermoelement-kabel/",
      "unit": 15.0, "order_qty": 1, "total": 15.0, "status": S_}),
    ("H04", "PID-Regler Omron E5CC-QX2ABM-000 / -QX2ASM-800 (SSR-Ausgang, 2 Alarme)", 1, "Stk", "B", False,
     {"note": "Alternative fuer die einfachste Ausfuehrung: Inkbird/Rex-C100 + Uebertemperatur-Abschaltung separat - "
              "nur mit eigenem Alarmkontakt, siehe Elektrik"}),
    ("H05", "Halbleiterrelais 25 A Nulldurchgang 3-32 V DC", 1, "Stk", "B", False, {}),
    ("H05b", "Kuehlkoerper SSR fuer Hutschiene", 1, "Stk", "B", False, {}),
    # ---------------- Flussmittel / Bett / Park
    ("H14", "Filzplatte 5 mm / Markerspitzen-Rohlinge Ø5 (Dochte) + Faserspeicher", 1, "Satz", "B", False,
     {"product": "Filzplatte 5 mm + Polyesterfaser/Markerkern", "article": "733-6775 (5-mm-Variante waehlen)",
      "url": "https://de.rs-online.com/web/p/filzplatten/7336775", "unit": 45.0, "order_qty": 1, "total": 45.0, "status": S_}),
    ("F34", "Zellstoffschwamm (Dochtpark)", 1, "Stk", "B", False, {}),
    ("F33", "Silikonstopfen Ø10 (Tank-Einfuelloeffnung)", 1, "Stk", "S", False, {}),
    ("F38", "Silikon-Rundschnur Ø2 mm (Tankdichtung)", 1, "Rolle", "B", False, {}),
    ("L19", "PTFE-Glasgewebe selbstklebend 0,25 mm (Silikonkleber), 2 Bahnen 100 mm x 1,4 m (Bett)", 1, "Satz", "S", False, {}),
    ("L24", "Lötrauchabsauger mobil mit Aktivkohlefilter (Arm ueber dem Portal)", 1, "Stk", "S", False,
     {"product": "Loetrauchabsaugung 1-Arm mit Aktivkohle (z. B. Weller Zero Smog EL / Budgetgeraet)", "url": AMZ + "L%C3%B6trauchabsaugung+Aktivkohle",
      "unit": 180.0, "total": 180.0, "status": S_, "note": "RL-15; entfaellt, wenn Werkstattabsaugung vorhanden"}),
    ("L25", "Beruehrschutz: Alu-Lochblech 1 mm 500x250 + Warnschild 'Heisse Oberflaeche' (Portal und Parkstation)", 1, "Satz", "C", False,
     {"product": "Aluminium-Lochblech 1 mm RV 3-5, Zuschnitt 500x250 + Warnschild W017", "unit": 22.0, "total": 22.0,
      "status": S_, "note": "RL-15: bei der Inbetriebnahme anpassen und an Quertraeger/Saeule schrauben (nicht im CAD)"}),
    ("H16", "Vollsilikon 1 mm Streifen 10 x 182 (Klemmleiste)", 1, "Stk", "S", False,
     {"product": "Silikonplatte 1 mm, 60 Shore A, Reststueck", "url": AMZ + "Silikonplatte+1mm+hitzebest%C3%A4ndig",
      "unit": 8.0, "total": 8.0, "status": S_}),
    ("N06", "Kleinteile Lite: M5x40 + Mutter (Umlenkrolle), M5x20 (Spannschraube), Gewindestift M6x30 + 10 Scheiben M6 "
            "(Zusatzgewicht), 2 Blechschrauben M3x12 (Tank), M3x12 DIN 7991 (Wagen)", 1, "Satz", "B", False,
     {"product": "Normteile A2 gemischt", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 8.0, "total": 8.0, "status": S_}),
    ("L16", "Zylinderschraube niedriger Kopf DIN 7984 M5x12 (Klemmleiste)", 2, "Stk", "B", False,
     {"product": "DIN 7984 M5x12 A2", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 0.4, "order_qty": 10, "total": 4.0, "status": S_}),
    # ---------------- Normteile
    ("F20", "Endschalter Omron SS-5GL2 (Rollenhebel)", 2, "Stk", "B", False,
     {"unit": 4.5, "total": 9.0, "status": S_, "note": "1 Referenzschalter + 1 Reserve"}),
    ("N05", "Schraube M2x12 + Mutter (Endschalter)", 1, "Pack", "B", False, {"unit": 5.0, "total": 5.0, "status": S_}),
    ("F10", "Schraubensortiment ISO 7380 A2 M3-M6 + Muttern/Scheiben", 1, "Satz", "B", False, {}),
    ("N01", "Senkschraube DIN 7991 M5x16 A2 (Bettplatte)", 8, "Stk", "B", False,
     {"product": "Senkschraube Innensechskant M5x16 A2", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/schrauben/senkschrauben/",
      "unit": 0.25, "order_qty": 25, "total": 6.25, "status": S_}),
    ("N02", "Zylinderschraube M5x25 + Sicherungsmutter (Rollenachsen)", 8, "Stk", "B", False,
     {"product": "ISO 4762 M5x25 A2 + DIN 985 M5", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 0.4, "order_qty": 10, "total": 4.0, "status": S_}),
    ("N03", "Zylinder-/Senkschrauben M3 + M4 + Muttern (Motor, Schiene, Wagen, Servo, Halter)", 1, "Satz", "B", False,
     {"product": "ISO 4762/DIN 7991 M3, M4 A2 Sortiment", "url": "https://de.rs-online.com/web/c/schrauben-befestigungselemente/",
      "unit": 12.0, "order_qty": 1, "total": 12.0, "status": S_}),
    # ---------------- Halbzeug (C) - nur Saegen/Bohren
    ("L12", "Alu-Platte AlMg3 10 mm, Zuschnitt 1600 x 182 -0,5/0 (Bettplatte)", 1, "Stk", "C", False,
     {"note": "Breite = Zellbreite (Anlegekante), Toleranz 182 -0,5/0 und 'Saegekanten parallel' bestellen (RL-27). "
              "Eben auf +/-0,2 mm zum Portal ausrichten (Tiefenanschlag 0,5 mm, RL-14); bei Verzug Gussplatte 5083"}),
    ("L07", "Alu-Flachstab EN AW-6060 30x5, 1 m (Buegeltraeger 290)", 1, "Stk", "C", False, {}),
    ("L09", "Flachstahl blank S235 10x3, 0,5 m (Klemmleiste 182)", 1, "Stk", "C", False,
     {"product": "Blankstahl flach 10x3, Zuschnitt 500 mm", "url": "https://www.gemmel-metalle.de/stahl/flach/1.html",
      "unit": 4.0, "total": 4.0, "status": S_, "note": "Stahl statt Alu (3x steifer, RL-26), Bauhoehe 3 mm"}),
    ("L10", "Edelstahl-Winkel 1.4301 25x25x3, 0,3 m (Patronenhalter 2x 60)", 1, "Stk", "C", False,
     {"product": "Edelstahl Winkel 25x25x3 1.4301, Zuschnitt 300 mm", "url": "https://www.gemmel-metalle.de/edelstahl/winkel/1.html",
      "unit": 9.0, "order_qty": 1, "total": 9.0, "status": S_}),
    ("L11", "Flachstahl blank S235 60x10, 0,2 m (Schlittenplatte 80 = Anpressgewicht, + Reserve)", 1, "Stk", "C", False,
     {"product": "Blankstahl flach 60x10 S235, Zuschnitt 200 mm", "unit": 7.0, "order_qty": 1, "total": 7.0, "status": S_}),
    ("L13", "Alu-U-Profil 30x20x2, 0,3 m (Reinigungswanne 180)", 1, "Stk", "C", False, {}),
    ("O01", "OPTION Tischversuch Cu-Ringe: Kupferrohr 12x1 0,5 m + Edelstahlrohr 12x1 0,5 m (RL-01 b)", 1, "Satz", "S", True,
     {"product": "Installationsrohr Cu 12x1 + Edelstahlrohr 12x1, je 0,5 m", "unit": 15.0, "total": 15.0, "status": S_}),
    # ---------------- Elektrik (wie NLM-10, Schaltplan identisch bis auf Heizleistung)
    ("E01", "Netzteil 24 V 150 W Hutschiene (Mean Well HDR-150-24)", 1, "Stk", "B", False, {}),
    ("E02", "DC/DC 24->5 V 10 A (Mean Well DDR-60G-5)", 1, "Stk", "B", False, {}),
    ("E04", "Schrittmotortreiber TMC2209 Breakout", 1, "Stk", "B", False, {}),
    ("E05", "OLED 128x64 I2C SSD1306", 1, "Stk", "B", False, {}),
    ("E06", "Drehgeber mit Taster + Knopf", 1, "Satz", "B", False, {}),
    ("E07", "Hauptschalter (Lasttrennschalter) abschliessbar", 1, "Stk", "B", False, {}),
    ("E08", "FI/LS-Schalter 1P+N C16 30 mA Typ A", 1, "Stk", "B", False,
     {"product": "FI/LS 1P+N C16 30 mA Typ A (z. B. ABB DSE201 M C16 A30)", "article": "RS 136-7785 (Typ A)",
      "url": "https://de.rs-online.com/web/c/?searchTerm=1367785", "unit": 65.0, "total": 65.0, "status": S_,
      "note": "Typ A, nicht AC (RL-32)"}),
    ("E09", "NOT-HALT Pilztaster 22 mm, 2 Oeffner", 1, "Stk", "B", False, {}),
    ("E10", "Schuetz K1 3-polig 24 V DC (Heizung L+N) + Relais K2 (Antrieb)", 1, "Satz", "B", False, {}),
    ("E11", "Drucktaster 22 mm: START, STOP, 2x TIPP, HEIZUNG EIN/AUS", 1, "Satz", "B", False, {}),
    ("E12", "Schaltschrank Stahl 300x300x150 mit Montageplatte", 1, "Stk", "B", False, {}),
    ("E13", "Gehaeuse Bedienpult (>= 260x120x75)", 1, "Stk", "B", False, {}),
    ("E14", "Reihenklemmen 2,5 mm² + Endplatten + Hutschiene", 1, "Satz", "B", False, {}),
    ("E15", "Kabelverschraubungen M16/M20", 1, "Satz", "B", False, {}),
    ("E16", "Netzleitung Schuko 16 A, 3G1,5, 3 m", 1, "Stk", "B", False, {"unit": 15.0, "total": 15.0, "status": S_}),
    ("E17", "Sicherungshalter + Feinsicherungen 6,3 A T / 2 A T / 1 A T", 1, "Satz", "B", False, {}),
    ("E18", "Leuchtmelder 24 V 'Heizung aktiv'", 1, "Stk", "B", False, {}),
    ("E19", "Steuerleitung LiYY/LiYCY + hochflexible Silikonleitung 3x0,75 2 m", 1, "Satz", "B", False,
     {"unit": 55.0, "order_qty": 1, "total": 55.0, "status": S_}),
    ("E20", "Alu-Druckgussgehaeuse Hammond 1590B (Klemmenkasten Portal)", 1, "Stk", "B", False, {}),
    ("E03", "ESP32-DevKitC-32E", 1, "Stk", "S", False, {}),
    ("M08", "Filament PC Blend 1 kg + PETG 1 kg (falls nicht im Bestand)", 2, "Spule", "S", False, {}),
]

if __name__ == "__main__":
    rows, own = MB.build_rows()
    MB.write_outputs(rows, own)
