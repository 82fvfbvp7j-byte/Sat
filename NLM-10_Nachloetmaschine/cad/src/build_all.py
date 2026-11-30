#!/usr/bin/env python3
"""
NLM-10 - Exporte erzeugen.

  python build_all.py --step      STEP Gesamtbaugruppe (farbig, strukturiert) + STEP je Eigenfertigungsteil
  python build_all.py --stl       STL aller 3D-Druckteile (+ Einzelteil-STL aller Eigenfertigungsteile)
  python build_all.py --meshes    Render-Meshes (je Gruppe/Material) + manifest.json fuer Blender
  python build_all.py --all

Voraussetzung: Python-Umgebung mit cadquery (siehe cad/README.md).
"""
import argparse
import json
import os
import re
import sys
import time

import cadquery as cq

sys.path.insert(0, os.path.dirname(__file__))
from nlm10 import machine as M  # noqa: E402
from nlm10 import params as P  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT_STEP = os.path.join(ROOT, "step")
OUT_STL = os.path.join(ROOT, "stl")
OUT_MESH = os.path.join(ROOT, "..", "renders", "meshes")

# Farben fuer STEP (RGB 0..1) je Render-Material
COLORS = {
    "alu": (0.80, 0.81, 0.83), "alu_profile": (0.75, 0.76, 0.78), "alu_dark": (0.25, 0.25, 0.27),
    "alu_bed": (0.82, 0.83, 0.85), "alu_bright": (0.88, 0.88, 0.90), "alu_cast": (0.70, 0.70, 0.70),
    "pom_black": (0.08, 0.08, 0.08), "steel": (0.62, 0.63, 0.65), "steel_dark": (0.30, 0.30, 0.32),
    "stainless": (0.72, 0.72, 0.74), "copper": (0.85, 0.50, 0.30), "brass": (0.80, 0.65, 0.30),
    "brass_wool": (0.78, 0.62, 0.30), "black": (0.05, 0.05, 0.05), "black_rubber": (0.06, 0.06, 0.06),
    "black_glossy": (0.02, 0.02, 0.03), "black_plastic": (0.07, 0.07, 0.07), "pc_print": (0.15, 0.35, 0.65),
    "petg_blue": (0.35, 0.65, 0.85), "felt": (0.92, 0.90, 0.85), "white_fiber": (0.95, 0.95, 0.95),
    "fr4": (0.75, 0.72, 0.35), "ptfe": (0.62, 0.48, 0.30), "red": (0.80, 0.05, 0.05), "green": (0.05, 0.60, 0.15),
    "yellow": (0.95, 0.80, 0.05), "white_led": (0.95, 0.95, 0.95), "ral7035": (0.80, 0.81, 0.79),
    "spring": (0.55, 0.56, 0.58), "cell": (0.05, 0.08, 0.20), "ribbon": (0.85, 0.85, 0.87),
    "sponge": (0.90, 0.80, 0.40), "silicone_red": (0.70, 0.15, 0.10),
}

GROUP_PARENT = {
    "gantry": None, "gantry_f": "gantry", "he_solder": "gantry", "he_flux": "gantry", "he_hd": "gantry",
    "float_solder": "gantry", "float_flux": "gantry", "float_hd": "gantry",
    "lever_solder": "gantry", "lever_flux": "gantry", "lever_hd": "gantry",
}


def safe(s):
    return re.sub(r"[^A-Za-z0-9_\-]+", "_", s).strip("_")


def located(inst):
    return inst.pdef.shape().moved(inst.loc)


# ------------------------------------------------------------------------------------------- STEP
def export_step(R):
    os.makedirs(os.path.join(OUT_STEP, "teile"), exist_ok=True)
    top = cq.Assembly(name="NLM-10_Nachloetmaschine")
    groups = {}
    for i, inst in enumerate(R.insts):
        g = inst.group
        if g not in groups:
            groups[g] = cq.Assembly(name=g)
        col = COLORS.get(inst.pdef.rmat, (0.7, 0.7, 0.7))
        groups[g].add(inst.pdef.shape(), name=f"{inst.pdef.pn}_{i:03d}", loc=inst.loc,
                      color=cq.Color(*col))
    for g, a in groups.items():
        top.add(a, name=g)
    path = os.path.join(OUT_STEP, "NLM-10_Gesamtbaugruppe.step")
    top.save(path)
    print("STEP", path)
    # Einzelteile (nur Eigenfertigung)
    for pn, pd in sorted(R.parts.items()):
        if pd.kind == "kauf" or pn.startswith("S-"):
            continue
        fn = os.path.join(OUT_STEP, "teile", f"{pn}_{safe(pd.name)}.step")
        cq.exporters.export(pd.shape(), fn)
    print("STEP Einzelteile ->", os.path.join(OUT_STEP, "teile"))


# ------------------------------------------------------------------------------------------- STL
def export_stl(R):
    os.makedirs(OUT_STL, exist_ok=True)
    os.makedirs(os.path.join(OUT_STL, "eigenfertigung"), exist_ok=True)
    for pn, pd in sorted(R.parts.items()):
        if pd.kind == "kauf" or pn.startswith("S-"):
            continue
        sub = "" if pd.kind == "druck" else "eigenfertigung"
        fn = os.path.join(OUT_STL, sub, f"{pn}_{safe(pd.name)}.stl")
        # Druckteile: in Druckorientierung bringen = Teil auf Z=0 setzen
        s = pd.shape()
        bb = s.BoundingBox()
        s = s.translate(cq.Vector(-bb.center.x, -bb.center.y, -bb.zmin))
        cq.exporters.export(s, fn, tolerance=0.02, angularTolerance=0.1)
    print("STL ->", OUT_STL)


# ------------------------------------------------------------------------------------------- Meshes
def export_meshes(R, tag, explode=None):
    """explode: None | 'machine' | 'module' ; schreibt je (Gruppe, Material) eine STL."""
    out = os.path.join(OUT_MESH, tag)
    os.makedirs(out, exist_ok=True)
    buckets = {}
    for inst in R.insts:
        if explode == "module" and not (inst.group.endswith("solder")):
            continue
        s = located(inst)
        if explode == "machine":
            g = inst.group
            lift = 0.0
            if g.startswith(("gantry", "he_", "float_", "lever_")) or g == "chain":
                lift = 430.0
            ex = inst.explode
            if g.startswith(("he_", "float_", "lever_")):
                ex = (ex[0] * 0.6, ex[1] * 0.6, ex[2] * 0.6)
            s = s.translate(cq.Vector(ex[0], ex[1], ex[2] + lift))
        elif explode == "module":
            ex = inst.explode_mod
            s = s.translate(cq.Vector(ex[0], ex[1], ex[2] + 230.0))   # ganzes Modul ueber die Werkbank heben
        key = (inst.group, inst.pdef.rmat)
        buckets.setdefault(key, []).append(s)
    objs = []
    for (g, m), shapes in buckets.items():
        comp = cq.Compound.makeCompound(shapes)
        fn = f"{g}__{m}.stl"
        bb = comp.BoundingBox()
        tol = 0.03 if max(bb.xlen, bb.ylen, bb.zlen) < 400 else 0.08
        cq.exporters.export(comp, os.path.join(out, fn), tolerance=tol, angularTolerance=0.15)
        objs.append({"file": fn, "group": g, "material": m, "parent": GROUP_PARENT.get(g)})
    return objs


def manifest(objs_by_tag):
    man = {
        "units": "mm",
        "params": {
            "XG_PARK": P.XG_PARK, "X_S0": P.X_S0, "STRING_L": P.STRING_L, "X_HE_SOLDER": P.X_HE_SOLDER,
            "X_HE_FLUX": P.X_HE_FLUX, "X_HD_ROLL": P.X_HD_ROLL, "HE_LIFT": P.HE_LIFT, "Z_PIV": P.Z_PIV,
            "XG_END": P.XG_END, "Z_TABLE": P.Z_TABLE, "CHAIN_Y": P.CHAIN_Y, "CHAIN_W": P.CHAIN_W,
            "CHAIN_H": P.CHAIN_H, "CHAIN_R": P.CHAIN_R, "CHAIN_FIX_X": P.CHAIN_FIX_X, "Z_TRAY_TOP": P.Z_TRAY_TOP,
            "lever_axes": {"solder": [P.X_HE_SOLDER - 6.0, 48.0, P.Z_PIV + 62.0],
                           "flux": [P.X_HE_FLUX - 6.0, 48.0, P.Z_PIV + 62.0],
                           "hd": [P.X_HE_HD + 6.0, -48.0, P.Z_PIV + 62.0]},
        },
        "colors": COLORS,
        "sets": objs_by_tag,
    }
    with open(os.path.join(OUT_MESH, "manifest.json"), "w") as f:
        json.dump(man, f, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", action="store_true")
    ap.add_argument("--stl", action="store_true")
    ap.add_argument("--meshes", action="store_true")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    t = time.time()
    xg_ref = P.XG_PARK + 520.0   # Referenzpose fuer STEP / Renderings (Prozess mitten auf dem String)
    lift_work = {"flux": 0.0, "solder": 0.0, "hd": 0.0}
    if a.step or a.all:
        R = M.build(xg_ref, lift_work, options=False)
        export_step(R)
    if a.stl or a.all:
        R = M.build(xg_ref, lift_work, options=True)
        export_stl(R)
    if a.meshes or a.all:
        sets = {}
        # Animationsbasis: Portal bei XG=0-Bezug -> Gruppen 'gantry' etc. werden in Blender verschoben.
        R0 = M.build(0.0, {"flux": 0.0, "solder": 0.0, "hd": 0.0}, options=False, chain=False)
        sets["anim"] = export_meshes(R0, "anim")
        Rw = M.build(xg_ref, lift_work, options=False, chain=True)
        sets["work"] = export_meshes(Rw, "work")
        Ro = M.build(xg_ref, lift_work, options=True, chain=True)
        sets["options"] = [o for o in export_meshes(Ro, "options") if o["group"].startswith("opt_")]
        Rx = M.build(xg_ref, {"flux": 0.0, "solder": 0.0, "hd": 0.0}, options=False, chain=True)
        sets["explode"] = export_meshes(Rx, "explode", explode="machine")
        sets["explode_solder"] = export_meshes(Rx, "explode_solder", explode="module")
        manifest(sets)
        print("Meshes ->", OUT_MESH)
    print(f"fertig in {time.time() - t:.0f} s")


if __name__ == "__main__":
    main()
