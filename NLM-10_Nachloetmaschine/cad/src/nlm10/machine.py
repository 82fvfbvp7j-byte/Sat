"""
NLM-10 Nachloetmaschine - Bauteile und Gesamtbaugruppe.  Revision B (nach Design-Review 2)

Teilenummern:
  NLM-1xx Rahmen / Bett / Antrieb statisch      NLM-2xx Portal
  NLM-3xx Hubeinheit MGN12 (2x identisch)       NLM-4xx Loetmodul
  NLM-5xx Flussmittelmodul                      NLM-7xx Parkstation / Stringhandling
  NLM-8xx Optionen                              K-...   Kaufteile (Verweis auf Stuecklisten-ID)
Das Niederhaltermodul (NLM-6xx, Rev A) entfaellt im ersten Prototyp (DR2 R2-21). Die -X-Seite des
Loet-Quertraegers bleibt als Schnittstelle frei.
"""
import math

import cadquery as cq

from . import params as P
from .lib import (PartDef, Registry, bearing, box, cyl, gt2_idler, gt2_pulley, leveling_foot, nema17, nut,
                  screw, servo_ds3218, shoulder_screw, solid, spring_helix, tube, vslot, vwheel)

BB = P.bb_positions()
LANDS = P.land_positions_cold()
ZB = P.Z_BAR - P.Z_PIV          # Walzenachse lokal (Pendelachse = 0)
RB = P.BAR_D_BODY / 2
RL = P.BAR_D_LAND / 2


# =============================================================================================
# Hilfen
# =============================================================================================
def holes_z(wp, pts, d, depth=400, z0=-200):
    for (x, y) in pts:
        wp = wp.cut(cyl(d, depth, base=(x, y, z0)))
    return wp


def holes_x(wp, pts, d, x0=-3000, depth=6000):
    for (y, z) in pts:
        wp = wp.cut(cyl(d, depth, "X", base=(x0, y, z)))
    return wp


def holes_y(wp, pts, d, y0=-600, depth=1200):
    for (x, z) in pts:
        wp = wp.cut(cyl(d, depth, "Y", base=(x, y0, z)))
    return wp


def slot_xz(wp, x0, x1, z, w, y0=-600, depth=1200):
    """Langloch in X (Bohrachse Y)."""
    s = box(x1 - x0, depth, w, x0=x0, y0=y0, z0=z - w / 2)
    s = s.union(cyl(w, depth, "Y", base=(x0, y0, z))).union(cyl(w, depth, "Y", base=(x1, y0, z)))
    return wp.cut(s)


def slot_x_hole_x(wp, y, z0, z1, w, x0=-3000, depth=6000):
    """Langloch in Z (Bohrachse X)."""
    s = box(depth, w, z1 - z0, x0=x0, y0=y - w / 2, z0=z0)
    s = s.union(cyl(w, depth, "X", base=(x0, y, z0))).union(cyl(w, depth, "X", base=(x0, y, z1)))
    return wp.cut(s)


def csink(wp, x, y, ztop, d=5.5, dk=10.4):
    """Kegelsenkung 90 Grad von oben."""
    return wp.cut(cq.Workplane("XY").circle(dk / 2).workplane(offset=-(dk - d) / 2).circle(d / 2).loft()
                  .translate((x, y, ztop)))


# =============================================================================================
# KAUFTEILE (vereinfachte Modelle)
# =============================================================================================
def K(pn, name, bom, rmat, fn, notes=""):
    return PartDef(pn=pn, name=name, kind="kauf", material="Kaufteil", process="kaufen", rmat=rmat, fn=fn,
                   bom=bom, notes=notes)


RAIL = K("K-F01", "V-Slot 20x40 L=2000 (Laufschiene)", "F01", "alu_profile", lambda: vslot(20, 40, P.RAIL_L, "X"))
CROSS = K("K-F02", "V-Slot 20x40 L=270 (Quertraeger Rahmen)", "F02", "alu_profile", lambda: vslot(20, 40, P.CROSS_L, "Y"))
GCB = K("K-F03", "V-Slot 20x40 L=314 (Portal-Quertraeger)", "F03", "alu_profile", lambda: vslot(20, 40, P.CB_L, "Y"))
TRAY = K("K-F29", "V-Slot 20x40 L=2000 (Kettenauflage)", "F29", "alu_profile", lambda: vslot(40, 20, P.RAIL_L, "X"))


def _bracket20():
    t = 3.5
    a = box(20, t, 20, x0=-20, y0=-t, z0=0)
    b = box(t, 20, 20, x0=-t, y0=-20, z0=0)
    g = cq.Workplane("XY").polyline([(-t, -t), (-16, -t), (-t, -16)]).close().extrude(3).translate((0, 0, 8.5))
    return a.union(b).union(g).cut(cyl(5.5, 10, "Y", base=(-11, -10, 10))).cut(cyl(5.5, 10, "X", base=(-10, -11, 10)))


BRACKET = K("K-F08", "Eckwinkel 20er Nut", "F08", "alu_dark", _bracket20)
WHEEL = K("K-F04", "Solid V-Wheel Kit", "F04", "pom_black", vwheel)
SPACER6 = K("K-F06", "Distanzhuelse 6 mm", "F06", "alu", lambda: tube(10, 5.2, 6.0))
ECC6 = K("K-F05", "Exzenter-Distanz 6 mm", "F05", "alu",
         lambda: solid(cq.Workplane("XY").polygon(6, 11.5).extrude(6).cut(cyl(5.2, 6, base=(0.8, 0, 0)))))
WBOLT = K("K-N02", "Zylinderschraube M5x35 (Rollenachse)", "N02", "steel_dark", lambda: screw(5, 35))
WNUT = K("K-N02n", "Sicherungsmutter M5", "N02", "steel_dark", lambda: nut(5, 5.0))
FOOT = K("K-F18", "Stellfuss M8", "F18", "steel_dark", leveling_foot)
MOTOR = K("K-F11", "Schrittmotor NEMA17", "F11", "black", nema17)
PULLEY = K("K-F12", "GT2 Zahnscheibe 20Z", "F12", "alu", gt2_pulley)
IDLER = K("K-F13", "GT2 Umlenkrolle 10 mm", "F13", "alu", gt2_idler)
SERVO = K("K-F26", "Servo 20 kg*cm (DS3218, 180 Grad)", "F26", "black", servo_ds3218)
EYEBOLT = K("K-F23", "Augenschraube M5 + Raendelmutter", "F23", "steel",
            lambda: solid(cyl(5, 30, base=(0, 0, 0)).union(
                cq.Workplane("XZ").center(0, -5).circle(6).circle(3.5).extrude(2.5, both=True))))
SPRING_Z = K("K-F21", "Zugfeder ~0.3 N/mm (Gewichtsausgleich)", "F21", "spring",
             lambda: spring_helix(1.0, 9.0, 62.0, 21, hooks=True))
PIN6 = K("K-F25", "Zylinderstift ISO 8734 Ø6 m6 x 24 (Pendelachse)", "F25", "steel", lambda: cyl(6, 24, "X", base=(-12, 0, 0)))
BEAR623 = K("K-F30", "Kugellager 623-2Z", "F30", "steel", lambda: bearing(3, 10, 4))
MAGNET = K("K-F31", "Flachtopfmagnet Ø16x4.5 Innengewinde M4", "F31", "steel", lambda: cyl(16, 4.5))
STANDOFF3 = K("K-F32a", "Distanzhuelse M4 x 3 Edelstahl", "F32", "stainless", lambda: tube(8, 4.3, 2.95))
STANDOFF55 = K("K-F32b", "Distanzhuelse M4 x 5.5 Edelstahl", "F32", "stainless", lambda: tube(8, 4.3, 5.5))
STANDOFF21 = K("K-F39", "Abstandsbolzen M5x15 (Tank)", "F39", "alu",
               lambda: solid(cq.Workplane("XY").polygon(6, 9.2).extrude(-18 - (P.Z_TANK0 + P.TANK_H + 3 - P.Z_PIV))))
STANDOFF45 = K("K-F40", "Abstandsbolzen M5x45 (Haube)", "F40", "alu",
               lambda: solid(cq.Workplane("XY").polygon(6, 9.2).extrude(45)))
CERAMIC = K("K-H06", "Keramik-Klemmblock 3-polig", "H06", "ceramic", lambda: box(22, 14, 12, center=(0, 0, 6)))
BIMETAL = K("K-F41", "Bimetall-Temperaturschalter NC 160 °C (Zweitschutz)", "F41", "steel",
            lambda: solid(cyl(16, 4).union(box(28, 8, 1.5, center=(0, 0, 0.75)))))


def _mgn12_rail():
    r = box(8, 12, 100, x0=-25, y0=-6, z0=20)
    for y in (-6.0, 6.0):
        r = r.cut(box(3, 2.2, 100, x0=-20.5, y0=y - 1.1 + (0.8 if y < 0 else -0.8), z0=20))
    for z in (32.5, 57.5, 82.5, 107.5):
        r = r.cut(cyl(3.5, 10, "X", base=(-25, 0, z)))
    return r


def _mgn12h(zc):
    b = box(10, 27, 32.4, x0=-22, y0=-13.5, z0=zc - 16.2)
    caps = box(9, 25, 6.5, x0=-21.5, y0=-12.5, z0=zc + 16.2).union(box(9, 25, 6.5, x0=-21.5, y0=-12.5, z0=zc - 22.7))
    b = b.cut(box(6, 13, 50, x0=-25, y0=-6.5, z0=zc - 25))
    for y in (-10, 10):
        for z in (zc - 10, zc + 10):
            b = b.cut(cyl(2.5, 6, "X", base=(-13, y, z)))
    return b.union(caps)


MGN_RAIL = K("K-F42", "Profilschiene MGN12 L=100", "F42", "steel", _mgn12_rail)
MGN_CAR = K("K-F43", "Fuehrungswagen MGN12H", "F43", "steel_dark", lambda: _mgn12h(0.0))


def _belt_strands():
    t = 1.4
    zu, zl = P.Z_BELT_UP, P.Z_BELT_UP - P.PULLEY_PD
    xa, xb = P.MOTOR_X, P.IDLER_X
    y0 = P.BELT_Y - P.BELT_W / 2
    up = box(xb - xa, P.BELT_W, t, x0=xa, y0=y0, z0=zu - t / 2)
    lo = box(xb - xa, P.BELT_W, t, x0=xa, y0=y0, z0=zl - t / 2)
    r = P.PULLEY_PD / 2
    zc = (zu + zl) / 2
    a1 = tube(2 * r + t, 2 * r - t, P.BELT_W, "Y", base=(xa, y0, zc)).cut(box(r + t, 40, 3 * r, x0=xa, y0=y0 - 10, z0=zc - 1.5 * r))
    a2 = tube(2 * r + t, 2 * r - t, P.BELT_W, "Y", base=(xb, y0, zc)).cut(box(r + t, 40, 3 * r, x0=xb - r - t, y0=y0 - 10, z0=zc - 1.5 * r))
    return up.union(lo).union(a1).union(a2)


BELT = K("K-F14", "Zahnriemen GT2 9 mm Stahlcord (Schleife)", "F14", "black_rubber", _belt_strands)
PTFE = K("K-H10", "PTFE-Glasgewebe selbstklebend 0.25 mm", "H10", "ptfe",
         lambda: box(P.BED_X1 - P.PTFE_X0, P.BED_W, P.PTFE_T, x0=P.PTFE_X0, y0=-P.BED_W / 2, z0=P.Z_BED_PLATE + P.BED_T))


def _cabinet():
    b = box(150, 300, 300, x0=0, y0=0, z0=0)
    return b.union(box(2, 280, 280, x0=-2, y0=10, z0=10)).union(box(6, 12, 40, x0=-8, y0=260, z0=130))


CABINET = K("K-E12", "Schaltschrank 300x300x150", "E12", "ral7035", _cabinet)
PANEL = K("K-E13", "Bedienpult-Gehaeuse", "E13", "ral7035",
          lambda: cq.Workplane("YZ").polyline([(0, 0), (120, 0), (120, 45), (0, 80)]).close().extrude(260))
_btn = lambda: solid(cyl(30, 6).union(cyl(22, 10, base=(0, 0, 6))))
BTN_G = K("K-E11g", "Drucktaster gruen (START)", "E11", "green", _btn)
BTN_R = K("K-E11r", "Drucktaster rot (STOP / HEIZUNG AUS)", "E11", "red", _btn)
BTN_K = K("K-E11k", "Drucktaster schwarz (TIPP)", "E11", "black", _btn)
BTN_W = K("K-E11w", "Leuchttaster weiss (HEIZUNG EIN)", "E11", "white_led", _btn)
ESTOP = K("K-E09", "NOT-HALT Pilztaster", "E09", "red",
          lambda: solid(cyl(40, 3).union(cyl(26, 14, base=(0, 0, 3))).union(cyl(40, 10, base=(0, 0, 17)))))
ESTOP_RING = K("K-E09s", "NOT-HALT Schild gelb", "E09", "yellow", lambda: tube(60, 23, 1.5))
OLED = K("K-E05", "OLED I2C", "E05", "black_glossy", lambda: box(36, 30, 2, center=(0, 0, 1)))
ENCODER = K("K-E06", "Drehgeber mit Knopf", "E06", "black", lambda: solid(cyl(24, 16)))
JBOX = K("K-E20", "Klemmenkasten Hammond 1590B (Portal)", "E20", "alu_cast", lambda: box(112, 31, 60, x0=-56, y0=0, z0=0))


def _switch():
    body = box(6.4, 10, 19.8, x0=0, y0=-5, z0=0)
    lever = box(9.0, 4, 0.6, x0=6.4, y0=-2, z0=18).rotate((6.4, 0, 18.3), (6.4, 1, 18.3), 35)
    roller = cyl(5, 4, "Y", base=(12.0, -2, 12.0))
    b = body.union(lever).union(roller)
    for z in (5.15, 14.65):
        b = b.cut(cyl(2.35, 20, "X", base=(-5, 0, z)))
    return solid(b)


SWITCH = K("K-F20", "Endschalter Omron SS-5GL2 (Rollenhebel), 2x M2 + Mutter", "F20", "black", _switch)


def _chain(xg):
    zl = P.Z_TRAY_TOP + P.CHAIN_H / 2
    rc = P.CHAIN_R + P.CHAIN_H / 2
    zu = zl + 2 * rc
    L_ = P.CHAIN_LEN - math.pi * rc
    xm = xg
    xloop = (L_ + P.CHAIN_FIX_X + xm) / 2
    pitch = 25.0
    links = []
    y0 = P.CHAIN_Y - P.CHAIN_W / 2
    x = P.CHAIN_FIX_X
    while x < xloop - 1:
        links.append(box(min(pitch - 1.5, xloop - x), P.CHAIN_W, P.CHAIN_H, x0=x, y0=y0, z0=zl - P.CHAIN_H / 2))
        x += pitch
    n = int(math.pi * rc / pitch)
    for i in range(n + 1):
        a = -math.pi / 2 + math.pi * i / n
        cx, cz = xloop + rc * math.cos(a), (zl + zu) / 2 + rc * math.sin(a)
        lk = box(pitch - 1.5, P.CHAIN_W, P.CHAIN_H, center=(0, 0, 0)).rotate((0, 0, 0), (0, 1, 0), -math.degrees(a) - 90)
        links.append(lk.translate((cx, P.CHAIN_Y, cz)))
    x = xloop
    while x > xm + 1:
        links.append(box(min(pitch - 1.5, x - xm), P.CHAIN_W, P.CHAIN_H, x0=max(xm, x - pitch + 1.5), y0=y0,
                         z0=zu - P.CHAIN_H / 2))
        x -= pitch
    return cq.Compound.makeCompound([solid(l) for l in links])


# =============================================================================================
# EIGENFERTIGUNGSTEILE
# =============================================================================================
def F(pn, name, kind, material, process, rmat, fn, notes="", dims=None, drawing=True):
    return PartDef(pn=pn, name=name, kind=kind, material=material, process=process, rmat=rmat, fn=fn,
                   notes=notes, dims=dims or [], drawing=drawing)


Y_MH = (P.BELT_Y + 23.0, P.BELT_Y + 51.0)    # Bohrbild Motor-/Umlenkhalter an Stirnplatte (Y)
Z_MH = (-5.0, 45.0)                          # (Z)
ZC_BELT = P.Z_BELT_UP - P.PULLEY_PD / 2       # Achshoehe Zahnscheibe/Umlenkrolle


# ---------------------------------------------------------------------------- NLM-101 Stirnplatte (2x Gleichteil)
def _endplate(x0):
    t = P.END_T
    y1 = P.BELT_Y + 65.0
    p = box(t, y1 - P.END_Y0, P.END_Z1 - P.END_Z0, x0=x0, y0=P.END_Y0, z0=P.END_Z0)
    p = p.cut(box(t + 2, 24, 60, x0=x0 - 1, y0=P.BELT_Y - 12, z0=5))                      # Riemendurchtritt
    p = holes_x(p, [(y, z) for y in (-P.RAIL_Y, P.RAIL_Y) for z in (10.0, 30.0)], 5.5)    # Schienen
    for y in (P.CHAIN_Y - 10, P.CHAIN_Y + 10):                                            # Kettenauflage
        p = p.cut(cyl(5.5, 40, "X", base=(x0 - 10, y, -18.0)))
    p = holes_x(p, [(y, z) for y in Y_MH for z in Z_MH], 4.2)                             # M5 Motor-/Umlenkhalter
    p = holes_x(p, [(P.GP_Y_IN + 4.0, 73.15), (P.GP_Y_IN + 4.0, 82.65)], 2.4)             # Endschalter M2
    return p


ENDPLATE = F("NLM-101", "Stirnplatte (Motor- und Spannseite, 2x Gleichteil)", "fert", "EN AW-5083 Gussplatte 8 mm",
             "CNC-Fraesen 2D", "alu", lambda: _endplate(-P.END_T),
             notes="4x Ø5.5 Schienen (Gewinde M5 in Profilenden), 2x Ø5.5 mit Senkung 90 Grad aussen fuer "
                   "Kettenauflage (Senkkopf buendig – liegt unter Motorhalter), 4x M5 Motor-/Umlenkhalter "
                   "(Y 198/226, Z -5/45), 2x Ø2.4 Endschalter. Riemendurchtritt 24 x 60.",
             dims=["412 x 125 x 8", "Bohrbild Halter Y 198/226 x Z -5/45 (gleich wie NLM-106/107)"])


# ---------------------------------------------------------------------------- NLM-103 Fussadapter
FOOTPLATE = F("NLM-103", "Fussadapter", "fert", "EN AW-5083/6082 8 mm", "Saegen + Bohren", "alu",
              lambda: holes_z(holes_z(box(40, 60, P.FOOT_PLATE_T, center=(0, 0, -P.FOOT_PLATE_T / 2)), [(0, 0)], 6.8),
                              [(0, -20), (0, 20)], 5.5),
              notes="M8 mittig fuer Stellfuss; 2x Ø5.5 fuer M5 + Nutenstein im Quertraeger.",
              dims=["40 x 60 x 8", "M8 mittig", "2x Ø5.5 Abstand 40"])


# ---------------------------------------------------------------------------- NLM-104 Bettplatte
XT = P.XG_PARK + P.X_HE_SOLDER        # Walzenmitte in Parkstellung (130)
XC = P.XG_PARK + P.X_HE_FLUX          # Dochte in Parkstellung (255)


def _bedplate():
    p = box(P.BED_X1 - P.BED_X0, P.BED_W, P.BED_T, x0=P.BED_X0, y0=-P.BED_W / 2, z0=P.Z_BED_PLATE)
    zt = P.Z_BED_PLATE + P.BED_T
    for xc in P.CROSS_FIXED:
        for yp in P.PAD_Y:
            if abs(xc - 940.0) < 1:
                p = p.cut(cyl(5.5, 20, base=(xc, yp, P.Z_BED_PLATE - 5)))
            else:
                p = p.cut(box(8, 5.5, 20, center=(xc, yp, zt)))
                p = p.cut(cyl(5.5, 20, base=(xc - 4, yp, P.Z_BED_PLATE - 5))).cut(cyl(5.5, 20, base=(xc + 4, yp, P.Z_BED_PLATE - 5)))
            p = csink(p, xc, yp, zt)
    for x in (XT - 22, XT + 22):                                # Reinigungswanne M4
        p = p.cut(cyl(3.3, 12, base=(x, 0, P.Z_BED_PLATE - 1)))
    for y in (-108.0, 108.0):                                   # Stahleinsaetze Magnetklemme
        p = p.cut(cyl(16.2, 4.0, base=(P.X_S0 - 10, y, zt - 4.0)))
    return p


BEDPLATE = F("NLM-104", "Bettplatte", "fert", "EN AW-5083 Gussplatte 8 mm, beidseitig plangefraest",
             "Saegen, Bohren mit Schablone/Bohrstaender (kein CNC noetig)", "alu_bed", _bedplate,
             notes="9x Senkbohrung M5 nur ueber den Quertraegern X 110/940/1770 (mittlerer rund, aussen Langloch "
                   "13x5.5 fuer Waermedehnung). Quertraeger 525/1355 tragen ueber Stellschrauben M5 (Ebenheit "
                   "einstellen, R2-35). 2x M4 Reinigungswanne, 2x Senkung Ø16.2x4 fuer Stahleinsaetze NLM-109.",
             dims=["1700 x 250 x 8", "Ebenheit 0.1 mm", "Bohrbild Y -90/0/+90"])
PAD = F("NLM-105", "Isolierklotz", "fert", "FR4 / Hgw 2372, 3 mm", "Saegen + Bohren", "fr4",
        lambda: holes_z(box(20, 30, P.PAD_T, center=(0, 0, P.PAD_T / 2)), [(0, 0)], 5.5),
        notes="Thermische Trennung Bett/Rahmen und Reinigungswanne/Bett.", dims=["20 x 30 x 3", "Ø5.5 mittig"])


# ---------------------------------------------------------------------------- NLM-106/107 Motor-/Umlenkhalter
def _leg1(x0):
    p = box(8, 51, 85, x0=x0, y0=P.BELT_Y + 10, z0=-30)
    return holes_x(p, [(y, z) for y in Y_MH for z in Z_MH], 5.5)


def _motorholder():
    p = _leg1(-16).union(box(47, 5, 45, x0=P.MOTOR_X - 23, y0=P.BELT_Y + 10, z0=ZC_BELT - 22.5))
    p = p.cut(cyl(23, 20, "Y", base=(P.MOTOR_X, P.BELT_Y, ZC_BELT)))
    for dx in (-15.5, 15.5):
        for dz in (-15.5, 15.5):
            p = p.cut(cyl(3.4, 20, "Y", base=(P.MOTOR_X + dx, P.BELT_Y, ZC_BELT + dz)))
    return p


MOTORHOLDER = F("NLM-106", "Motorhalter", "fert", "EN AW-6082 (Block 60x60)", "CNC-Fraesen aus dem Vollen", "alu",
                _motorholder, notes="Motorzentrierung Ø23, 4x Ø3.4 (31 mm Lochquadrat); 4x Ø5.5 Bohrbild wie NLM-101.",
                dims=["Schenkel 51 x 85 x 8 + Motorplatte 47 x 45 x 5", "Ø23, 31x31"])


def _idlerholder():
    x0 = P.RAIL_L + P.END_T
    p = _leg1(x0)
    leg2 = box(62, 6, 30, x0=x0 + 8, y0=P.BELT_Y + 10, z0=ZC_BELT - 15)
    lip = box(8, 26, 30, x0=x0 + 62, y0=P.BELT_Y - 10, z0=ZC_BELT - 15)
    p = p.union(leg2).union(lip)
    for dz in (-9.0, 9.0):                                                   # Langloecher fuer Rollengabel
        s = box(24, 20, 4.5, x0=P.IDLER_X - 12, y0=P.BELT_Y + 5, z0=ZC_BELT + dz - 2.25)
        s = s.union(cyl(4.5, 20, "Y", base=(P.IDLER_X - 12, P.BELT_Y + 5, ZC_BELT + dz)))
        s = s.union(cyl(4.5, 20, "Y", base=(P.IDLER_X + 12, P.BELT_Y + 5, ZC_BELT + dz)))
        p = p.cut(s)
    p = p.cut(cyl(5.5, 20, "X", base=(x0 + 60, P.BELT_Y, ZC_BELT)))         # Spannschraube M5
    return p


IDLERHOLDER = F("NLM-107", "Umlenkrollenhalter mit Spannlippe", "fert", "EN AW-6082 (Block)", "CNC-Fraesen aus dem Vollen",
                "alu", _idlerholder,
                notes="Rollengabel NLM-111 wird mit 2x M4 in den Langloechern gefuehrt; Spannschraube M5x40 durch die "
                      "Lippe in die Gabel (zieht nach aussen). Bohrbild Stirnplatte wie NLM-106.",
                dims=["Schenkel 51 x 85 x 8 + Steg 62 x 6 x 30 + Lippe 8 x 26 x 30", "2 Langloecher 4.5 x 24"])


def _idlerfork():
    xa = P.IDLER_X
    p = box(18, 3.3, 26, x0=xa - 6, y0=P.BELT_Y - 10.5, z0=ZC_BELT - 13)            # Wange -Y
    p = p.union(box(18, 3.5, 26, x0=xa - 6, y0=P.BELT_Y + 6.5, z0=ZC_BELT - 13))     # Wange +Y
    p = p.union(box(10, 20.5, 26, x0=xa + 12, y0=P.BELT_Y - 10.5, z0=ZC_BELT - 13))  # Steg mit Spanngewinde
    p = p.cut(cyl(5.2, 40, "Y", base=(xa, P.BELT_Y - 20, ZC_BELT)))                # Rollenachse
    p = p.cut(cyl(4.2, 14, "X", base=(xa + 12, P.BELT_Y, ZC_BELT)))                # M5 Spannschraube
    for dz in (-9.0, 9.0):
        p = p.cut(cyl(3.3, 10, "Y", base=(xa, P.BELT_Y + 5, ZC_BELT + dz)))         # M4 Fuehrung
    return p


IDLERFORK = F("NLM-111", "Rollengabel (Riemenspanner)", "fert", "EN AW-6082", "CNC-Fraesen", "alu", _idlerfork,
              notes="Umlenkrolle beidseitig gefasst (M5 Achse). M5-Gewinde fuer Spannschraube, 2x M4 Fuehrung.",
              dims=["U-Gabel 28 x 20 x 26"])

STEELDISC = F("NLM-109", "Stahleinsatz Magnetklemme", "fert", "S235JR", "Drehen", "steel_dark",
              lambda: cyl(16, 3.9), notes="In Bettplatte einkleben (Epoxid), plan mit Oberflaeche.", dims=["Ø16 -0.05 x 3.9"])
TRAYBLOCK = F("NLM-110", "Stuetzklotz Kettenauflage", "druck", "PC", "3D-Druck 60 %", "pc_print",
              lambda: holes_z(box(40, 40, 20, center=(0, 0, -10)), [(0, -10), (0, 10)], 5.5), dims=["40 x 40 x 20"])
FENCE = F("NLM-112", "Seitenanschlag String", "fert", "FR4 1.2 mm (oder PTFE-Streifen)", "Saegen, aufkleben (Silikonkleber)",
          "fr4", lambda: box(1300, P.FENCE_W, P.FENCE_H, x0=300, y0=P.CELL_W / 2 + 0.5, z0=P.Z_BED),
          notes="Hinten (+Y) auf das PTFE kleben, Abstand zur Zellkante 0.5 mm. Hoehe max. 1.2 mm (Walzenfreiheit).",
          dims=["1300 x 4 x 1.2", "Kante bei Y +91.6"])


# ---------------------------------------------------------------------------- NLM-201 Portalseitenplatte
def _gantryplate():
    p = box(P.GP_X1 - P.GP_X0, P.GP_T, P.GP_Z1 - P.GP_Z0, x0=P.GP_X0, y0=0, z0=P.GP_Z0)
    for x in (-P.WHEEL_X, P.WHEEL_X):
        p = p.cut(cyl(5.2, 20, "Y", base=(x, -5, P.Z_WHEEL_TOP)))
        p = p.cut(cyl(7.2, 20, "Y", base=(x, -5, P.Z_WHEEL_BOT)))
    for cbx in (P.CB_X_SOLDER, P.CB_X_FLUX):
        for z in (P.CB_Z0 + 10, P.CB_Z0 + 30):
            p = slot_xz(p, cbx - P.CB_SLOT, cbx + P.CB_SLOT, z, 5.5)
    p = p.cut(box(90, 20, 38, x0=-45, y0=-5, z0=70))                                   # Kabeldurchfuehrung
    p = holes_y(p, [(-18, P.Z_BELT_UP + 3), (18, P.Z_BELT_UP + 3),                     # Riemenklemme
                    (-15, 137), (15, 137),                                             # Kettenhalter
                    (-45, 175), (45, 175), (-45, 205), (45, 205)], 4.2)                # Klemmenkasten
    return p


GANTRYPLATE = F("NLM-201", "Portalseitenplatte", "fert", "EN AW-5083 Gussplatte 8 mm", "CNC-Fraesen 2D", "alu",
                _gantryplate,
                notes="Rollen oben Ø5.2, unten Ø7.2 (Exzenter), Rollenabstand vertikal 59.7. Quertraeger-Langloecher "
                      "nur +/-20 mm um Nennlage (Lage anreissen). Kabeldurchfuehrung 90x38 mit Kantenschutz. Gewinde M5 "
                      "fuer Riemenklemme, Kettenhalter, Klemmenkasten.",
                dims=["230 x 263 x 8", "Rollen X +/-80, Z 49.85 / -9.85 (abs.)", "Langloecher Z 195/215 (abs.)"])


def _beltclamp_base():
    zt = P.Z_BELT_UP - 0.7
    p = box(50, 18, zt - 14, x0=-25, y0=0, z0=14)
    for i in range(25):                                    # GT2-Zahnluecken (Teilung 2)
        p = p.cut(box(1.0, 11, 0.8, x0=-24.5 + 2 * i, y0=P.BELT_Y - P.GP_Y_IN - P.GP_T - 5.5, z0=zt - 0.75))
    return p.cut(cyl(5.5, 30, "Y", base=(-18, -5, 18))).cut(cyl(5.5, 30, "Y", base=(18, -5, 18)))


BELTCLAMP_B = F("NLM-202", "Riemenklemme Unterteil (GT2-Zahnprofil)", "druck", "PC", "3D-Druck 100 %, Zahnseite oben",
                "pc_print", _beltclamp_base,
                notes="Beide Riemenenden je >= 8 Zaehne in das Zahnprofil legen, Oberteil NLM-208 aufschrauben.",
                dims=["50 x 18 x 10.3"])
BELTCLAMP_T = F("NLM-208", "Riemenklemme Oberteil", "druck", "PC", "3D-Druck 100 %", "pc_print",
                lambda: box(50, 18, 8, x0=-25, y0=0, z0=P.Z_BELT_UP + 0.7).cut(cyl(5.5, 30, "Y", base=(-18, -5, P.Z_BELT_UP + 4.7)))
                .cut(cyl(5.5, 30, "Y", base=(18, -5, P.Z_BELT_UP + 4.7))), dims=["50 x 18 x 8"])


def _chainholder():
    v = box(40, 6, 18, x0=-20, y0=0, z0=128)
    h = box(40, 67, 6, x0=-20, y0=0, z0=140)
    p = v.union(h).cut(cyl(5.5, 20, "Y", base=(-15, -5, 137))).cut(cyl(5.5, 20, "Y", base=(15, -5, 137)))
    return holes_z(p, [(-10, P.CHAIN_Y - P.GP_Y_IN - P.GP_T), (10, P.CHAIN_Y - P.GP_Y_IN - P.GP_T)], 4.5)


CHAINHOLDER = F("NLM-203", "Energiekettenhalter Portal", "fert", "EN AW-6082 Winkel 40x6", "Saegen + Bohren", "alu",
                _chainholder, notes="Kettenendstueck von unten mit 2x M4 anschrauben.", dims=["Winkel 67 x 18 x 6, L 40"])


def _cover():
    p = box(230, 2 * P.GP_Y_IN + 2 * P.GP_T, 2, x0=-115, y0=-P.GP_Y_IN - P.GP_T, z0=P.CB_Z0 + 40 + 45)
    p = p.cut(cyl(50, 10, base=(P.X_HE_SOLDER, 60, P.CB_Z0 + 80)))
    for cbx in (P.CB_X_SOLDER, P.CB_X_FLUX):
        for y in (-110, 110):
            p = p.cut(cyl(5.5, 10, base=(cbx, y, P.CB_Z0 + 80)))
    return p


COVER = F("NLM-204", "Portalhaube mit Absaugoeffnung", "blech", "EN AW-5754 2 mm", "Zuschnitt + Bohren", "alu_dark",
          _cover, notes="Beruehrungsschutz fuer Hubhebel/Servos und Absaughaube. Ø50 fuer Absaugstutzen NLM-205.",
          dims=["230 x 330 x 2", "Ø50 bei X -10 / Y +60"])
EXSTUB = F("NLM-205", "Absaugstutzen Ø50", "druck", "PC", "3D-Druck", "pc_print",
           lambda: tube(56, 50, 40, base=(0, 0, 0)).union(tube(80, 50, 3, base=(0, 0, 0))),
           notes="Schlauchanschluss Ø50 fuer Loetrauchabsaugung, mit 3 Schrauben auf Haube.", dims=["Ø56/50 x 43"])


# ---------------------------------------------------------------------------- Hubeinheit MGN12 (lokal: Pendelachse = 0)
def _he_plate():
    p = box(8, 70, 115, x0=-33, y0=-35, z0=15)
    for y in (-25, 25):
        for z in (80, 100):
            p = slot_x_hole_x(p, y, z - 5, z + 5, 5.5)
    p = holes_x(p, [(0, z) for z in (32.5, 57.5, 82.5, 107.5)], 2.5)          # M3 Schiene
    p = holes_x(p, [(19.5, 50), (19.5, 57)], 4.5)                             # Anschlagklotz
    p = holes_x(p, [(-27, 118), (-17, 118)], 4.5)                             # Federbruecke
    p = holes_x(p, [(30, 48), (30, 84)], 4.5)                                 # Servohalter
    return p


HE_PLATE = F("NLM-301", "HE-Grundplatte", "fert", "EN AW-6082 8 mm", "CNC-Fraesen 2D", "alu", _he_plate,
             notes="4x M3 fuer Schiene MGN12 (Teilung 25, Schiene mittig, senkrecht ausrichten mit Winkel). "
                   "4 Langloecher Hoehenverstellung +/-5 fuer M5 + Nutenstein im Portal-Quertraeger.",
             dims=["70 x 115 x 8", "Schienenbohrungen Z 32.5..107.5"])


def _adapter():
    v = box(8, 27, 60, x0=-12, y0=-13.5, z0=14)                     # Platte am Fuehrungswagen
    f = box(24, 40, 24.5, x0=-12, y0=-20, z0=-8.5)                  # Pendelgabel
    tab = box(60, 12, 8, x0=-4, y0=-6, z0=66)                       # Hubnase (mittig)
    stp = box(8, 8.5, 8, x0=-12, y0=13.5, z0=66)                    # Anschlaglasche
    p = v.union(f).union(tab).union(stp)
    p = p.cut(box(12.4, 31, 20.5, x0=-6.2, y0=-15.5, z0=-8.51))     # Tasche Pendelbock
    p = p.cut(cyl(6, 26, "X", base=(-13, 0, 0)))                    # Ø6 H7 beidseitig (Stift m6 eingepresst)
    for y in (-18, 18):
        p = p.cut(cyl(3.3, 10, base=(0, y, -8.6)))                  # M4 Pendelanschlag
    p = p.cut(cyl(3.3, 8, base=(0, -17, 9)))                        # M4 Federoese
    p = p.cut(cyl(4.2, 12, base=(-8, 17.75, 63)))                   # M5 Tiefenanschlag
    for y in (-10, 10):
        for z in (35, 55):
            p = p.cut(cyl(3.4, 12, "X", base=(-13, y, z)))          # 4x M3 Wagen
    return p


ADAPTER = F("NLM-303", "HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase)", "fert", "EN AW-6082",
            "CNC-Fraesen (2 Aufspannungen)", "alu", _adapter,
            notes="4x Ø3.4 auf MGN12H-Wagen (20x20). Pendelbohrung Ø6 H7 durch beide Gabelwangen (Zylinderstift m6 "
                  "eingepresst, buendig). Hubnase mittig ueber "
                  "der Schiene (R2-02). M5 Tiefenanschlag in Lasche, M4 Federoese, 2x M4 Pendelanschlag (+/-1 Grad).",
            dims=["Gabel 24 x 40 x 24.5, Platte 8 x 27 x 60, Nase 60 x 12 x 8", "Ø6 H7"])

STOPBLOCK = F("NLM-309", "Anschlagklotz Tiefenanschlag", "fert", "EN AW-6082", "Saegen + Bohren", "alu",
              lambda: holes_x(box(19, 10, 14.5, x0=-25, y0=14.5, z0=46), [(19.5, 50), (19.5, 57)], 3.3, x0=-26, depth=10),
              notes="2x M4 von hinten durch NLM-301. Gegenflaeche fuer die Anschlagschraube M5 (gehaertete Scheibe "
                    "aufkleben).", dims=["19 x 10 x 14.5"])


def _he_bridge():
    v = box(6, 20, 26, x0=-25, y0=-32, z0=104)
    h = box(31, 14, 8, x0=-25, y0=-24, z0=122)
    p = v.union(h).cut(cyl(5.5, 20, base=(0, -17, 115)))
    return holes_x(p, [(-27, 118), (-17, 118)], 4.5)


HE_BRIDGE = F("NLM-305", "HE-Federbruecke", "druck", "PC", "3D-Druck 60 %, 4 Perimeter, liegend (Zug in Schichtebene)",
              "pc_print", _he_bridge, notes="Traegt Augenschraube M5 mit Raendelmutter (Federvorspannung).",
              dims=["L-Winkel 31 x 20 x 26"])


def _servo_holder():
    plate = box(65, 6, 60, x0=-25, y0=25.2, z0=36)
    flange = box(6, 10, 52, x0=-25, y0=25.2, z0=40)
    p = plate.union(flange)
    p = p.cut(box(20.6, 10, 40.6, x0=14.7, y0=24, z0=45.7))
    for x in (20.0, 30.0):
        for z in (42.0, 91.5):
            p = p.cut(cyl(4.5, 20, "Y", base=(x, 20, z)))
    return holes_x(p, [(30, 48), (30, 84)], 4.5, x0=-30, depth=20)


SERVOHOLDER = F("NLM-306", "Servohalter", "druck", "PC", "3D-Druck 60 %, liegend (Plattenebene auf Druckbett)",
                "pc_print", _servo_holder, notes="Servo mit 4x M4 + Mutter; 2x M4 an NLM-301.",
                dims=["65 x 6 x 60 + Flansch"])


def _lever():
    arm = box(25, 6, 8, x0=0, y0=-3, z0=-4)
    hub = cyl(16, 6, "Y", base=(0, -3, 0))
    tip = cyl(8, 6, "Y", base=(25, -3, 0))
    return arm.union(hub).union(tip).cut(cyl(3.2, 20, "Y", base=(25, -10, 0))).cut(cyl(5, 20, "Y", base=(0, -10, 0)))


LEVER = F("NLM-307", "Hubhebel (auf Servohorn)", "druck", "PC", "3D-Druck 100 %, flach", "pc_print", _lever,
          notes="Auf runde Metall-Servoscheibe schrauben; 623-2Z an Spitze (M3x10, R=25).", dims=["R = 25"])


def _lug():
    p = box(12, 30, 20, center=(0, 0, 0))
    p = p.cut(cyl(6, 20, "X", base=(-10, 0, 0)))
    return p.cut(cyl(4.2, 10, base=(0, -8, -10.01))).cut(cyl(4.2, 10, base=(0, 8, -10.01)))


LUG = F("NLM-405", "Pendelbock", "fert", "EN AW-6082", "CNC-Fraesen / Bohren", "alu", _lug,
        notes="Ø6 F7 (Laufsitz auf Zylinderstift) in X; 2x M5 von unten, 10 tief (Abstand 16).",
        dims=["12 x 30 x 20", "Ø6 F7 Mitte", "2x M5 Abstand 16"])


# ---------------------------------------------------------------------------- Loetmodul (lokal)
def _bar():
    L = P.BAR_L
    b = cyl(P.BAR_D_BODY, L, "Y", base=(0, -L / 2, 0))
    for y in LANDS:
        b = b.union(cyl(P.BAR_D_LAND, P.LAND_W, "Y", base=(0, y - P.LAND_W / 2, 0)))
    try:
        b = b.edges("not(<Y or >Y)").chamfer(0.5)
    except Exception:
        pass
    b = b.cut(cyl(P.HEATER_D, P.HEATER_BORE_DEPTH, "Y", base=(0, L / 2 - P.HEATER_BORE_DEPTH, 0)))
    b = b.cut(cyl(P.KNOCKOUT_D, 25, "Y", base=(0, -L / 2 - 1, 0)))               # Ausdrueckbohrung
    b = b.cut(cyl(3.1, RB - 4.0 + 1, "X", base=(4.0, P.TC_Y, 0)))               # TC radial (3 Uhr) bis r=4
    b = b.cut(cyl(4.2, 10, "Y", base=(-8.0, -L / 2 - 0.1, 0)))                  # Helicoil M4 PE (Stirnseite vorn)
    return b


BAR = F("NLM-401", "Loetwalze (Stegwalze) Kupfer", "fert", "CuTeP CW118C (Variante Cu-ETP / C15)",
        "Drehen; Bohrungen auf Drehmaschine", "copper", _bar,
        notes=f"10 Lotstege Ø32 x 8, KALT-Teilung {P.BB_PITCH / P.BAR_HOT_K:.3f} (warm {P.BB_PITCH:.2f} bei 370 degC, Festpunkt vordere Schelle; "
              "Stegpositionen in cad/kollisionspruefung.md). "
              "Grundkoerper Ø26 (Freistich 3 mm, NICHT verzinnen). Heizpatronenbohrung Ø12.5 H7 (Istmass Patrone) "
              "x 221 von +Y, Ausdrueckbohrung Ø5 von -Y. TC-Bohrung radial Ø3.1 bei Y -115 (3 Uhr) bis r = 4. PE: "
              "Helicoil M4 Edelstahl in Stirnseite vorn (r = 8, 9 Uhr): Bohrung Ø4.2 = Kernloch HELICOIL M4 (Sondergewindebohrer), "
              "NICHT M5. Keine tragenden Gewinde im Kupfer.",
        dims=["Ø32/Ø26 x 240", f"Stege 10x Ø32 x 8, kalt Teilung {P.BB_PITCH / P.BAR_HOT_K:.3f}", "Ø12.5 H7 x 221", "Ø5 Ausdrueckbohrung",
              "Rz <= 6.3 auf Stegen"])


def _carrier(L=250.0, lug=True, straps=True, shield=True):
    p = box(40, L, 8, x0=-20, y0=-L / 2, z0=-18)
    if lug:
        p = p.cut(cyl(5.5, 20, base=(0, -8, -20))).cut(cyl(5.5, 20, base=(0, 8, -20)))
    if straps:
        for y in (-P.STRAP_Y, P.STRAP_Y):
            p = p.cut(cyl(4.5, 20, base=(-8, y, -20))).cut(cyl(4.5, 20, base=(8, y, -20)))
        for y in (-118.0, 118.0):
            p = p.cut(cyl(3.3, 20, base=(0, y, -20)))                               # Keramikklemmen M4
        p = p.cut(cyl(3.3, 20, base=(0, 40, -20)))                                  # Bimetall
    if shield:
        for y in (-60, 60):
            p = p.cut(cyl(4.5, 20, base=(0, y, -20)))
    return p


CARRIER = F("NLM-402", "Walzentraeger", "fert", "EN AW-6082 Flachstange 40x8", "Saegen + Bohren", "alu",
            lambda: _carrier(250.0),
            notes="2x Ø5.5 Pendelbock, 4x Ø4.5 Lagerschellen (Y +/-104), 2x Ø4.5 Hitzeschild, 3x M4 (Keramikklemmen "
                  "vorn/hinten, Bimetall-Zweitschutz). PE separat anschliessen.", dims=["40 x 8 x 250"])


def _strap(clamp=True):
    """Lagerschelle (Blech 1.5 Edelstahl, zweiteilig, hier als ein Koerper): Ring um Walze, Ohren, Steg zum Traeger."""
    t, w = P.STRAP_T, P.STRAP_W
    ri = RB + (0.0 if clamp else 0.15)
    ring = tube(2 * (ri + t), 2 * ri, w, "Y", base=(0, -w / 2, ZB))
    ears = box(2 * (ri + t + 7), w, 2 * t, center=(0, 0, ZB)).cut(cyl(2 * ri, w + 2, "Y", base=(0, -w / 2 - 1, ZB)))
    web = box(t, w, -18 - (ZB + ri + t) + 0.2, x0=-t / 2, y0=-w / 2, z0=ZB + ri + t - 0.2)
    foot = box(24, w, t, x0=-12, y0=-w / 2, z0=-18 - t)
    p = ring.union(ears).union(web).union(foot)
    for x in (-(ri + t + 3.5), ri + t + 3.5):
        p = p.cut(cyl(4.5, 10, base=(x, 0, ZB - 5)))
    for x in (-8, 8):
        p = p.cut(cyl(4.5, 10, base=(x, 0, -25)))
    return p


STRAP_F = F("NLM-408", "Lagerschelle vorn (Festlager, klemmend)", "blech", "Edelstahl 1.4301, 1.5 mm, 2-teilig",
            "Laserzuschnitt + Biegen ueber Dorn Ø26", "stainless", lambda: _strap(True),
            notes="Unterteil: Halbring + Ohren. Oberteil: Halbring + Steg + Fuss (90 Grad) an Walzentraeger. Ohren mit "
                  "M4 verschrauben = Klemmung (Festlager, Walze verdrehsicher; zum Umsetzen der Walze loesen).",
            dims=["Band 15 x 1.5, Innen-Ø 26.0"])
STRAP_R = F("NLM-409", "Lagerschelle hinten (Loslager)", "blech", "Edelstahl 1.4301, 1.5 mm, 2-teilig",
            "Laserzuschnitt + Biegen ueber Dorn Ø26.3", "stainless", lambda: _strap(False),
            notes="Wie NLM-408, Innen-Ø 26.3 (Spiel) – Walze gleitet axial (Waermedehnung ca. 1.4 mm). Ohren mit "
                  "Distanzhuelse verschrauben, nicht klemmen.", dims=["Band 15 x 1.5, Innen-Ø 26.3"])


def _shield():
    t = 0.5
    r = RL + 2.5
    top_z = ZB + RL + 3.0
    L = 236.0
    p = box(2 * r + 2 * t, L, t, x0=-r - t, y0=-L / 2, z0=top_z)
    p = p.union(box(t, L, top_z - (ZB + 4), x0=-r - t, y0=-L / 2, z0=ZB + 4))
    p = p.union(box(t, L, top_z - (ZB + 4), x0=r, y0=-L / 2, z0=ZB + 4))
    for y in (-60, 60):
        p = p.cut(cyl(4.5, 5, base=(0, y, top_z - 1)))
    for y in (-P.STRAP_Y, P.STRAP_Y):
        p = p.cut(box(3, P.STRAP_W + 2, 5, center=(0, y, top_z)))
    return p


SHIELD = F("NLM-406", "Hitzeschild unten (U)", "blech", "Edelstahl 1.4301, 0.5 mm", "Zuschnitt + Abkanten 2x90 Grad",
           "stainless", _shield, notes="2 Schlitze fuer die Schellenstege, 2x Ø4.5 fuer Abstandsbolzen.",
           dims=["U 38 x 15, L 236"])


def _shield2():
    z = ZB + RL + 3.0 + 4.0
    p = box(44, 236, 0.5, x0=-22, y0=-118, z0=z)
    for y in (-60, 60):
        p = p.cut(cyl(4.5, 5, base=(0, y, z - 1)))
    for y in (-P.STRAP_Y, P.STRAP_Y):
        p = p.cut(box(3, P.STRAP_W + 2, 5, center=(0, y, z)))
    return p


SHIELD2 = F("NLM-410", "Hitzeschild oben (Strahlungsblech)", "blech", "Edelstahl 1.4301, 0.5 mm", "Zuschnitt",
            "stainless", _shield2, notes="Zweite Lage mit 3.5 mm Luftspalt (R2-31).", dims=["236 x 44 x 0.5"])


def _heater():
    parts = [cyl(P.HEATER_D, P.HEATER_L, "Y", base=(0, -P.HEATER_L / 2, 0))]
    for x in (-3.0, 3.0):
        parts.append(cyl(3, 28 - 0.2, "Y", base=(x, P.HEATER_L / 2 + 0.1, 0)).union(
            cyl(3, -14 - ZB + 6, "Z", base=(x, 128.0 + 1.5, 0))))
    return cq.Compound.makeCompound([solid(q) for q in parts])


HEATER = K("K-H01", "Heizpatrone Ø12.5x200 230 V 800 W", "H01", "stainless", _heater)


def _tc():
    """Mantel-TC Ø3 radial (3 Uhr), Biegung nach oben ausserhalb des Schildes, Uebergangshuelse."""
    b = cyl(3, 22.0, "X", base=(4.0, 0, 0))
    b = b.union(cyl(3, 18, "Z", base=(25.5, 0, 0))).union(cyl(5, 20, "Z", base=(25.5, 0, 18)))
    return b


TCPROBE = K("K-H02", "Mantelthermoelement Typ K Ø3x50 mit flex. Leitung", "H02", "stainless", _tc)


# ---------------------------------------------------------------------------- Flussmittelmodul (lokal)
ZT0 = P.Z_TANK0 - P.Z_PIV            # -58
ZT1 = ZT0 + P.TANK_H                 # -42


ZWB = P.Z_WICKBOSS - P.Z_PIV


def _tank():
    p = box(36, 214, P.TANK_H, x0=-18, y0=-107, z0=ZT0)
    p = p.cut(box(26, 206, P.TANK_H - 4, x0=-13, y0=-103, z0=ZT0 + 4))
    for y in BB:
        p = p.union(cyl(9, ZT0 - ZWB + 0.5, base=(0, y, ZWB)))                    # Dochtroehrchen
        p = p.cut(cyl(P.WICK_D, 30, base=(0, y, ZWB - 1)))
    for y in (-100, -50, 0, 50, 100):
        for x in (-15.5, 15.5):
            p = p.cut(cyl(2.5, 8, base=(x, y, ZT1 - 7)))
    return p


TANK = F("NLM-501", "Flussmitteltank (Aluminium)", "fert", "EN AW-6082 Flachstange 40x20", "CNC-Fraesen", "alu",
         _tank, notes="Tasche 26 x 206 x 10.5 (ca. 55 ml, Fuellung max. 40 ml, R2-10). 10 Dochtroehrchen Ø9 x 8.5 "
                      f"mit Bohrung Ø5 auf Ribbonteilung {P.BB_PITCH:.2f} (Tank bleibt kalt) - Tankboden liegt so ueber der Klemmleiste. "
                      "10x M3 fuer Deckel, Silikonschnur Ø2 als Dichtung. Aus Flachstange 40x25 fraesen.",
         dims=["36 x 214 x 14.5 + Roehrchen Ø9 x 8.5", "Tasche 26 x 206 x 10.5", f"10x Ø5 Teilung {P.BB_PITCH:.2f}"])


def _lid():
    p = box(36, 214, 3, x0=-18, y0=-107, z0=ZT1)
    for y in (-100, -50, 0, 50, 100):
        for x in (-15.5, 15.5):
            p = p.cut(cyl(3.4, 6, base=(x, y, ZT1 - 1)))
    p = p.cut(cyl(10, 6, base=(0, 80, ZT1 - 1))).cut(cyl(1.0, 6, base=(0, -80, ZT1 - 1)))
    p = p.cut(cyl(4.2, 6, base=(0, -60, ZT1 - 1))).cut(cyl(4.2, 6, base=(0, 60, ZT1 - 1)))
    return p


LID = F("NLM-502", "Tankdeckel", "fert", "EN AW-5754 3 mm", "Zuschnitt + Bohren", "alu", _lid,
        notes="Einfuelloeffnung Ø10 (Silikonstopfen), Entlueftung Ø1, 2x M5 fuer Abstandsbolzen.",
        dims=["36 x 214 x 3"])
WICK = F("NLM-503", "Filzdocht Ø5 x 24", "fert", "Polyester-/Wollfilz 5 mm", "Zuschneiden, Spitze anschraegen", "felt",
         lambda: cyl(P.WICK_D, P.WICK_L), notes="Ueberstand 4 mm; Spitze auf 2-3 mm Breite anschraegen.", drawing=False)
WADDING = F("NLM-504", "Faserspeicher (verdichteter Filz/Markerkern)", "fert", "Polyesterfaser", "zuschneiden",
            "white_fiber", lambda: box(25, 205, P.TANK_H - 4.7, x0=-12.5, y0=-102.5, z0=ZT0 + 4.2), drawing=False)
TANKCARRIER = F("NLM-505", "Tanktraeger", "fert", "EN AW-6082 Flachstange 40x8", "Saegen + Bohren", "alu",
                lambda: _carrier(230.0, straps=False, shield=True),
                notes="2x Ø5.5 Pendelbock, 2x Ø4.5 fuer Abstandsbolzen zum Tankdeckel (Y +/-60).", dims=["40 x 8 x 230"])
PLUG = K("K-F33", "Silikonstopfen Ø10", "F33", "red", lambda: solid(cyl(12, 3, base=(0, 0, ZT1 + 3)).union(cyl(10, 3, base=(0, 0, ZT1)))))


# ---------------------------------------------------------------------------- Parkstation / Stringklemme
def _tray_clean():
    zt = P.Z_BED_PLATE + P.BED_T + P.PAD_T
    p = box(52, 252, 14, x0=XT - 26, y0=-126, z0=zt)
    p = p.cut(box(36, 246, 11, x0=XT - 18, y0=-123, z0=zt + 3))
    return holes_z(p, [(XT - 22, 0), (XT + 22, 0)], 4.5)


TRAY_CLEAN = F("NLM-701", "Reinigungswanne Messingwolle", "fert", "EN AW-6082", "CNC-Fraesen", "alu", _tray_clean,
               notes="Tasche 246x36x11. Auf 2 FR4-Kloetzen NLM-105 (thermisch getrennt, R2-20), 2x M4.",
               dims=["52 x 252 x 14", "Tasche 246 x 36 x 11"])
BRASSWOOL = K("K-H08", "Messingwolle", "H08", "brass_wool",
              lambda: box(34, 244, 9.5, x0=XT - 17, y0=-122, z0=P.Z_BED_PLATE + P.BED_T + P.PAD_T + 3.0))


def _cap():
    zt = P.Z_BED_PLATE + P.BED_T
    p = box(30, 224, 10, x0=XC - 15, y0=-112, z0=zt)
    return p.cut(box(24, 218, 9, x0=XC - 12, y0=-109, z0=zt + 1.5))


CAP = F("NLM-702", "Dochtkappe (Feuchthaltung)", "druck", "PETG / PP", "3D-Druck 100 %", "petg_blue", _cap,
        notes="Zellstoffschwamm nur mit Flussmittel tranken (kein IPA nachfuellen bei heisser Walze).",
        dims=["30 x 224 x 10"])
SPONGE = K("K-F34", "Zellstoffschwamm", "F34", "sponge",
           lambda: box(23, 216, 7, x0=XC - 11.5, y0=-108, z0=P.Z_BED_PLATE + P.BED_T + 1.5))


def _clampbar():
    zb = P.Z_BED + 1.0
    p = box(16, 236, 10, x0=P.X_S0 - 18, y0=-118, z0=zb)
    for y in (-108, 108):
        p = p.cut(cyl(16.4, 5.0, base=(P.X_S0 - 10, y, zb - 0.01)))
        p = p.cut(cyl(4.5, 20, base=(P.X_S0 - 10, y, zb)))
        p = p.cut(cq.Workplane("XY").circle(4.5).workplane(offset=-2.3).circle(2.25).loft().translate((P.X_S0 - 10, y, zb + 10)))
    return p


CLAMPBAR = F("NLM-703", "Stringklemmleiste (magnetisch)", "fert", "EN AW-6082 16x10", "Saegen + Bohren", "alu_dark",
             _clampbar, notes="Unterseite: Vollsilikon 1 mm, 60 Shore A (Y +/-100). Magnete 0.5 mm zurueckgesetzt "
                              "(Senkung 5.0 tief), ziehen die Leiste auf den Streifen (R2-29). Ziel >= 10 N Auszugskraft.",
             dims=["16 x 10 x 236", "2x Senkung Ø16.4 x 5.0"])
SILSTRIP = K("K-H11", "Vollsilikonstreifen 1 mm 60 ShA", "H11", "silicone_red",
             lambda: box(14, 200, 1.0, x0=P.X_S0 - 17, y0=-100, z0=P.Z_BED))


# ---------------------------------------------------------------------------- String
def _string():
    cells, rib = [], []
    zc0 = P.Z_BED + P.RIB_T
    zf0 = zc0 + P.CELL_T
    for k in range(P.N_CELLS):
        x = P.X_S0 + k * (P.CELL_L + P.CELL_GAP)
        cells.append(box(P.CELL_L, P.CELL_W, P.CELL_T, x0=x, y0=-P.CELL_W / 2, z0=zc0))
        for y in BB:
            rib.append(box(P.CELL_L - 2.0, P.RIB_W, P.RIB_T, x0=x, y0=y - P.RIB_W / 2, z0=zf0))
            rib.append(box(P.CELL_L - 2.0, P.RIB_W, P.RIB_T, x0=x + 2.0, y0=y - P.RIB_W / 2, z0=P.Z_BED))
            if k > 0:
                rib.append(box(P.CELL_GAP, P.RIB_W, zf0 + P.RIB_T - P.Z_BED, x0=x - P.CELL_GAP, y0=y - P.RIB_W / 2, z0=P.Z_BED))
            else:
                rib.append(box(P.TAIL_L, P.RIB_W, P.RIB_T, x0=x - P.TAIL_L, y0=y - P.RIB_W / 2, z0=P.Z_BED))
                rib.append(box(1.0, P.RIB_W, zf0 + P.RIB_T - P.Z_BED, x0=x - 1.0, y0=y - P.RIB_W / 2, z0=P.Z_BED))
    xe = P.X_S0 + P.STRING_L
    for y in BB:
        rib.append(box(P.TAIL_L, P.RIB_W, P.RIB_T, x0=xe, y0=y - P.RIB_W / 2, z0=P.Z_BED))
    return (cq.Compound.makeCompound([solid(s) for s in cells]), cq.Compound.makeCompound([solid(s) for s in rib]))


_STR = {}


def _str(i):
    if "s" not in _STR:
        _STR["s"] = _string()
    return _STR["s"][i]


CELLS = K("S-CELL", "Solarzellen-String (14 Halbzellen M10) - Werkstueck", "-", "cell", lambda: _str(0))
RIBBONS = K("S-RIB", "Ribbons - Werkstueck", "-", "ribbon", lambda: _str(1))


# ---------------------------------------------------------------------------- Optionen
def _ha_holder():
    p = box(20, 40, 24, x0=-10, y0=-20, z0=0).cut(cyl(30.5, 30, "X", base=(-15, 0, 12)))
    return p.cut(box(30, 2, 30, x0=-15, y0=-1, z0=12))


HA_HOLDER = F("NLM-801", "Halter Heissluft-Handstueck (Option)", "druck", "PC", "3D-Druck 60 %", "pc_print",
              _ha_holder, notes="Option Vorwaermung.", dims=["Klemme Ø30"])
HA_GUN = K("K-O01", "Heissluft-Handstueck (Option)", "O01", "black",
           lambda: solid(cyl(30, 110, "X").union(cyl(16, 70, "X", base=(110, 0, 0))).union(cyl(10, 15, "X", base=(180, 0, 0)))))
HEATMAT = K("K-O02", "Silikon-Heizmatte 380x230 (Option)", "O02", "silicone_red", lambda: box(380, 230, 1.5, center=(0, 0, -0.75)))


# =============================================================================================
# GESAMTBAUGRUPPE
# =============================================================================================
def build(xg=P.XG_PARK + 520.0, lift=None, options=False, with_string=True, chain=True, tilt=0.0):
    """Registry fuer Portalposition xg (absolut), Hubzustaende lift = {'flux':0..1,'solder':0..1},
    tilt = Pendelschraeglage des Loetwerkzeugs in Grad (Kollisionspruefung)."""
    lift = lift or {"flux": 0.0, "solder": 0.0}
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
                    R.add(BRACKET, (xc - 10, yface, z + 20), rot=[("X", 180)], group="frame", explode=(0, 0, -60))
        for yp in P.PAD_Y:
            R.add(PAD, (xc, yp, P.RAIL_H), group="frame", explode=(0, 0, 40))
    for xc in P.FOOT_CROSS:
        for s in (-1, 1):
            R.add(FOOTPLATE, (xc, s * P.FOOT_Y, 0), group="frame", explode=(0, 0, -100))
            R.add(FOOT, (xc, s * P.FOOT_Y, -P.FOOT_PLATE_T), group="frame", explode=(0, 0, -160))
    R.add(ENDPLATE, group="frame", explode=(-120, 0, 0))
    R.add(ENDPLATE, (P.RAIL_L + P.END_T, 0, 0), group="frame", explode=(120, 0, 0))
    R.add(TRAY, (0, P.CHAIN_Y, -18), group="frame", explode=(0, 120, -60))
    R.add(TRAYBLOCK, (1000, P.CHAIN_Y, -28), group="frame", explode=(0, 120, -120))
    R.add(BEDPLATE, group="bed", explode=(0, 0, 120))
    R.add(PTFE, group="bed", explode=(0, 0, 170))
    R.add(FENCE, group="bed", explode=(0, 0, 190))
    for y in (-108.0, 108.0):
        R.add(STEELDISC, (P.X_S0 - 10, y, P.Z_BED_PLATE + P.BED_T - 3.95), group="bed", explode=(0, 0, 150))
    # Antrieb
    R.add(MOTORHOLDER, group="drive", explode=(-200, 0, 0))
    R.add(MOTOR, (P.MOTOR_X, P.BELT_Y + 15, ZC_BELT), rot=[("X", 90)], group="drive", explode=(-200, 80, 0))
    R.add(PULLEY, (P.MOTOR_X, P.BELT_Y + 14, ZC_BELT), rot=[("X", 90)], group="drive", explode=(-200, 40, 0))
    R.add(IDLERHOLDER, group="drive", explode=(200, 0, 0))
    R.add(IDLERFORK, group="drive", explode=(260, 0, 0))
    R.add(IDLER, (P.IDLER_X, P.BELT_Y + 6.25, ZC_BELT), rot=[("X", 90)], group="drive", explode=(260, 40, 0))
    R.add(BELT, group="drive", explode=(0, 150, 0))
    R.add(SWITCH, (0.0, P.GP_Y_IN + 4.0, 68.0), group="frame", explode=(-80, 0, 0))
    R.add(SWITCH, (P.RAIL_L, P.GP_Y_IN + 4.0, 68.0), rot=[("Z", 180)], group="frame", explode=(80, 0, 0))
    # Schaltschrank / Bedienpult
    R.add(CABINET, (-470, -150, P.Z_TABLE), group="elec", explode=(-150, 0, 0))
    R.add(PANEL, (250, -380, P.Z_TABLE), group="elec", explode=(0, -150, 0))
    ang = math.degrees(math.atan2(80 - 45, 120))

    def on_panel(pd, u, v, lz=0.0):
        R.add(pd, (250 + u, -380 + 120 * v, P.Z_TABLE + 80 - 35 * v + lz), rot=[("X", -ang)], group="elec",
              explode=(0, -150, 0))
    on_panel(ESTOP_RING, 40, 0.5)
    on_panel(ESTOP, 40, 0.5)
    on_panel(BTN_W, 92, 0.72)
    on_panel(BTN_R, 128, 0.72)
    on_panel(BTN_R, 170, 0.72)
    on_panel(BTN_G, 206, 0.72)
    on_panel(ENCODER, 240, 0.72)
    on_panel(BTN_K, 170, 0.28)
    on_panel(BTN_K, 206, 0.28)
    on_panel(OLED, 110, 0.28, 0.5)

    # ------------------------------------------------------------------ Parkstation / Klemme / String
    for x in (XT - 22, XT + 22):
        R.add(PAD, (x, 0, P.Z_BED_PLATE + P.BED_T), group="park", explode=(0, 0, 60))
    R.add(TRAY_CLEAN, group="park", explode=(0, 0, 80))
    R.add(BRASSWOOL, group="park", explode=(0, 0, 110))
    R.add(CAP, group="park", explode=(0, 0, 80))
    R.add(SPONGE, group="park", explode=(0, 0, 110))
    R.add(CLAMPBAR, group="park", explode=(0, 0, 100))
    R.add(SILSTRIP, group="park", explode=(0, 0, 80))
    for y in (-108, 108):
        R.add(MAGNET, (P.X_S0 - 10, y, P.Z_BED + 1.5), group="park", explode=(0, 0, 100))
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
                ysp = s * (P.RAIL_Y + P.WHEEL_W / 2)
                R.add(spc, (xg + xw, ysp, zw), rot=[("X", -90 if s > 0 else 90)], group=G, explode=(0, s * 130, 0))
                yo = s * (P.GP_Y_IN + P.GP_T)
                R.add(WBOLT, (xg + xw, yo, zw), rot=[("X", -90 if s > 0 else 90)], group=G, explode=(0, s * 190, 0))
                yn = s * (P.RAIL_Y - P.WHEEL_W / 2)
                R.add(WNUT, (xg + xw, yn, zw), rot=[("X", 90 if s > 0 else -90)], group=G, explode=(0, s * 70, 0))
    G = "gantry"
    for cbx in (P.CB_X_SOLDER, P.CB_X_FLUX):
        R.add(GCB, (xg + cbx, -P.CB_L / 2, P.CB_Z0 + 20), group=G, explode=(0, 0, 160))
        for y in (-110, 110):
            R.add(STANDOFF45, (xg + cbx, y, P.CB_Z0 + 40), group=G, explode=(0, 0, 200))
    R.add(COVER, (xg, 0, 0), group=G, explode=(0, 0, 260))
    R.add(EXSTUB, (xg + P.X_HE_SOLDER, 60, P.CB_Z0 + 87), group=G, explode=(0, 0, 300))
    R.add(BELTCLAMP_B, (xg, P.GP_Y_IN + P.GP_T, 0), group=G, explode=(0, 120, 0))
    R.add(BELTCLAMP_T, (xg, P.GP_Y_IN + P.GP_T, 0), group=G, explode=(0, 120, 30))
    R.add(CHAINHOLDER, (xg, P.GP_Y_IN + P.GP_T, 0), group=G, explode=(0, 120, 60))
    R.add(JBOX, (xg, P.GP_Y_IN + P.GP_T, 160), group=G, explode=(0, 140, 60))

    # ------------------------------------------------------------------ Hubeinheiten
    def he(name, x_he, lift_frac, spring=True):
        gfix, gflt = f"he_{name}", f"float_{name}"
        dz = lift_frac * P.HE_LIFT
        X0 = xg + x_he

        def place(pd, xyz, group, ex=(0, 0, 0), rot=None):
            R.add(pd, (X0 + xyz[0], xyz[1], P.Z_PIV + xyz[2]), rot=rot, group=group, explode=ex, explode_mod=ex)

        place(HE_PLATE, (0, 0, 0), gfix, (-40, 0, 40))
        place(MGN_RAIL, (0, 0, 0), gfix, (-25, 0, 40))
        place(STOPBLOCK, (0, 0, 0), gfix, (-30, 30, 40))
        place(HE_BRIDGE, (0, 0, 0), gfix, (-20, 0, 110))
        if spring:
            place(EYEBOLT, (0, -17, 116.0), gfix, (0, 0, 140))
        place(SERVOHOLDER, (0, 0, 0), gfix, (0, 60, 40))
        R.add(SERVO, (X0 + P.SERVO_X, 22.7, P.Z_PIV + P.SERVO_Z), rot=("plane", (0, 0, 1), (0, -1, 0)), group=gfix,
              explode=(40, 90, 40), explode_mod=(40, 90, 40))
        phi = -30.0 if lift_frac <= 0 else math.degrees(math.asin(min(1.0, (5.0 + dz) / P.LEVER_R)))
        R.add(LEVER, (X0 + P.SERVO_X, 5.0, P.Z_PIV + P.SERVO_Z), rot=[("Y", -phi)], group=f"lever_{name}",
              explode=(40, 60, 40), explode_mod=(40, 60, 40))
        tx = P.SERVO_X + P.LEVER_R * math.cos(math.radians(phi))
        tz = P.SERVO_Z + P.LEVER_R * math.sin(math.radians(phi))
        R.add(BEAR623, (X0 + tx, 0.0, P.Z_PIV + tz), rot=[("X", 90)], group=f"lever_{name}", explode=(40, 60, 40),
              explode_mod=(40, 60, 40))
        place(MGN_CAR, (0, 0, 45 + dz), gflt, (-25, 0, 60))
        place(ADAPTER, (0, 0, dz), gflt, (0, 0, 0))
        place(PIN6, (0, 0, dz), gflt, (40, 0, 0))
        if spring:
            place(SPRING_Z, (0, -17, 27 + dz), gflt, (0, 0, 30))
        return dz

    # Loetmodul
    dz = he("solder", P.X_HE_SOLDER, lift["solder"])

    def sold(pd, xyz=(0, 0, 0), ex=(0, 0, 0), rot=None):
        x, y, z = xyz
        if tilt:   # Schraeglage um die Pendelachse (X durch 0)
            a = math.radians(tilt)
            y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
            rot = (rot or []) + [("X", tilt)]
        R.add(pd, (xg + P.X_HE_SOLDER + x, y, P.Z_PIV + z + dz), rot=rot, group="float_solder", explode=ex,
              explode_mod=ex)
    sold(LUG, ex=(0, 0, -25))
    sold(CARRIER, ex=(0, 0, -45))
    sold(BAR, (0, 0, ZB), ex=(0, 0, -170))
    sold(HEATER, (0, 0, ZB), ex=(0, 280, -170))
    sold(TCPROBE, (0, P.TC_Y, ZB), ex=(60, -60, -170))
    sold(STRAP_F, (0, -P.STRAP_Y, 0), ex=(0, -30, -110))
    sold(STRAP_R, (0, P.STRAP_Y, 0), ex=(0, 30, -110))
    sold(SHIELD, ex=(0, 0, -85))
    sold(SHIELD2, ex=(0, 0, -65))
    for y in (-60, 60):
        sold(STANDOFF3, (0, y, ZB + RL + 3.5), ex=(0, 0, -75))
        sold(STANDOFF55, (0, y, ZB + RL + 7.5), ex=(0, 0, -55))
    for y in (-118.0, 118.0):
        sold(CERAMIC, (0, y, -10.0), ex=(0, 0, 30))
    sold(BIMETAL, (0, 40, -10.0), ex=(0, 0, 30))

    # Flussmittelmodul (ohne Ausgleichsfeder)
    dz = he("flux", P.X_HE_FLUX, lift["flux"], spring=False)

    def flx(pd, xyz=(0, 0, 0), ex=(0, 0, 0), rot=None):
        R.add(pd, (xg + P.X_HE_FLUX + xyz[0], xyz[1], P.Z_PIV + xyz[2] + dz), rot=rot, group="float_flux",
              explode=ex, explode_mod=ex)
    flx(LUG, ex=(0, 0, -25))
    flx(TANKCARRIER, ex=(0, 0, -45))
    for y in (-60, 60):
        flx(STANDOFF21, (0, y, ZT1 + 3), ex=(0, 0, -60))
    flx(LID, ex=(0, 0, -80))
    flx(TANK, ex=(0, 0, -120))
    flx(WADDING, ex=(0, 0, -100))
    flx(PLUG, (0, 80, 0), ex=(0, 0, -70))
    for y in BB:
        flx(WICK, (0, y, P.Z_CONTACT - P.Z_PIV), ex=(0, 0, -160))

    # ------------------------------------------------------------------ Optionen
    if options:
        for y in (-60.0, 0.0, 60.0):
            R.add(HA_HOLDER, (xg + P.CB_X_FLUX - 20, y, P.CB_Z0 - 24), group="opt_hotair")
            R.add(HA_GUN, (xg + P.CB_X_FLUX - 20, y, P.CB_Z0 - 12), rot=[("Y", 135)], group="opt_hotair")
        for i in range(4):
            R.add(HEATMAT, (P.CROSS_X[i] + 207.5, 0, P.Z_BED_PLATE), group="opt_heatbed")

    if chain:
        CH = K("K-F19", "Energiekette 15x30 R48", "F19", "black_plastic", lambda: _chain(xg))
        R.add(CH, group="chain", explode=(0, 160, 0))
    return R
