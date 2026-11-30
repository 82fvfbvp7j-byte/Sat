#!/usr/bin/env python3
"""
NLM-10 - Kollisionspruefung (Durchdringungen zwischen Bauteilen) fuer mehrere Stellungen.

Methode: Bounding-Box-Vorfilter, dann exakte Boolesche Schnittmenge (OCC). Gemeldet werden Durchdringungen
> 0.5 mm^3. Gewollte Ueberdeckungen (Presssitze, Schrauben im Gewinde, Lager auf Welle) stehen in ALLOW.
Ergebnis: cad/kollisionspruefung.md
"""
import itertools
import os
import sys
import time

import cadquery as cq

sys.path.insert(0, os.path.dirname(__file__))
from nlm10 import machine as M  # noqa
from nlm10 import params as P  # noqa

# gewollte Ueberdeckungen (Teilenummer-Paare, ungeordnet)
ALLOW = {
    frozenset(["NLM-503", "NLM-501"]),      # Filzdocht im Schacht (Presssitz 5.0 in 4.8)
    frozenset(["NLM-503", "NLM-504"]),      # Docht steckt in der Watte
    frozenset(["NLM-503", "K-F34"]),        # Docht im Schwamm (Parkstellung)
    frozenset(["K-H01", "NLM-401"]),        # Heizpatrone in Bohrung (Leitungen modellhaft)
    frozenset(["K-H01", "NLM-404"]),        # Anschlussleitungen durch Ausschnitt (Modell vereinfacht)
    frozenset(["K-H02", "NLM-401"]),
    frozenset(["K-F21", "K-F23"]),          # Federoese im Augenbolzen
    frozenset(["K-F21", "NLM-303"]),        # Federhaken in Oese am Schlitten
    frozenset(["K-F25", "NLM-405"]),        # Pendelbolzen im Pendelbock
    frozenset(["K-F25", "NLM-303"]),
    frozenset(["K-F36", "NLM-603"]),        # Schraube M5 im Gewinde der Wippe
    frozenset(["K-F36", "K-F24"]),          # Schraube durch Lager-Innenring
    frozenset(["K-F22", "NLM-605"]),        # Druckfeder in Federsitz
    frozenset(["K-F22", "NLM-603"]),
    frozenset(["K-F31", "NLM-703"]),        # Magnet in Senkung
    frozenset(["NLM-407", "NLM-401"]),      # Stift im Gewinde
    frozenset(["K-F16a", "NLM-303"]), frozenset(["K-F16a", "NLM-304"]),
    frozenset(["K-F16a", "K-F17"]),
    frozenset(["K-F17", "NLM-302"]),
    frozenset(["K-F04", "K-F05"]), frozenset(["K-F04", "K-F06"]),
    frozenset(["K-H08", "NLM-401"]),        # Walze liegt in Messingwolle (Park)
    frozenset(["K-F12", "K-F11"]),
    frozenset(["K-F12", "NLM-106"]),
    frozenset(["K-F14", "K-F12"]), frozenset(["K-F14", "K-F13"]), frozenset(["K-F14", "NLM-202"]),
    frozenset(["K-F23", "NLM-305"]),
    frozenset(["K-F21", "NLM-305"]),        # Modellartefakt: Feder wird beim Anheben kuerzer, im Modell starr verschoben
    frozenset(["K-F16b", "NLM-602"]), frozenset(["K-F16b", "NLM-603"]), frozenset(["K-F16b", "NLM-606"]),
    frozenset(["K-F16b", "NLM-607"]), frozenset(["K-F16b", "NLM-608"]),
    frozenset(["K-F30", "NLM-307"]),
    frozenset(["K-F31", "K-H10"]),          # Magnet liegt auf PTFE (Flaechenkontakt)
    frozenset(["K-H01", "NLM-403"]), frozenset(["K-F26", "NLM-306"]),
    frozenset(["K-E09", "K-E09s"]), frozenset(["K-E09", "K-E13"]), frozenset(["K-E09s", "K-E13"]),
    frozenset(["K-E11g", "K-E13"]), frozenset(["K-E11r", "K-E13"]), frozenset(["K-E11k", "K-E13"]),
    frozenset(["K-E11w", "K-E13"]), frozenset(["K-E06", "K-E13"]), frozenset(["K-E05", "K-E13"]),
    frozenset(["K-F18", "NLM-103"]),
}


def bb_of(s):
    b = s.BoundingBox()
    return (b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax)


def overlap(a, b, tol=0.01):
    return not (a[3] <= b[0] + tol or b[3] <= a[0] + tol or a[4] <= b[1] + tol or b[4] <= a[1] + tol or
                a[5] <= b[2] + tol or b[5] <= a[2] + tol)


def check(R, label, focus=None):
    shapes = []
    for i, inst in enumerate(R.insts):
        if inst.pdef.pn.startswith("S-") or inst.group == "chain":
            continue
        s = inst.pdef.shape().moved(inst.loc)
        shapes.append((i, inst, s, bb_of(s)))
    hits = []
    for (i, a, sa, ba), (j, b, sb, bbb) in itertools.combinations(shapes, 2):
        if not overlap(ba, bbb):
            continue
        if frozenset([a.pdef.pn, b.pdef.pn]) in ALLOW:
            continue
        if a.pdef.pn == b.pdef.pn and a.pdef.pn in ("K-F01", "K-F02"):
            continue
        if focus and not (a.group in focus or b.group in focus):
            continue
        try:
            c = sa.intersect(sb)
            v = c.Volume()
        except Exception:
            v = -1
        if v > 0.5 or v < 0:
            hits.append((label, a.pdef.pn, a.pdef.name, a.group, b.pdef.pn, b.pdef.name, b.group, round(v, 1)))
    return hits


def string_clearance(R, label):
    """Abstand Unterkante Werkzeuge zum Bett ausserhalb des Strings / Kontakt auf dem String."""
    out = []
    for inst in R.insts:
        if inst.group.startswith("float_"):
            s = inst.pdef.shape().moved(inst.loc)
            out.append((inst.group, inst.pdef.pn, round(s.BoundingBox().zmin - P.Z_BED, 2)))
    res = {}
    for g, pn, dz in out:
        if g not in res or dz < res[g][1]:
            res[g] = (pn, dz)
    return [(label, g, pn, dz) for g, (pn, dz) in sorted(res.items())]


def main():
    t = time.time()
    poses = [
        ("Arbeitsstellung Stringmitte", P.XG_PARK + 520.0, {"flux": 0, "solder": 0, "hd": 0}),
        ("Angehoben Stringmitte", P.XG_PARK + 520.0, {"flux": 1, "solder": 1, "hd": 1}),
        ("Angehoben ueber Klemmleiste", P.X_S0 - 18 - P.X_HE_SOLDER, {"flux": 1, "solder": 1, "hd": 1}),
        ("Angehoben Prozessende", P.XG_END, {"flux": 1, "solder": 1, "hd": 1}),
        ("Parkstellung", P.XG_PARK, {"flux": 0.3, "solder": 0.5, "hd": 1}),
    ]
    all_hits, clear = [], []
    for label, xg, lift in poses:
        R = M.build(xg, lift, options=False, chain=False)
        focus = None if label.startswith("Arbeits") else {"gantry", "gantry_f", "he_solder", "he_flux", "he_hd",
                                                            "float_solder", "float_flux", "float_hd",
                                                            "lever_solder", "lever_flux", "lever_hd"}
        h = check(R, label, focus)
        all_hits += h
        clear += string_clearance(R, label)
        print(label, len(h), "Treffer", f"{time.time() - t:.0f}s", flush=True)
    out = os.path.join(os.path.dirname(__file__), "..", "kollisionspruefung.md")
    with open(out, "w") as f:
        f.write("# NLM-10 - Kollisionspruefung (automatisch)\n\n")
        f.write("Erzeugt mit `cad/src/check_collisions.py`. Gemeldet: Durchdringungen > 0.5 mm3 zwischen Bauteilen "
                "(gewollte Presssitze/Gewinde ausgenommen, Liste `ALLOW` im Skript).\n\n")
        f.write("## Durchdringungen\n\n")
        if not all_hits:
            f.write("Keine.\n\n")
        else:
            f.write("| Stellung | Teil A | Gruppe A | Teil B | Gruppe B | Volumen mm3 |\n|---|---|---|---|---|---|\n")
            for h in all_hits:
                f.write(f"| {h[0]} | {h[1]} {h[2]} | {h[3]} | {h[4]} {h[5]} | {h[6]} | {h[7]} |\n")
        f.write("\n## Tiefster Punkt der schwimmenden Module ueber Bettoberflaeche\n\n"
                "| Stellung | Modul | tiefstes Teil | Abstand zur Bettoberflaeche mm |\n|---|---|---|---|\n")
        for c in clear:
            f.write(f"| {c[0]} | {c[1]} | {c[2]} | {c[3]} |\n")
        f.write(f"\nString: Oberkante Vorderseitenribbon = Bett + {P.Z_CONTACT - P.Z_BED:.2f} mm; "
                f"Klemmleiste Oberkante = Bett + 12.0 mm.\n")
    print("->", out)


if __name__ == "__main__":
    main()
