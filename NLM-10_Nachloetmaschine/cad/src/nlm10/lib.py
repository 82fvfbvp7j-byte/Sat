"""
Geometrie-Hilfsfunktionen und Normteil-Modelle (vereinfacht, massgenau in den Anschlussmassen).
"""
import math
from dataclasses import dataclass, field
from typing import Callable, Optional

import cadquery as cq


# ----------------------------------------------------------------------------- Grundkoerper
def box(dx, dy, dz, x0=None, y0=None, z0=None, center=(0, 0, 0)):
    """Quader. Wenn x0/y0/z0 gegeben: Unterkante/Ecke, sonst zentriert um center."""
    cx = (x0 + dx / 2) if x0 is not None else center[0]
    cy = (y0 + dy / 2) if y0 is not None else center[1]
    cz = (z0 + dz / 2) if z0 is not None else center[2]
    return cq.Workplane("XY").box(dx, dy, dz).translate((cx, cy, cz))


def cyl(d, h, axis="Z", base=(0, 0, 0)):
    """Zylinder Durchmesser d, Laenge h, beginnend bei base entlang +axis."""
    wp = {"Z": "XY", "X": "YZ", "Y": "XZ"}[axis]
    c = cq.Workplane(wp).circle(d / 2).extrude(h)
    if axis == "Y":
        # XZ-Workplane extrudiert in -Y -> umdrehen
        c = cq.Workplane("XZ").circle(d / 2).extrude(-h)
    return c.translate(base)


def tube(do, di, h, axis="Z", base=(0, 0, 0)):
    return cyl(do, h, axis, base).cut(cyl(di, h, axis, base))


def solid(wp):
    """Workplane -> einzelner Shape (Compound bei mehreren Solids)."""
    if isinstance(wp, cq.Workplane):
        vals = wp.vals()
        if len(vals) == 1:
            return vals[0]
        return cq.Compound.makeCompound(vals)
    return wp


# ----------------------------------------------------------------------------- V-Slot-Profil
def _slot_poly():
    """V-Nut 20er Raster, lokal: Oberflaeche bei y=0, Tiefe nach -y. Leicht vereinfacht."""
    return [(-4.6, 0.6), (-4.6, 0.0), (-2.95, -1.65), (-2.95, -2.0), (-5.6, -2.0), (-5.6, -3.4),
            (-2.9, -6.1), (2.9, -6.1), (5.6, -3.4), (5.6, -2.0), (2.95, -2.0), (2.95, -1.65),
            (4.6, 0.0), (4.6, 0.6)]


def vslot_section(w, h):
    """2D-Querschnitt eines V-Slot-Profils w x h (Vielfache von 20) als Face in XY (zentriert)."""
    outer = cq.Workplane("XY").rect(w, h).extrude(1)
    cuts = []
    nx, ny = int(round(w / 20)), int(round(h / 20))
    # Nuten auf den Flaechen y=+h/2 und y=-h/2 (eine je 20er Raster in x)
    for i in range(nx):
        x = -w / 2 + 10 + 20 * i
        for side in (1, -1):
            pts = [(x + px, (h / 2 + py) if side > 0 else -(h / 2 + py)) for px, py in _slot_poly()]
            cuts.append(cq.Workplane("XY").polyline(pts).close().extrude(1))
    for j in range(ny):
        y = -h / 2 + 10 + 20 * j
        for side in (1, -1):
            pts = [((w / 2 + py) if side > 0 else -(w / 2 + py), y + px) for px, py in _slot_poly()]
            cuts.append(cq.Workplane("XY").polyline(pts).close().extrude(1))
    # Kernbohrungen
    for i in range(nx):
        for j in range(ny):
            x = -w / 2 + 10 + 20 * i
            y = -h / 2 + 10 + 20 * j
            cuts.append(cq.Workplane("XY").center(x, y).circle(2.1).extrude(1))
    sec = outer
    for c in cuts:
        sec = sec.cut(c)
    return sec


_VSLOT_CACHE = {}


def vslot(w, h, length, axis="X"):
    """V-Slot-Profil w x h mit Laenge entlang axis, Startflaeche bei 0, Querschnitt zentriert.
    axis='X': w entlang Y, h entlang Z.   axis='Y': w entlang X, h entlang Z.   axis='Z': w entlang X, h entlang Y.
    """
    key = (w, h)
    if key not in _VSLOT_CACHE:
        _VSLOT_CACHE[key] = vslot_section(w, h).faces("<Z").val()
    face = _VSLOT_CACHE[key]
    prism = cq.Solid.extrudeLinear(face, cq.Vector(0, 0, length))
    if axis == "Z":
        return prism
    if axis == "X":
        # zyklische Vertauschung x->Y, y->Z, z->X = 120 Grad um (1,1,1)
        return prism.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 1, 1), 120)
    # axis == "Y": 90 Grad um X (y->Z, z->-Y), dann um Laenge verschieben
    return prism.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, length, 0))


# ----------------------------------------------------------------------------- Normteile
def vwheel():
    """Solid V-Wheel (OpenBuilds) Achse entlang Z, Mitte bei 0."""
    r_hub, r_max, half = 9.8, 23.9 / 2, 10.23 / 2
    pts = [(2.5, -half), (r_hub, -half), (r_hub, -3.1), (r_max, -0.75), (r_max, 0.75),
           (r_hub, 3.1), (r_hub, half), (2.5, half)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()


def bearing(d, D, B):
    """Kugellager vereinfacht, Achse Z, Mitte 0."""
    outer = cyl(D, B, base=(0, 0, -B / 2)).cut(cyl(D - 0.25 * (D - d), B, base=(0, 0, -B / 2)))
    inner = cyl(d + 0.25 * (D - d), B, base=(0, 0, -B / 2)).cut(cyl(d, B, base=(0, 0, -B / 2)))
    shield = tube(D - 0.25 * (D - d), d + 0.25 * (D - d), B - 0.6, base=(0, 0, -(B - 0.6) / 2))
    return solid(outer.union(inner).union(shield))


def nema17(length=48.0):
    """NEMA17, Flanschflaeche bei z=0, Koerper in -z, Welle in +z (Ø5 x 24)."""
    body = cq.Workplane("XY").rect(42.3, 42.3).extrude(-length).edges("|Z").chamfer(4.0)
    boss = cyl(22, 2.0)
    shaft = cyl(5, 24)
    holes = cq.Workplane("XY").rarray(31, 31, 2, 2).circle(1.5).extrude(-4.5)
    return solid(body.cut(holes).union(boss).union(shaft))


def gt2_pulley(width=10.0, bore=5.0):
    """Zahnscheibe GT2 20Z, Achse Z, beginnt bei z=0 (Nabe) ."""
    hub = cyl(16, 7, base=(0, 0, 0))
    fl1 = cyl(18, 1.0, base=(0, 0, 7))
    teeth = cyl(12.2, width + 1, base=(0, 0, 8))
    fl2 = cyl(18, 1.0, base=(0, 0, 9 + width))
    return solid(hub.union(fl1).union(teeth).union(fl2).cut(cyl(bore, 40, base=(0, 0, -5))))


def gt2_idler(width=10.0, bore=5.0):
    fl1 = cyl(18, 1.0)
    core = cyl(12.2, width + 1, base=(0, 0, 1))
    fl2 = cyl(18, 1.0, base=(0, 0, width + 2))
    return solid(fl1.union(core).union(fl2).cut(cyl(bore, 40, base=(0, 0, -5))))


def servo_ds3218():
    """Servo Standardgroesse. Abtriebswelle entlang +Z bei (0,0), Flanschebene z=0 ist Montageflaeche.
    Koerper 40 (x) x 20 (y); Welle 10 mm vom Koerperende x=-30..+10 -> Welle bei x=0."""
    body = box(40, 20, 37.2, x0=-10, y0=-10, z0=-26.5)        # Gehaeuse
    flange = box(54.5, 20, 2.5, x0=-17.25, y0=-10, z0=-2.5)  # Befestigungslaschen
    holes = cq.Workplane("XY").pushPoints([(-14.0, -5), (-14.0, 5), (35.5 - 0.0, -5), (35.5, 5)]) \
        .circle(2.2).extrude(5).translate((0, 0, -4))
    top = cyl(13, 2.0, base=(0, 0, 10.7 - 2.0 - 0.1))
    spline = cyl(6, 4.0, base=(0, 0, 10.7))
    return solid(body.union(flange).cut(holes).union(top).union(spline))


def shoulder_screw(d_sh, l_sh, thread_d, thread_l, head_d, head_h):
    """Passschulterschraube, Kopf unten bei z<0, Schaft ab z=0 nach +z."""
    head = cyl(head_d, head_h, base=(0, 0, -head_h))
    sh = cyl(d_sh, l_sh)
    th = cyl(thread_d, thread_l, base=(0, 0, l_sh))
    return solid(head.union(sh).union(th))


def screw(d, l, head="socket"):
    """Schraube, Kopfauflage bei z=0, Schaft nach -z."""
    if head == "socket":
        h = cyl(1.5 * d, d).cut(cyl(0.5 * d, 0.6 * d, base=(0, 0, 0.4 * d)))
    elif head == "button":
        h = cyl(1.75 * d, 0.55 * d)
    else:  # countersunk -> flach
        h = cq.Workplane("XY").circle(d).workplane(offset=-0.6 * d).circle(d / 2).loft().translate((0, 0, 0))
    s = cyl(d, l, base=(0, 0, -l))
    return solid(h.union(s))


def nut(d, h=None):
    h = h or 0.8 * d
    return solid(cq.Workplane("XY").polygon(6, 1.8 * d * 1.1547).extrude(h).cut(cyl(d, h)))


def spring_helix(d_wire, d_mean, length, n_turns, hooks=False):
    """Schraubenfeder, Achse Z, von z=0 bis length (vereinfacht als Helix-Sweep)."""
    pitch = length / n_turns
    helix = cq.Wire.makeHelix(pitch, length, d_mean / 2)
    prof = cq.Workplane("XZ").center(d_mean / 2, 0).circle(d_wire / 2)
    try:
        sp = prof.sweep(cq.Workplane().add(helix), isFrenet=True).val()
    except Exception:
        sp = tube(d_mean + d_wire, d_mean - d_wire, length).val()
    if hooks:
        r = d_mean / 2
        h1 = cq.Workplane("XZ").center(0, -r).circle(r).circle(r - d_wire).extrude(d_wire / 2, both=True)
        h2 = cq.Workplane("XZ").center(0, length + r).circle(r).circle(r - d_wire).extrude(d_wire / 2, both=True)
        sp = cq.Workplane().add(sp).union(h1).union(h2).val()
    return sp


def leveling_foot(thread=8, h=40.0, base_d=40.0):
    """Stellfuss: Gewindestift oben (z>0), Teller unten. Oberkante Mutter bei z=0, Teller bei -h."""
    base = cyl(base_d, 6, base=(0, 0, -h))
    rubber = cyl(base_d - 4, 2, base=(0, 0, -h - 2 + 0.01))
    ball = cq.Workplane("XY").sphere(8).translate((0, 0, -h + 10))
    stud = cyl(thread, h - 2.5, base=(0, 0, -h + 10))   # endet 0.5 mm unter Oberkante Fussadapter
    nt = nut(thread).translate((0, 0, -6.4 - 0.0))
    return solid(base.union(rubber).union(ball).union(stud).union(cq.Workplane().add(nt)))


# ----------------------------------------------------------------------------- Registry
@dataclass
class PartDef:
    pn: str                 # Teilenummer
    name: str               # Benennung
    kind: str               # 'fert' (CNC/Dreh), 'druck' (3D-Druck), 'kauf', 'blech', 'halbzeug'
    material: str
    process: str
    rmat: str               # Render-Material-Schluessel
    fn: Callable            # erzeugt Shape im Teil-KS
    qty_note: str = ""
    notes: str = ""
    bom: str = ""           # Verweis auf Kaufteil-ID der Stueckliste
    drawing: bool = False   # Fertigungsblatt erzeugen
    dims: list = field(default_factory=list)   # wichtige Masse fuer das Fertigungsblatt
    _shape: Optional[object] = None

    def shape(self):
        if self._shape is None:
            s = self.fn()
            self._shape = solid(s) if isinstance(s, cq.Workplane) else s
        return self._shape


@dataclass
class Inst:
    pdef: PartDef
    loc: cq.Location
    group: str
    explode: tuple = (0, 0, 0)
    explode_mod: tuple = (0, 0, 0)
    label: str = ""


class Registry:
    def __init__(self):
        self.parts = {}
        self.insts = []

    def part(self, pdef: PartDef):
        if pdef.pn in self.parts:
            return self.parts[pdef.pn]
        self.parts[pdef.pn] = pdef
        return pdef

    def add(self, pdef, xyz=(0, 0, 0), rot=None, group="misc", explode=(0, 0, 0), explode_mod=(0, 0, 0), label=""):
        """rot: Liste von (achse, winkel) nacheinander um den Ursprung des Teils, dann Verschiebung xyz."""
        pdef = self.part(pdef)
        loc = cq.Location(cq.Vector(*xyz))
        if rot and rot[0] == "plane":
            # rot = ("plane", xdir, zdir): lokale x-Achse -> xdir, lokale z-Achse -> zdir (Weltkoordinaten)
            pl = cq.Plane(origin=cq.Vector(*xyz), xDir=cq.Vector(*rot[1]), normal=cq.Vector(*rot[2]))
            loc = cq.Location(pl)
        elif rot:
            # Rotationen in Reihenfolge anwenden: erst rot[0], dann rot[1] ...
            l = cq.Location()
            for ax, ang in rot:
                axv = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[ax]
                l = cq.Location(cq.Vector(0, 0, 0), cq.Vector(*axv), ang) * l
            loc = cq.Location(cq.Vector(*xyz)) * l
        self.insts.append(Inst(pdef, loc, group, explode, explode_mod, label))
        return loc

    def counts(self):
        c = {}
        for i in self.insts:
            c[i.pdef.pn] = c.get(i.pdef.pn, 0) + 1
        return c
