from sdlib import *


def sheet2(total=4):
    s = Sheet(2, total, "24-V-Steuer- und Sicherheitskreis")
    s.t(12, 288, "Blatt 2 – 24 V DC Steuerung, NOT-HALT-Kreis, Heizungsfreigabe (-K1) und Antriebsfreigabe (-K2)", 9.5, "left", w="bold")
    yP, yM = 258, 50          # +24 V und 0 V Schiene

    # ---- G1 ----
    s.dev(12, 216, 46, 262, "-G1", "24 V DC 150 W\nHDR-150-24\nL/N/PE von Bl. 1",
          ports=[("P", "R", 258, "+V"), ("M", "R", 226, "−V")], ty=257)
    s.ln([(46, yP), (400, yP)], RD, 1.6)
    s.ln([(46, 226), (52, 226), (52, yM), (400, yM)], BL, 1.6)
    s.t(56, yP + 2.3, "+24 V (rot)", 5.6, "left", c=RD)
    s.t(56, yM - 2.6, "0 V (blau)", 5.6, "left", c=BL)

    # ---- F7 ----
    s.dot(100, yP, RD)
    s.ln([(100, yP), (100, 252.5)], RD, 1.2)
    s.fuse(100, 248)
    s.lab(104, 248, "-F7", "2 A T")
    s.ln([(100, 243.5), (100, 238), (210, 238)], RD, 1.2)
    s.dot(100, 238, RD)
    s.t(160, 240.4, "+24 V_S (nach -F7)", 5.4, c=RD)

    # ---- Kette -K1 : Bedienfeld ----
    s.rect(60, 136, 118, 232, fill="#fafafa", ls="--", lw=0.7)
    s.t(62, 229, "Bedienfeld (Frontseite)", 5.4, "left", c=GY)
    s.ln([(100, 238), (100, 232)], RD, 1.2)
    s.term(100, 232, "X2:1", 3.5, 0, "left")
    s.ln([(100, 232), (100, 227)], RD, 1.2)
    s.contact(100, 222, "NC", push=True, estop=True, n1="11", n2="12")
    s.lab(84, 222, "-S0 NOT-HALT", "Kanal 1 (Öffner)", ha="right")
    s.ln([(100, 217), (100, 203)], RD, 1.2)
    s.contact(100, 198, "NC", push=True, n1="1", n2="2")
    s.lab(88, 198, "-S2 „Heizung AUS“", "Taster Öffner", ha="right")
    s.ln([(100, 193), (100, 165)], RD, 1.2)
    s.dot(100, 180, RD)
    s.contact(100, 160, "NO", push=True, n1="3", n2="4")
    s.lab(88, 160, "-S1 „Heizung EIN“", "Taster Schließer", ha="right")
    s.ln([(100, 155), (100, 145)], RD, 1.2)
    s.dot(100, 145, RD)
    s.ln([(100, 180), (135, 180)], RD, 1.2)
    s.ln([(100, 145), (135, 145)], RD, 1.2)
    s.term(118, 180, "X2:2", 3.5, 0, "left")
    s.term(118, 145, "X2:3", 3.5, 0, "left")
    s.t(104, 150.6, "", 5)
    # K1 Hilfskontakt (Selbsthaltung)
    s.ln([(135, 180), (135, 167.5)], RD, 1.2)
    s.dot(135, 180, RD)
    s.contact(135, 162.5, "NO", n1="13", n2="14")
    s.ln([(135, 157.5), (135, 145)], RD, 1.2)
    s.dot(135, 145, RD)
    s.lab(146, 172, "-K1 Hilfskontakt", "13/14 (Selbsthaltung)")
    # A1 AL1
    s.ln([(135, 145), (135, 135)], RD, 1.2)
    s.contact(135, 130, "NO", n1="", n2="")
    s.lab(141, 132, "-A1 AL1", "Relaiskontakt, im Normalbetrieb GESCHLOSSEN\n(> 395 °C / Fühlerbruch / Ausfall → offen)")
    # F10 Bimetall auf dem Balkentraeger (ueber -X4)
    s.ln([(135, 125), (135, 119)], RD, 1.2)
    s.contact(135, 114, "NC", n1="", n2="")
    s.t(133.0, 114, "θ", 6.5, "right", c=RD)
    s.lab(141, 116, "-F10 Bimetall 160 °C (Öffner)", "auf Balkenträger, 24 V DC; Adern W20 über\n-X4:7/8 ↔ -X3:20/21 (Schleppkette)", size=6.2, subsize=5.0)
    s.ln([(135, 109), (135, 105)], RD, 1.2)
    s.dot(135, 107, RD)
    s.contact(135, 100, "NO", n1="", n2="")
    s.ln([(135, 95), (135, 79)], RD, 1.2)
    s.dot(135, 95, RD)
    s.ln([(135, 107), (126, 107), (126, 95), (135, 95)], GY, 0.9, "--")
    s.lab(141, 101, "-A2 AL1 (optional, Heizbett)", "in Reihe; ohne A2: Brücke (gestr.)", size=6.2, subsize=5.0, c=GY)
    # Spule K1
    s.dot(135, 86, RD)
    s.ln([(135, 86), (116, 86), (116, 74.2)], RD, 1.0)
    s.diode(116, 72)
    s.ln([(116, 69.8), (116, 58), (135, 58)], BL, 1.0)
    s.t(112, 72, "D1", 5.2, "right")
    s.coil(135, 72, "K1")
    s.dot(135, 58, BL)
    s.ln([(135, 65), (135, yM)], BL, 1.2)
    s.dot(135, yM, BL)
    s.lab(141, 64, "-K1 Schütz", "Spule 24 V DC; Hauptkontakte 1/2 (L),\n3/4 (N) auf Blatt 1; 13/14 Selbsthaltung")
    # K3 (Option Heizbett / Heissluft) - Spule parallel zu K1, gleiche Sicherheitskette
    s.ln([(116, 86), (80, 86), (80, 79)], RD, 1.0)
    s.dot(116, 86, RD)
    s.ln([(80, 65), (80, 58), (116, 58)], BL, 1.0)
    s.dot(116, 58, BL)
    s.coil(80, 72, "K3")
    s.lab(71, 72, "-K3 Schütz (Option)", "Spule 24 V DC parallel zu -K1 (gleiche Kette);\nPol 1/2 L, 3/4 N: Heizbett ODER Heißluft -X5", ha="right", size=6.4, subsize=5.0)
    s.t(98, 88.2, "Freilaufdiode D1 wirkt für -K1 und -K3", 4.6, "center", c=GY)
    s.ln([(140, 72), (196, 72), (196, 162.5), (138.5, 162.5)], GY, 0.8, "--")

    # ---- Kette -K2 ----
    s.dot(210, 238, RD)
    s.ln([(210, 238), (210, 232)], RD, 1.2)
    s.rect(192, 206, 228, 232, fill="#fafafa", ls="--", lw=0.7)
    s.t(194, 229, "Bedienfeld", 5.2, "left", c=GY)
    s.term(210, 232, "X2:4", 3.5, 0, "left")
    s.ln([(210, 232), (210, 227)], RD, 1.2)
    s.contact(210, 222, "NC", push=True, estop=True, n1="21", n2="22")
    s.lab(198, 213, "-S0 Kanal 2", "", ha="left") if False else s.t(194, 211, "-S0 Kanal 2 (Öffner)", 5.2, "left", w="bold")
    s.ln([(210, 217), (210, 206)], RD, 1.2)
    s.term(210, 206, "X2:5", 3.5, 0, "left")
    s.ln([(210, 206), (210, 157)], RD, 1.2)
    s.ln([(97, 222), (207, 222)], GY, 0.8, "--") if False else None
    s.ln([(103, 222), (192, 222)], GY, 0.8, "--")
    s.t(147, 224.4, "-S0: beide Kanäle mechanisch gekoppelt (zwangsöffnend)", 5.0, c=GY)
    s.dot(210, 164, RD)
    s.ln([(210, 164), (196, 164), (196, 152.2)], RD, 1.0)
    s.diode(196, 150)
    s.ln([(196, 147.8), (196, 136), (210, 136)], BL, 1.0)
    s.t(192, 150, "D2", 5.2, "right")
    s.coil(210, 150, "K2")
    s.dot(210, 136, BL)
    s.ln([(210, 143), (210, yM)], BL, 1.2)
    s.dot(210, yM, BL)
    s.lab(215, 190, "-K2 Relais", "„Antrieb frei“, Spule 24 V DC\n13/14: VM-Freigabe (A4)\n23/24: ESTOP_OK (A3)")
    s.ln([(215, 150), (262.5, 150), (262.5, 205)], GY, 0.8, "--")
    s.ln([(262.5, 150), (322.5, 150), (322.5, 205)], GY, 0.8, "--")

    # ---- Rung 3: F8 -> K2 13/14 -> VM ----
    s.dot(265, yP, RD)
    s.ln([(265, yP), (265, 252.5)], RD, 1.2)
    s.fuse(265, 248)
    s.lab(269, 248, "-F8", "2 A T")
    s.ln([(265, 243.5), (265, 210)], RD, 1.4)
    s.contact(265, 205, "NO", n1="13", n2="14")
    s.lab(272, 205, "-K2 13/14", "Schließer\n(Antrieb frei)")
    s.ln([(265, 200), (265, 186)], RD, 1.4)
    s.flag(265, 186, "VM +24 V ▶ A4:VM (Bl. 3)", "R", wid=40)
    s.t(268, 192, "rt 0,75", 5, "left", c=RD)
    s.t(268, 180, "Rückleiter GND(A4) = 0 V", 4.8, "left", c=BL)

    # ---- Rung 4: ESTOP_OK ----
    x4 = 325
    s.ln([(x4, 232), (x4, 210)], OR, 1.0)
    s.flag(x4, 232, "ESTOP_OK ▶ A3 GPIO36 (Bl. 3)", "R", wid=41)
    s.contact(x4, 205, "NO", n1="23", n2="24")
    s.lab(x4 + 7, 205, "-K2 23/24", "Schließer\n(ESTOP_OK)")
    s.ln([(x4, 200), (x4, yM)], BL, 1.0)
    s.dot(x4, yM, BL)
    s.t(x4 + 2, 176, "schließt gegen GND\n(= 0 V) wenn OK", 4.8, "left")

    # ---- Rung 5: TEMP_OK ----
    x5 = 372
    s.ln([(x5, 218), (x5, 210)], OR, 1.0)
    s.flag(x5 - 20, 218, "", "R", wid=1) if False else None
    s.t(x5 - 2, 219.5, "◀ von A3 GPIO39 (TEMP_OK, Bl. 3)", 5.0, "right", c=BK) if False else None
    s.ln([(x5, 232), (x5, 210)], OR, 1.0)
    s.flag(x5, 232, "TEMP_OK ▶ GPIO39", "R", wid=30)
    s.contact(x5, 205, "NO", n1="", n2="")
    s.lab(x5 + 6, 207, "-A1 AL2", "Relaiskontakt:\nschließt im Band\n±10 K um SP")
    s.ln([(x5, 200), (x5, yM)], BL, 1.0)
    s.dot(x5, yM, BL)

    # ---- G2 ----
    s.dot(252, yP, RD)
    s.ln([(252, yP), (252, 125)], RD, 1.4)
    s.dev(240, 70, 290, 125, "-G2", "DC/DC 24 V → 5 V\n10 A, DDR-60G-5\nNICHT über NOT-HALT",
          ports=[("P", "T", 252, ""), ("M", "B", 252, ""), ("OP", "R", 110, "+5 V"), ("OM", "R", 85, "0 V")], ty=121)
    s.ln([(252, 70), (252, yM)], BL, 1.4)
    s.dot(252, yM, BL)
    s.ln([(290, 85), (298, 85), (298, yM)], BL, 1.2)
    s.dot(298, yM, BL)
    s.ln([(290, 110), (294, 110)], RD, 1.4)
    s.flag(294, 110, "+5 V ▶ -F9 (Bl. 3)", "R", wid=29)
    s.t(256, 128.5, "+24 V rt 1,0", 4.8, "left", c=RD)
    s.t(300, 76, "0 V gemeinsam\n(ESP32-GND)", 4.8, "left", c=BL)

    # ---- Hinweise unten ----
    s.t(14, 44.5, "Funktion", 5.8, "left", w="bold")
    notes = [
        "NOT-HALT -S0 (Stopp-Kategorie 0): Kanal 1 öffnet → -K1 und -K3 fallen ab → alle 230-V-Heizkreise allpolig (L und N) getrennt; Kanal 2 öffnet → -K2 fällt ab → Motorversorgung VM weg, ESTOP_OK offen.",
        "Heizungs-Wiederanlauf nur durch -S1 (Selbsthaltung -K1 13/14). Kette in Reihe: -A1 AL1 (absolut 395 °C, Fühlerbruch) → -F10 Bimetall 160 °C (unabhängiger Zweitschutz am Balkenträger) → -K1/-K3-Spulen.",
        "-F10 (Öffner, 24 V DC) sitzt auf dem Balkenträger und ist über den Klemmkasten -X4 (X4:7/8) in die -K1-Kette geschleift; Ansprechtemperatur nach Messung der Trägertemperatur im Betrieb festlegen (Träger normal ≈ 100–130 °C).",
        "-G2 (5 V) wird bewusst NICHT vom NOT-HALT geschaltet: Servos bleiben versorgt (geringe Kraft ≈ bis 65 N an der Hubnase), damit die Firmware den heißen Lötbalken abheben kann; Hebelbereich abgedeckt, Entscheidung in der Risikobeurteilung dokumentieren.",
        "Freilaufdioden D1/D2: 1N4007 (Kathode an +24 V, Anode an 0 V). Alle Steuerleitungen 0,75 mm² (rot +24 V, blau 0 V); Kontaktnummern funktionsbezogen, mit realen Bauteilen abgleichen.",
    ]
    for i, n in enumerate(notes):
        s.t(14, 41.0 - i * 3.3, n, 4.9, "left", c=GY)
    return s
