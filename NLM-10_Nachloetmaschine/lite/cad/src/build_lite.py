#!/usr/bin/env python3
"""
NLM-10 Lite - Exporte erzeugen (STEP Gesamtbaugruppe + Einzelteile, STL, Render-Meshes).

  /home/user/venvs/cad/bin/python build_lite.py --all
Nutzt die Normteil-Bibliothek des Hauptmodells (../../../cad/src/nlm10).
"""
import argparse
import json
import os
import re
import sys
import time

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "cad", "src")))
from nlm10l import machine as M  # noqa: E402
from nlm10l import params as P  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, ".."))
OUT_STEP = os.path.join(ROOT, "step")
OUT_STL = os.path.join(ROOT, "stl")
OUT_MESH = os.path.join(ROOT, "..", "renders", "meshes")

COLORS = {
    "alu": (0.80, 0.81, 0.83), "alu_profile": (0.75, 0.76, 0.78), "alu_dark": (0.25, 0.25, 0.27),
    "alu_bed": (0.82, 0.83, 0.85), "alu_cast": (0.70, 0.70, 0.70), "pom_black": (0.08, 0.08, 0.08),
    "steel": (0.62, 0.63, 0.65), "steel_dark": (0.30, 0.30, 0.32), "stainless": (0.72, 0.72, 0.74),
    "brass_wool": (0.78, 0.62, 0.30), "black": (0.05, 0.05, 0.05), "black_rubber": (0.06, 0.06, 0.06),
    "black_plastic": (0.07, 0.07, 0.07), "pc_print": (0.15, 0.35, 0.65), "petg_blue": (0.35, 0.65, 0.85),
    "felt": (0.92, 0.90, 0.85), "white_fiber": (0.95, 0.95, 0.95), "ptfe": (0.62, 0.48, 0.30),
    "cell": (0.05, 0.08, 0.20), "ribbon": (0.85, 0.85, 0.87), "sponge": (0.90, 0.80, 0.40),
    "silicone_red": (0.70, 0.15, 0.10), "solder": (0.86, 0.87, 0.88),
}
GROUP_PARENT = {"gantry": None, "he_solder": "gantry", "he_flux": "gantry", "float_solder": "gantry",
                "float_flux": "gantry", "lever_solder": "gantry", "lever_flux": "gantry"}


def safe(s):
    return re.sub(r"[^A-Za-z0-9_\-]+", "_", s).strip("_")


def export_step(R):
    os.makedirs(os.path.join(OUT_STEP, "teile"), exist_ok=True)
    top = cq.Assembly(name="NLM-10_Lite")
    groups = {}
    for i, inst in enumerate(R.insts):
        g = inst.group
        if g not in groups:
            groups[g] = cq.Assembly(name=g)
        groups[g].add(inst.pdef.shape(), name=f"{inst.pdef.pn}_{i:03d}", loc=inst.loc,
                      color=cq.Color(*COLORS.get(inst.pdef.rmat, (0.7, 0.7, 0.7))))
    for g, a in groups.items():
        top.add(a, name=g)
    path = os.path.join(OUT_STEP, "NLM-10L_Gesamtbaugruppe.step")
    top.save(path)
    print("STEP", path)
    for pn, pd in sorted(R.parts.items()):
        if pd.kind == "kauf" or pn.startswith("S-"):
            continue
        cq.exporters.export(pd.shape(), os.path.join(OUT_STEP, "teile", f"{pn}_{safe(pd.name)}.step"))


def export_stl(R):
    os.makedirs(os.path.join(OUT_STL, "handfertigung"), exist_ok=True)
    for pn, pd in sorted(R.parts.items()):
        if pd.kind == "kauf" or pn.startswith("S-"):
            continue
        sub = "" if pd.kind == "druck" else "handfertigung"
        s = pd.shape()
        bb = s.BoundingBox()
        s = s.translate(cq.Vector(-bb.center.x, -bb.center.y, -bb.zmin))
        cq.exporters.export(s, os.path.join(OUT_STL, sub, f"{pn}_{safe(pd.name)}.stl"), tolerance=0.02,
                            angularTolerance=0.1)
    print("STL ->", OUT_STL)


def export_meshes(R, tag, explode=None):
    out = os.path.join(OUT_MESH, tag)
    os.makedirs(out, exist_ok=True)
    buckets = {}
    for inst in R.insts:
        if explode == "module" and inst.group not in ("he_solder", "float_solder", "lever_solder"):
            continue
        s = inst.pdef.shape().moved(inst.loc)
        if explode == "machine":
            g = inst.group
            lift = 380.0 if (g.startswith(("gantry", "he_", "float_", "lever_"))) else 0.0
            ex = inst.explode
            s = s.translate(cq.Vector(ex[0], ex[1], ex[2] + lift))
        elif explode == "module":
            ex = inst.explode
            s = s.translate(cq.Vector(ex[0] * 0.8, ex[1] * 0.8, ex[2] * 0.8 + 200.0))
        buckets.setdefault((inst.group, inst.pdef.rmat), []).append(s)
    objs = []
    for (g, m), shapes in buckets.items():
        comp = cq.Compound.makeCompound(shapes)
        fn = f"{g}__{m}.stl"
        bb = comp.BoundingBox()
        tol = 0.03 if max(bb.xlen, bb.ylen, bb.zlen) < 400 else 0.08
        cq.exporters.export(comp, os.path.join(out, fn), tolerance=tol, angularTolerance=0.15)
        objs.append({"file": fn, "group": g, "material": m, "parent": GROUP_PARENT.get(g)})
    return objs


def main():
    ap = argparse.ArgumentParser()
    for k in ("step", "stl", "meshes", "all"):
        ap.add_argument("--" + k, action="store_true")
    a = ap.parse_args()
    t = time.time()
    xg_ref = P.XG_PARK + 520.0
    work = {"flux": 0.0, "solder": 0.0}
    if a.step or a.all:
        export_step(M.build(xg_ref, work))
    if a.stl or a.all:
        export_stl(M.build(xg_ref, work))
    if a.meshes or a.all:
        sets = {"work": export_meshes(M.build(xg_ref, work, chain=True), "work")}
        Rp = M.build(P.XG_PARK, {"flux": P.PARK_LIFT_FLUX, "solder": P.PARK_LIFT_SOLDER}, chain=True)
        sets["park"] = export_meshes(Rp, "park")
        Rx = M.build(xg_ref, work, chain=False)
        sets["explode"] = export_meshes(Rx, "explode", explode="machine")
        sets["explode_solder"] = export_meshes(Rx, "explode_solder", explode="module")
        man = {"units": "mm", "params": {"XG_PARK": P.XG_PARK, "X_S0": P.X_S0, "STRING_L": P.STRING_L,
                                         "XG_REF": xg_ref, "Z_TABLE": P.Z_TABLE, "X_HT_REL": P.X_HT_REL,
                                         "X_FL_REL": P.X_FL_REL, "Z_HT": P.Z_HT},
               "colors": COLORS, "sets": sets}
        with open(os.path.join(OUT_MESH, "manifest.json"), "w") as f:
            json.dump(man, f, indent=1)
        print("Meshes ->", OUT_MESH)
    print(f"fertig in {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
