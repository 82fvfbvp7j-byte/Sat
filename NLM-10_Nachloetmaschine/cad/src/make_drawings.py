#!/usr/bin/env python3
"""Fertigungsblaetter (Werkstattzeichnungen) aus dem parametrischen CadQuery-Modell NLM-10.

Aufruf:  /home/user/venvs/cad/bin/python cad/src/make_drawings.py [PN ...]
         (ohne Argumente: alle Teile mit drawing=True und kind in fert/druck/blech)

Erzeugt in cad/drawings/:
  <pn>_<safe(name)>.pdf                 Einzelblatt (A4/A3 quer, ggf. + Folgeseite)
  NLM-10_Fertigungszeichnungen.pdf      Sammel-PDF mit Index-Seite
  teileliste_eigenfertigung.csv

Nur lesender Zugriff auf cad/src/nlm10/.
"""
import csv
import math
import os
import re
import shutil
import sys
import tempfile
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
CAD = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import cadquery as cq
from reportlab.lib.units import mm as MM
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder

from nlm10 import machine as M

OUT = os.path.join(CAD, "drawings")
DATE = "2026-11-30"
PROJECT = "NLM-10 Nachlötmaschine"
KINDS = ("fert", "druck", "blech")
PDF_NAME = "NLM-10_Fertigungszeichnungen.pdf"
INDEX_TITLE = "NLM-10 Nachlötmaschine – Fertigungszeichnungen (Eigenfertigung)"
THREADS = ((3.3, "M4"), (4.2, "M5"), (6.8, "M8"), (2.05, "M2.5"), (2.1, "M2.5"))
AXN = "XYZ"
SCALES = [10, 5, 2, 1, 0.5, 0.4, 0.2, 0.1, 0.05, 0.025]
FONT, FONTB = "Helvetica", "Helvetica-Bold"
THREAD_NOTE = ("Gewinde: Kernlochdurchmesser 3.3 = M4, 4.2 = M5, 6.8 = M8, "
               "2.05 = M2.5 (Gewinde schneiden)")


def safe(s):
    return re.sub(r"[^A-Za-z0-9_\-]+", "_", s).strip("_")


def stepname(pd):
    return f"{pd.pn}_{safe(pd.name)}.step"


def fmt(v, nd=2):
    s = f"{v:.{nd}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


# ----------------------------------------------------------------------------- Bohrungen
def _probe_open(shape, pt, d, t_from, t_to, ax):
    """True, wenn entlang der Achse von t_from nach t_to (Richtung d=+-1) kein Material liegt."""
    if (t_to - t_from) * d <= 0:
        return True
    L = abs(t_to - t_from)
    ts = [0.15, 0.4, 0.8, 1.5, 2.5, 4]
    ts += [4 + 4 * k for k in range(1, int(max(0, L - 4) // 4) + 1)]
    ts = [t for t in ts if t < L] + [L - 0.05]
    for dt in ts:
        p = list(pt)
        p[ax] = t_from + d * dt
        try:
            if shape.isInside(cq.Vector(*p), 1e-5):
                return False
        except Exception:
            return True
    return True


def find_holes(shape):
    """Sucht konkave Zylinderflaechen (Bohrungen). shape: auf Min-Ecke normiert."""
    bb = shape.BoundingBox()
    size = (bb.xlen, bb.ylen, bb.zlen)
    raw = []
    skipped = 0
    for f in shape.Faces():
        ad = BRepAdaptor_Surface(f.wrapped, True)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        cy = ad.Cylinder()
        r = cy.Radius()
        if r > 25.0:
            continue
        ax = cy.Axis()
        loc, dr = ax.Location(), ax.Direction()
        loc = (loc.X(), loc.Y(), loc.Z())
        dr = (dr.X(), dr.Y(), dr.Z())
        u0, u1, v0, v1 = ad.FirstUParameter(), ad.LastUParameter(), ad.FirstVParameter(), ad.LastVParameter()
        if max(abs(v0), abs(v1)) > 1e5:
            continue
        # konkav?
        p = ad.Value((u0 + u1) / 2, (v0 + v1) / 2)
        pv = cq.Vector(p.X(), p.Y(), p.Z())
        try:
            n = f.normalAt(pv)
        except Exception:
            continue
        s = sum((pv.toTuple()[i] - loc[i]) * dr[i] for i in range(3))
        ac = [loc[i] + s * dr[i] for i in range(3)]
        to_axis = [ac[i] - pv.toTuple()[i] for i in range(3)]
        if n.x * to_axis[0] + n.y * to_axis[1] + n.z * to_axis[2] <= 0:
            continue
        i = max(range(3), key=lambda k: abs(dr[k]))
        if abs(dr[i]) < 0.9995:
            skipped += 1
            continue
        sg = 1 if dr[i] > 0 else -1
        ta, tb = loc[i] + v0 * dr[i], loc[i] + v1 * dr[i]
        t0, t1 = min(ta, tb), max(ta, tb)
        perp = tuple(round(loc[k], 3) for k in range(3) if k != i)
        raw.append(dict(i=i, perp=perp, r=round(r, 4), t0=t0, t1=t1, ang=abs(u1 - u0)))
    # gruppieren
    groups = {}
    for h in raw:
        groups.setdefault((h["i"], h["perp"], round(h["r"], 3)), []).append(h)
    holes = []
    for (i, perp, r), lst in groups.items():
        lst.sort(key=lambda h: h["t0"])
        cur = None
        merged = []
        for h in lst:
            if cur and h["t0"] <= cur["t1"] + 0.02:
                cur["t1"] = max(cur["t1"], h["t1"])
                cur["ang"] += h["ang"]
            else:
                cur = dict(h)
                merged.append(cur)
        for h in merged:
            if h["ang"] < math.radians(170):
                continue
            holes.append(dict(i=i, perp=perp, r=r, t0=h["t0"], t1=h["t1"], ang=h["ang"]))
    # durch / Sackloch
    for h in holes:
        i = h["i"]
        others = [k for k in range(3) if k != i]
        pt = [0.0, 0.0, 0.0]
        pt[others[0]], pt[others[1]] = h["perp"]
        lo_open = _probe_open(shape, pt, -1, h["t0"], 0.0, i)
        hi_open = _probe_open(shape, pt, +1, h["t1"], size[i], i)
        h["through"] = lo_open and hi_open
        h["open_lo"], h["open_hi"] = lo_open, hi_open
        h["depth"] = h["t1"] - h["t0"]
        h["partial"] = h["ang"] < math.radians(350)
        # Stufenbohrung: andere Radien auf gleicher Achse
        h["step"] = any(o is not h and o["i"] == i and o["perp"] == h["perp"] and abs(o["r"] - h["r"]) > 1e-3
                        for o in holes)
        pt[i] = (h["t0"] + h["t1"]) / 2
        h["pt"] = tuple(pt)
        h["slot"] = 0.0
    # Langloecher: zwei Halbkreis-Enden (je ~180 Grad) gleicher Achse/Radius/Tiefe, fluchtend
    part = [h for h in holes if math.radians(170) <= h["ang"] <= math.radians(190)]
    used = set()
    for a in part:
        if id(a) in used:
            continue
        best = None
        for b in part:
            if b is a or id(b) in used or b["i"] != a["i"] or abs(b["r"] - a["r"]) > 1e-3:
                continue
            if abs(b["t0"] - a["t0"]) > 0.02 or abs(b["t1"] - a["t1"]) > 0.02:
                continue
            dd = (b["perp"][0] - a["perp"][0], b["perp"][1] - a["perp"][1])
            if min(abs(dd[0]), abs(dd[1])) > 0.02:
                continue
            dist = max(abs(dd[0]), abs(dd[1]))
            if 0.02 < dist <= 80 and (best is None or dist < best[0]):
                best = (dist, b)
        if best:
            b = best[1]
            used.add(id(a))
            used.add(id(b))
            a["slot"] = best[0] + 2 * a["r"]
            a["perp"] = ((a["perp"][0] + b["perp"][0]) / 2, (a["perp"][1] + b["perp"][1]) / 2)
            a["partial"] = False
            a["pt"] = tuple((a["pt"][k] + b["pt"][k]) / 2 for k in range(3))
            b["drop"] = True
    holes = [h for h in holes if not h.get("drop")]
    return holes, skipped


def thread_remark(d, kind):
    for dd, t in THREADS:
        if abs(d - dd) < 0.04:
            return f"{t} (Gewinde)"
    if kind == "druck":
        if abs(d - 2.5) < 0.04:
            return "Ø2.5 selbstschneidend / Einsatz"
        if abs(d - 5.6) < 0.04:
            return "Einschmelzmutter M5"
    return ""


def hole_rows(holes, kind):
    rows = {}
    for h in holes:
        d = 2 * h["r"]
        art = "durch" if h["through"] else "Sackloch"
        if h["slot"]:
            art += f", Langloch {fmt(h['slot'], 2)}x{fmt(2 * h['r'], 2)}"
        if h["partial"]:
            art += ", Teilbogen"
        key = (h["i"], round(d, 2), round(h["depth"], 1), art, h["step"])
        rows.setdefault(key, []).append(h)
    out = []
    for key in sorted(rows, key=lambda k: (k[0], k[1], k[2], k[3])):
        i, d, depth, art, step = key
        hs = sorted(rows[key], key=lambda h: h["perp"])
        rem = thread_remark(d, kind)
        if step:
            rem = (rem + " " if rem else "") + "Stufe"
        out.append(dict(i=i, d=d, depth=depth, art=art, rem=rem.strip(), holes=hs, n=len(hs)))
    for nr, r in enumerate(out, 1):
        r["nr"] = nr
    return out


# ----------------------------------------------------------------------------- SVG-Ansichten
class View:
    pass


def _restyle(svg, f_pt, vis_pt=0.5, hid_pt=0.25):
    sw_v, sw_h = vis_pt / f_pt, hid_pt / f_pt
    dash, gap = 2.2 / f_pt * 2.83465 * 0.35, 1.0 / f_pt * 2.83465 * 0.35
    svg = re.sub(r'(<g transform="scale\([^"]*"\s+)stroke-width="[^"]*"', rf'\1stroke-width="{sw_v:.6f}"', svg, count=1)
    svg = re.sub(r'stroke="rgb\(160,160,160\)" fill="none" stroke-dasharray="[^"]*"',
                 f'stroke="rgb(90,90,90)" fill="none" stroke-width="{sw_h:.6f}" '
                 f'stroke-dasharray="{4 * sw_h:.5f},{2.2 * sw_h:.5f}"', svg, count=1)
    return svg


def make_view(shape_local, projdir, hidden, tmpdir, tag, approx_size):
    """Exportiert HLR-SVG, liest Geometrie-Parameter. approx_size: (w,h) der Ansicht in mm (fuer unitScale)."""
    u = 8.0
    w = max(approx_size[0], 1) * u / 0.75
    h = max(approx_size[1], 1) * u / 0.75
    path = os.path.join(tmpdir, f"{tag}.svg")
    cq.exporters.export(cq.Workplane("XY").add(shape_local), path, opt={
        "projectionDir": projdir, "showHidden": hidden, "width": w, "height": h,
        "marginLeft": 0, "marginTop": 0, "strokeWidth": 0.1, "showAxes": False})
    txt = open(path, encoding="utf-8").read()
    m = re.search(r'transform="scale\(([^,]+),\s*([^)]+)\)\s+translate\(([^,]+),([^)]+)\)"', txt)
    v = View()
    v.u, v.xT, v.yT = float(m.group(1)), float(m.group(3)), float(m.group(4))
    v.H = float(re.search(r'height="([\d.eE+-]+)"', txt).group(1))
    pts = [(float(a), float(b)) for a, b in re.findall(r'[ML]\s*([-\d.eE+]+)\s*,\s*([-\d.eE+]+)', txt)]
    if not pts:
        raise RuntimeError("leere HLR-Ansicht")
    v.bx0, v.bx1 = min(p[0] for p in pts), max(p[0] for p in pts)
    v.by0, v.by1 = min(p[1] for p in pts), max(p[1] for p in pts)
    v.txt, v.path, v.hidden = txt, path, hidden
    return v


def draw_view(c, v, X0, Y0, f):
    """Zeichnet View v so, dass lokale Min-Ecke bei (X0,Y0) mm liegt; f = mm Papier je mm Modell."""
    fpt = f * MM
    txt = _restyle(v.txt, fpt)
    p = v.path + ".r.svg"
    open(p, "w", encoding="utf-8").write(txt)
    d = svg2rlg(p)
    # svglib rechnet px -> pt (Faktor 0.75): Zeichnungskoordinate = 0.75 * SVG-px
    PX = 0.75
    k = fpt / (v.u * PX)
    tx = X0 * MM + (-v.xT - v.bx0) * fpt
    ty = Y0 * MM + (-v.H * PX / (v.u * PX) - v.yT - v.by0) * fpt
    c.saveState()
    c.translate(tx, ty)
    c.scale(k, k)
    renderPDF.draw(d, c, 0, 0)
    c.restoreState()


# ----------------------------------------------------------------------------- Zeichen-Helfer (mm)
class Pen:
    def __init__(self, c):
        self.c = c

    def line(self, x1, y1, x2, y2, w=0.25, dash=None):
        c = self.c
        c.setLineWidth(w)
        c.setDash(*dash) if dash else c.setDash()
        c.line(x1 * MM, y1 * MM, x2 * MM, y2 * MM)
        c.setDash()

    def rect(self, x, y, w, h, lw=0.25, fill=None):
        c = self.c
        c.setLineWidth(lw)
        if fill is not None:
            c.setFillColorRGB(*fill)
        c.rect(x * MM, y * MM, w * MM, h * MM, stroke=1, fill=1 if fill is not None else 0)
        c.setFillColorRGB(0, 0, 0)

    def text(self, x, y, s, size=7, bold=False, align="l", rot=0):
        c = self.c
        c.setFont(FONTB if bold else FONT, size)
        if rot:
            c.saveState()
            c.translate(x * MM, y * MM)
            c.rotate(rot)
            self._t(0, 0, s, align)
            c.restoreState()
        else:
            self._t(x * MM, y * MM, s, align)

    def _t(self, x, y, s, align):
        c = self.c
        if align == "c":
            c.drawCentredString(x, y, s)
        elif align == "r":
            c.drawRightString(x, y, s)
        else:
            c.drawString(x, y, s)

    def fit(self, x, y, s, wmm, maxsize=8, minsize=4.5, bold=False, align="l"):
        size = maxsize
        fn = FONTB if bold else FONT
        while size > minsize and stringWidth(s, fn, size) > wmm * MM:
            size -= 0.25
        if stringWidth(s, fn, size) > wmm * MM:  # abschneiden
            while len(s) > 3 and stringWidth(s + "…", fn, size) > wmm * MM:
                s = s[:-1]
            s += "..."
        self.text(x, y, s, size, bold, align)

    def arrow(self, x, y, dx, dy, ln=2.2, wd=0.8):
        """Pfeilspitze bei (x,y), zeigt in Richtung (dx,dy)."""
        n = math.hypot(dx, dy)
        dx, dy = dx / n, dy / n
        bx, by = x - dx * ln, y - dy * ln
        px, py = -dy * wd / 2, dx * wd / 2
        c = self.c
        c.setFillColorRGB(0, 0, 0)
        pth = c.beginPath()
        pth.moveTo(x * MM, y * MM)
        pth.lineTo((bx + px) * MM, (by + py) * MM)
        pth.lineTo((bx - px) * MM, (by - py) * MM)
        pth.close()
        c.drawPath(pth, stroke=0, fill=1)

    def dim_h(self, x1, x2, y, ytxt_side, text, ext_from_y1=None, ext_from_y2=None):
        """Horizontale Masslinie bei y von x1..x2. ext_from_*: y-Position der Objektkante fuer Hilfslinien."""
        for xx, ef in ((x1, ext_from_y1), (x2, ext_from_y2)):
            if ef is not None:
                s = 1 if y > ef else -1
                self.line(xx, ef + s * 1.0, xx, y + s * 1.8, 0.18)
        self._dim_line(x1, y, x2, y, text, ytxt_side, False)

    def dim_v(self, y1, y2, x, xtxt_side, text, ext_from_x1=None, ext_from_x2=None):
        for yy, ef in ((y1, ext_from_x1), (y2, ext_from_x2)):
            if ef is not None:
                s = 1 if x > ef else -1
                self.line(ef + s * 1.0, yy, x + s * 1.8, yy, 0.18)
        self._dim_line(x, y1, x, y2, text, xtxt_side, True)

    def _dim_line(self, xa, ya, xb, yb, text, side, vertical):
        L = abs(yb - ya) if vertical else abs(xb - xa)
        dx, dy = ((0, 1) if vertical else (1, 0))
        lo = (xa, ya) if (ya <= yb if vertical else xa <= xb) else (xb, yb)
        hi = (xb, yb) if lo == (xa, ya) else (xa, ya)
        al = 2.2
        if L >= 2.6 * al:
            self.line(*lo, *hi, 0.2)
            self.arrow(lo[0], lo[1], -dx, -dy, al)
            self.arrow(hi[0], hi[1], dx, dy, al)
        else:
            self.line(lo[0] - dx * 4.5, lo[1] - dy * 4.5, hi[0] + dx * 4.5, hi[1] + dy * 4.5, 0.2)
            self.arrow(lo[0], lo[1], dx, dy, al)
            self.arrow(hi[0], hi[1], -dx, -dy, al)
        mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
        if vertical:
            off = 0.9 if side > 0 else -0.9
            tx = mx + (3.2 if side > 0 else -0.9)
            self.text(tx, my, text, 7, False, "c", rot=90)
        else:
            self.text(mx, my + (0.9 if side > 0 else -3.0), text, 7, False, "c")


def wrap(s, fn, size, wmm):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if stringWidth(t, fn, size) <= wmm * MM:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines or [""]


# ----------------------------------------------------------------------------- Blatt
def page_size(dmax_len, extra_big):
    if dmax_len > 400 or extra_big:
        return 420.0, 297.0, "A3"
    return 297.0, 210.0, "A4"


def draw_frame(pen, W, H):
    pen.rect(8, 8, W - 16, H - 16, 0.7)
    # Zentrier-/Faltmarken sparsam: nur Rahmen


def draw_title_block(pen, pd, qty, W, H, scale_txt, sheet_txt, fmt_txt):
    uy0 = 11
    ux1 = W - 11
    bw, bh = 170.0, 46.0
    x0, y0 = ux1 - bw, uy0
    pen.rect(x0, y0, bw, bh, 0.6)
    rows = [11, 9, 9, 8, 9]
    ys = [y0 + bh]
    for r in rows:
        ys.append(ys[-1] - r)
    for yy in ys[1:-1]:
        pen.line(x0, yy, x0 + bw, yy, 0.3)

    def cell(x, ytop, h, w, label, val, size=8, bold=False):
        pen.text(x + 1.2, ytop - 2.5, label, 4.5)
        pen.fit(x + 1.2, ytop - h + 2.0, val, w - 2.4, size, 4.8, bold)

    # Zeile 1
    cell(x0, ys[0], 11, 110, "Benennung", pd.name, 11, True)
    pen.line(x0 + 110, ys[0], x0 + 110, ys[1], 0.3)
    cell(x0 + 110, ys[0], 11, 60, "Teilenummer", pd.pn, 14, True)
    # Zeile 2
    cell(x0, ys[1], 9, 110, "Werkstoff", pd.material)
    pen.line(x0 + 110, ys[1], x0 + 110, ys[3], 0.3)
    pen.line(x0 + 140, ys[1], x0 + 140, ys[3], 0.3)
    cell(x0 + 110, ys[1], 9, 30, "Maßstab", scale_txt, 9, True)
    cell(x0 + 140, ys[1], 9, 30, "Stückzahl je Maschine", str(qty), 9, True)
    # Zeile 3
    cell(x0, ys[2], 9, 110, "Fertigungsverfahren", pd.process)
    cell(x0 + 110, ys[2], 9, 30, "Datum", DATE, 8)
    cell(x0 + 140, ys[2], 9, 30, "Blatt / Format", f"{sheet_txt}  {fmt_txt}", 8)
    # Zeile 4
    cell(x0, ys[3], 8, 110, "Projekt", PROJECT, 8)
    pen.line(x0 + 110, ys[3], x0 + 110, ys[4], 0.3)
    cell(x0 + 110, ys[3], 8, 60, "Erstellt", "make_drawings.py (CadQuery)", 6.5)
    # Zeile 5
    pen.fit(x0 + 1.2, ys[4] - 3.6, "Maße in mm – Allgemeintoleranzen ISO 2768-mK – Kanten gebrochen 0,3x45°",
            bw - 2.4, 6.5, 4.5)
    pen.fit(x0 + 1.2, ys[4] - 7.4, f"Maßgebend: STEP-Datei cad/step/teile/{stepname(pd)}", bw - 2.4, 6.5, 4.5, True)
    return x0, y0 + bh


def draw_notes_box(pen, pd, x0, y0, w, h):
    """Zeichnet Hinweise + Masse. Gibt Liste ueberlaufender Zeilen zurueck ([] wenn alles passte)."""
    pen.rect(x0, y0, w, h, 0.4)
    pen.text(x0 + 1.5, y0 + h - 3.2, "Hinweise / Wichtige Maße/Toleranzen", 6, True)
    pen.line(x0, y0 + h - 4.5, x0 + w, y0 + h - 4.5, 0.3)
    items = []  # (text, bold, indent)
    if pd.notes:
        items.append(("Hinweise:", True, 0))
        items.append((pd.notes, False, 0))
    if pd.dims:
        items.append(("Wichtige Maße/Toleranzen:", True, 0))
        for d in pd.dims:
            items.append(("- " + d, False, 2))
    avail = h - 6.5
    for size in (6.5, 6, 5.5, 5, 4.6):
        lh = size * 0.42
        lines = []
        for t, b, ind in items:
            for ln in wrap(t, FONTB if b else FONT, size, w - 3 - ind):
                lines.append((ln, b, ind))
        if len(lines) * lh <= avail:
            break
    cap = int(avail / lh)
    over = lines[cap:]
    y = y0 + h - 7.5
    for i, (ln, b, ind) in enumerate(lines[:cap]):
        if over and i == cap - 1:
            ln = ln.rstrip() + " ... (Fortsetzung auf Folgeseite)"
        pen.text(x0 + 1.5 + ind, y, ln, size, b)
        y -= lh
    return items if over else []


def draw_hole_table(pen, rows, x0, ytop, w, ybot, start=0, kind="fert"):
    """Zeichnet Bohrungstabelle ab Zeile start. Gibt Index der ersten nicht gezeichneten Zeile zurueck."""
    cols = [("Nr", 6), ("Ø", 10), ("Gewinde / Bem.", 24), ("Achse", 9), ("Tiefe", 9), ("Art", 13), ("Anz.", 7)]
    used = sum(c[1] for c in cols)
    cols.append(("Lage (a|b) ab Min-Ecke", w - used))
    xs = [x0]
    for _, cw in cols:
        xs.append(xs[-1] + cw)
    size, lh = 5.3, 2.3
    pen.text(x0, ytop - 3.2, "Bohrungstabelle", 8, True)
    y = ytop - 5.0
    hh = 5.2
    pen.rect(x0, y - hh, w, hh, 0.3, fill=(0.88, 0.88, 0.88))
    for (n, cw), xx in zip(cols, xs):
        pen.fit(xx + 0.8, y - 3.4, n, cw - 1.2, 5.3, 4.2, True)
    y -= hh
    i = start
    while i < len(rows):
        r = rows[i]
        ax = AXN[r["i"]]
        ot = [AXN[k] for k in range(3) if k != r["i"]]
        poss = [f"{fmt(h['perp'][0])}|{fmt(h['perp'][1])}" for h in r["holes"]]
        lagetxt = "; ".join(poss)
        llines = wrap(lagetxt, FONT, size, cols[-1][1] - 1.6)
        remlines = wrap(r["rem"], FONT, size, cols[2][1] - 1.6) if r["rem"] else [""]
        artlines = wrap(r["art"], FONT, size, cols[5][1] - 1.6)
        nl = max(2, len(llines), len(remlines), len(artlines))
        rh = nl * lh + 1.2
        if y - rh < ybot:
            break
        vals = [str(r["nr"]), f"{r['d']:.2f}", None, None, fmt(r["depth"], 1), None, str(r["n"]), None]
        for (nme, cw), xx, v in zip(cols, xs, vals):
            if v:
                pen.text(xx + 0.8, y - 2.6, v, size)
        for k, ln in enumerate(remlines):
            pen.text(xs[2] + 0.8, y - 2.6 - k * lh, ln, size)
        pen.text(xs[3] + 0.8, y - 2.6, ax, size, True)
        pen.text(xs[3] + 0.8, y - 2.6 - lh, f"({ot[0]}|{ot[1]})", size - 0.6)
        for k, ln in enumerate(artlines):
            pen.text(xs[5] + 0.8, y - 2.6 - k * lh, ln, size)
        for k, ln in enumerate(llines):
            pen.text(xs[7] + 0.8, y - 2.6 - k * lh, ln, size)
        y -= rh
        pen.line(x0, y, x0 + w, y, 0.2)
        i += 1
    pen.rect(x0, y, w, ytop - 5.0 - y, 0.4)
    for xx in xs[1:-1]:
        pen.line(xx, ytop - 5.0, xx, y, 0.2)
    return i, y


def choose_scale(w_area, h_area, a, b, c, DL=17, DR=12, DT=15, DB=14, g=15):
    for s in SCALES:
        Wb = DL + a * s + g + c * s + DR
        Hb = DT + b * s + g + c * s + DB
        if Wb <= w_area and Hb <= h_area:
            return s
    return SCALES[-1]


def scale_text(s):
    return f"{s:g}:1" if s >= 1 else f"1:{1 / s:g}"


def axes_caption(right, up):
    def nm(v):
        i = max(range(3), key=lambda k: abs(v[k]))
        return ("+" if v[i] > 0 else "-") + AXN[i]
    return f"rechts = {nm(right)}, oben = {nm(up)}"


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def make_sheet(c, pd, qty, R, tmpdir, sheet_no, n_sheets, info):
    """Zeichnet Blatt (+ evtl. Folgeseite) auf Canvas c. Gibt Meldungen zurueck."""
    msgs = []
    shape0 = pd.shape()
    bb = shape0.BoundingBox()
    shape = shape0.translate(cq.Vector(-bb.xmin, -bb.ymin, -bb.zmin))
    size = [bb.xlen, bb.ylen, bb.zlen]
    order = sorted(range(3), key=lambda k: -size[k])
    Lx, Mx, Sx = order
    Ls, Ms, Ss = size[Lx], size[Mx], size[Sx]

    # Bohrungen
    holes, skipped, rows = [], 0, []
    try:
        holes, skipped = find_holes(shape)
        rows = hole_rows(holes, pd.kind)
    except Exception as e:
        msgs.append(f"Bohrungserkennung fehlgeschlagen: {e}")
        traceback.print_exc()
    has_holes = bool(rows)

    # Format / Layout
    def layout(W, H):
        ux0, uy0, ux1, uy1 = 11, 11, W - 11, H - 11
        tw = 104 if W < 400 else 135
        ax0, ax1 = ux0, ux1 - (tw + 4 if has_holes else 0)
        ay0, ay1 = uy0 + 46 + 5, uy1
        return ux0, uy0, ux1, uy1, tw, ax0, ax1, ay0, ay1

    W, H, fmt_txt = page_size(max(size), False)
    ux0, uy0, ux1, uy1, tw, ax0, ax1, ay0, ay1 = layout(W, H)
    s = choose_scale(ax1 - ax0, ay1 - ay0, Ls, Ms, Ss)
    if fmt_txt == "A4" and s < 0.2:
        W, H, fmt_txt = 420.0, 297.0, "A3"
        ux0, uy0, ux1, uy1, tw, ax0, ax1, ay0, ay1 = layout(W, H)
        s = choose_scale(ax1 - ax0, ay1 - ay0, Ls, Ms, Ss)
    f = s
    c.setPageSize((W * MM, H * MM))
    pen = Pen(c)
    draw_frame(pen, W, H)
    stxt = scale_text(s)
    info["scale"], info["fmt"] = stxt, fmt_txt

    tb_x0, tb_y1 = draw_title_block(pen, pd, qty, W, H, stxt, f"{sheet_no}/{n_sheets}", fmt_txt)
    over_items = draw_notes_box(pen, pd, ux0, uy0, tb_x0 - 3 - ux0, 46)

    # Ansichten
    r_f = tuple(1.0 if k == Lx else 0.0 for k in range(3))
    u_f = tuple(1.0 if k == Mx else 0.0 for k in range(3))
    n_f = cross(r_f, u_f)
    neg = lambda v: tuple(-x for x in v)
    specs = {
        "front": ("Vorderansicht", r_f, u_f, n_f),
        "top": ("Draufsicht", r_f, neg(n_f), u_f),
        "left": ("Seitenansicht von links", n_f, u_f, neg(r_f)),
    }
    views = {}
    for key, (nm, right, up, toward) in specs.items():
        try:
            pl = cq.Plane(origin=(0, 0, 0), xDir=cq.Vector(*right), normal=cq.Vector(*toward))
            loc = shape.transformShape(pl.fG)
            ws = {"front": (Ls, Ms), "top": (Ls, Ss), "left": (Ss, Ms)}[key]
            v = make_view(loc, (0, 0, 1), True, tmpdir, f"{pd.pn}_{key}", ws)
            v.right, v.up = right, up
            views[key] = v
        except Exception as e:
            msgs.append(f"Ansicht {nm} fehlgeschlagen: {e}")
            traceback.print_exc()

    DL, DT, g = 17, 15, 15
    a, b, cc = Ls * f, Ms * f, Ss * f
    fx0, fy1 = ax0 + DL, ay1 - DT
    fy0 = fy1 - b
    tx0, ty1 = fx0, fy0 - g
    ty0 = ty1 - cc
    lx0, ly0 = fx0 + a + g, fy0
    geo = {"front": (fx0, fy0, a, b), "top": (tx0, ty0, a, cc), "left": (lx0, ly0, cc, b)}

    for key, (nm, right, up, toward) in specs.items():
        gx, gy, gw, gh = geo[key]
        if key in views:
            try:
                draw_view(c, views[key], gx, gy, f)
            except Exception as e:
                msgs.append(f"Zeichnen {nm} fehlgeschlagen: {e}")
                traceback.print_exc()
                pen.text(gx, gy + gh / 2, f"[{nm}: Fehler]", 7)
        else:
            pen.rect(gx, gy, gw, gh, 0.2)
            pen.text(gx + 1, gy + gh / 2, f"[{nm}: nicht erzeugt]", 6)
        pen.text(gx, gy - 4.2 if key != "top" else gy - 4.2, f"{nm}  ({axes_caption(right, up)})", 5.5)

    # Hauptmasse
    dimtxt = lambda v: fmt(v, 2)
    fx1, tx1 = fx0 + a, tx0 + a
    lx1 = lx0 + cc
    pen.dim_h(fx0, fx1, fy1 + 9, +1, dimtxt(Ls), fy1, fy1)                 # Front: Laenge
    pen.dim_v(fy0, fy1, fx0 - 9, -1, dimtxt(Ms), fx0, fx0)                 # Front: Hoehe
    pen.dim_v(ty0, ty1, tx0 - 9, -1, dimtxt(Ss), tx0, tx0)                 # Top: Tiefe
    pen.dim_h(tx0, tx1, ty0 - 9, +1, dimtxt(Ls), ty0, ty0)                 # Top: Laenge
    pen.dim_v(ly0, ly0 + b, lx1 + 9, +1, dimtxt(Ms), lx1, lx1)             # Left: Hoehe
    pen.dim_h(lx0, lx1, ly0 + b + 9, +1, dimtxt(Ss), ly0 + b, ly0 + b)     # Left: Tiefe

    # Bohrungsmarken
    if has_holes:
        view_for_axis = {Sx: "front", Mx: "top", Lx: "left"}
        used_lbl = {}
        for r in rows:
            vk = view_for_axis.get(r["i"])
            if vk not in views:
                continue
            v = views[vk]
            gx, gy, gw, gh = geo[vk]
            for h in r["holes"]:
                p = h["pt"]
                lx = sum(p[k] * v.right[k] for k in range(3))
                ly = sum(p[k] * v.up[k] for k in range(3))
                px = gx + (lx - v.bx0) * f
                py = gy + (ly - v.by0) * f
                rr = h["r"] * f
                off = rr * 0.7071 + 2.4
                kk = (vk, round(px, 1), round(py, 1))
                nuse = used_lbl.get(kk, 0)
                used_lbl[kk] = nuse + 1
                sx, sy = [(1, 1), (-1, 1), (1, -1), (-1, -1)][nuse % 4]
                bx, by = px + sx * off, py + sy * off
                pen.line(px + sx * rr * 0.7071, py + sy * rr * 0.7071, bx - sx * 1.1, by - sy * 1.1, 0.12)
                c.setLineWidth(0.15)
                c.setFillColorRGB(1, 1, 1)
                c.circle(bx * MM, by * MM, 1.7 * MM, stroke=1, fill=1)
                c.setFillColorRGB(0, 0, 0)
                pen.text(bx, by - 0.6, str(r["nr"]), 4.2, False, "c")

    # Isometrie
    try:
        pl = cq.Plane(origin=(0, 0, 0), xDir=cq.Vector(*r_f), normal=cq.Vector(*n_f))
        loc = shape.transformShape(pl.fG)
        iv = make_view(loc, (1.0, 0.85, 1.0), False, tmpdir, f"{pd.pn}_iso", (max(size), max(size)))
        iw, ih = iv.bx1 - iv.bx0, iv.by1 - iv.by0
        cands = [
            (tx1 + 14, ay0, ax1, ly0 - 20),            # rechts neben Draufsicht, unter Seitenansicht
            (lx1 + 22, ay0, ax1, ay1 - 4),             # rechts der Seitenansicht
            (ax0, ay0, ax1, ty0 - 16),                 # unterhalb Draufsicht (voll breit)
            (fx1 + 4 + 20, ay0, ax1, ay1),
        ]
        best, bscore = None, 0
        for (cx0, cy0, cx1, cy1) in cands:
            cw_, ch_ = cx1 - cx0, cy1 - cy0 - 6
            if cw_ < 22 or ch_ < 22:
                continue
            fi = min(cw_ / iw, ch_ / ih, 90.0 / max(iw, ih), 1.0 * 2.0)
            sc = fi * max(iw, ih)
            if sc > bscore:
                best, bscore = (cx0, cy0, cx1, cy1, fi), sc
        if best is None:
            msgs.append("Isometrie: kein freier Platz")
        else:
            cx0, cy0, cx1, cy1, fi = best
            X0 = cx0 + (cx1 - cx0 - iw * fi) / 2
            Y0 = cy0 + 6 + (cy1 - cy0 - 6 - ih * fi) / 2
            print("ISO", best, iw, ih, X0, Y0, ay0, ty0, ly0) if os.environ.get("DBG") else None
            draw_view(c, iv, X0, Y0, fi)
            pen.text(X0 + iw * fi / 2, Y0 - 4.2, "Isometrie (ohne Maßstab)", 5.5, False, "c")
    except Exception as e:
        msgs.append(f"Isometrie fehlgeschlagen: {e}")
        traceback.print_exc()

    # Tabelle rechts
    cont_rows_start = None
    if has_holes:
        tx = ux1 - tw
        i_next, ylast = draw_hole_table(pen, rows, tx, uy1, tw, tb_y1 + 3 + 22, 0, pd.kind)
        if i_next < len(rows):
            cont_rows_start = i_next
            pen.text(tx, ylast - 4, "... Fortsetzung auf Folgeseite", 5.5, True)
        yy = (ylast if i_next >= len(rows) else ylast - 6) - 4
        yy = max(yy, tb_y1 + 3 + 3)
        lines = wrap(THREAD_NOTE, FONT, 5.3, tw)
        for ln in lines:
            pen.text(tx, yy, ln, 5.3)
            yy -= 2.3
        lines2 = wrap("Bohrungsnummern (Kreise) in den Ansichten = Nr der Bohrungstabelle. Lage a|b = Achsmitte "
                      "relativ zur Min-Ecke des Rohteils (Achsen X/Y/Z des Modells). Maßgebend: STEP-Datei.",
                      FONT, 5.0, tw)
        for ln in lines2:
            pen.text(tx, yy, ln, 5.0)
            yy -= 2.2
        if skipped:
            pen.text(tx, yy, f"{skipped} schräge Zylinderfläche(n) nicht in der Tabelle.", 5.0)

    c.showPage()
    npages = 1
    # Folgeseite
    if cont_rows_start is not None or over_items:
        c.setPageSize((W * MM, H * MM))
        draw_frame(pen, W, H)
        tb_x0, tb_y1 = draw_title_block(pen, pd, qty, W, H, stxt, f"{sheet_no}/{n_sheets} F", fmt_txt)
        pen.text(ux0 + 2, uy1 - 5, f"{pd.pn} {pd.name} – Folgeseite", 10, True)
        xx, yt = ux0, uy1 - 10
        if cont_rows_start is not None:
            idx = cont_rows_start
            while idx < len(rows):
                idx2, yl = draw_hole_table(pen, rows, xx, yt, 190 if W < 400 else 250, tb_y1 + 5, idx, pd.kind)
                if idx2 == idx:
                    break
                idx = idx2
                break
            if idx < len(rows):
                msgs.append("Bohrungstabelle auch auf Folgeseite nicht vollständig")
        if over_items:
            nx = ux0 + (195 if W < 400 else 255)
            nw = ux1 - nx
            pen.rect(nx, tb_y1 + 5, nw, uy1 - 10 - tb_y1 - 5, 0.4)
            y = uy1 - 14
            for t, b, ind in over_items:
                for ln in wrap(t, FONTB if b else FONT, 6.5, nw - 3 - ind):
                    pen.text(nx + 1.5 + ind, y, ln, 6.5, b)
                    y -= 3.0
        c.showPage()
        npages = 2
    info["pages"] = npages
    info["holes"] = sum(r["n"] for r in rows)
    info["rows"] = len(rows)
    return msgs


# ----------------------------------------------------------------------------- Index
def make_index(path, entries, rows_per_page=27):
    W, H = 297.0, 210.0
    c = rl_canvas.Canvas(path, pagesize=(W * MM, H * MM))
    pen = Pen(c)
    cols = [("Teilenummer", 28), ("Benennung", 78), ("Werkstoff", 72), ("Verfahren", 62), ("Stück", 12), ("Blatt-Nr.", 15)]
    x0 = 11
    total_pages = max(1, math.ceil(len(entries) / rows_per_page))
    for pg in range(total_pages):
        draw_frame(pen, W, H)
        pen.text(14, H - 18, INDEX_TITLE, 14, True)
        pen.text(14, H - 24, f"Index – Stand {DATE} – Seite {pg + 1}/{total_pages} – Maße in mm, Allgemeintoleranzen "
                             f"ISO 2768-mK, Maßgebend: STEP-Dateien cad/step/teile/", 6.5)
        y = H - 30
        xs = [x0]
        for _, w in cols:
            xs.append(xs[-1] + w)
        pen.rect(x0, y - 6, xs[-1] - x0, 6, 0.3, fill=(0.88, 0.88, 0.88))
        for (n, w), xx in zip(cols, xs):
            pen.text(xx + 1, y - 4.2, n, 7, True)
        y -= 6
        for e in entries[pg * rows_per_page:(pg + 1) * rows_per_page]:
            vals = [e["pn"], e["name"], e["material"], e["process"], str(e["qty"]), e["sheet"]]
            for (n, w), xx, v in zip(cols, xs, vals):
                pen.fit(xx + 1, y - 4.0, v, w - 2, 7, 4.5, n == "Teilenummer")
            y -= 5.6
            pen.line(x0, y, xs[-1], y, 0.15)
        pen.rect(x0, y, xs[-1] - x0, H - 30 - y, 0.4)
        for xx in xs[1:-1]:
            pen.line(xx, y, xx, H - 36, 0.2)
        c.showPage()
    c.save()
    return total_pages


# ----------------------------------------------------------------------------- Main
def main():
    t0 = time.time()
    only = set(a for a in sys.argv[1:])
    os.makedirs(OUT, exist_ok=True)
    R = M.build()
    counts = R.counts()
    parts = [p for p in R.parts.values() if p.kind in KINDS and p.drawing]
    parts.sort(key=lambda p: p.pn)
    if only:
        parts = [p for p in parts if p.pn in only]
    # CSV
    with open(os.path.join(OUT, "teileliste_eigenfertigung.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["pn", "name", "kind", "material", "process", "qty"])
        for p in sorted((p for p in R.parts.values() if p.kind in KINDS), key=lambda p: p.pn):
            w.writerow([p.pn, p.name, p.kind, p.material, p.process, counts.get(p.pn, 0)])

    tmp = tempfile.mkdtemp(prefix="nlmdraw_")
    entries, sheet_files, log = [], [], []
    n = len(parts)
    for k, pd in enumerate(parts, 1):
        ts = time.time()
        fname = f"{pd.pn}_{safe(pd.name)}.pdf"
        fpath = os.path.join(OUT, fname)
        info = {}
        try:
            c = rl_canvas.Canvas(fpath)
            msgs = make_sheet(c, pd, counts.get(pd.pn, 0), R, tmp, k, n, info)
            c.save()
        except Exception as e:
            traceback.print_exc()
            msgs = [f"Blatt fehlgeschlagen: {e}"]
            c = rl_canvas.Canvas(fpath, pagesize=(297 * MM, 210 * MM))
            pen = Pen(c)
            draw_frame(pen, 297, 210)
            draw_title_block(pen, pd, counts.get(pd.pn, 0), 297, 210, "-", f"{k}/{n}", "A4")
            pen.text(20, 150, f"Fehler bei Erzeugung: {e}", 9)
            c.showPage()
            c.save()
            info.setdefault("pages", 1)
        sheet_files.append(fpath)
        entries.append(dict(pn=pd.pn, name=pd.name, material=pd.material, process=pd.process,
                            qty=counts.get(pd.pn, 0), sheet=f"{k:02d}", pages=info.get("pages", 1)))
        line = (f"[{k:2d}/{n}] {pd.pn} {pd.name[:40]:40s} {info.get('fmt', '?')} {info.get('scale', '?'):>6s} "
                f"Bohr.-Zeilen={info.get('rows', 0)} ({info.get('holes', 0)} Stk) {time.time() - ts:5.1f}s")
        print(line, flush=True)
        for m in msgs:
            print("      WARN:", m, flush=True)

    # Sammel-PDF
    from pypdf import PdfWriter, PdfReader
    idx_path = os.path.join(tmp, "index.pdf")
    make_index(idx_path, entries)
    wr = PdfWriter()
    for fp in [idx_path] + sheet_files:
        for pg in PdfReader(fp).pages:
            wr.add_page(pg)
    out_all = os.path.join(OUT, PDF_NAME)
    with open(out_all, "wb") as fh:
        wr.write(fh)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{len(sheet_files)} Blätter -> {out_all}  ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
