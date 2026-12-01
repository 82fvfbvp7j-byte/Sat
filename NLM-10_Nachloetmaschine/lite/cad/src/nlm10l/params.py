"""
NLM-10 Lite - zentrale Parameter (mm).  Stark vereinfachte Variante ohne Fraes-/Drehteile.   Revision L1 (nach Review)

Grundidee: statt Kupfer-Stegwalze eine Standard-Heizpatrone Ø10 x 250 (Edelstahlmantel), deren Mantel nur an den
10 Ribbonpositionen mit Edelstahl-Loetwasser verzinnt wird ("Loetbaender" 4 mm). Zwischen den Baendern bleibt der
Edelstahl unbenetzt. Die Patrone haengt pendelnd an einer MGN12-Hubeinheit und liegt mit Eigengewicht
(Schlittenplatte aus Flachstahl = Gewicht) auf dem String. Das Flussmittelmodul ist ein Schwenkarm direkt am Servo.

Alle Teile: Kaufteile, 3D-Druck oder Saegen/Bohren/Gewindeschneiden aus Halbzeug (Flachstab, Winkel, Platte).

Koordinatensystem wie NLM-10 Rev B:
  X  Laengsachse, X=0 Stirnflaeche der Laufschienen Motorseite, Prozessrichtung +X
  Y  quer, Y=0 Mitte, -Y Bedienerseite;  Z hoch, Z=0 Unterkante Laufschienen.
"""

import math

# ----------------------------------------------------------------------------- String / Zelle (wie Rev B)
CELL_W = 182.2
CELL_L = 183.75 / 2          # Suniva ARTisun M10R 10BB, halbiert
CELL_T = 0.18
CELL_GAP = 2.0
N_CELLS = 14
STRING_L = N_CELLS * CELL_L + (N_CELLS - 1) * CELL_GAP   # 1312.25
N_BB = 10
BB_PITCH = 17.30             # Busbarteilung Suniva M10R (Datenblatt)
RIB_W = 0.9
RIB_T = 0.25
TAIL_L = 10.0


def bb_positions():
    return [(i - (N_BB - 1) / 2) * BB_PITCH for i in range(N_BB)]


# ----------------------------------------------------------------------------- Rahmen (nur Profile + Winkel)
RAIL_L = 2000.0              # V-Slot 2040 stehend, Standardlaenge (kein Zuschnitt)
RAIL_Y = 145.0
RAIL_H = 40.0
CROSS_X = [120.0, 650.0, 1180.0, 1690.0]   # Quertraeger 2040 stehend zwischen den Schienen
CROSS_L = 2 * (RAIL_Y - 10.0)              # 270
FOOT_Y = 80.0
FOOT_H = 33.0
Z_TABLE = -(FOOT_H + 2.0)                  # -35 Werkbank

# ----------------------------------------------------------------------------- Bett (Alu-Platte = Stringbreite)
BED_T = 10.0
BED_X0, BED_X1 = 100.0, 1700.0
BED_W = 182.0                # = Zellbreite: Bettkanten dienen als Anlegekante (kein Seitenanschlag noetig)
PTFE_T = 0.25
PTFE_X0 = 320.0
Z_BED_PLATE = RAIL_H                       # Bett liegt direkt auf den Quertraegern
Z_BED = Z_BED_PLATE + BED_T + PTFE_T       # 50.25
Z_CONTACT = Z_BED + RIB_T + CELL_T + RIB_T # 50.93 Oberkante Vorderseitenribbon
BED_SCREW_Y = 34.6                         # Senkschrauben zwischen den Ribbons

# ----------------------------------------------------------------------------- Portal (Kaufplatten + Profile)
GP_L, GP_H, GP_T = 127.0, 88.0, 3.0        # Ooznest Large V-Slot Gantry Plate 127x88
GP_Y_IN = 157.0
WHEEL_OFF = 9.85
WHEEL_X = 40.0
Z_WHEEL_TOP = RAIL_H + WHEEL_OFF           # 49.85
Z_WHEEL_BOT = -WHEEL_OFF
GP_ZC = RAIL_H / 2
POST_Y0 = GP_Y_IN + GP_T                   # 160 Saeule aussen auf der Portalplatte
POST_Z0, POST_Z1 = -20.0, 100.0            # Saeule 2040 stehend, L=120
BEAM_Z0 = POST_Z1                          # Quertraeger 2040 liegend auf den Saeulen
BEAM_L = 2 * (POST_Y0 + 20.0)              # 360
BEAM_W, BEAM_H = 40.0, 20.0

# ----------------------------------------------------------------------------- Hubeinheit Loetwerkzeug (MGN12)
# Einheiten-KS: x = 0 an der Quertraeger-Stirnflaeche, +x zum Werkzeug; y wie Welt; z absolut.
HT_Z0, HT_Z1 = 95.0, 205.0                 # Hubtraeger 2020 senkrecht (L=110)
RAIL_Z0 = 100.0                            # MGN12 Schiene L=100
X_RAILBASE = 20.0
X_CARTOP = X_RAILBASE + 13.0               # 33
SP_T, SP_W, SP_H = 10.0, 60.0, 80.0        # Schlittenplatte Flachstahl 60x10 (= Gewicht)
Z_PIV = 93.0                               # Pendelachse in Arbeitsstellung
SP_Z0 = Z_PIV - 12.0                       # 81
Z_CAR = 135.0                              # Wagenmitte in Arbeitsstellung
X_TOOL0 = X_CARTOP + SP_T + 1.0            # 44 Werkzeug-Rueckseite (1 mm PTFE-Scheibe)
LIFT = 25.0                                # Hub
PIN_Z = 150.0                              # Hubstift Zylinderstift Ø6x20, 13 tief eingeklebt, steht 7 mm vor
PIN_D, PIN_OUT = 6.0, 7.0
ROLL_D = 10.0                              # Laufrolle 623-2Z am Hebel
LEV_R = 25.0                               # Hubhebel bis Rollenmitte
GAP_FREE = 0.5                             # Rolle 0.5 mm unter dem Stift: Tiefenanschlag haelt die Patrone ohne String
                                           # 0.18 mm ueber dem PTFE (RL-14) -> Bett auf +/-0.2 mm zum Portal ausrichten
SERVO_X = 15.0
SERVO_Z = PIN_Z - (PIN_D + ROLL_D) / 2 - GAP_FREE + (LIFT + GAP_FREE) / 2   # 154.25 -> Hebel +/-30.7 Grad
LEV_T = 5.0                                # Hebeldicke (Nabe Ø24 auf Alu-Rundhorn)
LEV_Y = 40.5                               # Hebelmitte (y): Hebel 38..43, Rolle 34..38 unter dem Stift (30..37)
HORN_T = 3.0
SERVO_Y = LEV_Y + LEV_T / 2 + HORN_T + 10.7   # 56.7 Flanschebene Servo

# ----------------------------------------------------------------------------- Loetwerkzeug: Heizpatrone
HT_D = 10.0                  # (!) Patronen-Istdurchmesser messen (Handelsware 9.8-10.0), Halterbohrung 10.3
HT_L = 250.0                 # Standard-Heizpatrone Ø10 x 250, 230 V, 400-500 W, Edelstahlmantel (Amazon/eBay/Fachhandel)
TC_D = 1.5                   # Mantel-Thermoelement Typ K, mit Mini-Schlauchschelle auf den Mantel geklemmt (RL-12)
TC_Y = 98.0                  # Lage der TC-Klemmung (Welt-Y, Litzenseite, ausserhalb der Zellbreite 91.1)
CB_T, CB_H, CB_L = 5.0, 30.0, 290.0        # Buegeltraeger Alu-Flachstab 30x5
LEG_A, LEG_T, LEG_H = 25.0, 3.0, 60.0      # Halter Edelstahl-Winkel 25x25x3
LEG_Y = 113.5                              # Innenflaeche Halterschenkel (Patronenbohrung)
X_HT_LOC = X_TOOL0 + CB_T + LEG_T + (LEG_A - LEG_T) / 2     # 63 Patronenachse im Einheiten-KS
Z_HT = Z_CONTACT + HT_D / 2                # 55.93
LEG_Z0 = Z_HT - 10.0
ALPHA_SS = 16.5e-6           # Mantel 1.4541/Incoloy (Mittelwert 20-370 degC)
T_WORK = 370.0
HT_HOT_K = 1.0 + ALPHA_SS * (T_WORK - 25.0)
BAND_W = 4.0                 # Breite Verzinnungsband (RL-03: 4 statt 6 mm, weniger Lot neben dem Busbar)
FIX_Y = LEG_Y                # Festpunkt: Stellring an den litzenseitigen Halter (Welt +Y) geschraubt (RL-16/17)


def band_positions_cold():
    """Mitten der Loetbaender KALT (Welt-Y = Patronen-Y). Die Patrone dehnt sich vom Festpunkt bei +FIX_Y aus;
    warm liegen die Baender genau auf der Busbarteilung."""
    return [FIX_Y + (y - FIX_Y) / HT_HOT_K for y in bb_positions()]


# ----------------------------------------------------------------------------- Flussmittel: Tank am Servo-Schwenkarm (RL-34)
WICK_D, WICK_L = 5.0, 28.0
WICK_BOSS_D = 9.0            # Dochtroehrchen am Tankboden (Tank liegt ueber Klemmleiste)
TANK_D = 30.0                # Tiefe in x
TANK_H = 20.0
TANK_LEN = 214.0
Z_TANK0 = Z_CONTACT + 11.0   # Tankboden ueber den Klemmschrauben
Z_WICKBOSS = Z_CONTACT + 4.0 # Unterkante Dochtroehrchen, Docht steht 4 mm vor
TANK_X0 = 50.0               # Tank-Rueckwand im Einheiten-KS (x ab Quertraeger-Stirnflaeche +X)
X_FL_LOC = TANK_X0 + TANK_D / 2            # 65 Dochtlinie
FL_PIV_X, FL_PIV_Z = 18.0, 125.0           # Servoachse Schwenkarm (Achse || y), ueber der Quertraeger-Oberkante
FL_ARM_T = 6.0                             # Armdicke (y -3..+3)
FL_SERVO_Y = FL_ARM_T / 2 + HORN_T + 10.7  # 16.7 Flanschebene Fluss-Servo
LID_T = 4.0                                # Deckel = Armfuss
FL_DX = X_FL_LOC - FL_PIV_X                # Dochtspitze relativ zur Schwenkachse (x)
FL_DZ = Z_CONTACT - FL_PIV_Z               # (z, negativ)


def flux_lift(theta_deg):
    """Hub der Dochtspitze (mm) bei Armwinkel theta (Grad, + = hoch)."""
    t = math.radians(theta_deg)
    return FL_DX * math.sin(t) + FL_DZ * (math.cos(t) - 1.0)


def flux_dx(theta_deg):
    """Verschiebung der Dochtspitze in +X bei Armwinkel theta."""
    t = math.radians(theta_deg)
    return FL_DX * (math.cos(t) - 1.0) - FL_DZ * math.sin(t)


def flux_angle(lift_mm):
    """Armwinkel (Grad) fuer einen Hub der Dochtspitze von lift_mm (Bisektion)."""
    lo, hi = 0.0, 60.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if flux_lift(mid) < lift_mm:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2

# ----------------------------------------------------------------------------- Lage der Werkzeuge relativ zum Portal
X_HT_REL = -(BEAM_W / 2 + X_HT_LOC)        # -83 Patrone hinter dem Portal (nachlaufend)
X_FL_REL = BEAM_W / 2 + X_FL_LOC           # +85 Dochte vor dem Portal

# ----------------------------------------------------------------------------- Parkstation / Prozess
TRAY_X = 125.0               # Messingwolle-Wanne (Alu-U 30x20) Mitte
XG_PARK = TRAY_X - X_HT_REL                # 208
XG_HOME = XG_PARK - 10.0                   # Referenzschalter (Firmware x = XG - XG_HOME)
X_WICKTRAY = XG_PARK + X_FL_REL + flux_dx(flux_angle(7.0))   # Dochte im Park um den Armwinkel versetzt
X_S0 = 345.0                 # erste Zellkante
CLAMP_X0 = X_S0 - 12.0      # Klemmleiste Flachstahl 10x3 auf 8 mm der rueckseitigen Ribbonenden (RL-26)
CLAMP_T = 3.0
MARGIN_IN = 5.0              # Werkzeuge 5 mm hinter der Zellkante absenken (Patrone frei von der Klemmleiste)
XG_END = X_S0 + STRING_L + 10.0 - X_HT_REL
PARK_LIFT_SOLDER = 7.0 / LIFT              # Patrone liegt in der Messingwolle
PARK_LIFT_FLUX = 7.0 / LIFT                # Dochte druecken 2 mm in den Schwamm

# ----------------------------------------------------------------------------- Antrieb (wie Rev B, Halter gedruckt)
BELT_W = 9.0
MOTOR_X = -40.0
IDLER_X = 2030.0
Z_BELT_UP = 25.0
PULLEY_PD = 12.73
MH_Y0 = 180.0                # Motorflansch / Halterplatte
BELT_Y = MH_Y0 + 5.0 + 1.0 + 13.5          # 199.5

# ----------------------------------------------------------------------------- Energiekette (liegt auf der Werkbank)
CHAIN_Y = 240.0
CHAIN_W, CHAIN_H = 40.0, 23.0
CHAIN_R = 48.0
CHAIN_FIX_X = 930.0
CHAIN_LEN = 1150.0
Z_TRAY_TOP = Z_TABLE

# ----------------------------------------------------------------------------- Referenzschalter (Fahne am Quertraeger)
SW_Y = 124.0
