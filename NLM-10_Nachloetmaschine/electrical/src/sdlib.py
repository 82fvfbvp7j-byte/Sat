"""Kleine Zeichenbibliothek auf Basis von schemdraw (Koordinaten in mm auf A3 quer, 420 x 297)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle
import schemdraw
import schemdraw.elements as elm

schemdraw.use("matplotlib")
schemdraw.config(lw=1.0, fontsize=6)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.fonttype"] = "path"
plt.rcParams["pdf.fonttype"] = 42

# Farben (Aderfarben nach IEC 60445 / typische Praxis)
BK = "#111111"
BR = "#8a4b1f"   # braun  (L)
BL = "#1f5fbf"   # blau   (N / 0 V)
GN = "#2a9a3a"   # gruen-gelb (PE) - gruen Grundfarbe
YE = "#f0d000"
RD = "#d12a2a"   # rot (+24 V / +5 V)
OR = "#e07b00"
GY = "#707070"
VI = "#7b3fa0"
WH = "#ffffff"
TCG = "#1c8a3a"  # Thermoleitung Typ K (gruen)

W, H = 420.0, 297.0


class Sheet:
    def __init__(self, no, total, title, subtitle=""):
        self.no, self.total, self.title, self.subtitle = no, total, title, subtitle
        self.d = schemdraw.Drawing(show=False)
        self.tx = []
        self.pa = []

    # ---------- Grundelemente ----------
    def ln(self, pts, c=BK, lw=1.0, ls="-"):
        for a, b in zip(pts[:-1], pts[1:]):
            if a == b:
                continue
            e = elm.Line().at(a).to(b).color(c).linewidth(lw)
            if ls != "-":
                e = e.linestyle(ls)
            self.d.add(e)

    def pe(self, pts, lw=1.8):
        self.ln(pts, GN, lw)
        self.ln(pts, YE, lw * 0.55, "--")

    def dot(self, x, y, c=BK, r=0.9):
        self.d.add(elm.Dot(radius=r).at((x, y)).color(c).fill(c))

    def rect(self, x1, y1, x2, y2, fill=WH, ls="-", lw=1.0, c=BK):
        self.pa.append(Rectangle((min(x1, x2), min(y1, y2)), abs(x2 - x1), abs(y2 - y1),
                                 fc=fill if fill else "none", ec=c, lw=lw * 0.9,
                                 ls="--" if ls != "-" else "-", zorder=1.5))

    def t(self, x, y, s, size=6.0, ha="center", va="center", c=BK, w="normal", rot=0, st="normal", bg=False):
        self.tx.append((x, y, s, dict(fontsize=size, ha=ha, va=va, color=c, fontweight=w, rotation=rot,
                                      fontstyle=st, linespacing=1.15,
                                      bbox=dict(fc="white", ec="none", pad=0.4) if bg else None)))

    def lab(self, x, y, name, sub="", ha="left", size=7.0, subsize=5.6, c=BK):
        self.t(x, y, name, size, ha, "center", c, "bold")
        if sub:
            self.t(x, y - 2.4, sub, subsize, ha, "top", c)

    def circ(self, x, y, r, fc=WH, ec=BK, lw=0.9):
        self.pa.append(Circle((x, y), r, fc=fc, ec=ec, lw=lw, zorder=4))

    def poly(self, pts, fc=WH, ec=BK, lw=0.8):
        self.pa.append(Polygon(pts, closed=True, fc=fc, ec=ec, lw=lw, zorder=4))

    # ---------- Symbole ----------
    def term(self, x, y, label=None, lx=0, ly=3, ha="center", size=5.6, c=BK):
        self.circ(x, y, 1.0)
        if label:
            self.t(x + lx, y + ly, label, size, ha, "center", c)

    def fuse(self, x, y, vert=True, c=BK):
        if vert:
            self.rect(x - 1.9, y - 4.5, x + 1.9, y + 4.5)
            self.ln([(x, y - 4.5), (x, y + 4.5)], c, 0.9)
            return (x, y + 4.5), (x, y - 4.5)
        self.rect(x - 4.5, y - 1.9, x + 4.5, y + 1.9)
        self.ln([(x - 4.5, y), (x + 4.5, y)], c, 0.9)
        return (x - 4.5, y), (x + 4.5, y)

    def contact(self, x, y, kind="NO", vert=True, push=False, estop=False, n1=None, n2=None, c=BK):
        """Kontakt, Mittelpunkt (x,y), Laenge 10 mm. Fluss: vertikal von oben nach unten /
        horizontal von links nach rechts. Gibt (Anfang, Ende) zurueck."""
        if vert:
            P = lambda a, b: (x + b, y - a)
        else:
            P = lambda a, b: (x + a, y + b)
        self.ln([P(-5, 0), P(-3, 0)], c)
        self.ln([P(5, 0), P(3.2, 0)], c)
        self.ln([P(3.2, 0), P(-3, -3.6)], c)
        if kind == "NC":
            self.ln([P(-3, -3.6), P(-3, 0)], c)
        if push:
            self.ln([P(0.4, -1.8), P(0.4, -6)], GY, 0.8, "--")
            self.ln([P(-1.6, -6), P(2.4, -6)], c, 0.9)
        if estop:
            ox, oy = P(0.4, -7.4)
            self.circ(ox, oy, 2.1, fc="#e03030", ec=BK)
        if n1:
            ax, ay = P(-5, 3)
            self.t(ax, ay, n1, 5.2, "left" if vert else "center", "center")
        if n2:
            ax, ay = P(5, 3)
            self.t(ax, ay, n2, 5.2, "left" if vert else "center", "center")
        return P(-5, 0), P(5, 0)

    def coil(self, x, y, name, a1="A1", a2="A2", w=10.0, h=14.0, sub=""):
        self.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        self.t(x, y + h / 2 - 2.2, a1, 5.2)
        self.t(x, y - h / 2 + 2.2, a2, 5.2)
        self.t(x, y + (0.0 if not sub else 0.6), name, 6.6, w="bold")
        if sub:
            self.t(x, y - 2.0, sub, 4.8)
        return (x, y + h / 2), (x, y - h / 2)

    def diode(self, x, y, c=BK, size=2.2):
        """Freilaufdiode senkrecht: Anode unten, Kathode oben (Strom nach oben)."""
        s = size
        self.ln([(x - s, y - s), (x + s, y - s), (x, y + s), (x - s, y - s)], c, 0.9)
        self.ln([(x - s, y + s), (x + s, y + s)], c, 1.1)
        return (x, y + s), (x, y - s)

    def lamp(self, x, y, r=4.0):
        self.circ(x, y, r, fc="none")
        k = r * 0.7071
        self.ln([(x - k, y - k), (x + k, y + k)], BK, 0.9)
        self.ln([(x - k, y + k), (x + k, y - k)], BK, 0.9)
        return (x, y + r), (x, y - r)

    def gnd(self, x, y, c=BK):
        self.ln([(x, y), (x, y - 2)], c)
        for i, wd in enumerate((4.0, 2.6, 1.2)):
            self.ln([(x - wd, y - 2 - i * 1.4), (x + wd, y - 2 - i * 1.4)], c, 1.0)

    def pegnd(self, x, y):
        """PE-Symbol (gruen-gelbe Leitung endet auf Schutzleiter-Bezugspunkt)"""
        self.ln([(x, y), (x, y - 2.5)], GN, 1.6)
        self.ln([(x, y), (x, y - 2.5)], YE, 0.9, "--")
        for i, wd in enumerate((4.0, 2.6, 1.2)):
            self.ln([(x - wd, y - 2.5 - i * 1.4), (x + wd, y - 2.5 - i * 1.4)], BK, 1.0)

    def dev(self, x1, y1, x2, y2, title, sub="", ports=(), dashed=False, fill=WH, tsize=7.0, ssize=5.6,
            ty=None, align="center", c=BK, lw=1.0):
        """Geraetekasten mit Anschluessen. ports: (name, seite 'L'/'R'/'T'/'B', Position, Label, [lx,ly])
        Position = y (L/R) bzw. x (T/B) absolut. Gibt dict name->(x,y) zurueck."""
        self.rect(x1, y1, x2, y2, fill=fill, ls="--" if dashed else "-", lw=lw, c=c)
        cx = (x1 + x2) / 2
        if title:
            self.t(cx if align == "center" else x1 + 1.5, (y2 - 3.0) if ty is None else ty, title, tsize,
                   "center" if align == "center" else "left", "center", c, "bold")
        if sub:
            self.t(cx if align == "center" else x1 + 1.5, ((y2 - 6.0) if ty is None else ty - 3.0), sub, ssize,
                   "center" if align == "center" else "left", "top")
        out = {}
        for p in ports:
            name, side, pos, label = p[:4]
            if side == "L":
                px, py = x1, pos
                lx, ly, ha = x1 + 1.4, pos, "left"
            elif side == "R":
                px, py = x2, pos
                lx, ly, ha = x2 - 1.4, pos, "right"
            elif side == "T":
                px, py = pos, y2
                lx, ly, ha = pos, y2 - 2.6, "center"
            else:
                px, py = pos, y1
                lx, ly, ha = pos, y1 + 2.6, "center"
            self.circ(px, py, 0.9)
            if label:
                self.t(lx, ly, label, 5.2, ha, "center")
            out[name] = (px, py)
        return out

    def flag(self, x, y, text, d="R", fc="#f4f4f4", size=5.4, c=BK, wid=None):
        """Querverweis-Fahne. Anschlusspunkt = (x,y); d='R': Fahne zeigt nach rechts (weg),
        d='L' nach links."""
        wd = wid if wid else 3.2 + 1.33 * len(text)
        h = 2.3
        tip = 2.2
        if d == "R":
            pts = [(x, y - h), (x + wd - tip, y - h), (x + wd, y), (x + wd - tip, y + h), (x, y + h)]
            self.poly(pts, fc)
            self.t(x + (wd - tip) / 2 + 0.3, y, text, size, c=c)
        else:
            pts = [(x, y - h), (x - wd + tip, y - h), (x - wd, y), (x - wd + tip, y + h), (x, y + h)]
            self.poly(pts, fc)
            self.t(x - (wd - tip) / 2 - 0.3, y, text, size, c=c)
        return wd

    # ---------- Ausgabe ----------
    def render(self, svg=None, png=None, pdf=None, dpi=150):
        fig = plt.figure(figsize=(W / 25.4, H / 25.4))
        fig.patch.set_facecolor("white")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        ax.set_aspect("auto")
        ax.axis("off")
        self.d.draw(show=False, canvas=ax)
        ax.set_xlim(0, W)
        ax.set_ylim(0, H)
        for p in self.pa:
            ax.add_patch(p)
        for (x, y, s, kw) in self.tx:
            ax.text(x, y, s, zorder=10, **kw)
        self._frame(ax)
        if svg:
            fig.savefig(svg, format="svg")
        if png:
            fig.savefig(png, format="png", dpi=dpi)
        if pdf is not None:
            pdf.savefig(fig)
        plt.close(fig)

    def _frame(self, ax):
        def L(x1, y1, x2, y2, lw=0.8):
            ax.plot([x1, x2], [y1, y2], color=BK, lw=lw, solid_capstyle="butt", zorder=9)
        ax.add_patch(Rectangle((5, 5), W - 10, H - 10, fc="none", ec=BK, lw=1.2, zorder=9))
        ax.add_patch(Rectangle((8, 8), W - 16, H - 16, fc="none", ec=BK, lw=0.6, zorder=9))
        # Titelblock unten
        y0, y1 = 8, 25
        L(8, y1, W - 8, y1, 1.0)
        for xx in (100, 205, 245, 285):
            L(xx, y0, xx, y1, 0.8)
        ax.text(11, 20.5, "NLM-10 Nachlötmaschine", fontsize=11, fontweight="bold", va="center", zorder=10)
        ax.text(11, 13.2, "Elektrisches Steuerungskonzept – Schaltplan", fontsize=7, va="center", zorder=10)
        ax.text(103, 20.5, "Blatt", fontsize=5.5, va="center", color=GY, zorder=10)
        ax.text(103, 14.0, self.title, fontsize=8.2, fontweight="bold", va="center", zorder=10)
        ax.text(208, 20.5, "Blatt-Nr.", fontsize=5.5, va="center", color=GY, zorder=10)
        ax.text(208, 14.0, "%d/%d" % (self.no, self.total), fontsize=10, fontweight="bold", va="center", zorder=10)
        ax.text(248, 20.5, "Datum", fontsize=5.5, va="center", color=GY, zorder=10)
        ax.text(248, 14.0, "2026-11-30", fontsize=8, va="center", zorder=10)
        ax.text(288, 20.5, "Status", fontsize=5.5, va="center", color=GY, zorder=10)
        ax.text(288, 14.0, "Entwurf – vor Inbetriebnahme durch\nElektrofachkraft prüfen", fontsize=6.6,
                fontweight="bold", color="#b01010", va="center", linespacing=1.2, zorder=10)
