"""
NLM-10 Nachloetmaschine - Bauteile und Gesamtbaugruppe.

Teilenummern:
  NLM-1xx Rahmen / Bett / Antrieb statisch      NLM-2xx Portal
  NLM-3xx Hubeinheit (3x identisch)             NLM-4xx Loetmodul
  NLM-5xx Flussmittelmodul                      NLM-6xx Niederhaltermodul
  NLM-7xx Parkstation / Stringhandling          NLM-8xx Optionen
  K-...   Kaufteile (Verweis auf Stuecklisten-ID)
"""
import math

import cadquery as cq

from . import params as P
from .lib import (PartDef, Registry, bearing, box, cyl, gt2_idler, gt2_pulley, leveling_foot, nema17, nut,
                  screw, servo_ds3218, shoulder_screw, solid, spring_helix, tube, vslot, vwheel)

BB = P.bb_positions()


# =============================================================================================
# Hilfen
# =============================================================================================
def holes_z(wp, pts, d, depth=200, z0=-100):
    """senkrechte Bohrungen (entlang Z) an Punkten (x,y) abziehen"""
    for (x, y) in pts:
        wp = wp.cut(cyl(d, depth, base=(x, y, z0)))
    return wp


def holes_x(wp, pts, d, x0=-200, depth=400):
    for (y, z) in pts:
        wp = wp.cut(cyl(d, depth, "X", base=(x0, y, z)))
    return wp


def holes_y(wp, pts, d, y0=-300, depth=600):
    for (x, z) in pts:
        wp = wp.cut(cyl(d, depth, "Y", base=(x, y0, z)))
    return wp


def slot_x(wp, x0, x1, y, z, w, axis_hole="Y", depth=600):
    """Langloch in X-Richtung (Bohrachse Y)"""
    s = box(x1 - x0, depth, w, x0=x0, y0=-depth / 2, z0=z - w / 2)
    s = s.union(cyl(w, depth, "Y", base=(x0, -depth / 2, z))).union(cyl(w, depth, "Y", base=(x1, -depth / 2, z)))
    return wp.cut(s.translate((0, y, 0)))


# =============================================================================================
# KAUFTEILE (vereinfachte Modelle)
# =============================================================================================
def K(pn, name, bom, rmat, fn, material="Kaufteil", notes=""):
    return PartDef(pn=pn, name=name, kind="kauf", material=material, process="kaufen", rmat=rmat, fn=fn,
                   bom=bom, notes=notes)


def _rail():
    return vslot(20, 40, P.RAIL_L, "X")


def _cross():
    return vslot(20, 40, P.CROSS_L, "Y")


def _gcb():
    return vslot(20, 40, P.CB_L, "Y")


def _tray():
    return vslot(40, 20, P.RAIL_L, "X")


def _bracket20():
    """Winkel 20er Nut, Ecke im Ursprung, Schenkel entlang -X (Flaeche XZ bei y in [-3.5,0]) und -Y."""
    t = 3.5
    a = box(20, t, 20, x0=-20, y0=-t, z0=0)
    b = box(t, 20, 20, x0=-t, y0=-20, z0=0)
    g = cq.Workplane("XY").polyline([(-t, -t), (-16, -t), (-t, -16)]).close().extrude(3).translate((0, 0, 8.5))
    s = a.union(b).union(g)
    s = s.cut(cyl(5.5, 10, "Y", base=(-11, -10, 10))).cut(cyl(5.5, 10, "X", base=(-10, -11, 10)))
    return s


RAIL = K("K-F01", "V-Slot 20x40 L=2000 (Laufschiene)", "F01", "alu_profile", _rail)
CROSS = K("K-F02", "V-Slot 20x40 L=256 (Quertraeger Rahmen)", "F02", "alu_profile", _cross)
GCB = K("K-F03", "V-Slot 20x40 L=300 (Portal-Quertraeger)", "F03", "alu_profile", _gcb)
TRAY = K("K-F29", "V-Slot 20x40 L=2000 (Kettenauflage)", "F01", "alu_profile", _tray)
BRACKET = K("K-F08", "Winkel 20er Nut", "F08", "alu_dark", _bracket20)
WHEEL = K("K-F04", "Solid V-Wheel Kit", "F04", "pom_black", vwheel)
SPACER6 = K("K-F06", "Distanzhuelse 6 mm", "F06", "alu", lambda: tube(10, 5.2, 6.0))
ECC6 = K("K-F05", "Exzenter-Distanz 6 mm", "F05", "alu", lambda: solid(cq.Workplane("XY").polygon(6, 11.5).extrude(6).cut(cyl(5.2, 6, base=(0.8, 0, 0)))))
FOOT = K("K-F18", "Stellfuss M8", "F18", "steel_dark", leveling_foot)
MOTOR = K("K-F11", "Schrittmotor NEMA17", "F11", "black", nema17)
PULLEY = K("K-F12", "GT2 Zahnscheibe 20Z 10 mm", "F12", "alu", gt2_pulley)
IDLER = K("K-F13", "GT2 Umlenkrolle 10 mm", "F13", "alu", gt2_idler)
SHAFT80 = K("K-F16a", "Welle Ø8 h6 L=80", "F16", "steel", lambda: cyl(8, P.HE_SHAFT_L))
SHAFT204 = K("K-F16b", "Welle Ø8 h6 L=204", "F16", "steel", lambda: cyl(8, 204, "Y", base=(0, -102, 0)))
BUSH = K("K-F17", "Gleitlager Sinterbronze 8x12x12 Bund 16", "F17", "brass",
         lambda: solid(tube(12, 8, 12).union(tube(16, 8, 2, base=(0, 0, 12)))))
SERVO = K("K-F26", "Servo 20 kg*cm (DS3218)", "F26", "black", servo_ds3218)
SPRING_Z = K("K-F21", "Zugfeder ~0.3 N/mm (Gewichtsausgleich)", "F21", "spring",
             lambda: spring_helix(1.0, 9.0, 62.0, 21, hooks=True))
SPRING_D = K("K-F22", "Druckfeder Ø6.5 x 18", "F22", "spring", lambda: spring_helix(0.6, 5.8, 12.5, 6))
EYEBOLT = K("K-F23", "Augenschraube M5", "F23", "steel",
            lambda: solid(cyl(5, 30, base=(0, 0, 0)).union(
                cq.Workplane("XZ").center(0, -5).circle(6).circle(3.5).extrude(2.5, both=True))))
PIN6 = K("K-F25", "Passschulterschraube ISO 7379 Ø6x20 M5", "F25", "steel",
         lambda: shoulder_screw(6, 20, 5, 9.5, 10, 4.5))
BEAR625 = K("K-F24", "Rillenkugellager 625-2Z (Niederhalterrolle, Hochtemperaturfett)", "F24", "steel",
            lambda: bearing(5, 16, 5))
SCREW_R = K("K-F36", "Zylinderschraube DIN 7984 M5x10 + Scheibe", "F36", "steel_dark", lambda: screw(5, 10))
BEAR623 = K("K-F30", "Kugellager 623ZZ", "F30", "steel", lambda: bearing(3, 10, 4))
def _heater():
    parts = [cyl(P.HEATER_D, P.HEATER_L, "Y", base=(0, -P.HEATER_L / 2, 0))]
    for x in (-3.0, 3.0):   # Glasseide-Anschlussleitungen: axial bis Y 138, dann senkrecht nach oben
        parts.append(cyl(3, 138 - P.HEATER_L / 2 - 0.2, "Y", base=(x, P.HEATER_L / 2 + 0.1, 0))
                     .union(cyl(3, 45, "Z", base=(x, 136.5, 0))))
    return cq.Compound.makeCompound([solid(q) for q in parts])


def _tc():
    L1 = 136.0 - (P.BAR_L / 2 - P.TC_BORE_DEPTH)       # gerader Mantel bis Y 136
    b = cyl(3, L1, "Y", base=(0, 0, 0)).union(cyl(3, 30, "Z", base=(0, L1, 0)))   # 90-Grad-Biegung R~6
    b = b.union(cyl(5, 22, "Z", base=(0, L1, 30)))      # Uebergangshuelse
    return b


HEATER = K("K-H01", "Heizpatrone Ø12.5x200 230 V", "H01", "stainless", _heater)
TCPROBE = K("K-H02", "Mantelthermoelement Typ K Ø3, biegbar", "H02", "stainless", _tc)
MAGNET = K("K-F31", "Topfmagnet Ø16 x 4.5 mit Innengewinde M4", "F31", "steel", lambda: cyl(16, 4.5))
STEELDISC_FAKE = None


def _belt_strands():
    """Riemen geschlossene Schleife: oberes Trum Z_BELT_UP, unteres Trum darunter, statisch modelliert."""
    t = 1.4
    zu, zl = P.Z_BELT_UP, P.Z_BELT_UP - P.PULLEY_PD
    xa, xb = P.MOTOR_X, P.IDLER_X
    y0 = P.BELT_Y - P.BELT_W / 2
    up = box(xb - xa, P.BELT_W, t, x0=xa, y0=y0, z0=zu - t / 2)
    lo = box(xb - xa, P.BELT_W, t, x0=xa, y0=y0, z0=zl - t / 2)
    r = P.PULLEY_PD / 2
    zc = (zu + zl) / 2
    arc1 = tube(2 * r + t, 2 * r - t, P.BELT_W, "Y", base=(xa, y0, zc)).cut(
        box(r + t, 40, 3 * r, x0=xa, y0=y0 - 10, z0=zc - 1.5 * r))
    arc2 = tube(2 * r + t, 2 * r - t, P.BELT_W, "Y", base=(xb, y0, zc)).cut(
        box(r + t, 40, 3 * r, x0=xb - r - t, y0=y0 - 10, z0=zc - 1.5 * r))
    return up.union(lo).union(arc1).union(arc2)


BELT = K("K-F14", "Zahnriemen GT2 10 mm (Schleife)", "F14", "black_rubber", _belt_strands)


def _ptfe():
    return box(P.BED_X1 - 266.0, P.BED_W, P.PTFE_T, x0=266.0, y0=-P.BED_W / 2, z0=P.Z_BED_PLATE + P.BED_T)


PTFE = K("K-H10", "PTFE-Glasgewebe selbstklebend 0.25 mm", "H10", "ptfe", _ptfe)


def _cabinet():
    b = box(150, 300, 300, x0=0, y0=0, z0=0)
    door = box(2, 280, 280, x0=-2, y0=10, z0=10)
    handle = box(6, 12, 40, x0=-8, y0=260, z0=130)
    return b.union(door).union(handle)


CABINET = K("K-E12", "Schaltschrank 300x300x150", "E12", "ral7035", _cabinet)


def _panel():
    """Bedienpult (Gehaeuse, schraeg) - Taster als einfache Zylinder"""
    b = cq.Workplane("YZ").polyline([(0, 0), (120, 0), (120, 45), (0, 80)]).close().extrude(260)
    return b


PANEL = K("K-E13", "Bedienpult-Gehaeuse", "E13", "ral7035", _panel)
BTN_G = K("K-E11g", "Drucktaster gruen (START)", "E11", "green", lambda: solid(cyl(30, 6).union(cyl(22, 10, base=(0, 0, 6)))))
BTN_R = K("K-E11r", "Drucktaster rot (STOP)", "E11", "red", lambda: solid(cyl(30, 6).union(cyl(22, 10, base=(0, 0, 6)))))
BTN_K = K("K-E11k", "Drucktaster schwarz (TIPP)", "E11", "black", lambda: solid(cyl(30, 6).union(cyl(22, 10, base=(0, 0, 6)))))
BTN_W = K("K-E11w", "Leuchttaster weiss (HEIZUNG EIN)", "E11", "white_led", lambda: solid(cyl(30, 6).union(cyl(22, 10, base=(0, 0, 6)))))
ESTOP = K("K-E09", "NOT-HALT Pilztaster", "E09", "red", lambda: solid(cyl(40, 3, base=(0, 0, 0)).union(cyl(26, 14, base=(0, 0, 3))).union(cyl(40, 10, base=(0, 0, 17)))))
ESTOP_RING = K("K-E09s", "NOT-HALT Schild gelb", "E09", "yellow", lambda: tube(60, 23, 1.5))
OLED = K("K-E05", "OLED 1.3\" I2C", "E05", "black_glossy", lambda: box(36, 30, 2, center=(0, 0, 1)))
ENCODER = K("K-E06", "Drehgeber mit Knopf", "E06", "black", lambda: solid(cyl(24, 16)))
JBOX = K("K-E20", "Klemmenkasten Alu 100x50x40 (Portal)", "E20", "alu_cast", lambda: box(100, 40, 50, x0=-50, y0=0, z0=0))
def _switch():
    body = box(6.4, 10, 20, x0=0, y0=-5, z0=0)
    lever = box(9.0, 4, 0.6, x0=6.4, y0=-2, z0=18).rotate((6.4, 0, 18.3), (6.4, 1, 18.3), 35)
    roller = cyl(5, 4, "Y", base=(12.0, -2, 12.0))
    return solid(body.union(lever).union(roller))


SWITCH = K("K-F20", "Endschalter mit Rollenhebel (direkt an Stirnplatte, 2x M2.5)", "F20", "black", _switch)


def _chain(xg):
    """Energiekette fuer Portalposition xg: Untertrum ab Fixpunkt, Bogen, Obertrum zum Portal. Glieder als Kaestchen."""
    zl = P.Z_TRAY_TOP + P.CHAIN_H / 2
    rc = P.CHAIN_R + P.CHAIN_H / 2
    zu = zl + 2 * rc
    L_ = 800.0
    xm = xg  # Anschluss am Portal
    xloop = (L_ + P.CHAIN_FIX_X + xm) / 2
    pitch = 25.0
    links = []
    y0 = P.CHAIN_Y - P.CHAIN_W / 2
    # Untertrum
    x = P.CHAIN_FIX_X
    while x < xloop - 1:
        links.append(box(min(pitch - 1.5, xloop - x), P.CHAIN_W, P.CHAIN_H, x0=x, y0=y0, z0=zl - P.CHAIN_H / 2))
        x += pitch
    # Bogen
    n = int(math.pi * rc / pitch)
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        cx, cz = xloop + rc * math.cos(a), (zl + zu) / 2 + rc * math.sin(a)
        lk = box(pitch - 1.5, P.CHAIN_W, P.CHAIN_H, center=(0, 0, 0)).rotate((0, 0, 0), (0, 1, 0), -math.degrees(a) - 90)
        links.append(lk.translate((cx, P.CHAIN_Y, cz)))
    # Obertrum
    x = xloop
    while x > xm + 1:
        links.append(box(min(pitch - 1.5, x - xm), P.CHAIN_W, P.CHAIN_H, x0=max(xm, x - pitch + 1.5), y0=y0,
                         z0=zu - P.CHAIN_H / 2))
        x -= pitch
    s = links[0]
    comp = cq.Compound.makeCompound([solid(l) for l in links])
    return comp


# =============================================================================================
# EIGENFERTIGUNGSTEILE
# =============================================================================================
def F(pn, name, kind, material, process, rmat, fn, notes="", dims=None, drawing=True):
    return PartDef(pn=pn, name=name, kind=kind, material=material, process=process, rmat=rmat, fn=fn,
                   notes=notes, dims=dims or [], drawing=drawing)


# ---------------------------------------------------------------------------- NLM-101/102 Stirnplatten
def _endplate(motor_side=True):
    t = P.END_T
    x0 = -t if motor_side else P.RAIL_L
    p = box(t, P.END_Y1 - P.END_Y0 + 65, P.END_Z1 - P.END_Z0, x0=x0, y0=P.END_Y0, z0=P.END_Z0)  # Y bis 225
    # Aussparung fuer Riemen (Y 156..180, Z 5..oben)
    p = p.cut(box(t + 2, 24, 60, x0=x0 - 1, y0=156, z0=5))
    # Schienenanschluss: 2 Bohrungen je Schiene (Kernbohrungen Z=10/30)
    pts = [(y, z) for y in (-P.RAIL_Y, P.RAIL_Y) for z in (10.0, 30.0)]
    p = holes_x(p, pts, 5.5)
    # Kettenauflage 2040 liegend (Y 180..220, Z -28..-8) -> Kernbohrungen Y 190/210, Z -18
    p = holes_x(p, [(190.0, -18.0), (210.0, -18.0)], 5.5)
    # Motor-/Umlenkhalter (4x M5 Gewinde) im rechten Teil
    p = holes_x(p, [(192.0, -20.0), (214.0, -20.0), (192.0, 45.0), (214.0, 45.0)], 4.2)
    # Endschalter 2x M2.5 (Gewinde, 2.05 vorbohren)
    p = holes_x(p, [(154.0, 73.0), (154.0, 82.5)], 2.05) if P.END_Z1 > 85 else p
    return p


ENDPLATE_M = F("NLM-101", "Stirnplatte Motorseite", "fert", "EN AW-5083 Gussplatte 8 mm", "CNC-Fraesen 2D",
               "alu", lambda: _endplate(True),
               notes="Bohrungen 5.5 fuer M5 in Schienen-Kernbohrungen (Gewinde M5 in Profilenden schneiden). "
                     "Aussparung fuer Riemen. M5-Gewinde (4.2 vorbohren) fuer Motorhalter.",
               dims=["390 x 90 x 8", "Riemenaussparung 24 x 55", "4x Ø5.5 Schienenanschluss", "2x Ø5.5 Kettenauflage",
                     "4x M5 Motorhalter"])
ENDPLATE_I = F("NLM-102", "Stirnplatte Spannseite", "fert", "EN AW-5083 Gussplatte 8 mm", "CNC-Fraesen 2D",
               "alu", lambda: _endplate(False),
               notes="Gleichteil zu NLM-101 (Bohrbild symmetrisch), Schalter auf Innenseite.", dims=["wie NLM-101"])


# ---------------------------------------------------------------------------- NLM-103 Fussadapter
def _footplate():
    p = box(40, 60, P.FOOT_PLATE_T, center=(0, 0, -P.FOOT_PLATE_T / 2))
    p = holes_z(p, [(0, 0)], 6.8)           # M8 Gewinde
    p = holes_z(p, [(0, -20), (0, 20)], 5.5)  # M5 zu Nutenstein
    return p


FOOTPLATE = F("NLM-103", "Fussadapter", "fert", "EN AW-5083/6082 8 mm", "Saegen + Bohren", "alu", _footplate,
              notes="M8-Gewinde mittig fuer Stellfuss; 2x Ø5.5 fuer M5 + Hammermutter im Quertraeger.",
              dims=["40 x 60 x 8", "M8 mittig", "2x Ø5.5 Abstand 40"])


# ---------------------------------------------------------------------------- NLM-104 Bettplatte
def _bedplate():
    x0, x1 = P.BED_X0, P.BED_X1
    p = box(x1 - x0, P.BED_W, P.BED_T, x0=x0, y0=-P.BED_W / 2, z0=P.Z_BED_PLATE)
    zt = P.Z_BED_PLATE + P.BED_T
    for xc in P.CROSS_X:
        for yp in P.PAD_Y:
            if abs(xc - 940.0) < 1:
                p = p.cut(cyl(5.5, 20, base=(xc, yp, P.Z_BED_PLATE - 5)))
            else:  # Langloch fuer Waermedehnung (Option Heizbett)
                p = p.cut(box(8, 5.5, 20, center=(xc, yp, zt)))
                p = p.cut(cyl(5.5, 20, base=(xc - 4, yp, P.Z_BED_PLATE - 5))).cut(cyl(5.5, 20, base=(xc + 4, yp, P.Z_BED_PLATE - 5)))
            p = p.cut(cq.Workplane("XY").circle(5.5).workplane(offset=-2.75).circle(2.75).loft()
                      .translate((xc, yp, zt)))  # Senkung 90 Grad
    # Parkstation M4-Gewinde
    for (x, y) in [(P.XG_PARK + P.X_HE_SOLDER - 22, 0), (P.XG_PARK + P.X_HE_SOLDER + 22, 0)]:
        p = p.cut(cyl(3.3, 12, base=(x, y, P.Z_BED_PLATE - 1)))
    # Stahleinsaetze Magnetklemme
    for y in (-108.0, 108.0):
        p = p.cut(cyl(16.2, 4.0, base=(P.X_S0 - 10, y, zt - 4.0)))
    # Markierungsnuten Zellkante (0.3 tief) an den Enden
    return p


BEDPLATE = F("NLM-104", "Bettplatte", "fert", "EN AW-5083 Gussplatte 8 mm, beidseitig plangefraest",
             "Saegen, Bohren mit Schablone/Bohrstaender (kein CNC noetig)", "alu_bed", _bedplate,
             notes="15x Senkbohrung M5 (90 Grad) auf Quertraegern: mittlerer Quertraeger rund, sonst Langloch 13x5.5 "
                   "in X (Waermedehnung bei Option Heizbett). 2x M4 Reinigungswanne, 2x Senkung Ø16.2x4 fuer "
                   "Stahleinsaetze NLM-109. Oberseite entgraten, keine Kratzer im Stringbereich.",
             dims=["1700 x 250 x 8", "Ebenheit 0.1 mm", "Quertraegerraster 110/525/940/1355/1770 (abs. X)",
                   "Bohrbild Y -90/0/+90"])


PAD = F("NLM-105", "Isolierklotz", "fert", "FR4 / Hgw 2372, 3 mm", "Saegen + Bohren", "fr4",
        lambda: holes_z(box(20, 30, P.PAD_T, center=(0, 0, P.PAD_T / 2)), [(0, 0)], 5.5),
        notes="Thermische Trennung Bett/Rahmen (Option Heizbett).", dims=["20 x 30 x 3", "Ø5.5 mittig"])


# ---------------------------------------------------------------------------- NLM-106/107 Motor-/Umlenkhalter
def _motorholder():
    # Schenkel 1 (YZ) an Stirnplatte X -16..-8 ; Schenkel 2 (XZ) Y 178..183 traegt Motor
    leg1 = box(8, 47, 76, x0=-16, y0=178, z0=-30)
    leg2 = box(54, 5, 46, x0=-70, y0=178, z0=-4.4)
    p = leg1.union(leg2)
    zc = P.Z_BELT_UP - P.PULLEY_PD / 2
    p = p.cut(cyl(23, 20, "Y", base=(P.MOTOR_X, 170, zc)))
    for dx in (-15.5, 15.5):
        for dz in (-15.5, 15.5):
            p = p.cut(cyl(3.4, 20, "Y", base=(P.MOTOR_X + dx, 170, zc + dz)))
    p = holes_x(p, [(192.0, -20.0), (214.0, -20.0), (192.0, 45.0 - 0.0), (214.0, 40.0)], 5.5)
    return p


MOTORHOLDER = F("NLM-106", "Motorhalter", "fert", "EN AW-6082 (Winkelprofil 50x50x6 oder Block)", "CNC-Fraesen",
                "alu", _motorholder,
                notes="Motorflansch Ø23 + 4x Ø3.4 (31 mm Lochkreis-Quadrat) fuer M3; 4x Ø5.5 zur Stirnplatte.",
                dims=["Schenkel 47x76x8 + 54x46x5", "Motorzentrierung Ø23", "Lochbild 31x31"])


def _idlerholder():
    leg1 = box(8, 47, 76, x0=P.RAIL_L + 8, y0=178, z0=-30)
    leg2 = box(54, 6, 46, x0=P.RAIL_L + 16, y0=178, z0=-4.4)
    p = leg1.union(leg2)
    zc = P.Z_BELT_UP - P.PULLEY_PD / 2
    p = slot_x(p, P.IDLER_X - 10, P.IDLER_X + 12, 0, zc, 5.5)  # Spannlangloch
    p = p.cut(cyl(4.2, 40, "X", base=(P.RAIL_L + 50, 181, zc)))  # Spannschraube M5
    p = holes_x(p, [(192.0, -20.0), (214.0, -20.0), (192.0, 40.0), (214.0, 40.0)], 5.5)
    return p


IDLERHOLDER = F("NLM-107", "Umlenkrollenhalter mit Spannlangloch", "fert", "EN AW-6082", "CNC-Fraesen", "alu",
                _idlerholder, notes="Langloch 22 mm fuer Riemenspannung; Spannschraube M5 axial.",
                dims=["Schenkel 47x76x8 + 54x46x6", "Langloch 5.5 x 22"])

SWHOLDER = F("NLM-108", "Endschalterhalter", "druck", "PC (Polycarbonat)", "3D-Druck, 40 % Infill", "pc_print",
             lambda: box(30, 14, 16, x0=0, y0=-7, z0=0).cut(cyl(3.4, 20, "X", base=(-1, 0, 8))),
             notes="Haelt Mikroschalter mit 2x M2.5; Befestigung M4 an Stirnplatte.", dims=["30 x 14 x 16"])

STEELDISC = F("NLM-109", "Stahleinsatz Magnetklemme", "fert", "S235JR", "Drehen", "steel_dark",
              lambda: cyl(16, 3.9), notes="In Bettplatte einkleben (Epoxid), plan mit Oberflaeche.",
              dims=["Ø16 -0.05 x 3.9"])

TRAYBLOCK = F("NLM-110", "Stuetzklotz Kettenauflage", "druck", "PC", "3D-Druck 60 %", "pc_print",
              lambda: holes_z(box(40, 40, 20, center=(0, 0, -10)), [(0, -10), (0, 10)], 5.5),
              notes="Mittelstuetze der Kettenauflage auf dem Tisch.", dims=["40 x 40 x 20"])


# ---------------------------------------------------------------------------- NLM-201 Portalseitenplatte
def _gantryplate():
    t = P.GP_T
    p = box(P.GP_X1 - P.GP_X0, t, P.GP_Z1 - P.GP_Z0, x0=P.GP_X0, y0=0, z0=P.GP_Z0)   # Y 0..8 lokal (aussen +)
    # Rollen
    for x in (-P.WHEEL_X, P.WHEEL_X):
        p = p.cut(cyl(5.2, 20, "Y", base=(x, -5, P.Z_WHEEL_TOP)))
        p = p.cut(cyl(7.2, 20, "Y", base=(x, -5, P.Z_WHEEL_BOT)))
    # Langloecher Quertraeger
    for z in (P.CB_Z0 + 10, P.CB_Z0 + 30):
        p = slot_x(p, P.GP_X0 + 12, P.GP_X1 - 12, 0, z, 5.5)
    # Riemenklemme / Kettenhalter / Klemmenkasten (M5 Gewinde 4.2)
    p = holes_y(p, [(-15, P.Z_BELT_UP + 3), (15, P.Z_BELT_UP + 3), (-20, 118), (20, 118), (-30, 150), (30, 150)], 4.2)
    # Erleichterung
    p = p.cut(box(110, 20, 60, x0=-55, y0=-5, z0=80))
    return p


GANTRYPLATE = F("NLM-201", "Portalseitenplatte", "fert", "EN AW-5083 Gussplatte 8 mm", "CNC-Fraesen 2D", "alu",
                _gantryplate,
                notes="Rollenbohrungen: oben Ø5.2 (Distanzhuelse), unten Ø7.2 (Exzenter). Rollenabstand vertikal "
                      "59.7 mm (V-Slot 40 + 19.7). 2 Langloecher 5.5 fuer Quertraeger (frei in X verschiebbar). "
                      "Rueckseitige Platte: M5 fuer Riemenklemme, Kettenhalter, Klemmenkasten.",
                dims=["230 x 256 x 8", "Rollen X +/-80, Z 49.85 / -9.85 (abs.)", "Langloecher Z 188 / 208 (abs.)"])


def _beltclamp():
    b = box(50, 18, 20, x0=-25, y0=0, z0=-7)
    b = b.cut(box(60, 11, 2.0, x0=-30, y0=4, z0=-1.0))      # Riemenschlitz
    b = b.cut(cyl(5.5, 30, "Y", base=(-15, -5, 3))).cut(cyl(5.5, 30, "Y", base=(15, -5, 3)))
    return b


BELTCLAMP = F("NLM-202", "Riemenklemme", "druck", "PC", "3D-Druck 100 % (Zahnprofil in Schlitz)", "pc_print",
              _beltclamp, notes="Beide Riemenenden mit Zahnprofil einlegen, 2x M5 an Portalseitenplatte.",
              dims=["50 x 18 x 20", "Schlitz 11 x 2"])


def _chainholder():
    b = box(40, 50, 6, x0=-20, y0=0, z0=0).union(box(40, 6, 30, x0=-20, y0=0, z0=-24))
    return b


CHAINHOLDER = F("NLM-203", "Energiekettenhalter Portal", "fert", "EN AW-6082 Winkel 50x30x6", "Saegen + Bohren",
                "alu", _chainholder, dims=["Winkel 40 lang"])


# ---------------------------------------------------------------------------- Hubeinheit (lokal: Pendelachse = 0)
def _he_plate():
    p = box(8, 70, 94, x0=-20, y0=-35, z0=34)
    # Langloecher zum Quertraeger (Z 80/100 lokal, +/-5)
    for y in (-25, 25):
        for z in (80, 100):
            s = box(20, 5.5, 10, x0=-30, y0=y - 2.75, z0=z - 5)
            s = s.union(cyl(5.5, 20, "X", base=(-30, y, z - 5))).union(cyl(5.5, 20, "X", base=(-30, y, z + 5)))
            p = p.cut(s)
    # Fuehrungsblock 4x M5 (durchgesteckt von hinten)
    p = holes_x(p, [(-12, 44), (12, 44), (-12, 60), (12, 60)], 5.5)
    # Federbruecke 2x M4
    p = holes_x(p, [(-12, 120), (12, 120)], 4.5)
    return p


HE_PLATE = F("NLM-301", "HE-Grundplatte", "fert", "EN AW-6082 8 mm", "CNC-Fraesen 2D", "alu", _he_plate,
             notes="4 Langloecher (+/-5 mm Hoehenverstellung) fuer M5 + Hammermutter im Portal-Quertraeger.",
             dims=["70 x 94 x 8", "Langloecher Y +/-25, Z 80/100 (lokal)"])


def _he_block():
    p = box(24, 64, 30, x0=-12, y0=-32, z0=37)
    for y in (-P.HE_SHAFT_DY, P.HE_SHAFT_DY):
        p = p.cut(cyl(12, 40, base=(0, y, 30)))
    p = p.cut(cyl(14, 40, base=(0, 0, 30)))
    p = holes_x(p, [(-12, 44), (12, 44), (-12, 60), (12, 60)], 4.2, x0=-13, depth=10)
    p = holes_y(p, [(0, 44), (0, 60)], 3.3, y0=20, depth=14)   # Servohalter M4
    return p


HE_BLOCK = F("NLM-302", "HE-Fuehrungsblock", "fert", "EN AW-6082", "CNC-Fraesen", "alu", _he_block,
             notes="2x Ø12 H7 (Achsabstand 44.00 +/-0.02) fuer Bund-Gleitlager von oben und unten einpressen. "
                   "Mittelbohrung Ø14 fuer Zugfeder. Rueckseite 4x M5, Seite +Y 2x M4.",
             dims=["24 x 64 x 30", "2x Ø12 H7, Abstand 44", "Ø14 mittig"])


def _he_slide():
    p = box(24, 64, 20, x0=-12, y0=-32, z0=-6)
    p = p.cut(box(12.4, 31, 15, x0=-6.2, y0=-15.5, z0=-6.01))        # Tasche Pendelbock
    p = p.cut(cyl(6, 40, "X", base=(-20, 0, 0)))                      # Pendelbolzen Ø6 H7
    for y in (-P.HE_SHAFT_DY, P.HE_SHAFT_DY):
        p = p.cut(cyl(8, 13, base=(0, y, 2)))                          # Wellen Ø8 H7
        p = p.cut(cyl(3.3, 12, "Y", base=(0, y + (-12 if y < 0 else 0), 8)))  # Gewindestift M4
    p = p.cut(cyl(3.3, 8, base=(0, 0, 8)))                             # M4 Federoese
    for y in (-27, 27):
        p = p.cut(cyl(3.3, 10, base=(0, y, -7)))                       # Pendelanschlag M4
    return p


HE_SLIDE = F("NLM-303", "HE-Schlitten mit Pendelgabel", "fert", "EN AW-6082", "CNC-Fraesen", "alu", _he_slide,
             notes="Wellen Ø8 H7 Abstand 44 (gemeinsam mit NLM-302/304 fertigen), Klemmung je M4-Gewindestift. "
                   "Pendelbohrung Ø6 H7 in X, Gegenseite M5 fuer Passschulterschraube. 2x M4 Pendelanschlag unten.",
             dims=["24 x 64 x 20", "Tasche 12.4 x 31 x 15", "Ø6 H7 quer", "2x Ø8 H7 Abstand 44"])


def _he_top():
    p = box(16, 68, 10, x0=-8, y0=-32, z0=72)
    p = p.union(box(13, 44, 10, x0=-15, y0=36, z0=72))       # Hubnase (vor dem Servogehaeuse)
    p = p.union(box(6, 4, 10, x0=-8, y0=34, z0=72))
    for y in (-P.HE_SHAFT_DY, P.HE_SHAFT_DY):
        p = p.cut(cyl(8, 20, base=(0, y, 65)))
        p = p.cut(cyl(3.3, 10, "X", base=(0, y, 77)))   # Klemm-Gewindestift M4
    p = p.cut(cyl(14, 20, base=(0, 0, 65)))
    p = p.cut(cyl(4.2, 20, base=(0, -12, 65)))          # Tiefenanschlag M5
    return p


HE_TOP = F("NLM-304", "HE-Kopfleiste mit Hubnase und Tiefenanschlag", "fert", "EN AW-6082", "CNC-Fraesen", "alu",
           _he_top, notes="Wellenbohrungen Ø8 H7 (Abstand 44), M4-Gewindestifte zum Klemmen. M5 fuer "
                          "Tiefenanschlagschraube (Kontermutter). Hubnase Y +40..+80 fuer Servohebel.",
           dims=["16 x 68 x 10 + Nase 13 x 44", "2x Ø8 H7 Abstand 44", "Ø14 mittig", "M5 bei Y-12"])


def _he_bridge():
    v = box(6, 40, 26, x0=-12, y0=-20, z0=104)
    h = box(22, 40, 8, x0=-12, y0=-20, z0=122)
    p = v.union(h)
    p = p.cut(cyl(5.5, 20, base=(0, 0, 115)))
    p = holes_x(p, [(-12, 120), (12, 120)], 4.5)
    return p


HE_BRIDGE = F("NLM-305", "HE-Federbruecke", "druck", "PC", "3D-Druck 60 %, 4 Perimeter", "pc_print", _he_bridge,
              notes="Traegt Augenschraube M5 (Federvorspannung mit Raendelmutter).", dims=["L-Winkel 40 breit"])


def _servo_holder():
    base = box(32, 5, 32, x0=-12, y0=32, z0=37)
    plate = box(6, 30, 56, x0=14.2, y0=32, z0=44)
    p = base.union(plate)
    p = p.cut(box(10, 20.6, 40.6, x0=12, y0=37.7, z0=51.7))
    for z in (62 - 14.0, 62 + 35.5 - 0.0):
        for y in (43.0, 53.0):
            p = p.cut(cyl(2.5, 20, "X", base=(10, y, z)))
    p = holes_y(p, [(0, 44), (0, 60)], 4.5, y0=25, depth=20)
    return p


SERVOHOLDER = F("NLM-306", "Servohalter", "druck", "PC", "3D-Druck 60 %, 4 Perimeter", "pc_print", _servo_holder,
                notes="Servo mit 4x M4 (Blechschraube oder M4+Mutter) an Flanschplatte; 2x M4 an NLM-302.",
                dims=["L-Teil 32 x 30 x 63"])


def _lever():
    """Drehachse = X (Servowelle), Arm in +Y; Lager 623 an der Spitze auf -X-Seite."""
    arm = box(6, 25, 8, x0=-3, y0=0, z0=-4)
    hub = cyl(16, 6, "X", base=(-3, 0, 0))
    tip = cyl(8, 6, "X", base=(-3, 25, 0))
    p = arm.union(hub).union(tip).cut(cyl(3.2, 20, "X", base=(-10, 25, 0))).cut(cyl(5, 20, "X", base=(-10, 0, 0)))
    return p


LEVER = F("NLM-307", "Hubhebel (auf Servohorn)", "druck", "PC", "3D-Druck 100 %", "pc_print", _lever,
          notes="Auf runde Metall-Servoscheibe schrauben; 623ZZ-Lager an Spitze (M3x10, R=25).",
          dims=["Hebel R = 25"])


# ---------------------------------------------------------------------------- Pendelbock (alle Module)
def _lug():
    p = box(12, 30, 16, center=(0, 0, 0))
    p = p.cut(cyl(6, 20, "X", base=(-10, 0, 0)))
    p = p.cut(cyl(4.2, 6, base=(0, -8, -8.01))).cut(cyl(4.2, 6, base=(0, 8, -8.01)))
    return p


LUG = F("NLM-405", "Pendelbock", "fert", "EN AW-6082", "CNC-Fraesen / Bohren", "alu", _lug,
        notes="Ø6 H7 in X fuer Passschulterschraube; 2x M5 von unten (Abstand 16).",
        dims=["12 x 30 x 16", "Ø6 H7 Mitte", "2x M5 Abstand 16"])


# ---------------------------------------------------------------------------- Loetmodul (lokal: Pendelachse = 0)
ZB = P.Z_BAR - P.Z_PIV       # Walzenachse lokal (-41.07)


def _bar():
    L = P.BAR_L
    b = cyl(P.BAR_D_BODY, L, "Y", base=(0, -L / 2, 0))
    for y in BB:
        b = b.union(cyl(P.BAR_D_LAND, P.LAND_W, "Y", base=(0, y - P.LAND_W / 2, 0)))
    try:
        b = b.edges("not(<Y or >Y)").chamfer(0.4)
    except Exception:
        pass
    b = b.cut(cyl(P.HEATER_D, P.HEATER_BORE_DEPTH, "Y", base=(0, L / 2 - P.HEATER_BORE_DEPTH, 0)))
    b = b.cut(cyl(P.TC_BORE_D, P.TC_BORE_DEPTH, "Y", base=(P.TC_R, L / 2 - P.TC_BORE_DEPTH, 0)))
    b = b.cut(cyl(3.3, 9, "Y", base=(0, L / 2 - 9, P.STUB_R)))      # M4 Stift hinten
    b = b.cut(cyl(3.3, 9, "Y", base=(0, -L / 2, P.STUB_R)))         # M4 Stift vorn
    b = b.cut(cyl(3.3, 9, "Y", base=(-P.TC_R, L / 2 - 9, 0)))       # M4 PE
    return b


BAR = F("NLM-401", "Loetwalze (Stegwalze) Kupfer", "fert", "Cu-ETP CW004A (Variante: C15 / Reineisen)",
        "Drehen; Bohrungen auf Drehmaschine/Fraese", "copper", _bar,
        notes="10 Loetstege Ø30 x 5 auf Ribbonteilung 18.0 (!); Grundkoerper Ø28. Heizpatronenbohrung Ø12.5 H7 "
              "(auf Ist-Mass der Patrone reiben), Tiefe 221 von +Y. TC-Bohrung Ø3.2 x 70 bei r=10.5 (3 Uhr). "
              "Stiftgewinde M4x9 auf 12 Uhr r=10 an beiden Stirnseiten, PE M4x9 bei 9 Uhr hinten. "
              "Nach Fertigung: Stege mit Flussmittel + Lot verzinnen, Freistiche NICHT verzinnen.",
        dims=["Ø30/Ø28 x 240", "Stege 10x Ø30 x 5, Teilung 18.0", "Ø12.5 H7 x 221", "Ø3.2 x 70 @ r10.5",
              "Rz <= 6.3 auf Stegen"])

BAR_STEEL = F("NLM-401S", "Loetwalze Variante Stahl", "fert", "C15 / RFe100 (Reineisen)", "Drehen", "steel",
              _bar, notes="Wie NLM-401, Werkstoff Stahl/Reineisen fuer Verschleissversuche; Sollwert ~+50 K.",
              drawing=False)


def _carrier():
    p = box(40, 266, 8, x0=-20, y0=-133, z0=-16)
    p = p.cut(cyl(5.5, 20, base=(0, -8, -20))).cut(cyl(5.5, 20, base=(0, 8, -20)))
    for y in (-126, 126):
        p = p.cut(cyl(4.5, 20, base=(-10, y, -20))).cut(cyl(4.5, 20, base=(10, y, -20)))
    for y in (-60, 60):
        p = p.cut(cyl(4.5, 20, base=(0, y, -20)))
    return p


CARRIER = F("NLM-402", "Walzentraeger", "fert", "EN AW-6082 Flachstange 40x8", "Saegen + Bohren", "alu", _carrier,
            notes="2x Ø5.5 Pendelbock (Abstand 16), 4x Ø4.5 Wangen, 2x Ø4.5 Hitzeschild-Abstandsbolzen.",
            dims=["40 x 8 x 266"])

ZSTUB = ZB + P.STUB_R


def _cheek(front=True):
    y0 = -129.0 if front else 123.0
    zb = ZB + 3.0 if front else ZB + 5.0
    p = box(30, 6, -16 - zb, x0=-15, y0=y0, z0=zb)
    p = p.cut(cyl(5.0 if front else 5.1, 20, "Y", base=(0, y0 - 5, ZSTUB)))   # Stift
    p = p.cut(cyl(3.3, 20, base=(-10, y0 + 3, -20))).cut(cyl(3.3, 20, base=(10, y0 + 3, -20)))  # M4 oben
    if front:
        p = p.cut(cyl(2.5, 20, base=(0, y0 + 3, ZSTUB + 1)))       # M3 Klemmschraube
    else:
        p = p.cut(box(28, 10, 8, x0=-14, y0=y0 - 2, z0=zb - 0.01))  # Austritt Heizpatrone/TC
    return p


CHEEK_F = F("NLM-403", "Walzentraeger-Wange vorn (Festlager)", "fert", "EN AW-6082 6 mm", "CNC-Fraesen", "alu",
            lambda: _cheek(True), notes="Stiftbohrung Ø5 H8, Klemmung M3 von oben. 2x M4 zum Walzentraeger.",
            dims=["30 x 6 x 22", "Ø5 H8"])
CHEEK_R = F("NLM-404", "Walzentraeger-Wange hinten (Loslager)", "fert", "EN AW-6082 6 mm", "CNC-Fraesen", "alu",
            lambda: _cheek(False), notes="Stiftbohrung Ø5.1 (Gleitsitz, Loslager), Ausschnitt fuer Anschlussleitungen.",
            dims=["30 x 6 x 20", "Ø5.1 Gleitsitz"])


def _stub():
    return cyl(4, 6, "Y", base=(0, -6, 0)).union(cyl(5, 14, "Y", base=(0, 0, 0)))


STUB = F("NLM-407", "Stuetzstift", "fert", "Edelstahl 1.4305", "Drehen", "stainless", _stub,
         notes="M4x6 Gewinde + Ø5 h7 x 14 Schaft (Waermebruecke zum Traeger).", dims=["Ø5 h7 x 14 + M4 x 6"])


def _shield():
    t = 0.5
    r = P.BAR_D_LAND / 2 + 2.0
    top_z = ZB + P.BAR_D_BODY / 2 + 3.5
    L = 236.0
    top = box(2 * r + 2 * t, L, t, x0=-r - t, y0=-L / 2, z0=top_z)
    s1 = box(t, L, top_z - (ZB + 2), x0=-r - t, y0=-L / 2, z0=ZB + 2)
    s2 = box(t, L, top_z - (ZB + 2), x0=r, y0=-L / 2, z0=ZB + 2)
    p = top.union(s1).union(s2)
    for y in (-60, 60):
        p = p.cut(cyl(4.5, 5, base=(0, y, top_z - 1)))
    return p


SHIELD = F("NLM-406", "Hitzeschild", "blech", "Edelstahl 1.4301, 0.5 mm", "Laserschneiden/Schere + Abkanten 2x90 Grad",
           "stainless", _shield, notes="Zuschnitt 236 x ca. 70, zwei Kantungen, 2x Ø4.5. Befestigung mit "
                                         "Abstandsbolzen M4 x 7 am Walzentraeger.", dims=["U 35 x 15, L 236"])
STANDOFF7 = K("K-F32", "Abstandsbolzen M4 x 7 Edelstahl", "F32", "stainless", lambda: solid(cq.Workplane("XY").polygon(6, 8).extrude(7)))


# ---------------------------------------------------------------------------- Flussmittelmodul (lokal)
ZT_BOT = 60.0 - P.Z_PIV     # Tankboden aussen (lokal)
ZT_TOP = 92.0 - P.Z_PIV


def _tank():
    p = box(32, 214, ZT_TOP - ZT_BOT, x0=-16, y0=-107, z0=ZT_BOT)
    p = p.cut(box(27, 209, ZT_TOP - ZT_BOT, x0=-13.5, y0=-104.5, z0=ZT_BOT + 2.5))
    for y in BB:
        p = p.union(box(9, 9, 4, center=(0, y, ZT_BOT - 2)))
        p = p.cut(box(4.8, 4.8, 20, center=(0, y, ZT_BOT)))
    # Flansch fuer Deckelschrauben
    p = p.union(box(40, 222, 3, x0=-20, y0=-111, z0=ZT_TOP - 3).cut(box(27, 209, 5, x0=-13.5, y0=-104.5, z0=ZT_TOP - 4)))
    for y in (-100, -33, 33, 100):
        for x in (-17, 17):
            p = p.cut(cyl(2.5, 10, base=(x, y, ZT_TOP - 6)))
    return p


TANK = F("NLM-501", "Flussmitteltank", "druck", "PETG (alternativ PP)", "3D-Druck 100 % Boden/Waende, 0.2 mm",
         "petg_blue", _tank,
         notes="10 Dochtschaechte 4.8x4.8 (Presssitz fuer Filz 5x5) auf Ribbonteilung. Innen Faserwatte als "
               "Kapillarspeicher. Dichtheit nach Druck mit IPA pruefen.",
         dims=["32 x 214 x 32 (+Flansch)", "10 Schaechte 4.8 x 4.8, Teilung 18.0"])


def _lid():
    p = box(40, 222, 4, x0=-20, y0=-111, z0=ZT_TOP)
    p = p.union(box(16, 34, 4, center=(0, 0, ZT_TOP + 6)))   # Sockel fuer Pendelbock
    for y in (-100, -33, 33, 100):
        for x in (-17, 17):
            p = p.cut(cyl(3.4, 10, base=(x, y, ZT_TOP - 1)))
    p = p.cut(cyl(10, 10, base=(0, 80, ZT_TOP - 1)))     # Einfuelloeffnung
    p = p.cut(cyl(1.0, 10, base=(0, -80, ZT_TOP - 1)))   # Entlueftung
    p = p.cut(cyl(5.6, 12, base=(0, -8, ZT_TOP - 1))).cut(cyl(5.6, 12, base=(0, 8, ZT_TOP - 1)))  # Einschmelzmuttern M5
    return p


LID = F("NLM-502", "Tankdeckel mit Pendelbock-Sockel", "druck", "PETG", "3D-Druck 60 %", "petg_blue", _lid,
        notes="2 Einschmelzmuttern M5 fuer Pendelbock, 8x M3 zum Tank (Dichtschnur Silikon Ø2 dazwischen), "
              "Einfuelloeffnung Ø10 mit Stopfen, Entlueftung Ø1.", dims=["40 x 222 x 4"])

WICK = F("NLM-503", "Filzdocht 5x5x40", "fert", "Polyester-/Wollfilz 5 mm", "Zuschneiden (Cuttermesser)", "felt",
         lambda: box(P.WICK, P.WICK, P.WICK_L, center=(0, 0, 0)),
         notes="Aus Filzplatte 5 mm schneiden; Spitze 30 Grad anschraegen; Ueberstand 4 mm einstellen.",
         dims=["5 x 5 x 40"], drawing=False)
WADDING = F("NLM-504", "Faserwatte (Kapillarspeicher)", "fert", "Polyesterwatte", "zuschneiden", "white_fiber",
            lambda: box(26, 207, 22, x0=-13, y0=-103.5, z0=ZT_BOT + 3), drawing=False)

PLUG = K("K-F33", "Silikonstopfen Ø10", "F33", "red", lambda: solid(cyl(12, 3, base=(0, 0, ZT_TOP + 4)).union(cyl(10, 4, base=(0, 0, ZT_TOP)))))


# ---------------------------------------------------------------------------- Niederhaltermodul (lokal, nicht gedreht)
ZR = P.Z_CONTACT + P.HD_ROLL_D / 2 - P.Z_PIV          # Rollenachse lokal (-48.07)
XR = P.X_HD_ROLL - P.X_HE_HD                           # Rollenachse lokal X (+34)
XP, ZP = XR - 40.0, ZR + 6.0                           # Wippendrehpunkt lokal


def _hd_carrier():
    p = box(40, 210, 8, x0=-20, y0=-105, z0=-16)
    p = p.cut(cyl(5.5, 20, base=(0, -8, -20))).cut(cyl(5.5, 20, base=(0, 8, -20)))
    for y in (-99, 99):
        p = p.cut(cyl(4.5, 20, base=(-10, y, -20))).cut(cyl(4.5, 20, base=(10, y, -20)))
    return p


HD_CARRIER = F("NLM-601", "Niederhalter-Traeger", "fert", "EN AW-6082 Flachstange 40x8", "Saegen + Bohren", "alu",
               _hd_carrier, dims=["40 x 8 x 210"])


def _hd_side(sign):
    y0 = 96.0 if sign > 0 else -102.0
    z0 = ZP - 10
    p = box(40, 6, -8 - z0 - 8, x0=-15, y0=y0, z0=z0)
    p = p.union(box(14, 6, 10, x0=XR - 40 + 10 + 6, y0=y0, z0=-28))     # Lasche Federleiste
    p = p.cut(cyl(8, 20, "Y", base=(XP, y0 - 5, ZP)))
    p = p.cut(cyl(3.3, 20, base=(-10, y0 + 3, -20))).cut(cyl(3.3, 20, base=(10, y0 + 3, -20)))
    p = p.cut(cyl(3.4, 20, "Y", base=(XP + 30, y0 - 5, -23)))
    return p


HD_SIDE = F("NLM-602", "Niederhalter-Seitenplatte", "fert", "EN AW-6082 6 mm", "CNC-Fraesen 2D", "alu",
            lambda: _hd_side(1), notes="Wellenbohrung Ø8 H7, 2x M4 oben, Ø3.4 fuer Federleiste. 2 Stueck (gleich).",
            dims=["40 x 6 x ~42", "Ø8 H7"])


def _rocker():
    t = P.HD_ROCK_T
    a = cyl(14, t, "Y", base=(XP, 0, ZP)).union(cyl(14, t, "Y", base=(XR, 0, ZR)))
    ang = math.degrees(math.atan2(ZR - ZP, XR - XP))
    L = math.hypot(XR - XP, ZR - ZP)
    bar = box(L, t, 12, center=(0, t / 2, 0)).rotate((0, 0, 0), (0, 1, 0), -ang).translate(((XP + XR) / 2, 0, (ZP + ZR) / 2))
    p = a.union(bar)
    p = p.cut(cyl(8.2, 20, "Y", base=(XP, -5, ZP))).cut(cyl(4.2, 20, "Y", base=(XR, -5, ZR)))
    return p


ROCKER = F("NLM-603", "Niederhalter-Wippe", "fert", "EN AW-6082 6 mm", "CNC-Fraesen 2D / Wasserstrahl", "alu",
           _rocker, notes="Drehpunkt Ø8.2, Rollenachse M5-Gewinde (Passschulterschraube). Federsitz auf Oberkante.",
           dims=["Achsabstand 40.4", "Ø8.2 / M5", "Dicke 6"])

ROLLER = F("NLM-604", "Niederhalter-Rolle", "fert", "EN AW-2007 / 6082", "Drehen", "alu_bright",
           lambda: solid(tube(P.HD_ROLL_D, 6.0, P.HD_ROLL_W, "Y", base=(0, -P.HD_ROLL_W / 2, 0)).edges().chamfer(0.5)),
           notes="Ø16 x 6, Bohrung Ø6 H8, Laufflaeche fein gedreht, Kanten 0.5x45.", dims=["Ø16 x 6", "Ø6 H8"])


def _springbar():
    p = box(12, 191, 10, x0=XP + 24, y0=-95.5, z0=-28)
    for y in BB:
        p = p.cut(cyl(7.5, 4, base=(XP + 30, y - 6, -28.01)))
        p = p.cut(cyl(2.5, 20, base=(XP + 30, y - 6, -30)))
    for y in (-95.5, 95.5):
        p = p.cut(cyl(2.5, 10, "Y", base=(XP + 30, y - (10 if y > 0 else 0), -23)))
    return p


SPRINGBAR = F("NLM-605", "Niederhalter-Federleiste", "fert", "EN AW-6082 12x10", "Saegen + Bohren", "alu",
              _springbar, notes="10 Federsitze Ø7.5x4 + M3 Fuehrungsschrauben, Stirnseiten M3.",
              dims=["12 x 10 x 191", "10x Ø7.5 x 4", "Stirnseiten M3"])


def _sleeve(L):
    return tube(12, 8.3, L, "Y", base=(0, 0, 0))


SLEEVE12 = F("NLM-606", "Distanzhuelse 12 (Wippenteilung)", "druck", "PC", "3D-Druck 100 %", "pc_print",
             lambda: _sleeve(12.0), notes="Laenge = Ribbonteilung - Wippendicke.", dims=["Ø12/Ø8.3 x 12"])
SLEEVE6 = F("NLM-607", "Distanzhuelse 6", "druck", "PC", "3D-Druck 100 %", "pc_print", lambda: _sleeve(6.0),
            dims=["Ø12/Ø8.3 x 6"])
SLEEVE18 = F("NLM-608", "Distanzhuelse 18", "druck", "PC", "3D-Druck 100 %", "pc_print", lambda: _sleeve(18.0),
             dims=["Ø12/Ø8.3 x 18"])


# ---------------------------------------------------------------------------- Parkstation / Stringklemme
XT = P.XG_PARK + P.X_HE_SOLDER        # Walzenmitte in Parkstellung (130)
XC = P.XG_PARK + P.X_HE_FLUX          # Dochte in Parkstellung (245)


def _tray_clean():
    zt = P.Z_BED_PLATE + P.BED_T
    p = box(52, 254, 14, x0=XT - 26, y0=-127, z0=zt)
    p = p.cut(box(36, 246, 11, x0=XT - 18, y0=-123, z0=zt + 3))
    p = holes_z(p, [(XT - 22, 0), (XT + 22, 0)], 4.5)
    return p


TRAY_CLEAN = F("NLM-701", "Reinigungswanne Messingwolle", "fert", "EN AW-6082", "CNC-Fraesen", "alu", _tray_clean,
               notes="Tasche 246x36x11 fuer Messingwolle (Walze 240 + Waermedehnung). 2x Ø4.5 Befestigung auf "
                     "Bettplatte (M4), Unterseite der Bohrungen nicht in der Tasche.",
               dims=["52 x 254 x 14", "Tasche 246 x 36 x 11"])
BRASSWOOL = K("K-H08", "Messingwolle", "H08", "brass_wool",
              lambda: box(34, 244, 9.5, x0=XT - 17, y0=-122, z0=P.Z_BED_PLATE + P.BED_T + 3.0))


def _cap():
    zt = P.Z_BED_PLATE + P.BED_T
    p = box(34, 224, 10, x0=XC - 17, y0=-112, z0=zt)
    p = p.cut(box(28, 218, 9, x0=XC - 14, y0=-109, z0=zt + 1.5))
    return p


CAP = F("NLM-702", "Dochtkappe (Feuchthaltung)", "druck", "PETG / PP", "3D-Druck 100 %", "petg_blue", _cap,
        notes="Enthaelt Zellstoffschwamm, mit Flussmittel/IPA befeuchtet; Dochte parken darin. Befestigung mit "
              "hitzebestaendigem Doppelklebeband (Lage durch Anschlag an Klemmleiste nicht noetig).",
        dims=["34 x 224 x 10"])
SPONGE = K("K-F34", "Zellstoffschwamm", "F34", "sponge",
           lambda: box(27, 216, 7, x0=XC - 13.5, y0=-108, z0=P.Z_BED_PLATE + P.BED_T + 1.5))


def _clampbar():
    zb = P.Z_BED + 2.0
    p = box(16, 236, 10, x0=P.X_S0 - 18, y0=-118, z0=zb)
    for y in (-108, 108):
        p = p.cut(cyl(16.4, 4.6, base=(P.X_S0 - 10, y, zb - 0.01)))
        p = p.cut(cyl(4.5, 20, base=(P.X_S0 - 10, y, zb)))
        p = p.cut(cq.Workplane("XY").circle(4.5).workplane(offset=-2.3).circle(2.25).loft()
                  .translate((P.X_S0 - 10, y, zb + 10)))
    return p


CLAMPBAR = F("NLM-703", "Stringklemmleiste (magnetisch)", "fert", "EN AW-6082 16x10", "Saegen + Bohren", "alu_dark",
             _clampbar, notes="Unterseite: Silikonstreifen 2 mm (Y +/-100) aufkleben. Enden: Topfmagnete Ø16 "
                              "eingeschraubt (M4). Klemmt die Ribbonueberstaende am Stringanfang.",
             dims=["16 x 10 x 236", "2x Senkung Ø16.4 x 4.6"])
SILSTRIP = K("K-H11", "Silikonstreifen 2 mm", "H11", "silicone_red",
             lambda: box(14, 200, 2.0, x0=P.X_S0 - 17, y0=-100, z0=P.Z_BED))


# ---------------------------------------------------------------------------- String
def _string():
    cells, front, back = [], [], []
    zc0 = P.Z_BED + P.RIB_T
    zf0 = zc0 + P.CELL_T
    for k in range(P.N_CELLS):
        x = P.X_S0 + k * (P.CELL_L + P.CELL_GAP)
        cells.append(box(P.CELL_L, P.CELL_W, P.CELL_T, x0=x, y0=-P.CELL_W / 2, z0=zc0))
        for y in BB:
            front.append(box(P.CELL_L - 2.0, P.RIB_W, P.RIB_T, x0=x, y0=y - P.RIB_W / 2, z0=zf0))
            back.append(box(P.CELL_L - 2.0, P.RIB_W, P.RIB_T, x0=x + 2.0, y0=y - P.RIB_W / 2, z0=P.Z_BED))
            # Verbindung im Spalt (vorderes Ribbon taucht nach stromauf zur Rueckseite der Vorgaengerzelle)
            if k > 0:
                back.append(box(P.CELL_GAP, P.RIB_W, zf0 + P.RIB_T - P.Z_BED, x0=x - P.CELL_GAP, y0=y - P.RIB_W / 2,
                                z0=P.Z_BED))
            else:
                back.append(box(P.TAIL_L, P.RIB_W, P.RIB_T, x0=x - P.TAIL_L, y0=y - P.RIB_W / 2, z0=P.Z_BED))
                back.append(box(1.0, P.RIB_W, zf0 + P.RIB_T - P.Z_BED, x0=x - 1.0, y0=y - P.RIB_W / 2, z0=P.Z_BED))
    xe = P.X_S0 + P.STRING_L
    for y in BB:
        back.append(box(P.TAIL_L, P.RIB_W, P.RIB_T, x0=xe, y0=y - P.RIB_W / 2, z0=P.Z_BED))
    c = cq.Compound.makeCompound([solid(s) for s in cells])
    r = cq.Compound.makeCompound([solid(s) for s in front + back])
    return c, r


_STR = {}


def _string_cells():
    if "c" not in _STR:
        _STR["c"], _STR["r"] = _string()
    return _STR["c"]


def _string_ribbons():
    if "c" not in _STR:
        _STR["c"], _STR["r"] = _string()
    return _STR["r"]


CELLS = K("S-CELL", "Solarzellen-String (14 Halbzellen M10) - Werkstueck", "-", "cell", _string_cells)
RIBBONS = K("S-RIB", "Ribbons - Werkstueck", "-", "ribbon", _string_ribbons)


# ---------------------------------------------------------------------------- Option Heissluft
def _ha_holder():
    p = box(20, 40, 24, x0=-10, y0=-20, z0=0).cut(cyl(30.5, 30, "X", base=(-15, 0, 12)))
    p = p.cut(box(30, 2, 30, x0=-15, y0=-1, z0=12))
    return p


HA_HOLDER = F("NLM-801", "Halter Heissluft-Handstueck (Option)", "druck", "PC", "3D-Druck 60 %", "pc_print",
              _ha_holder, notes="Option Vorwaermung: klemmt Handstueck Ø30 am kalten Griffende.", dims=["Klemme Ø30"])
HA_GUN = K("K-O01", "Heissluft-Handstueck (Option)", "O01", "black",
           lambda: solid(cyl(30, 110, "X", base=(0, 0, 0)).union(cyl(16, 70, "X", base=(110, 0, 0)))
                         .union(cyl(10, 15, "X", base=(180, 0, 0)))))
HEATMAT = K("K-O02", "Silikon-Heizmatte 380x230 (Option)", "O02", "silicone_red",
            lambda: box(380, 230, 1.5, center=(0, 0, -0.75)))


# =============================================================================================
# GESAMTBAUGRUPPE
# =============================================================================================
def build(xg=P.XG_PARK + 300.0, lift=None, options=False, with_string=True, chain=True):
    """Baut die Registry fuer Portalposition xg (absolut) und Hubzustaende lift = {'flux':0..1,...}."""
    lift = lift or {"flux": 0.0, "solder": 0.0, "hd": 0.0}
    R = Registry()

    # ------------------------------------------------------------------ Rahmen
    for s in (-1, 1):
        R.add(RAIL, (0, s * P.RAIL_Y, 20), group="frame", explode=(0, s * 120, 0))
    for xc in P.CROSS_X:
        R.add(CROSS, (xc, -P.CROSS_L / 2, 20), group="frame", explode=(0, 0, -60))
        for s in (-1, 1):
            for z in (0.0, 20.0):
                yface = s * (P.RAIL_Y - 10)
                if s > 0:
                    R.add(BRACKET, (xc - 10, yface, z), group="frame", explode=(0, 0, -60))
                else:
                    R.add(BRACKET, (xc - 10, yface, z), rot=[("Z", 0)], group="frame", explode=(0, 0, -60)) if False else \
                        R.add(BRACKET, (xc - 10, yface, z + 20), rot=[("X", 180)], group="frame", explode=(0, 0, -60))
        for yp in P.PAD_Y:
            R.add(PAD, (xc, yp, P.RAIL_H), group="frame", explode=(0, 0, 40))
    for xc in P.FOOT_CROSS:
        for s in (-1, 1):
            R.add(FOOTPLATE, (xc, s * P.FOOT_Y, 0), group="frame", explode=(0, 0, -100))
            R.add(FOOT, (xc, s * P.FOOT_Y, -P.FOOT_PLATE_T), group="frame", explode=(0, 0, -160))
    R.add(ENDPLATE_M, group="frame", explode=(-120, 0, 0))
    R.add(ENDPLATE_I, group="frame", explode=(120, 0, 0))
    R.add(TRAY, (0, P.CHAIN_Y, -18), group="frame", explode=(0, 120, -60))
    R.add(TRAYBLOCK, (1000, P.CHAIN_Y, -28), group="frame", explode=(0, 120, -120))
    R.add(BEDPLATE, group="bed", explode=(0, 0, 120))
    R.add(PTFE, group="bed", explode=(0, 0, 170))
    for y in (-108.0, 108.0):
        R.add(STEELDISC, (P.X_S0 - 10, y, P.Z_BED_PLATE + P.BED_T - 3.95), group="bed", explode=(0, 0, 150))
    # Antrieb statisch
    R.add(MOTORHOLDER, group="drive", explode=(-200, 0, 0))
    zc = P.Z_BELT_UP - P.PULLEY_PD / 2
    R.add(MOTOR, (P.MOTOR_X, 183, zc), rot=[("X", 90)], group="drive", explode=(-200, 80, 0))
    R.add(PULLEY, (P.MOTOR_X, 182, zc), rot=[("X", 90)], group="drive", explode=(-200, 40, 0))
    R.add(IDLERHOLDER, group="drive", explode=(200, 0, 0))
    R.add(IDLER, (P.IDLER_X, 175, zc), rot=[("X", 90)], group="drive", explode=(200, 40, 0))
    R.add(BELT, group="drive", explode=(0, 150, 0))
    R.add(SWITCH, (0.0, 154.0, 68.0), group="frame", explode=(-80, 0, 0))
    R.add(SWITCH, (P.RAIL_L, 154.0, 68.0), rot=[("Z", 180)], group="frame", explode=(80, 0, 0))
    # Schaltschrank / Bedienpult
    R.add(CABINET, (-470, -150, P.Z_TABLE), group="elec", explode=(-150, 0, 0))
    R.add(PANEL, (250, -380, P.Z_TABLE), group="elec", explode=(0, -150, 0))
    # Taster auf Pultschraege: Ebene durch (y=-380+0..120, z=80..45)
    ang = math.degrees(math.atan2(80 - 45, 120))
    def on_panel(pd, u, v, lift_=0.0):
        # u entlang X (0..200), v entlang der Schraege (0..1)
        yy = -380 + 120 * v
        zz = P.Z_TABLE + 80 - 35 * v
        R.add(pd, (250 + u, yy, zz + lift_), rot=[("X", -ang)], group="elec", explode=(0, -150, 0))
    on_panel(ESTOP_RING, 40, 0.5)
    on_panel(ESTOP, 40, 0.5)
    on_panel(BTN_W, 92, 0.72)      # HEIZUNG EIN
    on_panel(BTN_R, 128, 0.72)     # HEIZUNG AUS
    on_panel(BTN_R, 170, 0.72)     # STOP
    on_panel(BTN_G, 206, 0.72)     # START
    on_panel(ENCODER, 240, 0.72)
    on_panel(BTN_K, 170, 0.28)     # TIPP -
    on_panel(BTN_K, 206, 0.28)     # TIPP +
    on_panel(OLED, 110, 0.28, 0.5)

    # ------------------------------------------------------------------ Parkstation / Klemme / String
    R.add(TRAY_CLEAN, group="park", explode=(0, 0, 80))
    R.add(BRASSWOOL, group="park", explode=(0, 0, 110))
    R.add(CAP, group="park", explode=(0, 0, 80))
    R.add(SPONGE, group="park", explode=(0, 0, 110))
    R.add(CLAMPBAR, group="park", explode=(0, 0, 100))
    R.add(SILSTRIP, group="park", explode=(0, 0, 80))
    for y in (-108, 108):
        R.add(MAGNET, (P.X_S0 - 10, y, P.Z_BED), group="park", explode=(0, 0, 100))
    if with_string:
        R.add(CELLS, group="string", explode=(0, 0, 220))
        R.add(RIBBONS, group="string", explode=(0, 0, 220))

    # ------------------------------------------------------------------ Portal
    for s in (-1, 1):
        G = "gantry" if s > 0 else "gantry_f"
        y_plate = P.GP_Y_IN if s > 0 else -P.GP_Y_IN - P.GP_T
        R.add(GANTRYPLATE, (xg, y_plate, 0), group=G, explode=(0, s * 160, 0))
        for xw in (-P.WHEEL_X, P.WHEEL_X):
            for zw, spc in ((P.Z_WHEEL_TOP, SPACER6), (P.Z_WHEEL_BOT, ECC6)):
                R.add(WHEEL, (xg + xw, s * P.RAIL_Y, zw), rot=[("X", 90)], group=G, explode=(0, s * 100, 0))
                ysp = s * (P.RAIL_Y + P.WHEEL_W / 2 + 0.0)
                R.add(spc, (xg + xw, ysp if s > 0 else ysp, zw), rot=[("X", -90 if s > 0 else 90)], group=G,
                      explode=(0, s * 130, 0))
    G = "gantry"
    for cbx in (P.CB_X_SOLDER, P.CB_X_FLUX):
        R.add(GCB, (xg + cbx, -P.CB_L / 2, P.CB_Z0 + 20), group=G, explode=(0, 0, 160))
    R.add(BELTCLAMP, (xg, P.GP_Y_IN + P.GP_T, P.Z_BELT_UP), group=G, explode=(0, 120, 0))
    R.add(CHAINHOLDER, (xg, P.GP_Y_IN + P.GP_T, 118), group=G, explode=(0, 120, 60))
    R.add(JBOX, (xg, P.GP_Y_IN + P.GP_T, 140), group=G, explode=(0, 140, 60))

    # ------------------------------------------------------------------ Hubeinheiten + Module
    def he(name, x_he, rotz, lift_frac):
        gfix = f"he_{name}"
        gflt = f"float_{name}"
        dz = lift_frac * P.HE_LIFT
        rot = [("Z", 180)] if rotz else None
        sgn = -1 if rotz else 1

        def place(pd, xyz, group, ex=(0, 0, 0), extra_rot=None):
            x, y, z = xyz
            if rotz:
                x, y = -x, -y
            r = list(extra_rot or [])
            if rotz:
                r = r + [("Z", 180)]
            R.add(pd, (xg + x_he + x, y, P.Z_PIV + z), rot=r or None, group=group,
                  explode=(sgn * ex[0], sgn * ex[1], ex[2]) if rotz else ex, explode_mod=ex)

        place(HE_PLATE, (0, 0, 0), gfix, (-40, 0, 40))
        place(HE_BLOCK, (0, 0, 0), gfix, (0, 0, 60))
        for y in (-P.HE_SHAFT_DY, P.HE_SHAFT_DY):
            place(BUSH, (0, y, 55), gfix, (0, 0, 90))
            place(BUSH, (0, y, 49), gfix, (0, 0, 30), extra_rot=[("X", 180)])
        place(HE_BRIDGE, (0, 0, 0), gfix, (-20, 0, 110))
        place(EYEBOLT, (0, 0, 114.0), gfix, (0, 0, 140))
        place(SERVOHOLDER, (0, 0, 0), gfix, (0, 60, 40))
        place(SERVO, (11.7, 48, 62), gfix, (40, 90, 40), extra_rot=[("Y", -90)])
        if lift_frac <= 0:
            th = -30.0
        else:
            th = math.degrees(math.asin(min(1.0, (72.0 + dz - 5.0 - 62.0) / 25.0)))
        place(LEVER, (-6.0, 48, 62), f"lever_{name}", (0, 90, 40), extra_rot=[("X", th)])
        ty, tz = 48 + 25 * math.cos(math.radians(th)), 62 + 25 * math.sin(math.radians(th))
        place(BEAR623, (-11.0, ty, tz), f"lever_{name}", (0, 90, 40), extra_rot=[("Y", 90)])
        # schwimmender Teil
        place(HE_SLIDE, (0, 0, dz), gflt, (0, 0, 0))
        for y in (-P.HE_SHAFT_DY, P.HE_SHAFT_DY):
            place(SHAFT80, (0, y, 2 + dz), gflt, (0, 0, 20))
        place(HE_TOP, (0, 0, dz), gflt, (0, 0, 75))
        place(PIN6, (12.5, 0, dz), gflt, (40, 0, 0), extra_rot=[("Y", -90)])
        place(SPRING_Z, (0, 0, 33 + dz), gflt, (0, 0, 30))
        place(LUG, (0, 0, dz), gflt, (0, 0, -25))
        return dz

    # Loetmodul
    dz = he("solder", P.X_HE_SOLDER, False, lift["solder"])
    def sold(pd, xyz=(0, 0, 0), ex=(0, 0, 0), rot=None):
        R.add(pd, (xg + P.X_HE_SOLDER + xyz[0], xyz[1], P.Z_PIV + xyz[2] + dz), rot=rot, group="float_solder",
              explode=ex, explode_mod=ex)
    sold(CARRIER, ex=(0, 0, -45))
    sold(CHEEK_F, ex=(0, -40, -45))
    sold(CHEEK_R, ex=(0, 40, -45))
    sold(BAR, (0, 0, ZB), ex=(0, 0, -150))
    sold(HEATER, (0, 0, ZB), ex=(0, 260, -150))
    sold(TCPROBE, (P.TC_R, P.BAR_L / 2 - P.TC_BORE_DEPTH, ZB), ex=(0, 200, -150))
    sold(STUB, (0, -P.BAR_L / 2, ZSTUB), rot=[("Z", 180)], ex=(0, -70, -150))
    sold(STUB, (0, P.BAR_L / 2, ZSTUB), ex=(0, 70, -150))
    sold(SHIELD, ex=(0, 0, -95))
    for y in (-60, 60):
        sold(STANDOFF7, (0, y, ZB + P.BAR_D_BODY / 2 + 4.0), ex=(0, 0, -70))

    # Flussmittelmodul
    dz = he("flux", P.X_HE_FLUX, False, lift["flux"])
    def flx(pd, xyz=(0, 0, 0), ex=(0, 0, 0), rot=None):
        R.add(pd, (xg + P.X_HE_FLUX + xyz[0], xyz[1], P.Z_PIV + xyz[2] + dz), rot=rot, group="float_flux",
              explode=ex, explode_mod=ex)
    flx(TANK, ex=(0, 0, -110))
    flx(LID, ex=(0, 0, -40))
    flx(WADDING, ex=(0, 0, -80))
    flx(PLUG, (0, 80, 0), ex=(0, 0, -20))
    for y in BB:
        flx(WICK, (0, y, (P.Z_CONTACT - P.Z_PIV) + P.WICK_L / 2), ex=(0, 0, -170))

    # Niederhaltermodul (Hubeinheit gedreht, Werkzeug nicht)
    dz = he("hd", P.X_HE_HD, True, lift["hd"])
    def hd(pd, xyz=(0, 0, 0), ex=(0, 0, 0), rot=None):
        R.add(pd, (xg + P.X_HE_HD + xyz[0], xyz[1], P.Z_PIV + xyz[2] + dz), rot=rot, group="float_hd",
              explode=ex, explode_mod=ex)
    hd(HD_CARRIER, ex=(0, 0, -45))
    hd(HD_SIDE, ex=(0, 40, -60))
    hd(HD_SIDE, (0, -198, 0), ex=(0, -40, -60))
    hd(SHAFT204, (XP, 0, ZP), ex=(0, 0, -100))
    hd(SPRINGBAR, ex=(0, 0, -20))
    for i, y in enumerate(BB):
        hd(ROCKER, (0, y - 9.0, 0), ex=(0, 0, -100))
        hd(BEAR625, (XR, y, ZR), rot=[("X", 90)], ex=(0, 0, -130))
        hd(SCREW_R, (XR, y + 2.5, ZR), rot=[("X", -90)], ex=(0, 30, -130))
        hd(SPRING_D, (XP + 30, y - 6.0, ZP + 6.0 - 0.5 + 0.0), ex=(0, 0, -60))
    # Distanzhuelsen
    edges = [(-96.0, BB[0] - 9.0)] + [(BB[i] - 3.0, BB[i + 1] - 9.0) for i in range(len(BB) - 1)] + [(BB[-1] - 3.0, 96.0)]
    for (a, b) in edges:
        L = round(b - a, 1)
        sl = {12.0: SLEEVE12, 6.0: SLEEVE6, 18.0: SLEEVE18}.get(L, SLEEVE12)
        hd(sl, (XP, a, ZP), ex=(0, 0, -100))

    # ------------------------------------------------------------------ Optionen
    if options:
        for y in (-60.0, 0.0, 60.0):
            R.add(HA_HOLDER, (xg + P.CB_X_FLUX - 10 - 10, y, P.CB_Z0 - 24), group="opt_hotair")
            R.add(HA_GUN, (xg + P.CB_X_FLUX - 20, y, P.CB_Z0 - 12), rot=[("Y", 135)], group="opt_hotair")
        for i in range(4):
            x0 = P.CROSS_X[i] + 17.5
            R.add(HEATMAT, (x0 + 190, 0, P.Z_BED_PLATE), group="opt_heatbed")

    # ------------------------------------------------------------------ Energiekette
    if chain:
        CH = K("K-F19", "Energiekette 15x30 R48", "F19", "black_plastic", lambda: _chain(xg))
        R.add(CH, group="chain", explode=(0, 160, 0))
    return R
