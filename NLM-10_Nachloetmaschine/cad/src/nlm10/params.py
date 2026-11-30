"""
NLM-10 Nachloetmaschine - zentrale Parameter (alle Masse in mm).   Revision B (nach Design-Review 2)

Koordinatensystem der Gesamtbaugruppe
  X  Maschinenlaengsachse = Stringrichtung. X=0 an der Stirnflaeche der Schienen auf der Motorseite.
     Prozessrichtung = +X (weg vom Motor / Referenzschalter).
  Y  quer. Y=0 Maschinenmitte. -Y = Bedienerseite (vorne), +Y = Rueckseite (Antrieb, Energiekette).
  Z  hoch. Z=0 = Unterkante Rahmenprofile.

Wird ein Parameter geaendert, build_all.py, check_collisions.py, make_drawings.py und bom/make_bom.py neu laufen
lassen. Werte mit (!) muessen vor der Fertigung am realen String bzw. an der gelieferten Komponente geprueft werden.
"""

# ----------------------------------------------------------------------------- String / Zelle
CELL_W = 182.2          # Zellbreite (quer, Y)
CELL_L = 183.75 / 2     # Zelllaenge (laengs, X): Suniva ARTisun M10R 10BB (183.75) halbiert = 91.875
CELL_T = 0.18           # Zelldicke
CELL_GAP = 2.0          # Zellabstand
N_CELLS = 14
STRING_L = N_CELLS * CELL_L + (N_CELLS - 1) * CELL_GAP   # 1312.25
N_BB = 10               # Busbars / Ribbons
BB_PITCH = 17.30        # Busbarteilung Suniva ARTisun M10R 10BB (Datenblatt; Rand 12.49 bezogen auf 180.68, symmetrisch)
RIB_W = 0.9             # (!) Ribbonbreite (Flachribbon); Runddraht ~0.3 Durchmesser
RIB_T = 0.25            # Ribbondicke inkl. Lot
TAIL_L = 10.0           # (!) Ribbonueberstand an den Stringenden


def bb_positions():
    """Y-Positionen der Ribbons (symmetrisch zur Maschinenmitte)."""
    return [(i - (N_BB - 1) / 2) * BB_PITCH for i in range(N_BB)]


# ----------------------------------------------------------------------------- Rahmen
RAIL_L = 2000.0         # Laufschienen 2040 (stehend, 40 hoch)
RAIL_Y = 145.0          # Y-Mitte der Laufschienen (Rev B: +7 mm, Platz fuer Rollenmuttern R2-06)
RAIL_H = 40.0
CROSS_X = [110.0, 525.0, 940.0, 1355.0, 1770.0]  # Quertraeger 2040 stehend
CROSS_FIXED = [110.0, 940.0, 1770.0]             # Bett hier verschraubt, an den uebrigen Stellschrauben (R2-35)
CROSS_L = 2 * (RAIL_Y - 10.0)                    # 270
FOOT_CROSS = [110.0, 940.0, 1770.0]
FOOT_Y = 70.0
FOOT_PLATE_T = 8.0
FOOT_H = 40.0
Z_TABLE = -(FOOT_PLATE_T + FOOT_H)                # -48

PAD_T = 3.0             # Isolierkloetze FR4
PAD_Y = [-90.0, 0.0, 90.0]
BED_T = 8.0
BED_X0, BED_X1 = 90.0, 1790.0
BED_W = 250.0
PTFE_T = 0.25
PTFE_X0 = 280.0
Z_BED_PLATE = RAIL_H + PAD_T                      # 43
Z_BED = Z_BED_PLATE + BED_T + PTFE_T              # 51.25
Z_CONTACT = Z_BED + RIB_T + CELL_T + RIB_T        # 51.93 Oberkante Vorderseitenribbon
FENCE_H, FENCE_W = 1.2, 4.0                       # Seitenanschlag (R2-12)

END_T = 8.0             # Stirnplatten
END_Y0 = -172.0
END_Z0, END_Z1 = -30.0, 95.0

# ----------------------------------------------------------------------------- Portal
GP_T = 8.0
WHEEL_OD = 23.9
WHEEL_W = 10.23
WHEEL_OFF = 9.85        # Abstand Rollenmitte zur Profiloberflaeche
GP_Y_IN = 157.0         # Innenflaeche Seitenplatten (Rolle 150.1 + Distanz 6 + Passscheibe 1)
GP_X0, GP_X1 = -115.0, 115.0
GP_Z0, GP_Z1 = -28.0, 235.0
WHEEL_X = 80.0
Z_WHEEL_TOP = RAIL_H + WHEEL_OFF                  # 49.85
Z_WHEEL_BOT = -WHEEL_OFF                          # -9.85
CB_L = 2 * GP_Y_IN                                # 314
CB_Z0 = 185.0                                     # Unterkante Portal-Quertraeger
CB_X_SOLDER = -53.0                               # relativ XG
CB_X_FLUX = 72.0
CB_SLOT = 20.0                                    # Langloch +/- um Nennlage (R2-34)

# ----------------------------------------------------------------------------- Hubeinheit (MGN12, 2x identisch)
Z_PIV = 115.0           # Pendelachse in Arbeitsstellung (alle Module)
HE_X_OFF = 43.0         # Pendelachse vor der Quertraeger-Mitte
HE_LIFT = 20.0
X_HE_SOLDER = CB_X_SOLDER + HE_X_OFF              # -10
X_HE_FLUX = CB_X_FLUX + HE_X_OFF                  # +115
SERVO_X, SERVO_Z = 25.0, 56.0                     # Servoachse lokal (Achse = Y)
LEVER_R = 25.0

# ----------------------------------------------------------------------------- Loetwalze (Rev B)
BAR_L = 240.0
BAR_D_BODY = 26.0       # Freistich-/Grundkoerper (3 mm unter Stegen, R2-13)
BAR_D_LAND = 32.0
LAND_W = 8.0            # R2-12: breitere Stege
HEATER_D = 12.5         # (!) Heizpatrone Nenndurchmesser -> Bohrung H7 auf Istmass reiben
HEATER_L = 200.0
HEATER_BORE_DEPTH = 221.0
KNOCKOUT_D = 5.0        # Ausdrueckbohrung von vorn (R2-16)
TC_D = 3.0
TC_Y = -115.0           # radiale TC-Bohrung im massiven Vorderende
STRAP_Y = 104.0         # Lagerschellen bei +/-104 (vorn Festlager klemmend, hinten Loslager)
STRAP_W, STRAP_T = 15.0, 1.5
ALPHA_CU = 17.0e-6
T_WORK = 370.0
BAR_HOT_K = 1.0 + ALPHA_CU * (T_WORK - 25.0)      # Laengenfaktor warm/kalt
Z_BAR = Z_CONTACT + BAR_D_LAND / 2                # Walzenachse (Arbeitsstellung)
X_BAR = X_HE_SOLDER


def land_positions_cold():
    """Stegpositionen KALT (Fertigungsmass): so gewaehlt, dass sie bei 370 degC auf der Ribbonteilung liegen.
    Festpunkt = vordere Lagerschelle bei Y = -STRAP_Y."""
    yf = -STRAP_Y
    return [yf + (y - yf) / BAR_HOT_K for y in bb_positions()]


# ----------------------------------------------------------------------------- Flussmittel (Rev B)
WICK_D = 5.0
WICK_L = 24.0
X_FLUX = X_HE_FLUX
Z_TANK0 = 64.5          # Unterkante Tank (ueber Klemmleiste); Dochtroehrchen bis Z 56
Z_WICKBOSS = 56.0       # Unterkante Dochtroehrchen (Docht-Ueberstand 4 mm)
TANK_H = 14.5

# ----------------------------------------------------------------------------- Prozesspositionen (absolut X)
X_S0 = 290.0            # Stringanfang (erste Zellkante)
XG_PARK = 140.0         # Parkposition Portal (Walze ueber Reinigungswanne)
XG_HOME = 130.0         # Referenzschalter schaltet (ca.)
XG_END = X_S0 + STRING_L + 10.0 - X_HE_SOLDER     # Prozessende (Walze 10 mm hinter Stringende)
PARK_LIFT_SOLDER = 0.85  # Parkstellung Walze: schwebt ueber der Messingwolle (Servowinkel "Park")
PARK_LIFT_FLUX = 0.30    # Dochte liegen im Schwamm

# ----------------------------------------------------------------------------- Antrieb
BELT_W = 9.0            # GT2 9 mm PU/Stahlcord (Ooznest)
BELT_Y = GP_Y_IN + GP_T + 10.0                    # 175
Z_BELT_UP = 25.0
PULLEY_PD = 12.73
MOTOR_X = -40.0
IDLER_X = 2032.0

# ----------------------------------------------------------------------------- Energiekette
CHAIN_Y = 210.0
CHAIN_W, CHAIN_H = 40.0, 23.0
CHAIN_R = 48.0
CHAIN_FIX_X = 900.0
CHAIN_LEN = 1150.0      # 1,2 m bestellen (R2-36)
Z_TRAY_TOP = -8.0
