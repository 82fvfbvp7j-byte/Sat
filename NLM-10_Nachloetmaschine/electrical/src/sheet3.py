from sdlib import *


def bar_up(s, x, y, text, c=RD):
    s.ln([(x - 3, y), (x + 3, y)], c, 1.2)
    s.t(x, y + 2.0, text, 5.0, c=c)


def bar_left(s, x, y, text, c=RD):
    """Netzmarke links eines Leiters: senkrechter Strich + Text"""
    s.ln([(x, y - 1.8), (x, y + 1.8)], c, 1.2)
    s.t(x - 1.6, y, text, 4.8, "right", c=c)


def sheet3(total=4):
    s = Sheet(3, total, "ESP32, TMC2209, Servos, Ein-/Ausgänge")
    s.t(12, 288, "Blatt 3 – Steuerung: ESP32-DevKitC (-A3), TMC2209 (-A4), Motor -M1, Servos -M2…-M4, Taster, Geber, Display", 9.5, "left", w="bold")

    ys = [248 - 16.5 * i for i in range(11)]   # Zeilen
    ex1, ex2 = 165, 235
    # ---------- ESP32 ----------
    s.rect(ex1, 62, ex2, 258)
    s.t(200, 253, "-A3  ESP32-DevKitC", 7.5, w="bold")
    s.t(200, 246, "3,3-V-Logik, GPIO nicht 5-V-tolerant", 4.8, c=GY)
    left = [("GPIO36", "ESTOP_OK", True), ("GPIO39", "TEMP_OK", True), ("GPIO32", "HOME", False),
            ("GPIO33", "END", False), ("GPIO13", "START", False), ("GPIO14", "STOP", False),
            ("GPIO16", "JOG−", False), ("GPIO17", "JOG+", False), ("GPIO4", "ENC_A", False),
            ("GPIO34", "ENC_B", True), ("GPIO35", "ENC_SW", True)]
    # Gruppen (Quelle)
    s.rect(62, 226, 112, 255.5, fill="#fafafa", ls="--", lw=0.7)
    s.t(62, 257.4, "Schaltschrank intern", 4.8, "left", c=GY)
    s.rect(62, 193.5, 112, 222, fill="#fafafa", ls="--", lw=0.7)
    s.t(62, 223.9, "Feldseite (-X3): Endschalter", 4.8, "left", c=GY)
    s.rect(62, 75, 112, 189.5, fill="#fafafa", ls="--", lw=0.7)
    s.t(62, 191.4, "Bedienfeld (-X2)", 4.8, "left", c=GY)
    srcs = [("-K2 23/24 (Bl. 2)", "NO", False, None), ("-A1 AL2 (Bl. 2)", "NO", False, None),
            ("-B1 HOME (Öffner)", "NC", False, "X3:5"), ("-B2 END (Öffner)", "NC", False, "X3:7"),
            ("-S3 START", "NO", True, "X2:7"), ("-S4 STOP (Öffner)", "NC", True, "X2:8"),
            ("-S5 JOG−", "NO", True, "X2:9"), ("-S6 JOG+", "NO", True, "X2:10"),
            ("-S7 Geber A", "NO", False, "X2:11"), ("-S7 Geber B", "NO", False, "X2:12"),
            ("-S7 Taster (Push)", "NO", True, "X2:13")]
    gndt = [None, None, "X3:6", "X3:8", "X2:6", "X2:6", "X2:6", "X2:6", "X2:6", "X2:6", "X2:6"]
    for i, (pin, name, ext) in enumerate(left):
        y = ys[i]
        s.circ(ex1, y, 0.9)
        s.t(ex1 + 1.6, y, pin, 5.0, "left")
        # Signalleitung
        s.ln([(95, y), (ex1, y)], OR, 1.0)
        s.t(131, y + 2.0, name, 5.4, w="bold")
        if ext:
            s.dot(150, y, OR)
            s.ln([(150, y), (150, y + 2.5)], OR, 1.0)
            s.rect(148.5, y + 2.5, 151.5, y + 9.5)
            s.ln([(150, y + 9.5), (150, y + 11)], BK, 1.0)
            bar_up(s, 150, y + 11, "+3V3", RD)
            s.t(153, y + 6, "10 k", 4.6, "left")
        # Kontakt
        lab, kind, push, term = srcs[i]
        s.ln([(68, y), (85, y)], BK, 1.0)
        s.contact(90, y, kind, vert=False, push=push)
        s.t(90, y + 5.2, lab, 5.0)
        if gndt[i]:
            s.term(68, y, None)
            s.t(68, y + 3.0, gndt[i], 4.4)
        s.gnd(68, y)
        if term:
            s.term(112, y, None)
            s.t(109, y + 3.0, term, 4.4, "right")
    s.t(98, 265.5, "Eingänge (alle gegen 0 V schaltend)", 5.6, "left", w="bold")
    s.t(98, 262.0, "Öffner/Taster mit Pull-up (extern 10 k bzw. intern)", 4.8, "left", c=GY)

    # ---------- TMC2209 ----------
    s.dev(275, 184, 335, 258, "-A4  TMC2209", "Schrittmotortreiber\n(1/8-Schritt, interpol.)",
          ports=[("STEP", "L", 248, "STEP"), ("DIR", "L", 231.5, "DIR"), ("EN", "L", 215, "EN"),
                 ("VIO", "L", 206, "VIO"), ("MS1", "L", 196, "MS1"), ("MS2", "L", 189, "MS2"),
                 ("VM", "T", 295, "VM"), ("GND", "T", 308, "GND"),
                 ("A1", "R", 246, "A1"), ("A2", "R", 238, "A2"), ("B1", "R", 230, "B1"), ("B2", "R", 222, "B2")], ty=249.5)
    for (rowi, nm) in ((0, "STEP"), (1, "DIR"), (2, "EN")):
        y = ys[rowi + 0] if False else [248, 231.5, 215][rowi]
        s.ln([(ex2, y), (275, y)], OR, 1.0)
        s.circ(ex2, y, 0.9)
    s.t(200 + 55, 250.2, "STEP", 5.0, "center", w="bold") if False else None
    for y, pin, nm in ((248, "GPIO25", "STEP"), (231.5, "GPIO26", "DIR"), (215, "GPIO27", "EN")):
        s.t(ex2 - 1.6, y, pin, 5.0, "right")
        s.t(255, y + 2.0, nm, 5.4, w="bold")
    s.t(250, 211.5, "EN: low = Treiber an", 4.6, c=GY)
    # VIO, MS
    s.ln([(275, 206), (266, 206), (266, 209)], RD, 1.0)
    bar_up(s, 266, 209, "+3V3", RD)
    s.ln([(275, 196), (266, 196), (266, 189)], BK, 1.0)
    s.dot(266, 196, BK)
    s.ln([(275, 189), (266, 189)], BK, 1.0)
    s.gnd(266, 189)
    s.t(262, 192.5, "MS1/MS2 = GND", 4.4, "right")
    # VM / C1
    s.ln([(295, 258), (295, 277)], RD, 1.4)
    s.flag(295, 277, "VM 24 V ◀ -F8 / -K2 13/14 (Bl. 2)", "L", wid=50)
    s.dot(295, 269, RD)
    s.ln([(295, 269), (299.2, 269)], RD, 1.2)
    s.ln([(299.2, 266), (299.2, 272)], BK, 1.4); s.ln([(300.8, 266), (300.8, 272)], BK, 1.4)
    s.ln([(300.8, 269), (308, 269), (308, 258)], BL, 1.2)
    s.t(300, 274.5, "-C1 100 µF/50 V", 4.8, "left")
    s.t(309.5, 263, "0 V", 4.8, "left", c=BL)
    # Motor
    s.rect(372, 214, 405, 254, fill="#fafafa", ls="--", lw=0.7)
    s.circ(390, 236, 9)
    s.t(390, 236, "M\nNEMA17", 5.6, w="bold")
    s.t(390, 220, "-M1 Schrittmotor\nAntrieb (Motorende)", 4.8)
    cols = [RD, BL, GN, YE]
    for y, nm, xn in ((246, "A1", "X3:1"), (238, "A2", "X3:2"), (230, "B1", "X3:3"), (222, "B2", "X3:4")):
        s.ln([(335, y), (372, y)], BK, 1.0)
        s.term(350, y, None)
        s.t(350, y + 2.6, xn, 4.4)
        s.circ(372, y, 0.9)
        s.t(373.5, y, nm, 4.6, "left")
    s.t(353, 251, "W11: LiYCY 4×0,5 mm², geschirmt, Schirm einseitig PE (≈ 1 m)", 4.6, "center") if False else None
    s.t(340, 256.5, "W11 LiYCY 4×0,5 (Schirm → PE)", 4.6, "left")

    # ---------- Servos ----------
    s.rect(335, 119, 408, 177, fill="#fafafa", ls="--", lw=0.7)
    s.t(337, 174.5, "Portalwagen: Klemmkasten -X4", 4.8, "left", c=GY)
    servos = [(165.5, "-M2", "FLUX", "GPIO18", "10", "11", "12", "W8"),
              (149.0, "-M3", "SOLDER", "GPIO19", "13", "14", "15", "W9"),
              (132.5, "-M4", "HOLDDOWN", "GPIO23", "16", "17", "18", "W10")]
    for (y, mn, fn, gp, n5, ng, nsg, wn) in servos:
        s.circ(ex2, y, 0.9)
        s.t(ex2 - 1.6, y, gp, 5.0, "right")
        s.t(255, y + 2.0, "PWM " + fn, 5.2, w="bold")
        # Leitungen
        yt, yg = y + 4.5, y - 4.5
        s.ln([(ex2, y), (300, y), (345, y)], OR, 1.0)
        s.ln([(292, yt), (345, yt)], RD, 1.0)
        s.ln([(292, yg), (345, yg)], BR, 1.0)
        bar_left(s, 292, yt, "+5 V", RD)
        bar_left(s, 292, yg, "0 V", BL)
        for yy, nx in ((yt, n5), (y, nsg), (yg, ng)):
            s.term(300, yy, None)
            s.term(345, yy, None)
            s.t(303, yy + 1.5, "X3:" + nx, 3.8, "left")
            s.t(342, yy + 1.5, "X4:" + nx, 3.8, "right")
            s.ln([(345, yy), (369, yy)], RD if yy == yt else (OR if yy == y else BR), 1.0)
        s.rect(369, y - 7.5, 405, y + 7.5, ls="--" if mn == "-M4" else "-", c=GY if mn == "-M4" else BK)
        s.circ(369, yt, 0.8); s.circ(369, y, 0.8); s.circ(369, yg, 0.8)
        s.t(370.5, yt, "+", 4.4, "left"); s.t(370.5, y, "S", 4.4, "left"); s.t(370.5, yg, "−", 4.4, "left")
        s.t(388, y + 2.2, mn + (" (Option)" if mn == "-M4" else ""), 6.6, w="bold")
        s.t(388, y - 2.0, ("Servo " + fn.title()) if mn != "-M4" else "nicht bestückt", 4.8)
        s.t(322, y + 7.0, wn + ": 3 × 0,5 mm² (Schleppkette)", 4.4, "center") if False else None
    s.t(322, 178.6, "W8 / W9 / W10: je 3 × 0,5 mm², Kettenleitung, ≈ 3,5 m  (rt +5 V · br 0 V · or PWM)", 4.4, "center") if False else None
    s.t(337, 180.5, "W8/W9/W10: je 3 × 0,5 mm² (Kettenleitung) ≈ 3,5 m;  -C2 1000 µF/10 V im -X4 (empfohlen)", 4.4, "left")
    s.t(337, 186.5, "Servos DS3218 nur 180°-Version; Verlängerungsleitungen 300 mm bis -X4.", 4.4, "left")
    s.t(337, 183.5, "-M4 (Niederhalter): Option, am Prototyp nicht bestückt (Verdrahtung vorhanden).", 4.4, "left")

    # ---------- OLED ----------
    s.rect(335, 78, 408, 114, fill="#fafafa", ls="--", lw=0.7)
    s.t(337, 111.2, "Bedienfeld (-X2)", 4.8, "left", c=GY)
    s.dev(369, 79, 405, 111, "-P1 OLED", "SSD1306 I²C", ports=[], ty=107.5)
    s.circ(ex2, 100, 0.9); s.t(ex2 - 1.6, 100, "GPIO21", 5.0, "right")
    s.circ(ex2, 92, 0.9); s.t(ex2 - 1.6, 92, "GPIO22", 5.0, "right")
    s.t(255, 102.0, "SDA", 5.4, w="bold"); s.t(255, 94.0, "SCL", 5.4, w="bold")
    pins = [(108, "+3V3", "X2:14"), (100, "SDA", "X2:15"), (92, "SCL", "X2:16"), (84, "GND", "X2:6")]
    for (yy, nm, xn) in pins:
        s.circ(369, yy, 0.8)
        s.t(370.5, yy, nm, 4.4, "left")
        s.term(345, yy, None)
        s.t(343, yy + 1.8, xn, 3.8, "right")
        if nm == "+3V3":
            s.ln([(338, yy), (369, yy)], RD, 1.0)
            bar_left(s, 338, yy, "+3V3", RD)
        elif nm == "GND":
            s.ln([(338, yy), (369, yy)], BL, 1.0)
            bar_left(s, 338, yy, "0 V", BL)
        else:
            s.ln([(ex2, yy), (369, yy)], OR, 1.0)
    s.t(300, 96.0, "W3 LiYCY 12×0,25 mm²", 4.4, "center")

    # ---------- Stromversorgung ESP32 ----------
    s.dev(14, 32, 54, 62, "-G2", "DC/DC 24→5 V\nDDR-60G-5", ports=[("P", "R", 55, "+5 V"), ("M", "R", 38, "0 V")], ty=58)
    s.ln([(54, 55), (66, 55)], RD, 1.4)
    s.fuse(71, 55, vert=False)
    s.t(71, 61.0, "-F9  5 A T", 5.8, "center", w="bold")
    s.ln([(75.5, 55), (180, 55)], RD, 1.4)
    s.t(84, 57.5, "+5 V (rt 1,0 mm²)", 4.8, "left", c=RD)
    s.ln([(54, 38), (235, 38)], BL, 1.4)
    s.t(84, 35.5, "0 V / GND gemeinsam (G1, G2, ESP32, TMC2209)", 4.8, "left", c=BL)
    s.circ(180, 62, 0.9); s.t(180, 59.5, "5V", 4.8)
    s.ln([(180, 62), (180, 55)], RD, 1.4); s.dot(180, 55, RD)
    s.circ(200, 62, 0.9); s.t(200, 59.5, "GND", 4.8)
    s.ln([(200, 62), (200, 38)], BL, 1.4); s.dot(200, 38, BL)
    s.circ(220, 62, 0.9); s.t(220, 59.5, "3V3", 4.8)
    s.ln([(220, 62), (220, 50)], RD, 1.0); bar_up(s, 220, 50, "+3V3 (ESP32 → VIO, Pull-ups, OLED)", RD)
    s.t(220, 52.4, "", 4)
    s.dot(54, 38, BL)
    s.ln([(235, 38), (260, 38)], BL, 1.4) if False else None
    s.ln([(54, 38), (54, 38)], BL)

    # ---------- Hinweise ----------
    s.t(252, 75, "Hinweise", 5.8, "left", w="bold")
    notes = [
        "GPIO34/35/36/39 sind reine Eingänge ohne internen Pull-up → externe 10 k nach 3,3 V.",
        "Übrige Eingänge per INPUT_PULLUP; STOP, HOME und END sind Öffner (Drahtbruch = Fehler/Stopp).",
        "TMC2209: MS1 = MS2 = GND → 1/8-Schritt (interpoliert); Strom per Vref einstellen;",
        "   PDN_UART offen; VM nur über NOT-HALT-Relais -K2; Motor nie unter Spannung stecken.",
        "Servo-Versorgung 5 V über -G2/-F9, bewusst nicht über NOT-HALT; -C2 am Klemmkasten -X4.",
        "Servos bleiben bei NOT-HALT bestromt (Kraft ≈ bis 65 N an der Hubnase); Gantry-Abdeckung im Hebelbereich (Risikobeurteilung).",
        "Beim USB-Flashen 5-V-Einspeisung (-F9) trennen oder Schottky-Diode im 5-V-Zweig einfügen.",
        "GPIO-Zuordnung lt. Konzept; Pinbelegung des Modul-Steckers vor Inbetriebnahme prüfen.",
    ]
    for i, n in enumerate(notes):
        s.t(252, 71 - i * 3.5, n, 4.5, "left", c=GY)
    return s
