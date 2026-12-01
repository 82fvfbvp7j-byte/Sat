#!/usr/bin/env python3
"""
NLM-10 Lite - Kollisions- und Abstandspruefung (gleiche Methode wie NLM-10 Rev B).

Durchdringungen > 0.5 mm^3 in allen Stellungen; Abstaende < 2 mm zwischen relativ bewegten Baugruppen.
Ergebnis: lite/cad/kollisionspruefung.md
"""
import itertools
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "cad", "src")))
from nlm10l import machine as M  # noqa
from nlm10l import params as P  # noqa

ALLOW = {frozenset(x) for x in [
    ("L-505", "L-501"), ("L-505", "L-506"), ("L-505", "K-F34"), ("L-506", "L-501"),    # Dochte/Speicher im Tank
    ("K-L01", "S-BAND"), ("K-L01", "K-L22"), ("S-BAND", "K-L22"),                       # Verzinnung, TC auf Mantel
    ("K-L01", "K-L14"), ("K-L01", "K-L18"), ("K-L01", "L-402"), ("K-L18", "K-L22"),     # Patrone in Haltern/Schelle
    ("K-F42", "K-F43"),
    ("K-F04", "K-F05"), ("K-F04", "K-F06"), ("K-F04", "K-N02"), ("K-F05", "K-N02"), ("K-F06", "K-N02"),
    ("K-N02", "K-L04"),
    ("K-F12", "K-F11"), ("K-F12", "L-105"), ("K-F11", "L-105"), ("K-F14", "K-F12"), ("K-F14", "K-F13"),
    ("K-F14", "L-201"), ("K-F13", "L-106"),
    ("K-F30", "L-303"), ("K-L21", "L-301"), ("K-L15", "L-301"), ("K-L15", "K-L15w"), ("K-L15", "L-401"),
    ("K-H08", "K-L01"), ("K-H08", "S-BAND"), ("K-H08", "L-103"),                         # Reinigung in Messingwolle
    ("K-F34", "L-104"),
    ("K-F26", "L-302"), ("K-F26", "L-304"), ("K-F26", "K-F26h"), ("K-F26h", "L-303"), ("K-F26h", "L-503"),
    ("K-L17", "K-F02"),                                                                   # Fuss im Nutenstein
    ("K-L16", "L-101"), ("K-L16", "L-102"), ("K-L16", "K-H16"), ("K-H16", "S-RIB"),       # Klemmung
    ("S-CELL", "S-RIB"), ("K-L19", "K-L16"), ("S-BAND", "S-RIB"),
]}
CONTACT_OK = ALLOW | {frozenset(x) for x in [
    ("K-F04", "K-F01"), ("K-F30", "K-L21"), ("K-F43", "L-301"), ("K-L15w", "L-301"), ("K-L15w", "L-401"),
    ("L-505", "S-RIB"), ("L-505", "S-CELL"), ("S-BAND", "S-CELL"), ("K-L01", "S-RIB"), ("K-L01", "S-CELL"),
    ("L-401", "L-402"), ("L-402", "K-L14"), ("K-F41", "L-401"), ("L-501", "L-503"), ("L-505", "K-L19"),
    ("L-505", "L-101"), ("L-101", "K-L01"), ("K-L19", "K-L01"), ("L-101", "S-BAND"), ("K-L19", "S-BAND"),
    ("L-503", "L-506"),
    ("K-F26", "L-303"), ("K-F26", "L-503"),        # auf der Servowelle montiert (dreht nur um die Welle)
]}
MOVING = ("gantry", "he_", "float_", "lever_")


def bb(s):
    b = s.BoundingBox()
    return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)


def gap(a, b):
    return max(a[0] - b[3], b[0] - a[3], a[1] - b[4], b[1] - a[4], a[2] - b[5], b[2] - a[5], 0)


def same_rigid(ga, gb):
    fixed = ("gantry", "he_solder", "he_flux")
    return ga == gb or (ga in fixed and gb in fixed)


def check(R, label):
    shapes = [(i, i.pdef.shape().moved(i.loc)) for i in R.insts if i.group != "chain"]
    shapes = [(i, s, bb(s)) for i, s in shapes]
    hits, clear = [], []
    for (a, sa, ba), (b, sb, bbb) in itertools.combinations(shapes, 2):
        g = gap(ba, bbb)
        if g > 2.0:
            continue
        pair = frozenset([a.pdef.pn, b.pdef.pn])
        moving = (a.group.startswith(MOVING) or b.group.startswith(MOVING)) and not same_rigid(a.group, b.group)
        if not moving and g > 0.01:
            continue
        inter = False
        if g <= 0.01 and pair not in ALLOW:
            try:
                v = sa.intersect(sb).Volume()
            except Exception:
                v = -1
            if v > 0.5 or v < 0:
                hits.append((label, a.pdef.pn, a.pdef.name, a.group, b.pdef.pn, b.pdef.name, b.group, round(v, 1)))
                inter = True
        if moving and not inter and pair not in CONTACT_OK:
            try:
                d = sa.distance(sb)
            except Exception:
                continue
            if d < 2.0:
                clear.append((label, a.pdef.pn, a.pdef.name, a.group, b.pdef.pn, b.pdef.name, b.group, round(d, 2)))
    return hits, clear


def lowest(R, label):
    res = {}
    for inst in R.insts:
        if inst.group.startswith("float_"):
            z = inst.pdef.shape().moved(inst.loc).BoundingBox().zmin - P.Z_BED
            if inst.group not in res or z < res[inst.group][1]:
                res[inst.group] = (inst.pdef.pn, z)
    return [(label, g, pn, round(z, 2)) for g, (pn, z) in sorted(res.items())]


def main():
    t = time.time()
    xm = P.XG_PARK + 520.0
    poses = [
        ("Arbeitsstellung Stringmitte", xm, {"flux": 0, "solder": 0}, 0.0),
        ("Beide angehoben, Pendel +1.5 Grad", xm, {"flux": 1, "solder": 1}, 1.5),
        ("Patrone angehoben, Pendel -1.5 Grad", xm, {"flux": 0, "solder": 1}, -1.5),
        ("Beide angehoben", xm, {"flux": 1, "solder": 1}, 0.0),
        ("Fluss setzt auf (Stringanfang)", P.X_S0 + P.MARGIN_IN - P.X_FL_REL, {"flux": 0, "solder": 1}, 0.0),
        ("Patrone setzt auf (Stringanfang)", P.X_S0 + P.MARGIN_IN - P.X_HT_REL, {"flux": 0, "solder": 0}, 0.0),
        ("Fluss halb angehoben ueber Klemmleiste", P.CLAMP_X0 - P.X_FL_REL, {"flux": 0.5, "solder": 1}, 0.0),
        ("Fluss oben / Patrone unten (Stringende)", P.X_S0 + P.STRING_L - 40 - P.X_HT_REL, {"flux": 1, "solder": 0}, 0.0),
        ("Angehoben ueber Klemmleiste, Pendel +1.5", P.CLAMP_X0 + 5 - P.X_HT_REL, {"flux": 1, "solder": 1}, 1.5),
        ("Angehoben Prozessende", P.XG_END, {"flux": 1, "solder": 1}, 0.0),
        ("Parkstellung", P.XG_PARK, {"flux": P.PARK_LIFT_FLUX, "solder": P.PARK_LIFT_SOLDER}, 0.0),
        ("Referenzpunkt (angehoben)", P.XG_HOME + 3.0, {"flux": 1, "solder": 1}, 0.0),
    ]
    all_h, all_c, low = [], [], []
    for label, xg, lift, tilt in poses:
        R = M.build(xg, lift, chain=False, tilt=tilt)
        h, c = check(R, label)
        all_h += h
        all_c += c
        low += lowest(R, label)
        print(f"{label}: {len(h)} Durchdringungen, {len(c)} Abstaende <2 mm  ({time.time() - t:.0f}s)", flush=True)
        for x in h:
            print("   HIT", x[1:], flush=True)
    out = os.path.join(HERE, "..", "kollisionspruefung.md")
    with open(out, "w") as f:
        f.write("# NLM-10 Lite – Kollisions- und Abstandspruefung (automatisch)\n\n")
        f.write(f"Erzeugt mit `lite/cad/src/check_collisions_lite.py`: {len(poses)} Stellungen. Gemeldet werden "
                "Durchdringungen > 0,5 mm³ und Abstaende < 2 mm zwischen relativ zueinander bewegten Baugruppen "
                "(bestimmungsgemaesse Kontakte ausgenommen). Kleinschrauben sind nicht modelliert.\n\n## Durchdringungen\n\n")
        if not all_h:
            f.write("Keine.\n\n")
        else:
            f.write("| Stellung | Teil A | Gruppe | Teil B | Gruppe | mm³ |\n|---|---|---|---|---|---|\n")
            for h in all_h:
                f.write(f"| {h[0]} | {h[1]} {h[2]} | {h[3]} | {h[4]} {h[5]} | {h[6]} | {h[7]} |\n")
        f.write("\n## Abstaende < 2 mm (relativ bewegte Teile)\n\n")
        if not all_c:
            f.write("Keine.\n\n")
        else:
            f.write("| Stellung | Teil A | Gruppe | Teil B | Gruppe | Abstand mm |\n|---|---|---|---|---|---|\n")
            for c in all_c:
                f.write(f"| {c[0]} | {c[1]} {c[2]} | {c[3]} | {c[4]} {c[5]} | {c[6]} | {c[7]} |\n")
        f.write("\n## Tiefster Punkt der schwimmenden Module ueber Bettoberflaeche\n\n"
                "| Stellung | Modul | Teil | Abstand mm |\n|---|---|---|---|\n")
        for l in low:
            f.write(f"| {l[0]} | {l[1]} | {l[2]} | {l[3]} |\n")
        f.write(f"\nOberkante Vorderseitenribbon = Bett + {P.Z_CONTACT - P.Z_BED:.2f} mm.\n\n")
        f.write("## Loetbaender auf der Heizpatrone (Mitte, gemessen von der Patronenmitte)\n\n"
                f"Bandbreite {P.BAND_W:.0f} mm. Kalt anzeichnen; warm (370 °C) liegen sie auf der Busbarteilung.\n\n"
                "| Band | Y kalt mm | Y warm mm |\n|---|---|---|\n")
        for i, (yc, yh) in enumerate(zip(P.band_positions_cold(), P.bb_positions()), start=1):
            f.write(f"| {i} | {yc:.2f} | {yh:.2f} |\n")
    print("->", out)


if __name__ == "__main__":
    main()
