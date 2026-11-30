from sdlib import *


def sheet4(total=4):
    s = Sheet(4, total, "Übersicht / Blockschaltbild")
    s.t(12, 288, "Blatt 4 – Übersicht: Schaltschrank, Bedienfeld, Portal-Klemmkasten, Schleppkette und Leitungen", 9.5, "left", w="bold")

    def box(x1, y1, x2, y2, title, sub="", fill="#f6f6f6", c=BK, dashed=False, tsize=6.2, ssize=4.8, tc=None):
        s.rect(x1, y1, x2, y2, fill=fill, ls="--" if dashed else "-", lw=0.9, c=c)
        cx = (x1 + x2) / 2
        if sub:
            s.t(cx, y2 - 3.2, title, tsize, w="bold", c=tc or BK)
            s.t(cx, y2 - 6.2, sub, ssize, va="top")
        else:
            s.t(cx, (y1 + y2) / 2, title, tsize, w="bold", c=tc or BK)

    # ---- Netz ----
    box(14, 262, 70, 280, "Netz 230 V AC", "1~ N PE · Schuko 16 A", fill="#ffffff")
    s.ln([(30, 262), (30, 255)], BR, 1.6)
    s.t(33, 258.5, "W1 H05VV-F 3G1,5 mm² · 2 m", 4.6, "left")

    # ---- Schaltschrank ----
    s.rect(14, 150, 115, 255, fill="#fcfcfc", lw=1.4)
    s.t(16, 251.5, "Schaltschrank (am Motorende)", 7.2, "left", w="bold")
    items = [
        (18, 233, "-X0 · -Q1 · -F1", "Netz, Hauptschalter,\nRCBO C16 30 mA, -X1"),
        (64, 233, "-G1 · -F2/-F7/-F8", "24 V DC 150 W"),
        (18, 213, "-G2 · -F9", "5 V / 10 A (nicht\nüber NOT-HALT)"),
        (64, 213, "-A1 · -U1 · -F3 · -F5", "PID + SSR auf\nKühlkörper"),
        (18, 193, "-K1 · -K2 · -K3", "Heizung-/Antriebsfreigabe\n(NOT-HALT); K3 Option"),
        (64, 193, "-A3 ESP32 · -A4 TMC2209", "kleine Trägerplatine"),
        (18, 173, "-X2 · -X3 · -X1", "Klemmen Bedienfeld/\nFeld/230 V"),
        (64, 173, "Option: -A2 -U2 -F4 -F6 -K3\noder -X5 (-K3)", "Heizbett ODER Heißluft"),
    ]
    for (x, y, t, sub) in items:
        box(x, y, x + 44, y + 17, t, sub, fill="#ffffff", tsize=4.9, ssize=4.4)
    s.t(16, 153, "Alle Teile PE-verbunden; Kühlkörper + Gehäuse an PE-Schiene", 4.4, "left", c=GY)

    # ---- Bedienfeld ----
    s.ln([(30, 150), (30, 131)], RD, 1.2); s.circ(30, 150, 0.9); s.circ(30, 131, 0.9)
    s.ln([(45, 150), (45, 131)], OR, 1.2); s.circ(45, 150, 0.9); s.circ(45, 131, 0.9)
    s.ln([(60, 150), (60, 131)], BR, 1.2); s.circ(60, 150, 0.9); s.circ(60, 131, 0.9)
    s.t(32, 143, "W2 5×0,75 (24 V, X2:1…5)", 4.4, "left", bg=True)
    s.t(47, 138, "W3 LiYCY 12×0,25 (X2:6…16)", 4.4, "left", bg=True)
    s.t(62, 133.5, "W4 3G0,75 (H1)", 4.4, "left", bg=True)
    s.rect(14, 40, 115, 130, fill="#fcfcfc", lw=1.4)
    s.t(16, 126.5, "Bedienfeld (Bedienerseite vorn)", 7.2, "left", w="bold")
    for i, (t, sub) in enumerate([("-S0 NOT-HALT", "2 Kanäle (Öffner), Pilzdrucktaster"),
                                  ("-S1 Heizung EIN · -S2 Heizung AUS", "Taster Schließer / Öffner"),
                                  ("-S3 START · -S4 STOP", "-S5 JOG− · -S6 JOG+"),
                                  ("-S7 Drehgeber + Taster · -P1 OLED", "SSD1306, I²C"),
                                  ("-H1 Leuchtmelder „Heizung aktiv“", "230 V, PE bei Metallblende")]):
        y = 107 - i * 15.5 + 5
        box(20, y - 7, 109, y + 7, t, sub, fill="#ffffff", tsize=5.0, ssize=4.5)
        s.t(21, y - 5.2, "", 4)

    # ---- Maschine ----
    s.rect(170, 205, 400, 215, fill="#e4e4e4", lw=1.0)
    s.t(285, 210, "Aluminium-Profilrahmen · Verfahrweg 2 m · PE-verbunden (W14)", 5.6, w="bold")
    # Motor + Endschalter
    box(130, 200, 166, 222, "-M1 NEMA17", "Antrieb, Riemen", fill="#ffffff", tsize=5.4, ssize=4.6)
    box(190, 188, 214, 200, "-B1 HOME", "", fill="#ffffff", tsize=5.0)
    box(380, 188, 404, 200, "-B2 END", "", fill="#ffffff", tsize=5.0)
    s.ln([(166, 218.5), (297, 218.5)], GY, 0.9, "--")
    s.t(200, 221, "Zahnriemen (-M1 → Portal)", 4.4, "left", c=GY)
    # Portal
    s.rect(290, 222, 350, 266, fill="#fffdf2", lw=1.3)
    s.t(320, 269.5, "Portalwagen (Gantry)", 6.4, w="bold")
    s.circ(300, 218, 3.2, fc="#ffffff"); s.circ(340, 218, 3.2, fc="#ffffff")
    s.t(320, 217.0, "", 4)
    box(294, 224, 312, 262, "", fill="#ffffff")
    s.t(303, 243, "-X4 Klemmkasten\n(Keramikklemmen)", 5.0, w="bold", rot=90)
    box(316, 224, 346, 240, "-M2/-M3 (-M4 Option)", "Servos DS3218 180°\n-M4 nicht bestückt", fill="#ffffff", tsize=4.5, ssize=4.2)
    s.t(331, 241.6, "Schleife Si hochflex. -X4 ↔ -X6/-X7", 3.9, c=GY)
    box(316, 244, 346, 264, "Balkenträger (heiß)", "-X6 Keramikklemme · -X7 TC-Stecker\n-E1 800 W · -B3 TC Typ K (MI)\n-F10 Bimetall 160 °C (Öffner)\nPE: Stehbolzen → Nickelleiter", fill="#fff6f0", c=BR, tsize=4.9, ssize=3.9)
    s.t(320, 276.0, "", 4)
    s.t(352, 218.5, "POM-Laufrollen\n(elektrisch isolierend)", 4.6, "left", c=RD)
    # PE-Konzept
    s.rect(356, 224, 408, 266, fill="#f4fbf4", ls="--", lw=0.8, c=GN)
    s.t(358, 262.5, "PE-Konzept", 5.8, "left", w="bold", c=GN)
    s.t(358, 259, "Rahmen ↔ PE-Schiene (W14)\nPortalbleche ↔ PE nur über\nW6 (POM isoliert!)\nBalkenträger ↔ Portalbleche (W23)\nBalken: Edelstahl-M4 → Nickel-\nleiter W22 → -X6:3 → W18 → -X4:3\nHeizbettplatte ↔ W15\nJeder Metallteil explizit an PE", 4.3, "left", "top")

    # Schleppkette
    s.rect(225, 222, 290, 254, fill="#f0f0f0", ls="--", lw=0.8, c=GY)
    s.t(257.5, 257.5, "Schleppkette (Festpunkt Rahmenmitte)", 5.2, c=GY, w="bold")
    s.t(257.5, 266.0, "enthält W5…W10, W20 (+ opt. Handstück-\nleitungen der Heißluftstationen)", 4.4, c=GY)
    chain = [(250, "W20", RD, 1.2, "-F10 Bimetall 2×0,5", 150), (246, "W5", BR, 1.6, "Heizer Si 3G1,0", 150), (242, "W6", GN, 1.6, "PE 1×2,5", 172),
             (238, "W7", TCG, 1.2, "TC Typ K 2×0,5", 194), (234, "W8", OR, 1.2, "Servo FLUX", 150),
             (230, "W9", OR, 1.2, "Servo LOT", 172), (226, "W10", OR, 1.2, "Servo NIEDERH. (Option)", 194)]
    for (y, wn, col, lw, txt, xl) in chain:
        if wn == "W6":
            s.pe([(115, y), (294, y)], 1.4)
        else:
            s.ln([(115, y), (294, y)], col, lw)
        s.circ(115, y, 0.8); s.circ(294, y, 0.8)
        s.t(xl, y, wn + " " + txt, 4.3, "left", c=col if wn != "W6" else GN, bg=True)
    # Weitere Leitungen
    s.ln([(115, 211), (130, 211)], BK, 1.0); s.t(118, 213.2, "W11", 4.3, "left", bg=True)
    s.ln([(115, 196), (190, 196)], OR, 1.0); s.t(122, 196, "W12 (HOME)", 4.3, "left", bg=True)
    s.ln([(115, 186), (380, 186), (380, 190)], OR, 1.0); s.t(122, 186, "W13 (END)", 4.3, "left", bg=True)
    s.pe([(115, 178), (176, 178), (176, 205)], 1.4); s.t(122, 178, "W14 PE 1×4", 4.3, "left", c=GN, bg=True)
    s.t(172, 181.5, "PE", 4.3, "left", c=GN)
    s.ln([(115, 174), (260, 174), (260, 166)], TCG, 1.0, "--"); s.t(122, 174, "W16 TC (opt.)", 4.3, "left", c=TCG, bg=True)
    s.ln([(115, 170), (240, 170), (240, 166)], BR, 1.2, "--"); s.t(122, 170, "W15 Heizbett (opt.)", 4.3, "left", c=BR, bg=True)
    for y in (211, 196, 186, 178, 174, 170):
        s.circ(115, y, 0.8)
    # Bett
    s.rect(215, 125, 385, 166, fill="#fafafa", ls="--", lw=0.9, c=GY)
    s.t(217, 162.5, "Option A: Heizbett (feststehend)", 5.8, "left", w="bold", c=GY)
    s.t(217, 157, "-K3 · -E2 Heizmatten 4 × 250 W · -F6 Bimetall 130 °C (Öffner) · -B4 TC Typ K → -A2\nBettplatte an PE", 4.8, "left", "top")
    s.t(217, 145, "ODER", 5.8, "left", w="bold", c=GY)
    s.t(217, 141, "Option B: 3 Heißluftstationen (je bis 700 W) an Steckdose -X5 im Schaltschrank (über -K3);\nHandstückleitungen (W17, herstellerseitig) in der Schleppkette zum Portal", 4.8, "left", "top")
    s.t(217, 130, "(Heizbett und Heißluft nie gleichzeitig; Schütz -K3 schaltet nur eine Variante)", 4.6, "left", c=GY)

    # ---- Kabelübersicht ----
    s.t(215, 116, "Leitungsübersicht (Kurzform – vollständige Liste in Elektrokonzept.md)", 6.0, "left", w="bold")
    rows = [
        ("W1", "-X0 → -Q1", "H05VV-F 3G1,5 mm², Schuko 16 A, ≈ 2 m"),
        ("W2", "-X2 → Bedienfeld (S0, S1, S2)", "YSLY-JZ 5G0,75, ≈ 1,5 m"),
        ("W3", "-X2 → Bedienfeld (S3…S7, P1)", "LiYCY 12×0,25, ≈ 1,5 m"),
        ("W4", "-X1 → -H1", "H05VV-F 3G0,75, ≈ 1,5 m"),
        ("W5", "-X1 → -X4 (Heizer L, N, PE)", "Silikon 3G1,0, Kette, ≈ 3,5 m"),
        ("W6", "PE-Schiene → -X4 (Portal-PE)", "1×2,5 gn-ge flexibel, ≈ 3,5 m"),
        ("W7", "-A1 → -X4:5/6 (→ W19 → -X7)", "Thermoleitung Typ K 2×0,5, ≈ 3,5 m"),
        ("W8–10", "-X3 → -X4 (Servos -M2…-M4)", "je 3×0,5 Kettenleitung, ≈ 3,5 m (M4 Option)"),
        ("W11", "-X3 → -M1", "LiYCY 4×0,5, ≈ 1 m"),
        ("W12 / W13", "-X3 → -B1 / -B2", "je 2×0,25, ≈ 1 m / ≈ 3 m"),
        ("W14", "PE-Schiene → Rahmen", "H07V-K 1×4 gn-ge, ≈ 1 m"),
        ("W15", "-X1 → Heizbett (opt.)", "Silikon 3G1,0, ≈ 2 m"),
        ("W16", "-A2 → -B4 (opt.)", "Thermoleitung Typ K 2×0,5, ≈ 2 m"),
        ("W17", "Heißluft-Handstücke (opt.)", "Herstellerleitung"),
        ("W18", "-X4:1…3 → -X6:1…3 (Heizer, PE)", "Silikon hochflexibel 3G1,0, Schleife, ≈ 0,4 m"),
        ("W19", "-X4:5/6 → -X7 (TC-Stecker, -B3)", "Thermoleitung Typ K hochflex. 2×0,5, ≈ 0,4 m"),
        ("W20", "-X3:20/21 → -X4:7/8 (-F10)", "Kettenleitung 2×0,5, ≈ 3,5 m"),
        ("W21", "-X4:7/8 → -X6:4/5 (-F10)", "Silikon hochflexibel 2×0,5, ≈ 0,4 m"),
        ("W22", "Balken-Stehbolzen → -X6:3", "Nickel/Glasseide ≥ 400 °C 1×1,0, ≈ 0,2 m"),
        ("W23", "Balkenträger ↔ Portalbleche", "1×2,5 gn-ge hochflexibel, ≈ 0,3 m"),
    ]
    for i, (a, b, c) in enumerate(rows):
        y = 111 - i * 3.7
        s.t(216, y, a, 4.6, "left", w="bold")
        s.t(238, y, b, 4.6, "left")
        s.t(310, y, c, 4.6, "left")

    # ---- Beschriftungen Lage ----
    s.t(395, 224, "", 4)
    s.t(398, 195, "freies\nEnde", 4.4, "right", c=GY, st="italic") if False else None
    s.t(16, 36, "Legende:", 5.2, "left", w="bold")
    xs = 34
    for c, n in ((BR, "230 V L / Heizerleitung"), (GN, "PE (grün-gelb)"), (TCG, "Thermoleitung K"), (OR, "Signal / Servo"), (RD, "24 V")):
        if c == GN:
            s.pe([(xs, 36), (xs + 8, 36)], 1.4)
        else:
            s.ln([(xs, 36), (xs + 8, 36)], c, 1.4)
        s.t(xs + 10, 36, n, 4.8, "left")
        xs += 14 + 1.5 * len(n) + 6
    s.t(16, 31.5, "Schaltschrank am Motorende, Bedienfeld an der Vorderseite, Portal-Klemmkasten -X4 auf dem Wagen. Längen sind Schätzwerte (Entwurf).", 4.6, "left", c=GY)
    return s
