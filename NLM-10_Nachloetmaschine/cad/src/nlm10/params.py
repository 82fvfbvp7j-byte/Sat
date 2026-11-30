"""
NLM-10 Nachloetmaschine - zentrale Parameter (alle Masse in mm).

Koordinatensystem der Gesamtbaugruppe
  X  Maschinenlaengsachse = Stringrichtung. X=0 an der Stirnflaeche der Schienen auf der Motorseite.
     Prozessrichtung = +X (weg vom Motor / Referenzschalter).
  Y  quer. Y=0 Maschinenmitte. -Y = Bedienerseite (vorne), +Y = Rueckseite (Antrieb, Energiekette).
  Z  hoch. Z=0 = Unterkante Rahmenprofile.

Wird ein Parameter geaendert, das Skript build_all.py neu laufen lassen (STEP/STL/Zeichnungen/Manifest).
Werte mit (!) muessen vor der Fertigung am realen String verifiziert werden.
"""

# ----------------------------------------------------------------------------- String / Zelle
CELL_W = 182.2          # Zellbreite (quer, Y)
CELL_L = 94.0           # Zelllaenge (laengs, X)
CELL_T = 0.18           # Zelldicke
CELL_GAP = 2.0          # Zellabstand
N_CELLS = 14
STRING_L = N_CELLS * CELL_L + (N_CELLS - 1) * CELL_GAP   # 1342
N_BB = 10               # Busbars / Ribbons
BB_PITCH = 18.0         # (!) Ribbonteilung - am realen String messen
RIB_W = 0.9             # (!) Ribbonbreite (Flachribbon); Runddraht ~0.3 Durchmesser
RIB_T = 0.25            # Ribbondicke inkl. Lot
TAIL_L = 10.0           # (!) Ribbonueberstand an den Stringenden


def bb_positions():
    """Y-Positionen der Ribbons (symmetrisch zur Maschinenmitte)."""
    return [(i - (N_BB - 1) / 2) * BB_PITCH for i in range(N_BB)]


# ----------------------------------------------------------------------------- Rahmen
PROF = 20.0             # Profilraster 20er V-Slot
RAIL_L = 2000.0         # Laufschienen 2040 (stehend, 40 hoch)
RAIL_Y = 138.0          # Y-Mitte der Laufschienen
RAIL_H = 40.0
CROSS_X = [110.0, 525.0, 940.0, 1355.0, 1770.0]  # Quertraeger 2040 stehend
CROSS_L = 2 * (RAIL_Y - 10.0)                     # 256
FOOT_CROSS = [110.0, 940.0, 1770.0]               # Quertraeger mit Stellfuessen
FOOT_Y = 70.0
FOOT_PLATE_T = 8.0
FOOT_H = 40.0           # Stellfuss Hoehe (Unterkante Adapter bis Tisch)
Z_TABLE = -(FOOT_PLATE_T + FOOT_H)                # -48

PAD_T = 3.0             # Isolierkloetze FR4
PAD_Y = [-90.0, 0.0, 90.0]
BED_T = 8.0
BED_X0, BED_X1 = 90.0, 1790.0
BED_W = 250.0
PTFE_T = 0.25
Z_BED_PLATE = RAIL_H + PAD_T                      # 43 Unterkante Bettplatte
Z_BED = Z_BED_PLATE + BED_T + PTFE_T              # 51.25 Oberkante Auflage
Z_CONTACT = Z_BED + RIB_T + CELL_T + RIB_T        # Oberkante Vorderseitenribbon ~51.93

END_T = 8.0             # Stirnplatten
END_Y0, END_Y1 = -165.0, 160.0
END_Z0, END_Z1 = -30.0, 95.0

# ----------------------------------------------------------------------------- Portal
GP_T = 8.0              # Portalseitenplatte
GP_Y_IN = 150.0         # Innenflaeche der Seitenplatten bei +/-150
GP_X0, GP_X1 = -115.0, 115.0   # relativ zur Portalposition XG
GP_Z0, GP_Z1 = -28.0, 228.0
WHEEL_X = 80.0          # Rollen bei XG +/- 80
WHEEL_OD = 23.9
WHEEL_W = 10.23
WHEEL_OFF = 9.85        # Abstand Rollenmitte zur Profiloberflaeche
Z_WHEEL_TOP = RAIL_H + WHEEL_OFF                  # 49.85
Z_WHEEL_BOT = -WHEEL_OFF                          # -9.85
CB_L = 2 * GP_Y_IN                                # 300 Quertraeger Portal
CB_Z0 = 178.0                                     # Unterkante Portal-Quertraeger (2040 stehend)
CB_X_SOLDER = -40.0                               # relativ XG
CB_X_FLUX = 75.0

# ----------------------------------------------------------------------------- Hubeinheit (Schwebeeinheit, 3x identisch)
Z_PIV = 108.0           # Hoehe Pendelachse in Arbeitsstellung (alle Module)
HE_SHAFT_DY = 22.0      # Wellen bei +/-22
HE_SHAFT_D = 8.0
HE_SHAFT_L = 80.0
HE_LIFT = 20.0          # Hubweg
HE_X_OFF = 30.0         # Abstand Wellenachse zur Quertraeger-Mitte
# Module: Wellenachse X relativ XG
X_HE_SOLDER = CB_X_SOLDER + HE_X_OFF              # -10  (+X-Seite des Quertraegers)
X_HE_HD = CB_X_SOLDER - HE_X_OFF                  # -70  (-X-Seite)
X_HE_FLUX = CB_X_FLUX + HE_X_OFF                  # +105 (+X-Seite)

# ----------------------------------------------------------------------------- Loetwalze
BAR_L = 240.0
BAR_D_BODY = 28.0
BAR_D_LAND = 30.0
LAND_W = 5.0
HEATER_D = 12.5         # (!) Heizpatrone Nenndurchmesser -> Bohrung H7 auf Ist-Mass der Patrone
HEATER_L = 200.0
HEATER_BORE_DEPTH = 221.0
TC_D = 3.0
TC_BORE_D = 3.2
TC_BORE_DEPTH = 70.0
TC_R = 10.5
STUB_R = 10.0           # Stuetzstifte (Fest-/Loslager) auf 12 Uhr
Z_BAR = Z_CONTACT + BAR_D_LAND / 2                # Walzenachse ~66.9
X_BAR = X_HE_SOLDER                               # Kontaktlinie relativ XG

# ----------------------------------------------------------------------------- Niederhalter
HD_ROLL_D = 16.0
HD_ROLL_W = 6.0
HD_ARM = 40.0           # Abstand Wippendrehpunkt - Rollenachse
HD_ROCK_T = 6.0
X_HD_ROLL = -36.0       # Rollenkontakt relativ XG

# ----------------------------------------------------------------------------- Flussmittel
WICK = 5.0              # Filzdocht 5x5
WICK_L = 40.0
WICK_OUT = 4.0          # Ueberstand unter Tankboden
X_FLUX = X_HE_FLUX

# ----------------------------------------------------------------------------- Prozesspositionen (absolut X)
X_S0 = 290.0            # Stringanfang (erste Zellkante) im Maschinen-X
XG_PARK = 140.0         # Parkposition Portal (Walze ueber Reinigungswanne)
XG_HOME = 130.0         # Referenzschalter schaltet (ca.)
XG_END = X_S0 + STRING_L + 10.0 - X_HD_ROLL       # Ende Prozess

# ----------------------------------------------------------------------------- Antrieb
BELT_Y = 168.0          # Riemenmitte (Rueckseite, ausserhalb Portalplatte)
BELT_W = 10.0
Z_BELT_UP = 25.0        # oberes Trum (am Portal geklemmt)
PULLEY_PD = 12.73       # GT2 20 Z
MOTOR_X = -40.0
IDLER_X = 2030.0

# ----------------------------------------------------------------------------- Energiekette
CHAIN_Y = 200.0
CHAIN_W, CHAIN_H = 40.0, 23.0
CHAIN_R = 48.0
CHAIN_FIX_X = 900.0
Z_TRAY_TOP = -8.0
