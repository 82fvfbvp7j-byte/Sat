#!/usr/bin/env python3
"""
NLM-10 - Kollisions- und Abstandspruefung (Rev B, erweitert nach DR2 R2-45).

1. Durchdringungen > 0.5 mm^3 zwischen allen Bauteilen in 9 Stellungen (inkl. gemischter Hubzustaende und
   Pendelschraeglage +/-1 Grad).
2. Mindestabstaende < 2 mm zwischen bewegten Baugruppen (Portal, Hubeinheiten, schwimmende Module) und allen
   anderen Baugruppen.
Gewollte Kontakte/Ueberdeckungen (Presssitze, Schrauben im Gewinde, Rolle auf Schiene ...) stehen in ALLOW.
Ergebnis: cad/kollisionspruefung.md
"""
import itertools
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from nlm10 import machine as M  # noqa
from nlm10 import params as P  # noqa

ALLOW = {frozenset(x) for x in [
    ("NLM-503", "NLM-501"), ("NLM-503", "NLM-504"), ("NLM-503", "K-F34"),          # Dochte
    ("K-H01", "NLM-401"), ("K-H02", "NLM-401"),                                    # Patrone/TC in Bohrung
    ("K-F25", "NLM-405"), ("K-F25", "NLM-303"),                                    # Pendelstift
    ("K-F21", "K-F23"), ("K-F21", "NLM-303"), ("K-F21", "NLM-305"),               # Feder (Modell starr)
    ("K-F23", "NLM-305"),
    ("K-F42", "K-F43"),                                                            # Wagen auf Schiene
    ("K-F04", "K-F05"), ("K-F04", "K-F06"), ("K-F04", "K-N02"), ("K-F05", "K-N02"), ("K-F06", "K-N02"),
    ("K-N02", "K-N02n"), ("K-N02", "NLM-201"), ("K-F04", "K-N02n"),
    ("K-F12", "K-F11"), ("K-F12", "NLM-106"), ("K-F14", "K-F12"), ("K-F14", "K-F13"),
    ("K-F14", "NLM-202"), ("K-F14", "NLM-208"),
    ("K-F30", "NLM-307"), ("K-F31", "NLM-703"), ("K-F31", "K-H10"),
    ("K-H08", "NLM-401"), ("K-H08", "NLM-408"), ("K-H08", "NLM-409"),           # Reinigung in Messingwolle
    ("NLM-408", "NLM-401"), ("NLM-409", "NLM-401"),                                # Schellen auf Walze
    ("K-F26", "NLM-306"), ("K-F18", "NLM-103"), ("K-F26", "NLM-307"),
    ("K-H11", "S-RIB"),                                                            # Silikonstreifen drueckt Ueberstaende
    ("K-E09", "K-E09s"), ("K-E09", "K-E13"), ("K-E09s", "K-E13"), ("K-E11g", "K-E13"), ("K-E11r", "K-E13"),
    ("K-E11k", "K-E13"), ("K-E11w", "K-E13"), ("K-E06", "K-E13"), ("K-E05", "K-E13"),
]}
# Kontaktpaare, die beim Abstandstest nicht gemeldet werden (bestimmungsgemaesse Anlage/Montage)
CONTACT_OK = ALLOW | {frozenset(x) for x in [
    ("K-F04", "K-F01"),                    # Rolle auf Schiene
    ("K-F30", "NLM-303"),                  # Hebel-Lager an Hubnase (gehobene Stellung)
    ("NLM-503", "S-RIB"), ("NLM-401", "S-RIB"), ("NLM-503", "S-CELL"), ("NLM-401", "S-CELL"),
    ("K-F43", "NLM-303"), ("K-F42", "NLM-301"),          # Wagen-Adapter / Schiene-Grundplatte verschraubt
    ("NLM-303", "NLM-309"),                # Tiefenanschlag (Schraube auf Klotz)
    ("NLM-303", "K-F43"),
    ("NLM-104", "NLM-401"), ("K-H10", "NLM-401"), ("NLM-104", "NLM-503"), ("K-H10", "NLM-503"),  # Werkzeug auf String
]}
MOVING = ("gantry", "gantry_f", "he_", "float_", "lever_")


def bb(s):
    b = s.BoundingBox()
    return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)


def gap(a, b):
    return max(a[0] - b[3], b[0] - a[3], a[1] - b[4], b[1] - a[4], a[2] - b[5], b[2] - a[5], 0)


def is_moving(g):
    return g.startswith(MOVING)


def same_rigid(ga, gb):
    """Teile, die relativ zueinander fest sind (gleiche Gruppe bzw. Portal + feste Teile der Hubeinheiten)."""
    fixed_gantry = ("gantry", "gantry_f", "he_solder", "he_flux")
    if ga == gb:
        return True
    return ga in fixed_gantry and gb in fixed_gantry


def check(R, label):
    shapes = []
    for inst in R.insts:
        if inst.group in ("chain", "elec"):
            continue
        s = inst.pdef.shape().moved(inst.loc)
        shapes.append((inst, s, bb(s)))
    hits, clear = [], []
    for (a, sa, ba), (b, sb, bbb) in itertools.combinations(shapes, 2):
        g = gap(ba, bbb)
        if g > 2.0:
            continue
        pair = frozenset([a.pdef.pn, b.pdef.pn])
        moving = (is_moving(a.group) or is_moving(b.group)) and not same_rigid(a.group, b.group)
        if not moving and g > 0.01:
            continue
        if a.pdef.pn == b.pdef.pn and a.pdef.pn in ("K-F01", "K-F02"):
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
        ("Walze angehoben, Pendel +1 Grad", xm, {"flux": 0, "solder": 1}, 1.0),
        ("Walze angehoben, Pendel -1 Grad", xm, {"flux": 0, "solder": 1}, -1.0),
        ("Beide angehoben", xm, {"flux": 1, "solder": 1}, 0.0),
        ("Fluss unten / Walze oben (Stringanfang)", P.X_S0 + 5 - P.X_HE_FLUX, {"flux": 0, "solder": 1}, 0.0),
        ("Fluss oben / Walze unten (Stringende)", P.X_S0 + P.STRING_L - 40 - P.X_HE_SOLDER, {"flux": 1, "solder": 0}, 0.0),
        ("Angehoben ueber Klemmleiste, Pendel +1", P.X_S0 - 10 - P.X_HE_SOLDER, {"flux": 1, "solder": 1}, 1.0),
        ("Angehoben Prozessende", P.XG_END, {"flux": 1, "solder": 1}, 0.0),
        ("Parkstellung", P.XG_PARK, {"flux": P.PARK_LIFT_FLUX, "solder": P.PARK_LIFT_SOLDER}, 0.0),
    ]
    all_h, all_c, low = [], [], []
    for label, xg, lift, tilt in poses:
        R = M.build(xg, lift, options=False, chain=False, tilt=tilt)
        h, c = check(R, label)
        all_h += h
        all_c += c
        low += lowest(R, label)
        print(f"{label}: {len(h)} Durchdringungen, {len(c)} Abstaende <2 mm  ({time.time() - t:.0f}s)", flush=True)
    out = os.path.join(os.path.dirname(__file__), "..", "kollisionspruefung.md")
    with open(out, "w") as f:
        f.write("# NLM-10 – Kollisions- und Abstandspruefung (automatisch, Rev B)\n\n")
        f.write("Erzeugt mit `cad/src/check_collisions.py`: 9 Stellungen (Arbeit, Pendel ±1°, angehoben, gemischte "
                "Hubzustaende, ueber Klemmleiste, Prozessende, Park). Gemeldet werden Durchdringungen > 0,5 mm³ und "
                "Abstaende < 2 mm zwischen relativ zueinander bewegten Baugruppen (bestimmungsgemaesse Kontakte "
                "ausgenommen, Listen `ALLOW`/`CONTACT_OK`). Laufrollen-Schrauben sind modelliert, uebrige "
                "Normschrauben nicht.\n\n")
        f.write("## Durchdringungen\n\n")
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
        f.write(f"\nOberkante Vorderseitenribbon = Bett + {P.Z_CONTACT - P.Z_BED:.2f} mm. Seitenanschlag = Bett + "
                f"{P.FENCE_H} mm. Klemmleiste Oberkante = Bett + 11 mm.\n\n")
        f.write("## Stegpositionen Loetwalze (kalt = Fertigungsmass)\n\n| Steg | Y kalt mm | Y warm (370 °C) mm |\n|---|---|---|\n")
        for i, (yc, yh) in enumerate(zip(P.land_positions_cold(), P.bb_positions()), start=1):
            f.write(f"| {i} | {yc:.2f} | {yh:.2f} |\n")
    print("->", out)


if __name__ == "__main__":
    main()
