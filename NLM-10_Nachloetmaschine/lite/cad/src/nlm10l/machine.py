"""
NLM-10 Lite - Bauteile und Gesamtbaugruppe.

Fertigungsarten (PartDef.kind):
  'kauf'  Kaufteil            'druck' 3D-Druck (PETG/PC)
  'hand'  Handfertigung aus Halbzeug: Saegen, Bohren (Saeulenbohrmaschine), Gewinde schneiden - KEIN CNC, KEIN Drehen
Teilenummern:  L-1xx Rahmen/Bett/Antrieb   L-2xx Portal   L-3xx Hubeinheit (2x identisch)
               L-4xx Loetwerkzeug Heizpatrone   L-5xx Flussmittel   K-...  Kaufteile (Stuecklisten-ID)
Normteil-Modelle werden aus dem NLM-10-Hauptmodell (cad/src/nlm10) mitbenutzt.
"""
import math

import cadquery as cq

from nlm10.lib import (Inst, PartDef, Registry, box, cyl, gt2_idler, gt2_pulley, leveling_foot, nema17,
                       nut, screw, servo_ds3218, shoulder_screw, solid, tube, vslot, vwheel, bearing)
from nlm10.machine import _bracket20, _mgn12_rail, _mgn12h, _switch

from . import params as P

BB = P.bb_positions()
BANDS = P.band_positions_cold()


# =============================================================================================
# Hilfen
# =============================================================================================
def K(pn, name, bom, rmat, fn, notes=""):
    return PartDef(pn=pn, name=name, kind="kauf", material="Kaufteil", process="kaufen", rmat=rmat, fn=fn,
                   bom=bom, notes=notes)


def F(pn, name, kind, material, process, rmat, fn, notes="", dims=None, drawing=True):
    return PartDef(pn=pn, name=name, kind=kind, material=material, process=process, rmat=rmat, fn=fn,
                   notes=notes, dims=dims or [], drawing=drawing)


def hx(wp, pts, d, x0=-3000, depth=6000):
    """Bohrungen entlang X an (y, z)."""
    for (y, z) in pts:
        wp = wp.cut(cyl(d, depth, "X", base=(x0, y, z)))
    return wp


def hy(wp, pts, d, y0=-600, depth=1200):
    """Bohrungen entlang Y an (x, z)."""
    for (x, z) in pts:
        wp = wp.cut(cyl(d, depth, "Y", base=(x, y0, z)))
    return wp


def hz(wp, pts, d, z0=-200, depth=400):
    for (x, y) in pts:
        wp = wp.cut(cyl(d, depth, "Z", base=(x, y, z0)))
    return wp


def L(xyz=(0, 0, 0), rz=0.0):
    """Location: Drehung um Z (Grad) um den Ursprung, dann Verschiebung."""
    loc = cq.Location(cq.Vector(*xyz))
    if rz:
        loc = loc * cq.Location(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), rz)
    return loc


def LR(xyz, axis, ang):
    return cq.Location(cq.Vector(*xyz)) * cq.Location(cq.Vector(0, 0, 0), cq.Vector(*axis), ang)


def LP(origin, xdir, zdir):
    return cq.Location(cq.Plane(origin=cq.Vector(*origin), xDir=cq.Vector(*xdir), normal=cq.Vector(*zdir)))


def bracket_loc(corner, ext_a, ext_b, hdir):
    """Eckwinkel 20er: Schenkel a liegt auf Profil A und zeigt in ext_a, Schenkel b auf Profil B in ext_b,
    Hoehe 20 in Richtung hdir ab corner. Profil A liegt auf der Seite -ext_b, Profil B auf der Seite -ext_a."""
    xd = cq.Vector(*[-c for c in ext_a])
    yd = cq.Vector(*[-c for c in ext_b])
    zd = xd.cross(yd)
    h = cq.Vector(*hdir)
    o = cq.Vector(*corner)
    if zd.dot(h) < 0:
        o = o + h * 20.0
    return LP((o.x, o.y, o.z), (xd.x, xd.y, xd.z), (zd.x, zd.y, zd.z))


class R2(Registry):
    def put(self, pdef, loc, group, explode=(0, 0, 0), explode_mod=(0, 0, 0)):
        pdef = self.part(pdef)
        self.insts.append(Inst(pdef, loc, group, explode, explode_mod, ""))
        return loc


# =============================================================================================
# KAUFTEILE
# =============================================================================================
RAIL = K("K-F01", "V-Slot 20x40 L=2000 (Laufschiene)", "F01", "alu_profile", lambda: vslot(20, 40, P.RAIL_L, "X"))
CROSS = K("K-F02", "V-Slot 20x40 L=270 (Quertraeger Rahmen)", "F02", "alu_profile", lambda: vslot(20, 40, P.CROSS_L, "Y"))
POST = K("K-L05a", "V-Slot 20x40 L=120 (Portalsaeule)", "L05a", "alu_profile",
         lambda: vslot(40, 20, P.POST_Z1 - P.POST_Z0, "Z"))
BEAM = K("K-L05b", "V-Slot 20x40 L=360 (Portal-Quertraeger, liegend)", "L05b", "alu_profile",
         lambda: vslot(40, 20, P.BEAM_L, "Y"))
HTR = K("K-L05c", "V-Slot 20x20 L=110 (Hubtraeger senkrecht)", "L05c", "alu_profile",
        lambda: vslot(20, 20, P.HT_Z1 - P.HT_Z0, "Z"))
BRACKET = K("K-F08", "Eckwinkel 20er Nut", "F08", "alu_dark", _bracket20)
WHEEL = K("K-F04", "Solid V-Wheel Kit", "F04", "pom_black", vwheel)
SPACER6 = K("K-F06", "Distanzhuelse 6 mm", "F06", "alu", lambda: tube(10, 5.2, 6.0))
ECC6 = K("K-F05", "Exzenter-Distanz 6 mm", "F05", "alu",
         lambda: solid(cq.Workplane("XY").polygon(6, 11.5).extrude(6).cut(cyl(5.2, 6, base=(0.8, 0, 0)))))
WBOLT = K("K-N02", "Zylinderschraube M5x25 (Rollenachse)", "N02", "steel_dark", lambda: screw(5, 25))
FOOT = K("K-L17", "Gelenkfuss M6 Ø30 + Nutenstein M6", "L17", "steel_dark", lambda: leveling_foot(6, P.FOOT_H, 30.0))
MOTOR = K("K-F11", "Schrittmotor NEMA17", "F11", "black", nema17)
PULLEY = K("K-F12", "GT2 Zahnscheibe 20Z", "F12", "alu", gt2_pulley)
IDLER = K("K-F13", "GT2 Umlenkrolle 10 mm", "F13", "alu", gt2_idler)
SERVO = K("K-F26", "Servo 20 kg*cm (DS3218, 180 Grad)", "F26", "black", servo_ds3218)
MGN_RAIL = K("K-F42", "Profilschiene MGN12 L=100", "F42", "steel", _mgn12_rail)
MGN_CAR = K("K-F43", "Fuehrungswagen MGN12H", "F43", "steel_dark", lambda: _mgn12h(0.0))
SWITCH = K("K-F20", "Endschalter Omron SS-5GL2 (Rollenhebel)", "F20", "black", _switch)
BEAR623 = K("K-F30", "Kugellager 623-2Z (Laufrolle Hubhebel)", "F30", "steel", lambda: bearing(3, 10, 4))
PIN6 = K("K-L21", "Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt)", "L21", "steel",
         lambda: cyl(P.PIN_D, 20.0, "Y", base=(0, P.PIN_OUT - 20.0, 0)))
SHSCREW = K("K-L15", "Passschulterschraube ISO 7379 Ø6x10 M5 (Pendelachse)", "L15", "steel_dark",
            lambda: shoulder_screw(6.0, 10.0, 5.0, 9.5, 10.0, 4.5))
HORN = K("K-F26h", "Alu-Rundhorn 25T Ø25 (Servo-Zubehoer)", "F26", "alu", lambda: cyl(25, P.HORN_T, "Y"))
WASHER_PTFE = K("K-L15w", "PTFE-Scheibe 6,2x12x1", "L15", "white_fiber", lambda: tube(12, 6.2, 1.0))
JBOX = K("K-E20", "Klemmenkasten Hammond 1590B (Portal)", "E20", "alu_cast", lambda: box(112, 31, 60, x0=-56, y0=0, z0=0))
BIMETAL = K("K-F41", "Bimetall-Temperaturschalter NC, Keramikgehaeuse (Zweitschutz)", "F41", "steel",
            lambda: solid(cyl(16, 4).union(box(28, 8, 1.5, center=(0, 0, 0.75)))))
GPLATE = K("K-L04", "V-Slot Gantry Plate Large 127x88x3 (Ooznest VSGP-L)", "L04", "alu_dark",
           lambda: hy(box(P.GP_L, P.GP_T, P.GP_H, center=(0, P.GP_T / 2, 0)),
                      [(sx * P.WHEEL_X, sz) for sx in (-1, 1) for sz in (P.Z_WHEEL_TOP - P.GP_ZC, P.Z_WHEEL_BOT - P.GP_ZC)]
                      + [(sx, sz) for sx in (-10, 10) for sz in (-30, 30)], 5.2))
THUMB = K("K-L16", "Zylinderschraube niedriger Kopf DIN 7984 M5x12 (Klemmleiste)", "L16", "steel_dark",
          lambda: solid(cyl(8.5, 3.5).union(cyl(5, 12, base=(0, 0, -12)))))
SILICONE = K("K-H16", "Vollsilikon 1 mm (Klemmleiste)", "H16", "silicone_red", lambda: box(10, 182, 1.0, x0=0, y0=-91, z0=0))
PTFE = K("K-L19", "PTFE-Glasgewebe selbstklebend 0,25 mm (2 Bahnen 100 mm)", "L19", "ptfe",
         lambda: box(P.BED_X1 - P.PTFE_X0, P.BED_W, P.PTFE_T, x0=P.PTFE_X0, y0=-P.BED_W / 2, z0=P.Z_BED_PLATE + P.BED_T))
BRASS = K("K-H08", "Messingwolle", "H08", "brass_wool", lambda: box(26, 176, 15, x0=-13, y0=-88, z0=0))
SPONGE = K("K-F34", "Zellstoffschwamm (Dochtpark)", "F34", "sponge", lambda: box(24, 180, 8, x0=-12, y0=-90, z0=0))
COLLAR = K("K-L14", "Stellring DIN 705 A10 Edelstahl", "L14", "stainless", lambda: tube(20, 10, 10, "Y"))



def _heater():
    body = cyl(P.HT_D, P.HT_L, "Y", base=(0, -P.HT_L / 2, 0))
    lead = cyl(5, 12, "Y", base=(0, P.HT_L / 2, 0)).union(cyl(5, 50, "Z", base=(0, P.HT_L / 2 + 9.5, 0)))
    return cq.Compound.makeCompound([solid(body), solid(lead)])


HEATER = K("K-L01", "Heizpatrone Ø10x250 230 V 400-500 W Edelstahlmantel (Standard)", "L01", "stainless", _heater,
           notes="Mantel nur an 10 Baendern verzinnt (siehe Montageanleitung)")


def _tc():
    y0 = P.TC_Y
    tip = cyl(P.TC_D, 9.0, "Y", base=(0, y0 - 4.5, P.HT_D / 2 + P.TC_D / 2))
    lead = cyl(P.TC_D, 30, "Z", base=(0, y0 + 4.5, P.HT_D / 2 + P.TC_D / 2))
    return cq.Compound.makeCompound([solid(tip), solid(lead)])


TC = K("K-L22", "Mantelthermoelement Typ K Ø1,5 (unter Schelle geklemmt)", "L22", "steel", _tc)


def _tcclamp():
    band = tube(P.HT_D + 2 * P.TC_D + 1.6, P.HT_D, 7, "Y", base=(0, P.TC_Y - 3.5, 0))
    housing = box(6, 7, 8, x0=-P.HT_D / 2 - P.TC_D - 6.5, y0=P.TC_Y - 3.5, z0=-4)
    return solid(band.union(housing))


TCCLAMP = K("K-L18", "Mini-Schlauchschelle Edelstahl 8-12 mm W4 (klemmt Thermoelement auf den Mantel)", "L18",
            "stainless", _tcclamp)


def _bands():
    """Verzinnte Baender (nur Visualisierung, 0.1 mm Lotschicht)."""
    s = []
    for y in BANDS:
        s.append(solid(tube(P.HT_D + 0.2, P.HT_D, P.BAND_W, "Y", base=(0, y - P.BAND_W / 2, 0))))
    return cq.Compound.makeCompound(s)


BANDS_SOLDER = K("S-BAND", "Verzinnung (10 Baender) - Teil der Heizpatrone", "-", "solder", _bands)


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


BELT = K("K-F14", "Zahnriemen GT2 9 mm (Schleife)", "F14", "black_rubber", _belt_strands)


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
# EIGENFERTIGUNG - Handfertigung aus Halbzeug (Saegen/Bohren/Gewinde)
# =============================================================================================
HAND = "Saegen, Bohren (Saeulenbohrmaschine, Bohrlehre/Anriss), Gewinde von Hand"


# ---------------------------------------------------------------------------- L-101 Bettplatte
def _bed():
    b = box(P.BED_X1 - P.BED_X0, P.BED_W, P.BED_T, x0=P.BED_X0, y0=-P.BED_W / 2, z0=P.Z_BED_PLATE)
    zt = P.Z_BED_PLATE + P.BED_T
    for xc in P.CROSS_X:
        for y in (-P.BED_SCREW_Y, P.BED_SCREW_Y):
            b = b.cut(cyl(5.5, 30, base=(xc, y, P.Z_BED_PLATE - 5)))
            b = b.cut(cq.Workplane("XY").circle(5.2).workplane(offset=-2.7).circle(2.75).loft().translate((xc, y, zt)))
    b = hz(b, [(P.CLAMP_X0 + 5.0, y) for y in (-86.0, 86.0)], 4.2)            # M5 Klemmleiste
    b = hz(b, [(P.TRAY_X, y) for y in (-70.0, 70.0)], 3.3)                     # M4 Messingwanne
    b = hz(b, [(P.X_WICKTRAY, y) for y in (-70.0, 70.0)], 3.3)                 # M4 Schwammwanne
    return b


BED = F("L-101", "Bettplatte (Stringauflage)", "hand", "AlMg3 (EN AW-5754) Platte 10 mm, Zuschnitt 1600 x 182 vom Haendler",
        HAND, "alu_bed", _bed,
        notes="Zuschnitt 1600 x 182 (= Zellbreite! Bettkanten sind die Anlegekante fuer den String) beim Haendler "
              "bestellen. 8x Ø5.5 mit Senkung 90° fuer M5 DIN 7991 in die Quertraeger, 2x M5 fuer die Klemmleiste, "
              "4x M4 fuer die Parkwannen. Oberseite ab X 320 mit PTFE-Glasgewebe bekleben. Kanten entgraten.",
        dims=["1600 x 182 x 10", "8x Ø5.5 Senkung Ø10.4 (Quertraeger)", "2x M5 Klemmleiste", "4x M4 Parkwannen"])


# ---------------------------------------------------------------------------- L-102 Klemmleiste
def _clamp():
    b = box(10, 182, P.CLAMP_T, x0=P.CLAMP_X0, y0=-91, z0=P.Z_BED + P.RIB_T + 1.0)
    return hz(b, [(P.CLAMP_X0 + 5.0, y) for y in (-86.0, 86.0)], 5.5)


CLAMPBAR = F("L-102", "Klemmleiste Stringanfang", "hand", "Flachstahl blank S235 10x3", HAND, "steel", _clamp,
             notes="Laenge 182, 2x Ø5.5. Unterseite 1 mm Vollsilikon aufkleben. Mit 2 Flachkopfschrauben M5 "
                   "(DIN 7984, niedriger Kopf - Werkzeuge fahren darueber) auf die rueckseitigen Ribbonenden am "
                   "Stringanfang klemmen (Haltekraft >= 10 N pruefen).",
             dims=["182 x 10 x 3", "2x Ø5.5 bei Y +/-86"])


# ---------------------------------------------------------------------------- L-103 Messingwolle-Wanne
def _tray_brass():
    zb = P.Z_BED_PLATE + P.BED_T
    u = box(30, 180, 20, x0=-15, y0=-90, z0=0).cut(box(26, 182, 20, x0=-13, y0=-91, z0=2))
    u = hz(u, [(0, -70.0), (0, 70.0)], 4.5)
    return u.translate((P.TRAY_X, 0, zb))


TRAY_BRASS = F("L-103", "Reinigungswanne Messingwolle", "hand", "Alu-U-Profil 30x20x2 EN AW-6060", HAND, "alu",
               _tray_brass, notes="U-Profil Laenge 180, 2x Ø4.5 im Boden, mit M4 auf die Bettplatte. Mit Messingwolle "
                                  "fuellen. Die Patrone faehrt im Parkzustand in die Wolle (Reinigung bei jedem Takt).",
               dims=["30 x 20 x 2, L=180", "2x Ø4.5"])


# ---------------------------------------------------------------------------- L-301 Schlittenplatte (= Gewicht)
def _sled():
    b = box(P.SP_T, P.SP_W, P.SP_H, x0=P.X_CARTOP, y0=-P.SP_W / 2, z0=P.SP_Z0)
    xf = P.X_CARTOP + P.SP_T
    for y in (-10.0, 10.0):
        for z in (P.Z_CAR - 10.0, P.Z_CAR + 10.0):
            b = b.cut(cyl(3.4, 20, "X", base=(P.X_CARTOP - 5, y, z)))
            b = b.cut(cq.Workplane("YZ").circle(3.3).workplane(offset=-1.7).circle(1.7).loft().translate((xf, y, z)))
    b = b.cut(cyl(4.2, 20, "X", base=(P.X_CARTOP - 5, 0, P.Z_PIV)))                       # M5 Pendelachse
    b = b.cut(cyl(P.PIN_D, 20.0 - P.PIN_OUT, "Y", base=(P.X_CARTOP + P.SP_T / 2, P.SP_W / 2 - 20.0 + P.PIN_OUT, P.PIN_Z)))  # Hubstift
    b = b.cut(cyl(5.0, 15, base=(P.X_CARTOP + P.SP_T / 2, 0, P.SP_Z0 + P.SP_H - 15)))      # M6 oben
    return b


SLED = F("L-301", "Schlittenplatte (Wagenadapter + Gewicht)", "hand", "Flachstahl S235 blank 60x10", HAND, "steel",
         _sled,
         notes="Laenge 80 (0,38 kg = Anpressgewicht). 4x Ø3.4 mit Senkung fuer M3 DIN 7991 (Wagen MGN12H, Lochbild "
               "20x20), 1x M5 durchgehend (Pendelachse), Bohrung Ø6.0 x 13 tief in der Seitenflaeche (Zylinderstift "
               "mit Fuegekleber z. B. Loctite 648 einkleben, steht 7 mm vor), oben M6 x 15 (Zusatzgewicht/Feder). Senkschrauben M3x12 "
               "(Senkung 1.7 tief, Einschraubtiefe im Wagen ca. 3.5 mm pruefen).",
         dims=["80 x 60 x 10", "4x Ø3.4 Senkung 90° (20x20)", "M5 durch (Pendel)", "Ø6.0 x 13 seitlich (Stift einkleben)", "M6 x 15 oben"])


# ---------------------------------------------------------------------------- L-401 Buegeltraeger
def _crossbar():
    x0 = P.X_TOOL0
    zc = P.Z_PIV
    b = box(P.CB_T, P.CB_L, P.CB_H, x0=x0, y0=-P.CB_L / 2, z0=zc - P.CB_H / 2)
    yb = P.LEG_Y + P.LEG_T + (P.LEG_A - P.LEG_T) / 2       # 127.5
    zl = P.LEG_Z0
    b = hx(b, [(0.0, zc)], 6.2)
    b = hx(b, [(s * yb, zl + z) for s in (-1, 1) for z in (39.07, 55.07)], 4.5)
    b = hx(b, [(70.0 + dy, zc) for dy in (-14.0, 14.0)], 3.4)                # Bimetall
    b = hx(b, [(-40.0, zc + 8.0)], 4.5)                                       # Kabelbinder/Zugentlastung TC
    return b


CROSSBAR = F("L-401", "Buegeltraeger Heizpatrone", "hand", "Alu-Flachstab 30x5 EN AW-6060", HAND, "alu", _crossbar,
             notes="Laenge 290. Mitte Ø6.2 (Pendelachse, Passschulterschraube Ø6). 4x Ø4.5 fuer die Halter, 2x Ø3.4 "
                   "fuer den Bimetallschalter, 1x Ø4.5 Zugentlastung Thermoelement. Bohrungen symmetrisch zur Mitte "
                   "anreissen (Lochabstand Halter 255).",
             dims=["290 x 30 x 5", "Ø6.2 Mitte", "4x Ø4.5 (Y +/-127.5)", "2x Ø3.4 (Bimetall)"])


# ---------------------------------------------------------------------------- L-402 Halter (Gleichteil 2x)
def _leg():
    a, t, h = P.LEG_A, P.LEG_T, P.LEG_H
    fa = box(a, t, h, x0=0, y0=0, z0=0)          # Schenkel entlang +x
    fb = box(t, a, h, x0=0, y0=0, z0=0)          # Schenkel entlang +y
    b = fa.union(fb)
    c = t + (a - t) / 2                           # 14
    b = b.cut(cyl(10.3, 20, "Y", base=(c, -5, 10.0))).cut(cyl(10.3, 20, "X", base=(-5, c, 10.0)))
    for z in (39.07, 55.07):
        b = b.cut(cyl(4.5, 20, "Y", base=(c, -5, z))).cut(cyl(4.5, 20, "X", base=(-5, c, z)))
    b = b.cut(cyl(3.4, 20, "Y", base=(c + 6, -5, 16.0))).cut(cyl(3.4, 20, "X", base=(-5, c + 6, 16.0)))
    return b


LEG = F("L-402", "Patronenhalter (Gleichteil 2x)", "hand", "Edelstahl-Winkel 25x25x3 1.4301", HAND, "stainless", _leg,
        notes="Laenge 60. BEIDE Schenkel gleich bohren (dann links/rechts gleich): Ø10.3 auf Istmass der Patrone "
              "(+0.2..0.4; Stufenbohrer + Rundfeile, Schneidoel), 10 von unten; Ø3.4 diagonal daneben (M3-Schraube in den "
              "Stellring = Festpunkt, Verdrehsicherung, Schutzleiteranschluss); 2x Ø4.5 oben. Grat entfernen.",
        dims=["L 25x25x3, Laenge 60", "je Schenkel Ø10.3 (10 von unten)", "je Schenkel Ø3.4 (+6/+6 zur Ø10.3)",
              "je Schenkel 2x Ø4.5"])


# =============================================================================================
# EIGENFERTIGUNG - 3D-Druck
# =============================================================================================
PRINT_PC = "FDM-Druck PC, 5 Perimeter, 50 % Fuellung"
PRINT_PETG = "FDM-Druck PETG, 4 Perimeter, 40 % Fuellung"


def _motorholder():
    zc = P.Z_BELT_UP - P.PULLEY_PD / 2
    plate = box(100, 5, 53, x0=-70, y0=P.MH_Y0, z0=-8)
    plate = plate.cut(cyl(23, 20, "Y", base=(P.MOTOR_X, P.MH_Y0 - 5, zc)))
    for dx in (-15.5, 15.5):
        for dz in (-15.5, 15.5):
            plate = plate.cut(cyl(3.4, 20, "Y", base=(P.MOTOR_X + dx, P.MH_Y0 - 5, zc + dz)))
    blk = box(30, P.MH_Y0 - P.RAIL_Y - 10, 40, x0=0, y0=P.RAIL_Y + 10, z0=0)
    rib = box(5, P.MH_Y0 - P.RAIL_Y - 10, 40, x0=-5, y0=P.RAIL_Y + 10, z0=0)
    b = plate.union(blk).union(rib)
    b = hy(b, [(15, 10), (15, 30)], 5.5)
    return b


MOTORHOLDER = F("L-105", "Motorhalter", "druck", "PC (kein PETG: Riemenzug + Motorwaerme)", PRINT_PC, "pc_print", _motorholder,
                notes="Mit 2x M5 + Nutenstein an die Aussenseite der +Y-Laufschiene (Ende Motorseite). Motor mit 4x M3x10.")


def _idlerholder():
    zc = P.Z_BELT_UP - P.PULLEY_PD / 2
    yb = P.BELT_Y - 6.5
    base = box(48, yb - 5 - (P.RAIL_Y + 10), 40, x0=1960, y0=P.RAIL_Y + 10, z0=0)
    tab = box(8, 15, 30, x0=2000, y0=P.RAIL_Y - 5, z0=5)              # Spannlasche vor der Schienenstirn
    arm1 = box(85, 4.5, 37, x0=1960, y0=yb - 5, z0=0)
    arm2 = box(45, 4.5, 37, x0=2000, y0=yb + 13.5, z0=0)
    bridge = box(5, 23, 37, x0=2040, y0=yb - 5, z0=0)
    b = base.union(tab).union(arm1).union(arm2).union(bridge)
    b = b.cut(cyl(5.3, 40, "Y", base=(P.IDLER_X, yb - 10, zc)))
    b = b.cut(cyl(4.2, 20, "X", base=(1995, P.RAIL_Y + 2.5, 20.0)))      # M5 Spannschraube drueckt auf die Schienenstirn
    b = hy(b, [(1980, 10), (1980, 30)], 5.5)
    return b


IDLERHOLDER = F("L-106", "Umlenkrollenhalter", "druck", "PC (kein PETG: Dauerzug)", PRINT_PC, "pc_print", _idlerholder,
                notes="Mit 2x M5 + Nutenstein an die +Y-Laufschiene (Ende Spannseite). Spannen: Nutensteinschrauben leicht "
                      "loesen, Spannschraube M5x20 (Gewinde in die Lasche schneiden) gegen die Schienenstirn drehen, "
                      "festschrauben. Achse M5x40 + Sicherungsmutter.")


def _switchholder():
    zb = P.RAIL_H
    base = box(20, 14, 6, x0=P.CROSS_X[0] - 10, y0=P.SW_Y - 7, z0=zb)
    arm = box(62, 14, 6, x0=P.CROSS_X[0] - 10, y0=P.SW_Y - 7, z0=zb)
    b = base.union(arm)
    b = hz(b, [(P.CROSS_X[0], P.SW_Y)], 5.5)
    return b


SWHOLDER = F("L-107", "Halter Referenzschalter", "druck", "PETG", PRINT_PETG, "pc_print", _switchholder,
             notes="Auf den ersten Quertraeger (oben, M5 + Nutenstein). Schalter mit 2x M2.")


def _chainfix():
    return box(40, 50, 8, x0=P.CHAIN_FIX_X - 40, y0=P.CHAIN_Y - 25, z0=P.Z_TABLE).union(
        box(8, 50, 30, x0=P.CHAIN_FIX_X - 8, y0=P.CHAIN_Y - 25, z0=P.Z_TABLE))


CHAINFIX = F("L-108", "Kettenfestpunkt (Werkbank)", "druck", "PETG", PRINT_PETG, "pc_print", _chainfix,
             notes="Mit 2 Holzschrauben auf die Werkbank; Energiekette liegt lose auf der Werkbank.", drawing=False)


def _wicktray():
    zb = P.Z_BED_PLATE + P.BED_T
    t = box(30, 190, 10, x0=-15, y0=-95, z0=0).cut(box(26, 186, 9, x0=-13, y0=-93, z0=1.5))
    t = hz(t, [(0, -70.0), (0, 70.0)], 4.5)
    return t.translate((P.X_WICKTRAY, 0, zb))


WICKTRAY = F("L-104", "Parkwanne Dochte (Schwamm)", "druck", "PETG", PRINT_PETG, "petg_blue", _wicktray,
             notes="Schwamm mit Isopropanol/Flussmittel feucht halten. 2x M4 auf die Bettplatte.")


# ---------------------------------------------------------------------------- Portal
def _beltclamp():
    b = box(30, 25, 23, x0=-15, y0=P.POST_Y0 + 20, z0=15)
    b = b.cut(box(40, P.BELT_W + 0.6, 2.0, x0=-20, y0=P.BELT_Y - P.BELT_W / 2 - 0.3, z0=P.Z_BELT_UP - 1.0))
    b = hy(b, [(-8, 33), (8, 33)], 3.4)
    return hy(b, [(0, 20)], 5.5)


BELTCLAMP = F("L-201", "Riemenklemme Portal", "druck", "PC", PRINT_PC, "pc_print", _beltclamp,
              notes="Auf die Aussenseite der +Y-Saeule (M5 + Nutenstein). Beide Riemenenden mit Zahnprofil "
                    "einlegen, Deckel mit 2x M3 klemmen.")


def _flag():
    f1 = box(20, 15, 5, x0=-20, y0=P.SW_Y - 7, z0=P.BEAM_Z0 - 5)
    f2 = box(5, 5, P.BEAM_Z0 - 5 - 55.0, x0=-20, y0=P.SW_Y - 2.5, z0=55.0)
    return hz(f1.union(f2), [(-10, P.SW_Y)], 5.5)


FLAG = F("L-202", "Schaltfahne Referenzschalter", "druck", "PETG", PRINT_PETG, "pc_print", _flag,
         notes="Unter den Portal-Quertraeger (M5 + Nutenstein). Lage in X einstellbar.")


def _chainmount():
    return box(40, 40, 23, x0=-20, y0=P.POST_Y0 + 20, z0=P.Z_TRAY_TOP + P.CHAIN_H / 2 + 2 * (P.CHAIN_R + P.CHAIN_H / 2) - P.CHAIN_H / 2)


CHAINMOUNT = F("L-203", "Kettenhalter Portal", "druck", "PETG", PRINT_PETG, "pc_print", _chainmount,
               notes="Auf die Aussenseite der +Y-Saeule, oben. Bewegliches Kettenende.", drawing=False)


# ---------------------------------------------------------------------------- Hubeinheit (Einheiten-KS)
def _servoholder():
    base = box(20, 6, 60, x0=0, y0=10, z0=135)
    arm = box(20, P.SERVO_Y - 5 - 16, 15, x0=0, y0=16, z0=180)
    plate = box(59, 5, 56, x0=-4, y0=P.SERVO_Y - 5, z0=139)
    b = base.union(arm).union(plate)
    b = b.cut(box(40.5, 20, 20.5, x0=P.SERVO_X - 10.25, y0=P.SERVO_Y - 10, z0=P.SERVO_Z - 10.25))
    for dx in (-14.0, 35.5):
        for dz in (-5.0, 5.0):
            b = b.cut(cyl(4.5, 20, "Y", base=(P.SERVO_X + dx, P.SERVO_Y - 10, P.SERVO_Z + dz)))
    b = hy(b, [(10, 145), (10, 185)], 5.5)
    return b


SERVOHOLDER = F("L-302", "Servohalter Patrone", "druck", "PC", PRINT_PC, "pc_print", _servoholder,
                notes="An die Seitenflaeche des Hubtraegers (2x M5 + Nutenstein). Servo mit 4x M4x12.")


def _lever():
    t = P.LEV_T
    hub = cyl(24, t, "Y", base=(0, -t / 2, 0))
    arm = box(P.LEV_R, t, 9, x0=0, y0=-t / 2, z0=-4.5)
    tip = cyl(10, t, "Y", base=(P.LEV_R, -t / 2, 0))
    b = hub.union(arm).union(tip)
    b = b.cut(cyl(3.2, 10, "Y", base=(P.LEV_R, -5, 0))).cut(cyl(9.0, 10, "Y", base=(0, -5, 0)))
    for a in (45, 135, 225, 315):
        b = b.cut(cyl(3.2, 10, "Y", base=(8 * math.cos(math.radians(a)), -5, 8 * math.sin(math.radians(a)))))
    return b


LEVER = F("L-303", "Hubhebel (auf Servohorn)", "druck", "PC", PRINT_PC, "pc_print", _lever,
          notes="Nabe Ø24 mit 4x Ø3.2 auf Lochkreis Ø16 (vor dem Druck mit dem gelieferten Alu-Rundhorn abgleichen), "
                "Mitte Ø9 frei fuer die Hornschraube. Laufrolle 623-2Z auf M3-Schraube an der Spitze. Der Hebel hebt nur; "
                "in Arbeitsstellung 0.5 mm Luft unter dem Hubstift = Tiefenanschlag (haelt die Patrone ohne String ueber "
                "dem PTFE). Nur PC drucken.")


# ---------------------------------------------------------------------------- Flussmittel (Schwenkarm am Servo, RL-34)
def _tank():
    x0 = P.TANK_X0
    b = box(P.TANK_D, P.TANK_LEN, P.TANK_H, x0=x0, y0=-P.TANK_LEN / 2, z0=P.Z_TANK0)
    b = b.cut(box(P.TANK_D - 5, P.TANK_LEN - 5, P.TANK_H, x0=x0 + 2.5, y0=-P.TANK_LEN / 2 + 2.5, z0=P.Z_TANK0 + 2.5))
    for y in (-(P.TANK_LEN / 2 - 5.5), P.TANK_LEN / 2 - 5.5):           # Schraubsaeulen fuer Deckel/Arm
        b = b.union(cyl(7, P.TANK_H - 2.5, base=(x0 + P.TANK_D / 2, y, P.Z_TANK0 + 2.5)))
        b = b.cut(cyl(2.5, 10, base=(x0 + P.TANK_D / 2, y, P.Z_TANK0 + P.TANK_H - 10)))
    for y in BB:
        b = b.union(cyl(P.WICK_BOSS_D, P.Z_TANK0 - P.Z_WICKBOSS + 1.0, base=(P.X_FL_LOC, y, P.Z_WICKBOSS)))
        b = b.cut(cyl(P.WICK_D, 30, base=(P.X_FL_LOC, y, P.Z_WICKBOSS - 2)))
    return b


TANK = F("L-501", "Flussmitteltank", "druck", "PETG (isopropanolbestaendig)",
         "FDM-Druck PETG, Waende >= 2.5 mm, 5 Perimeter, Boden 100 %; Dichtheit 24 h mit Isopropanol pruefen", "petg_blue",
         _tank,
         notes="10 Dochtroehrchen Ø9 mit Bohrung Ø5 auf Teilung 17.30 (Tankboden liegt ueber der Klemmleiste). Fuellmenge "
               "<= 20 ml (RL-11); innen Faserspeicher (Markerkern-Watte), damit nichts tropft. 2 Saeulen mit Ø2.5 fuer "
               "M3-Blechschrauben (Arm/Deckel). Isopropanol-Flussmittel: Tank nie ueber 40 °C, nicht ueber der Patrone.")


def _armlid():
    x0, zt = P.TANK_X0, P.Z_TANK0 + P.TANK_H
    t = P.FL_ARM_T
    lid = box(P.TANK_D, P.TANK_LEN, P.LID_T, x0=x0, y0=-P.TANK_LEN / 2, z0=zt)
    for xr in (x0 + 1.0, x0 + P.TANK_D - 3.5):
        lid = lid.union(box(2.5, P.TANK_LEN - 10, 4, x0=xr, y0=-P.TANK_LEN / 2 + 5, z0=zt + P.LID_T))
    zl = zt + P.LID_T
    px, pz = P.FL_PIV_X, P.FL_PIV_Z
    web = cq.Workplane("XZ").polyline([(px - 8, pz - 9), (px + 9, pz + 8), (x0 + P.TANK_D - 2, zl),
                                       (x0 + 2, zl)]).close().extrude(t / 2, both=True)
    hub = cyl(24, t, "Y", base=(px, -t / 2, pz))
    b = lid.union(web).union(hub)
    b = b.cut(cyl(9.0, 20, "Y", base=(px, -10, pz)))
    for a in (45, 135, 225, 315):
        b = b.cut(cyl(3.2, 20, "Y", base=(px + 8 * math.cos(math.radians(a)), -10, pz + 8 * math.sin(math.radians(a)))))
    xc = x0 + P.TANK_D / 2
    b = b.cut(cyl(10, 20, base=(xc, 40.0, zt - 5))).cut(cyl(1.5, 20, base=(xc, 60.0, zt - 5)))
    for y in (-(P.TANK_LEN / 2 - 5.5), P.TANK_LEN / 2 - 5.5):
        b = b.cut(cyl(3.4, 20, base=(xc, y, zt - 5)))
    return b


ARMLID = F("L-503", "Schwenkarm mit Tankdeckel", "druck", "PC", PRINT_PC, "pc_print", _armlid,
           notes="Deckel und Arm in einem Teil (Druck liegend, Deckel auf dem Bett). Nabe Ø24 auf das Alu-Rundhorn "
                 "(4x M3, Lochkreis vor dem Druck am gelieferten Horn abgleichen). Mit 2 Blechschrauben M3 auf die "
                 "Tanksaeulen, dazwischen Silikonschnur Ø2. Einfuelloeffnung Ø10 mit Silikonstopfen, Belueftung Ø1.5. "
                 "Der Servo haelt den Tank in Arbeitsstellung so, dass die Dochte 0.5-1 mm angedrueckt werden (Teach-in).")


def _flservoholder():
    yf = P.FL_SERVO_Y
    px, pz = P.FL_PIV_X, P.FL_PIV_Z
    foot = box(5, 45 - yf, pz + 14 - P.BEAM_Z0, x0=0, y0=yf, z0=P.BEAM_Z0)
    plate = box(58, 5, 28, x0=0, y0=yf - 5, z0=pz - 14)
    b = foot.union(plate)
    b = b.cut(box(40.5, 20, 20.5, x0=px - 10.25, y0=yf - 10, z0=pz - 10.25))
    for dx in (-14.0, 35.5):
        for dz in (-5.0, 5.0):
            b = b.cut(cyl(4.5, 20, "Y", base=(px + dx, yf - 10, pz + dz)))
    b = hx(b, [(25.0, P.BEAM_Z0 + P.BEAM_H / 2), (40.0, P.BEAM_Z0 + P.BEAM_H / 2)], 5.5)
    return b


FLSERVOHOLDER = F("L-304", "Servohalter Flussmittel", "druck", "PC", PRINT_PC, "pc_print", _flservoholder,
                  notes="An die Vorderseite (+X) des Portal-Quertraegers (2x M5 + Nutenstein). Servo mit 4x M4x12.")


def _wicks():
    s = [solid(cyl(P.WICK_D, P.WICK_L, base=(P.X_FL_LOC, y, P.Z_CONTACT))) for y in BB]
    return cq.Compound.makeCompound(s)


WICKS = F("L-505", "Filzdochte Ø5 x 28 (10 Stk)", "hand", "Polyester-/Wollfilz Ø5 (Markerspitzen-Rohling)",
          "ablaengen", "felt", _wicks, drawing=False)


def _wadding():
    x0 = P.TANK_X0 + 2.5
    return box(P.TANK_D - 5, P.TANK_LEN - 5, P.TANK_H - 4, x0=x0, y0=-P.TANK_LEN / 2 + 2.5, z0=P.Z_TANK0 + 2.5)


WADDING = F("L-506", "Faserspeicher (Markerkern/Watte)", "hand", "Polyesterfaser", "zuschneiden", "white_fiber",
            _wadding, drawing=False)


# ---------------------------------------------------------------------------- String (Werkstueck)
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


CELLS = K("S-CELL", "Solarzellen-String (14 Halbzellen Suniva M10R) - Werkstueck", "-", "cell", lambda: _str(0))
RIBBONS = K("S-RIB", "Ribbons - Werkstueck", "-", "ribbon", lambda: _str(1))


# =============================================================================================
# GESAMTBAUGRUPPE
# =============================================================================================
def unit_loc(side, xg):
    """Einheiten-KS: 'flux' vor dem Portal (+X), 'solder' dahinter (-X, um 180 Grad gedreht)."""
    if side == "flux":
        return L((xg + P.BEAM_W / 2, 0, 0))
    return L((xg - P.BEAM_W / 2, 0, 0), 180.0)


def lever_angle(lift_mm):
    """Hebelwinkel (Grad, + = Spitze hoch) fuer Hub lift_mm (0 = Arbeitsstellung, Rolle GAP_FREE frei)."""
    zr = P.PIN_Z + lift_mm - (P.PIN_D + P.ROLL_D) / 2 - (P.GAP_FREE if lift_mm < 1e-6 else 0.0)
    s = max(-1.0, min(1.0, (zr - P.SERVO_Z) / P.LEV_R))
    return math.degrees(math.asin(s))


def build(xg=P.XG_PARK + 520.0, lift=None, with_string=True, chain=True, tilt=0.0, options=False):
    """lift: {'flux': 0..1, 'solder': 0..1} Anteil von P.LIFT; tilt: Pendelwinkel (Grad) beider Werkzeuge."""
    lift = lift or {"flux": 0.0, "solder": 0.0}
    R = R2()

    # ------------------------------------------------------------------ Rahmen
    for s in (-1, 1):
        R.add(RAIL, (0, s * P.RAIL_Y, P.RAIL_H / 2), group="frame")
    for xc in P.CROSS_X:
        R.add(CROSS, (xc, -P.CROSS_L / 2, P.RAIL_H / 2), group="frame")
        for s in (-1, 1):
            for dx in (-1, 1):
                R.put(BRACKET, bracket_loc((xc + dx * 10, s * (P.RAIL_Y - 10), P.RAIL_H / 2), (dx, 0, 0), (0, -s, 0),
                                           (0, 0, 1)), "frame")
            R.add(FOOT, (xc, s * P.FOOT_Y, 0), group="frame", explode=(0, 0, -60))
    R.add(BED, group="bed", explode=(0, 0, 60))
    R.add(PTFE, group="bed", explode=(0, 0, 80))
    R.add(CLAMPBAR, group="bed", explode=(0, 0, 140))
    R.add(SILICONE, (P.CLAMP_X0, 0, P.Z_BED + P.RIB_T), group="bed", explode=(0, 0, 120))
    for y in (-86.0, 86.0):
        R.add(THUMB, (P.CLAMP_X0 + 5.0, y, P.Z_BED + P.RIB_T + 1.0 + P.CLAMP_T), group="bed", explode=(0, 0, 170))
    R.add(TRAY_BRASS, group="park", explode=(0, 0, 80))
    R.add(BRASS, (P.TRAY_X, 0, P.Z_BED_PLATE + P.BED_T + 2.0), group="park", explode=(0, 0, 110))
    R.add(WICKTRAY, group="park", explode=(0, 0, 80))
    R.add(SPONGE, (P.X_WICKTRAY, 0, P.Z_BED_PLATE + P.BED_T + 1.5), group="park", explode=(0, 0, 100))
    # Antrieb
    zc = P.Z_BELT_UP - P.PULLEY_PD / 2
    R.add(MOTORHOLDER, group="drive", explode=(-40, 40, 0))
    R.put(MOTOR, LR((P.MOTOR_X, P.MH_Y0, zc), (1, 0, 0), -90), "drive", explode=(-40, -60, 0))
    R.put(PULLEY, LR((P.MOTOR_X, P.MH_Y0 + 6.0, zc), (1, 0, 0), -90), "drive", explode=(-40, 80, 0))
    R.add(IDLERHOLDER, group="drive", explode=(40, 40, 0))
    R.put(IDLER, LR((P.IDLER_X, P.BELT_Y - 6.5, zc), (1, 0, 0), -90), "drive", explode=(40, 80, 0))
    R.add(BELT, group="drive", explode=(0, 60, 0))
    R.add(SWHOLDER, group="drive", explode=(0, 0, 40))
    R.put(SWITCH, L((P.CROSS_X[0] + 43.0, P.SW_Y, P.RAIL_H + 6.0)), "drive", explode=(0, 0, 60))
    if chain:
        R.add(CHAINFIX, group="chain")
        ch = K("K-F19", "Energiekette 15x30 (lose auf Werkbank)", "F19", "black_plastic", lambda: _chain(xg))
        ch._shape = solid(_chain(xg))
        R.insts.append(Inst(ch, cq.Location(), "chain", (0, 0, 0), (0, 0, 0), ""))
        R.parts.setdefault(ch.pn, ch)

    # ------------------------------------------------------------------ Portal
    g = "gantry"
    for s in (-1, 1):
        yp = s * P.GP_Y_IN
        R.put(GPLATE, L((xg, yp, P.GP_ZC), 0 if s > 0 else 180), g, explode=(0, s * 40, 0))
        for dx in (-1, 1):
            for zw, sp in ((P.Z_WHEEL_TOP, SPACER6), (P.Z_WHEEL_BOT, ECC6)):
                R.put(WHEEL, LR((xg + dx * P.WHEEL_X, s * P.RAIL_Y, zw), (1, 0, 0), 90), g, explode=(0, s * 20, 0))
                R.put(sp, LR((xg + dx * P.WHEEL_X, s * (P.RAIL_Y + 5.115), zw), (1, 0, 0), -90 * s), g,
                      explode=(0, s * 30, 0))
                R.put(WBOLT, LR((xg + dx * P.WHEEL_X, s * (P.GP_Y_IN + P.GP_T), zw), (1, 0, 0), -90 * s), g,
                      explode=(0, s * 70, 0))
        R.add(POST, (xg, s * (P.POST_Y0 + 10), P.POST_Z0), group=g, explode=(0, s * 80, 0))
        for x0 in (xg - 20.0, xg):
            R.put(BRACKET, bracket_loc((x0, s * P.POST_Y0, P.BEAM_Z0), (0, -s, 0), (0, 0, -1), (1, 0, 0)), g,
                  explode=(0, s * 40, 30))
    R.add(BEAM, (xg, -P.BEAM_L / 2, P.BEAM_Z0 + P.BEAM_H / 2), group=g, explode=(0, 0, 60))
    R.put(BELTCLAMP, L((xg, 0, 0)), g, explode=(0, 60, 0))
    R.put(FLAG, L((xg, 0, 0)), g, explode=(0, 0, -30))
    R.put(CHAINMOUNT, L((xg, 0, 0)), g, explode=(0, 60, 30))
    R.put(JBOX, L((xg + 15.5, 116.0, P.BEAM_Z0 + P.BEAM_H), 90), g, explode=(0, 0, 80))

    # ------------------------------------------------------------------ Hubeinheit Loetwerkzeug (MGN12, Pendel)
    U = unit_loc("solder", xg)
    lf = lift.get("solder", 0.0) * P.LIFT
    he, fl, lv = "he_solder", "float_solder", "lever_solder"

    def put(pd, loc, grp, ex=(0, 0, 0)):
        R.put(pd, U * loc, grp, explode=(-ex[0], -ex[1], ex[2]))

    put(HTR, L((10.0, 0, P.HT_Z0)), he, (0, 0, 40))
    for sy in (-1, 1):
        put(BRACKET, bracket_loc((0, sy * 10.0, P.BEAM_Z0), (0, sy, 0), (1, 0, 0), (0, 0, 1)), he, (0, sy * 30, 30))
    put(MGN_RAIL, L((45.0, 0, P.RAIL_Z0 - 20.0)), he, (30, 0, 40))
    put(SERVOHOLDER, L(), he, (0, 60, 40))
    put(SERVO, LP((P.SERVO_X, P.SERVO_Y, P.SERVO_Z), (1, 0, 0), (0, -1, 0)), he, (0, 90, 40))
    la = lever_angle(lf)
    LV = L((P.SERVO_X, P.LEV_Y, P.SERVO_Z)) * LR((0, 0, 0), (0, 1, 0), -la)
    put(HORN, L((P.SERVO_X, P.LEV_Y + P.LEV_T / 2, P.SERVO_Z)), lv, (0, 80, 40))
    put(LEVER, LV, lv, (0, 70, 40))
    put(BEAR623, LV * LR((P.LEV_R, -(P.LEV_T / 2 + 2.0), 0), (1, 0, 0), 90), lv, (0, 70, 40))
    F0 = L((0, 0, lf))
    put(MGN_CAR, F0 * L((45.0, 0, P.Z_CAR)), fl, (50, 0, 40))
    put(SLED, F0, fl, (80, 0, 40))
    put(PIN6, F0 * L((P.X_CARTOP + P.SP_T / 2, P.SP_W / 2, P.PIN_Z)), fl, (80, 30, 40))
    put(WASHER_PTFE, F0 * LR((P.X_CARTOP + P.SP_T, 0, P.Z_PIV), (0, 1, 0), 90), fl, (100, 0, 40))
    put(SHSCREW, F0 * LR((P.X_TOOL0 + 9.0, 0, P.Z_PIV), (0, 1, 0), -90), fl, (170, 0, 40))
    tl = tilt if lf > 0.5 else 0.0          # aufliegendes Werkzeug folgt dem String (keine freie Neigung)
    T = F0 * LR((0, 0, P.Z_PIV), (1, 0, 0), tl) * L((0, 0, -P.Z_PIV))   # Pendel
    put(CROSSBAR, T, fl, (120, 0, 40))
    yl = P.LEG_Y
    put(LEG, T * L((P.X_TOOL0 + P.CB_T, yl, P.LEG_Z0)), fl, (140, 40, 0))
    put(LEG, T * L((P.X_TOOL0 + P.CB_T, -yl, P.LEG_Z0), -90), fl, (140, -40, 0))
    xh = P.X_HT_LOC
    # Einheit ist um 180 Grad gedreht: Patronen-KS (180 Grad zurueck) = Welt-Y. Litzen, Festpunkt, TC auf Welt +Y.
    H = T * L((xh, 0, P.Z_HT), 180)
    put(HEATER, H, fl, (140, 0, -40))
    put(BANDS_SOLDER, H, fl, (140, 0, -40))
    put(TC, H, fl, (140, 0, -10))
    put(TCCLAMP, H, fl, (140, 25, -40))
    put(COLLAR, T * L((xh, -yl, P.Z_HT)), fl, (140, -25, -40))       # Festpunkt, an den Halter geschraubt
    put(BIMETAL, T * LR((P.X_TOOL0 + P.CB_T, 70.0, P.Z_PIV), (0, 1, 0), 90), fl, (150, 0, 20))

    # ------------------------------------------------------------------ Flussmittel: Tank am Servo-Schwenkarm
    UF = unit_loc("flux", xg)
    th = P.flux_angle(lift.get("flux", 0.0) * P.LIFT) if lift.get("flux", 0.0) > 1e-6 else 0.0
    A = LR((P.FL_PIV_X, 0, P.FL_PIV_Z), (0, 1, 0), -th) * L((-P.FL_PIV_X, 0, -P.FL_PIV_Z))

    def putf(pd, loc, grp, ex=(0, 0, 0)):
        R.put(pd, UF * loc, grp, explode=ex)

    putf(FLSERVOHOLDER, L(), "he_flux", (0, 60, 40))
    putf(SERVO, LP((P.FL_PIV_X, P.FL_SERVO_Y, P.FL_PIV_Z), (1, 0, 0), (0, -1, 0)), "he_flux", (0, 90, 40))
    putf(HORN, L((P.FL_PIV_X, P.FL_ARM_T / 2, P.FL_PIV_Z)), "float_flux", (0, 40, 40))
    putf(ARMLID, A, "float_flux", (80, 0, 70))
    putf(TANK, A, "float_flux", (80, 0, 0))
    putf(WICKS, A, "float_flux", (80, 0, -50))
    putf(WADDING, A, "float_flux", (80, 0, 35))

    # ------------------------------------------------------------------ Werkstueck
    if with_string:
        R.add(CELLS, group="string")
        R.add(RIBBONS, group="string")
    return R
