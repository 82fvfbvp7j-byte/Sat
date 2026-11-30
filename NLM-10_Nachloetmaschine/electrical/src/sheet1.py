from sdlib import *


def sheet1(total=4):
    s = Sheet(1, total, "230-V-Leistungskreise")
    s.t(12, 288, "Blatt 1 – 230 V AC Netzeinspeisung und Leistungskreise (1~ N PE, 50 Hz, Schuko 16 A)", 9.5, "left", w="bold")

    yL, yN, yPE = 262, 250, 238
    yNb, yPb = 64, 52

    # ---- Netzstecker X0 ----
    s.rect(14, 230, 32, 272)
    s.t(23, 267, "-X0", 7, w="bold")
    s.t(23, 255, "Schuko-\nStecker\n16 A", 5.6)
    for y, n in ((yL, "L"), (yN, "N"), (yPE, "PE")):
        s.t(28.5, y, n, 5.4)
        s.circ(32, y, 1.0)
    s.ln([(32, yL), (47, yL)], BR, 1.4)
    s.ln([(32, yN), (47, yN)], BL, 1.4)
    s.pe([(32, yPE), (116, yPE)])
    s.t(40, yL + 2.0, "br", 5, c=BR)
    s.t(40, yN + 2.0, "bl", 5, c=BL)
    s.t(40, yPE + 2.0, "gn-ge", 5, c=GN)
    s.t(14, 225.5, "W1: H05VV-F 3G1,5 mm², ≈ 2 m (Netzanschlussleitung)", 5.6, "left")

    # ---- Q1 Hauptschalter ----
    s.contact(52, yL, "NO", vert=False, n1="1", n2="2")
    s.contact(52, yN, "NO", vert=False, n1="3", n2="4")
    s.ln([(47, yL), (47, yL)], BR)
    s.ln([(57, yL), (72, yL)], BR, 1.4)
    s.ln([(57, yN), (72, yN)], BL, 1.4)
    s.ln([(53.2, yL - 1.8), (53.2, yN + 1.8)], GY, 0.8, "--")
    s.ln([(53.2, 256), (61, 256)], GY, 0.8, "--")
    s.ln([(61, 253.6), (61, 258.4)], BK, 1.0)
    s.lab(41, 272.5, "-Q1", "Hauptschalter 2-polig,\nabschließbar, 20 A")

    # ---- F1 RCBO ----
    s.rect(72, 244, 98, 268)
    s.t(85, 264.4, "-F1", 7, w="bold")
    s.t(85, 253.4, "RCBO 1P+N\nC16 · 30 mA\nTyp A", 5.6)
    s.t(74.5, yL + 2.0, "1", 5.2); s.t(95.5, yL + 2.0, "2", 5.2)
    s.t(74.5, yN + 2.0, "N", 5.2); s.t(95.5, yN + 2.0, "N", 5.2)
    s.ln([(98, yL), (116, yL)], BR, 1.4)
    s.ln([(98, yN), (116, yN)], BL, 1.4)
    s.circ(74, yL, 0.9); s.circ(74, yN, 0.9); s.circ(96, yL, 0.9); s.circ(96, yN, 0.9)

    # ---- X1 Verteilung ----
    for y, lbl in ((yL, "X1:1…4"), (yN, "X1:5…9"), (yPE, "X1:10…15")):
        s.rect(114.5, y - 2.2, 118.5, y + 2.2, fill="#e8e8e8")
        s.t(116.5, y + 4.0, lbl, 5.4, bold if False else "center") if False else s.t(116.5, y + 4.2, lbl, 5.4)
    s.t(116.5, 275.5, "-X1 Netzklemmen (Verteilung)", 6.4, w="bold")

    # Sammelschienen
    s.ln([(118.5, yL), (404, yL)], BR, 1.6)
    s.ln([(118.5, yN), (134, yN), (134, yNb), (404, yNb)], BL, 1.6)
    s.pe([(118.5, yPE), (124, yPE), (124, yPb), (404, yPb)])
    s.t(142, yL + 2.2, "L – Sammelschiene (braun)", 5.6, "left", c=BR)
    s.t(140, yNb + 2.4, "N – Sammelschiene (blau)", 5.6, "left", c=BL)
    s.t(128, yPb - 2.6, "PE – Sammelschiene (grün-gelb)", 5.6, "left", c=GN)
    s.dot(124, yPE, GN)

    # ---- G1: F2 + Netzteil ----
    gx = 163
    s.dot(gx, yL, BR)
    s.ln([(gx, yL), (gx, 254.5)], BR, 1.2)
    s.fuse(gx, 250)
    s.ln([(gx, 245.5), (gx, 215)], BR, 1.2)
    s.lab(gx + 4, 250, "-F2", "2 A T")
    s.t(gx - 3, 238, "br 0,75", 5, "right", c=BR)
    p = s.dev(146, 160, 180, 215, "-G1", "Netzteil 24 V DC\n150 W / 6,5 A\nMean Well\nHDR-150-24",
              ports=[("L", "T", gx, "L"), ("N", "B", gx, "N"), ("PE", "L", 172, "PE"),
                     ("P", "R", 200, "+V"), ("M", "R", 172, "−V")], ty=210)
    s.ln([(gx, 160), (gx, yNb)], BL, 1.2)
    s.dot(gx, yNb, BL)
    s.t(gx + 2.5, 108, "bl 0,75", 5, "left", c=BL)
    s.pe([(146, 172), (124, 172)], 1.4)
    s.dot(124, 172, GN)
    s.ln([(180, 200), (183, 200)], RD, 1.2)
    s.ln([(180, 172), (183, 172)], BL, 1.2)
    s.flag(183, 200, "+24 V ▶ Bl. 2")
    s.flag(183, 172, "0 V ▶ Bl. 2")
    s.t(190, 204.3, "rt 1,0", 5, c=RD); s.t(190, 176.3, "bl 1,0", 5, c=BL)

    # ---- F5 -> A1 / A2 ----
    lx, nx = 214, 206
    s.dot(lx, yL, BR)
    s.ln([(lx, yL), (lx, 254.5)], BR, 1.2)
    s.fuse(lx, 250)
    s.lab(lx + 4, 250, "-F5", "1 A T")
    s.ln([(lx, 245.5), (lx, 140)], BR, 1.2)
    s.ln([(lx, 236), (222, 236)], BR, 1.2); s.dot(lx, 236, BR)
    s.ln([(lx, 140), (222, 140)], BR, 1.2); s.dot(lx, 140, BR)
    s.ln([(nx, yNb), (nx, 200), (222, 200)], BL, 1.2); s.dot(nx, yNb, BL)
    s.ln([(nx, 106), (222, 106)], BL, 1.2); s.dot(nx, 106, BL)

    # A1
    a1 = s.dev(222, 190, 262, 242, "-A1", "PID Lötbalken\nOmron E5CC-QX2ASM-800\nTyp K · SP 370 °C · AL1 395 °C",
               ports=[("L", "L", 236, "L (1)"), ("N", "L", 200, "N (2)"),
                      ("O1", "R", 205, "OUT1 +"), ("O2", "R", 198, "OUT1 −"),
                      ("AL1", "B", 230, "AL1"), ("AL2", "B", 238, "AL2"),
                      ("T1", "B", 246, "TC+"), ("T2", "B", 254, "TC−")], ty=238)
    # Staffel der Fahnen unter A1
    stair = {"AL1": (230, 172, "AL1 ▶ Bl. 2"), "AL2": (238, 177.5, "AL2 ▶ Bl. 2"),
             "T1": (246, 183, "◀ X4:5 (W7)"), "T2": (254, 188, "◀ X4:6 (W7)")}
    for k, (px, py, txt) in stair.items():
        col = TCG if k.startswith("T") else (OR if k.startswith("AL") else BK)
        s.ln([(px, 190), (px, py), (px + 2, py)], col, 1.0)
        s.flag(px + 2, py, txt, "R", size=5.0, wid=15 if k.startswith("T") else None)
    # OUT1 -> U1 Eingang
    s.ln([(262, 205), (285, 205), (285, 190), (287, 190)], OR, 1.0)
    s.ln([(262, 198), (280, 198), (280, 178), (287, 178)], OR, 1.0)
    # A2 (optional)
    a2 = s.dev(222, 100, 262, 146, "-A2 (optional)", "PID Heizbett\nOmron E5CC\nTyp K · SP Bett",
               ports=[("L", "L", 140, "L (1)"), ("N", "L", 106, "N (2)"),
                      ("O1", "R", 133, "OUT1 +"), ("O2", "R", 126, "OUT1 −"),
                      ("AL1", "B", 230, "AL1"), ("AL2", "B", 238, "AL2"),
                      ("T1", "B", 246, "TC+"), ("T2", "B", 254, "TC−")], ty=142, dashed=True)
    stair2 = {"AL1": (230, 78, "AL1 ▶ Bl. 2"), "AL2": (238, 83.5, "AL2 ▶ Bl. 2"),
              "T1": (246, 89, "◀ TC+ (B4)"), "T2": (254, 94.5, "◀ TC− (B4)")}
    for k, (px, py, txt) in stair2.items():
        col = TCG if k.startswith("T") else (OR if k.startswith("AL") else BK)
        s.ln([(px, 100), (px, py), (px + 2, py)], col, 1.0)
        s.flag(px + 2, py, txt, "R", size=5.0)
    s.ln([(262, 133), (268, 133)], OR, 1.0); s.flag(268, 133, "OUT1+ ▶ U2", "R", size=5.0)
    s.ln([(262, 126), (268, 126)], OR, 1.0); s.flag(268, 126, "OUT1− ▶ U2", "R", size=5.0)

    # ---- Heizkreis Loetbalken (x=300) ----
    hx = 300
    s.dot(hx, yL, BR)
    s.ln([(hx, yL), (hx, 254.5)], BR, 1.4)
    s.fuse(hx, 250)
    s.lab(hx + 4, 250, "-F3", "6,3 A T")
    s.ln([(hx, 245.5), (hx, 231)], BR, 1.4)
    s.contact(hx, 226, "NO", n1="1", n2="2")
    s.lab(hx + 7, 233, "-K1", "Pol 1 (S) – L")
    s.ln([(hx, 221), (hx, 205)], BR, 1.4)
    s.t(hx - 3, 238, "br 1,0", 5, "right", c=BR)
    # H1 Abzweig
    s.dot(hx, 213, BR)
    s.ln([(hx, 213), (343, 213), (343, 206)], BR, 1.2)
    s.term(343, 206, "X1:26", -3.5, 0, "right")
    s.ln([(343, 205), (343, 189)], BR, 1.2)
    s.rect(317, 164, 350, 198, fill="#fafafa", ls="--", lw=0.7)
    s.t(319, 195, "Bedienfeld", 5.2, "left", c=GY)
    s.t(319, 186, "-H1", 6.6, "left", w="bold")
    s.t(319, 182.6, "Heizung\naktiv", 5.0, "left", "top")
    s.t(319, 167.5, "W4 3G0,75 (+PE X1:28)", 4.4, "left")
    s.lamp(343, 185, 3.8)
    s.ln([(343, 181.2), (343, 156), (343, yNb)], BL, 1.2)
    s.term(343, 156, "X1:27", -3.5, 0, "right")
    s.dot(343, yNb, BL)
    # U1
    u1 = s.dev(287, 165, 313, 205, "-U1", "SSR 25 A\nIn 4–32 V DC\nm. Kühlkörper",
               ports=[("L1", "T", hx, ""), ("T1", "B", hx, ""), ("A1", "L", 190, "+"), ("A2", "L", 178, "−")], ty=200)
    s.t(hx + 1.8, 202.6, "1/L1", 4.6, "left"); s.t(hx + 1.8, 167.6, "2/T1", 4.6, "left")
    s.ln([(hx, 165), (hx, 158)], BR, 1.4)
    s.term(hx, 158, "X1:20", -3.5, 0, "right")
    # Portal
    s.rect(282, 82, 330, 152, fill="#fafafa", ls="--", lw=0.7)
    s.t(328, 149.5, "Portalwagen", 5.2, "right", c=GY)
    s.t(328, 146.0, "Klemmkasten -X4", 5.2, "right", c=GY)
    s.ln([(hx, 158), (hx, 146)], BR, 1.4)
    s.t(hx + 3, 155, "W5: Silikon 3G1,0 (Schleppkette)", 4.6, "left")
    s.term(hx, 146, "X4:1", -3.5, 0, "right")
    # Balkentraeger (heisse Seite) mit Keramikklemme -X6
    s.rect(286, 91, 320, 142, fill="#fff6f0", ls="--", lw=0.8, c=BR)
    s.t(288.3, 116, "Balkenträger (heiß) – Keramikklemme -X6", 4.4, "center", c=BR, rot=90)
    s.ln([(hx, 146), (hx, 136)], BR, 1.4)
    s.t(hx + 3, 142.5, "W18 Schleife", 4.4, "left", c=GY)
    s.term(hx, 136, "X6:1", 3.5, 0, "left")
    s.ln([(hx, 136), (hx, 126)], BR, 1.4)
    s.t(hx + 3, 131, "Anschlussdrähte\n250 mm Glasseide", 4.4, "left")
    s.dev(290, 100, 310, 126, "-E1", "800 W\nHeizpatrone", ty=122, tsize=7.0, ssize=5.0)
    s.ln([(hx, 100), (hx, 94)], BL, 1.4)
    s.term(hx, 94, "X6:2", 3.5, 0, "left")
    s.ln([(hx, 94), (hx, 86)], BL, 1.4)
    s.t(hx + 3, 89.5, "W18 Schleife", 4.4, "left", c=GY)
    s.term(hx, 86, "X4:2", -3.5, 0, "right")
    s.ln([(hx, 86), (hx, 78)], BL, 1.4)
    s.term(hx, 78, "X1:21", -3.5, 0, "right")
    # K1 zweiter Hauptkontakt im N-Leiter (allpolig)
    s.ln([(hx, 78), (hx, 75)], BL, 1.4)
    s.contact(hx, 70, "NO", n1="3", n2="4")
    s.lab(hx + 7, 71, "-K1", "Pol 2 (S) – N")
    s.ln([(hx, 65), (hx, yNb)], BL, 1.4)
    s.dot(hx, yNb, BL)
    # PE: Stehbolzen im Balken -> Nickelleiter -> X6:3 -> hochflexibel -> X4:3
    s.pe([(310, 107), (326, 107), (326, yPb)], 1.4)
    s.term(320, 107, "X6:3", 0, 2.6)
    s.term(326, 107, "X4:3", 0, -2.8)
    s.t(304.5, 107.5, "PE", 5, "left")
    s.t(324.5, 98, "Nickel/GF\n≥ 400 °C", 4.2, "right", c=GN, bg=False) if False else None
    s.term(326, 76, "X1:22", 3.5, 0, "left")
    s.dot(326, yPb, GN)

    # ---- Heizbettkreis (optional) ----
    bx = 372
    s.rect(354, 66, 406, 270, fill=None, ls="--", lw=0.8, c=GY)
    s.t(356, 266.5, "Option A: Heizbett\n(statt Heißluft) mit -K3", 5.4, "left", c=GY, w="bold")
    s.dot(bx, yL, BR)
    s.ln([(bx, yL), (bx, 254.5)], BR, 1.4)
    s.fuse(bx, 250)
    s.lab(bx + 4, 250, "-F4", "6,3 A T")
    s.ln([(bx, 245.5), (bx, 231)], BR, 1.4)
    s.contact(bx, 226, "NO", n1="1", n2="2")
    s.lab(bx + 7, 233, "-K3", "Pol 1 (S) – L")
    s.ln([(bx, 221), (bx, 205)], BR, 1.4)
    s.dev(359, 165, 385, 205, "-U2", "SSR 25 A\nmit Kühlkörper",
          ports=[("L1", "T", bx, ""), ("T1", "B", bx, ""), ("A1", "R", 190, "+"), ("A2", "R", 178, "−")], ty=201)
    s.ln([(385, 190), (388, 190)], OR); s.flag(388, 190, "◀ A2 OUT1+", "R", size=4.8, wid=15)
    s.ln([(385, 178), (388, 178)], OR); s.flag(388, 178, "◀ A2 OUT1−", "R", size=4.8, wid=15)
    s.ln([(bx, 165), (bx, 152)], BR, 1.4)
    s.term(bx, 152, "X1:23", 3.5, 0, "left")
    s.ln([(bx, 152), (bx, 143)], BR, 1.4)
    s.contact(bx, 138, "NC", n1=None, n2=None)
    s.lab(bx + 6, 138, "-F6", "Bimetall-\nthermostat\n130 °C (Ö)")
    s.ln([(bx, 133), (bx, 123)], BR, 1.4)
    s.dev(359, 92, 385, 123, "-E2", "Heizmatten\n4 × 250 W\nparallel", ty=119, ssize=5.0)
    s.ln([(bx, 92), (bx, 86)], BL, 1.4)
    s.term(bx, 86, "X1:24", 3.5, 0, "left")
    s.ln([(bx, 86), (bx, 80)], BL, 1.4)
    s.contact(bx, 75, "NO", n1="3", n2="4")
    s.lab(bx + 7, 76, "-K3", "Pol 2 (S) – N")
    s.ln([(bx, 70), (bx, yNb)], BL, 1.4)
    s.dot(bx, yNb, BL)
    s.pe([(385, 105), (397, 105), (397, yPb)], 1.4)
    s.term(397, 76, "X1:25", 3.5, 0, "left") if False else None
    s.t(395.5, 79.5, "X1:25", 4.5, "right")
    s.circ(397, 76, 1.0)
    s.dot(397, yPb, GN)
    s.t(387, 109, "PE Bett", 4.8, "left")
    s.t(bx - 3, 80, "W15: Silikon 3G1,0", 4.6, "right") if False else None

    # ---- K1 / K3 getrennte Schuetze ----
    s.t(306, 223.0, "-K1 (Heizer) und -K3 (Option):", 4.6, "left", c=GY)
    s.t(306, 219.5, "getrennte Schütze, Spulen parallel (Bl. 2)", 4.6, "left", c=GY)

    # ---- Variante B: Heissluft ----
    s.rect(14, 90, 112, 218, fill=None, ls="--", lw=0.8, c=GY)
    s.t(16, 214.5, "Option B: Heißluft statt Heizbett", 5.8, "left", w="bold", c=GY)
    s.t(16, 209, "-K3 (Pol 1 L, Pol 2 N) schaltet Steckdose -X5\n(Heizbett ODER Heißluft – nicht beides)", 5.2, "left", "top")
    s.flag(18, 191, "L-Schiene", "R", size=5.0, wid=17)
    s.ln([(35, 191), (46, 191), (46, 186)], BR, 1.2)
    s.fuse(46, 181.5)
    s.lab(50, 182, "-F4", "LS C16\n(statt 6,3 A T)")
    s.ln([(46, 177), (46, 166)], BR, 1.2)
    s.contact(46, 161, "NO", n1="1", n2="2")
    s.lab(52, 161, "-K3", "Pol 1 (L)")
    s.ln([(46, 156), (46, 139)], BR, 1.2)
    s.dev(24, 112, 74, 139, "-X5", "Steckdose 230 V/16 A\n3 Heißluftstationen\n3 × 700 W (nur C16, 1,5 mm²)", ty=135,
          ports=[("L", "T", 46, ""), ("N", "B", 40, ""), ("PE", "B", 52, "")])
    s.ln([(40, 112), (40, 109)], BL, 1.2)
    s.contact(40, 104, "NO", n1="3", n2="4")
    s.lab(34, 104, "-K3", "Pol 2 (N)", ha="right")
    s.ln([(40, 99), (40, 95)], BL, 1.2)
    s.flag(40, 94.5, "N-Schiene", "R", size=4.8, wid=15)
    s.ln([(52, 112), (52, 101)], GN, 1.2)
    s.flag(52, 100.5, "PE-Schiene", "R", size=4.8, wid=16)
    s.t(16, 93.5, "Σ ≤ 2,1 kW (9,1 A) + Grundlast; Heißluft-Schlauch/Handstück im Portal", 4.6, "left") if False else None

    # ---- Legende / Hinweise ----
    s.t(16, 84, "Legende", 6.0, "left", w="bold")
    ly = 79.5
    for i, (c, name) in enumerate([(BR, "L / geschaltetes L' (braun)"), (BL, "N / 0 V (blau)"),
                                   (GN, "PE (grün-gelb)"), (OR, "Steuersignal 12 V (E5CC OUT1)"), (TCG, "Thermoleitung Typ K")]):
        yy = ly - i * 4.6
        if c == GN:
            s.pe([(16, yy), (30, yy)], 1.4)
        else:
            s.ln([(16, yy), (30, yy)], c, 1.4)
        s.t(32, yy, name, 5.2, "left")
    s.t(16, 56, "Querverweise: ▶ = weiter auf Blatt …   ○ = Klemme (X1…X4)   gestrichelt = optional / Gerätegrenze", 5.0, "left", c=GY)
    s.t(16, 39.0,
        "Heizkreis Lötbalken ALLPOLIG geschaltet (R2-08): L über -F3 → -K1 Pol 1 → -U1 → -E1 → -K1 Pol 2 → N. Grund: Der Schuko-Stecker ist verpolbar; "
        "ein einpoliges Schalten könnte den Heizer im Neutralleiter trennen, die Patrone läge dann auch bei „Aus“/NOT-HALT an Netzspannung gegen Erde.\n"
        "Heizbett und Heißluft haben ein eigenes Schütz -K3 (Spule 24 V DC parallel zur -K1-Spule, gleiche Sicherheitskette, 2 Pole L + N); Heizbett ODER Heißluft, nie beides. "
        "Heißluft (3 × 700 W) nur mit C16 und 1,5 mm².\n"
        "-F1: RCBO Typ A, C16, 30 mA. Netzleitung 3G1,5 mm², Schuko 16 A. -A1/-A2: nur Omron E5CC-QX2ASM-800 oder E5CC-QX2ABM-000 (Q = Spannungsausgang für SSR) – "
        "NICHT die CX- (Strom) oder RX-Variante (Relais)!\n"
        "Alle Leiter H07V-K bzw. Silikonleitung; 230-V-Leiter innen 1,0–1,5 mm². Gerätepins von A1/A2 funktionsbezogen – Klemmennummern lt. Omron-E5CC-Handbuch ergänzen. "
        "-U1/-U2 auf gemeinsamem Kühlkörper ≤ 2,5 K/W (siehe Elektrokonzept.md).",
        5.0, "left", "center", GY)
    return s
