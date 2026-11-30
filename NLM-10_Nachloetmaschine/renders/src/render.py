"""
NLM-10 - Blender/Cycles-Renderings (Standbilder, Explosionsansicht, Animation).

Aufruf (Python-Modul bpy oder Blender im Hintergrund):
  python render.py --shot hero --out ../hero.png [--samples 96] [--res 1920x1080]
  python render.py --anim --out ../anim/frame_ [--frames 240]

Die Meshes stammen aus cad/src/build_all.py --meshes (renders/meshes/<set>/*.stl + manifest.json).
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
MESH = os.path.join(HERE, "..", "meshes")
HDRI = os.environ.get("NLM_HDRI", "/home/user/tools/hdri/studio.hdr")
S = 0.001  # mm -> m


# ------------------------------------------------------------------------------- Materialien
def mat(name, base, metal=0.0, rough=0.5, spec=0.5, trans=0.0, emission=None, coat=0.0, aniso=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if "Anisotropic" in b.inputs:
        b.inputs["Anisotropic"].default_value = aniso
    if trans and "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = trans
    if emission and "Emission Color" in b.inputs:
        b.inputs["Emission Color"].default_value = (*emission, 1.0)
        b.inputs["Emission Strength"].default_value = 2.0
    return m


def lin(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


MATDEF = {
    "alu": dict(base=lin((0.82, 0.83, 0.85)), metal=1.0, rough=0.32, aniso=0.3),
    "alu_profile": dict(base=lin((0.80, 0.81, 0.83)), metal=1.0, rough=0.42),
    "alu_dark": dict(base=lin((0.18, 0.18, 0.20)), metal=0.6, rough=0.45),
    "alu_bed": dict(base=lin((0.85, 0.86, 0.88)), metal=1.0, rough=0.25),
    "alu_bright": dict(base=lin((0.90, 0.90, 0.92)), metal=1.0, rough=0.15),
    "alu_cast": dict(base=lin((0.65, 0.66, 0.68)), metal=0.8, rough=0.6),
    "pom_black": dict(base=lin((0.03, 0.03, 0.03)), rough=0.35),
    "steel": dict(base=lin((0.66, 0.67, 0.70)), metal=1.0, rough=0.2),
    "steel_dark": dict(base=lin((0.22, 0.22, 0.24)), metal=1.0, rough=0.4),
    "stainless": dict(base=lin((0.74, 0.74, 0.76)), metal=1.0, rough=0.28, aniso=0.5),
    "copper": dict(base=lin((0.93, 0.58, 0.40)), metal=1.0, rough=0.22),
    "brass": dict(base=lin((0.86, 0.70, 0.38)), metal=1.0, rough=0.3),
    "brass_wool": dict(base=lin((0.80, 0.63, 0.32)), metal=1.0, rough=0.7),
    "black": dict(base=lin((0.03, 0.03, 0.035)), rough=0.45),
    "black_rubber": dict(base=lin((0.02, 0.02, 0.02)), rough=0.8),
    "black_glossy": dict(base=lin((0.01, 0.01, 0.015)), rough=0.05, coat=1.0),
    "black_plastic": dict(base=lin((0.04, 0.04, 0.045)), rough=0.5),
    "pc_print": dict(base=lin((0.12, 0.30, 0.62)), rough=0.45),
    "petg_blue": dict(base=lin((0.40, 0.68, 0.90)), rough=0.2, trans=0.35),
    "felt": dict(base=lin((0.90, 0.88, 0.82)), rough=0.95),
    "white_fiber": dict(base=lin((0.96, 0.96, 0.96)), rough=0.95),
    "fr4": dict(base=lin((0.75, 0.70, 0.35)), rough=0.5),
    "ptfe": dict(base=lin((0.55, 0.40, 0.25)), rough=0.55),
    "red": dict(base=lin((0.80, 0.03, 0.03)), rough=0.3),
    "green": dict(base=lin((0.05, 0.60, 0.15)), rough=0.3),
    "yellow": dict(base=lin((0.95, 0.78, 0.05)), rough=0.4),
    "white_led": dict(base=lin((0.95, 0.95, 0.95)), rough=0.3, emission=(1.0, 1.0, 0.95)),
    "ral7035": dict(base=lin((0.80, 0.81, 0.79)), rough=0.5),
    "spring": dict(base=lin((0.55, 0.56, 0.58)), metal=1.0, rough=0.3),
    "cell": dict(base=lin((0.04, 0.07, 0.20)), metal=0.0, rough=0.12, coat=0.6),
    "ribbon": dict(base=lin((0.85, 0.86, 0.88)), metal=1.0, rough=0.25),
    "sponge": dict(base=lin((0.90, 0.78, 0.40)), rough=0.9),
    "silicone_red": dict(base=lin((0.72, 0.18, 0.10)), rough=0.6),
}
_MATS = {}


def get_mat(key):
    if key not in _MATS:
        _MATS[key] = mat(key, **MATDEF.get(key, dict(base=(0.6, 0.6, 0.6))))
    return _MATS[key]


# ------------------------------------------------------------------------------- Szene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MATS.clear()


def setup_world(strength=0.9, rot=0.0):
    w = bpy.data.worlds.new("World")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    if os.path.exists(HDRI):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(HDRI)
        mapn = nt.nodes.new("ShaderNodeMapping")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mapn.inputs["Rotation"].default_value[2] = rot
        nt.links.new(tc.outputs["Generated"], mapn.inputs["Vector"])
        nt.links.new(mapn.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.8, 0.82, 0.85, 1)
    bg.inputs["Strength"].default_value = strength


def add_light(name, loc, rot, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.size = size
    ld.energy = energy
    ld.color = color
    o = bpy.data.objects.new(name, ld)
    o.location = loc
    o.rotation_euler = rot
    bpy.context.scene.collection.objects.link(o)
    return o


def add_floor(z_mm, color=(0.30, 0.31, 0.33)):
    bpy.ops.mesh.primitive_plane_add(size=12, location=(1.0, 0, z_mm * S))
    f = bpy.context.active_object
    m = mat("floor", lin(color), rough=0.55)
    f.data.materials.append(m)
    # Werkbankplatte
    bpy.ops.mesh.primitive_cube_add(location=(0.78, -0.05, z_mm * S - 0.02))
    t = bpy.context.active_object
    t.scale = (1.45, 0.42, 0.02)
    mt = mat("bench", lin((0.62, 0.50, 0.36)), rough=0.6)
    t.data.materials.append(mt)
    f.location.z = z_mm * S - 0.75


def import_set(tag, man, only_groups=None, skip_groups=()):
    objs = {}
    empties = {}
    for o in man["sets"][tag]:
        g = o["group"]
        if only_groups and g not in only_groups:
            continue
        if g in skip_groups:
            continue
        path = os.path.join(MESH, tag, o["file"])
        bpy.ops.wm.stl_import(filepath=path, global_scale=S)
        ob = bpy.context.selected_objects[0]
        ob.name = o["file"][:-4]
        ob.data.materials.clear()
        ob.data.materials.append(get_mat(o["material"]))
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
        except Exception:
            for p in ob.data.polygons:
                p.use_smooth = False
        objs.setdefault(g, []).append(ob)
    return objs


def make_group_empties(objs, parents):
    """Empty je Gruppe; Objekte daran haengen. parents: dict group->parent group."""
    emp = {}
    def get(g):
        if g in emp:
            return emp[g]
        e = bpy.data.objects.new("G_" + g, None)
        bpy.context.scene.collection.objects.link(e)
        emp[g] = e
        p = parents.get(g)
        if p:
            e.parent = get(p)
        return e
    for g, lst in objs.items():
        e = get(g)
        for ob in lst:
            ob.parent = e
    return emp


def camera(loc, target, lens=50, name="Cam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    cd.clip_end = 50
    c = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(c)
    c.location = Vector(loc)
    d = Vector(target) - Vector(loc)
    c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = c
    return c


def render_settings(res=(1920, 1080), samples=96, transparent=False):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.render.threads_mode = "AUTO"


def standard_lights():
    add_light("Key", (-0.6, -1.6, 1.6), (math.radians(55), 0, math.radians(-20)), 1.6, 380)
    add_light("Fill", (2.4, -1.2, 1.2), (math.radians(60), 0, math.radians(40)), 2.0, 160)
    add_light("Rim", (1.0, 1.6, 1.4), (math.radians(-55), 0, math.radians(180)), 2.0, 220)


def mm(x, y, z):
    return (x * S, y * S, z * S)


# ------------------------------------------------------------------------------- Shots
SHOTS = {
    # name: dict(set, cam (mm), target (mm), lens | ortho scale, hide groups, extra set)
    "hero": dict(set="work", cam=(-420, -1500, 820), tgt=(900, 20, 40), lens=30),
    "hero2": dict(set="work", cam=(2350, -1150, 700), tgt=(950, 30, 60), lens=32),
    "head": dict(set="work", cam=(300, -700, 380), tgt=(640, 0, 100), lens=42, hide=("gantry_f",)),
    "head_back": dict(set="work", cam=(1000, 560, 380), tgt=(640, 40, 110), lens=40),
    "solder_detail": dict(set="work", cam=(860, -420, 190), tgt=(640, -40, 80), lens=55, hide=("gantry_f",)),
    "top": dict(set="work", cam=(950, -60, 3300), tgt=(950, 0, 0), lens=32),
    "explode": dict(set="explode", cam=(-700, -2300, 1700), tgt=(850, 40, 230), lens=30),
    "explode_solder": dict(set="explode_solder", cam=(1150, -900, 720), tgt=(640, 0, 330), lens=36),
    "options": dict(set="work", cam=(300, -700, 380), tgt=(640, 0, 100), lens=42, hide=("gantry_f",), extra="options"),
    "park": dict(set="work", cam=(-120, -520, 330), tgt=(220, 0, 60), lens=45),
    # Montageschritte (kumulativ)
    "m1_rahmen": dict(set="work", cam=(-650, -1500, 1000), tgt=(900, 0, 0), lens=30, only=("frame",)),
    "m2_bett": dict(set="work", cam=(-650, -1500, 1000), tgt=(900, 0, 0), lens=30, only=("frame", "bed")),
    "m3_antrieb": dict(set="work", cam=(-380, 520, 260), tgt=(-10, 160, 20), lens=40, only=("frame", "bed", "drive")),
    "m4_portal": dict(set="work", cam=(150, -900, 650), tgt=(640, 0, 90), lens=38,
                      only=("frame", "bed", "drive", "gantry", "gantry_f")),
    "m5_hubeinheit": dict(set="explode_solder", cam=(1150, -900, 720), tgt=(640, 0, 330), lens=36,
                          only=("he_solder", "lever_solder")),
    "m6_module": dict(set="work", cam=(300, -700, 380), tgt=(640, 0, 100), lens=42,
                      only=("frame", "bed", "drive", "gantry", "he_solder", "he_flux", "he_hd", "lever_solder",
                            "lever_flux", "lever_hd", "float_solder", "float_flux", "float_hd")),
    "m7_park": dict(set="work", cam=(-120, -520, 330), tgt=(220, 0, 60), lens=45, hide=("string",)),
    "m8_komplett": dict(set="work", cam=(-420, -1500, 820), tgt=(900, 20, 40), lens=30),
    # Pruefansichten (orthografisch)
    "ortho_side": dict(set="work", cam=(650, -2000, 120), tgt=(650, 0, 120), ortho=420, hide=("gantry_f", "elec")),
    "ortho_side_zoom": dict(set="work", cam=(640, -2000, 75), tgt=(640, 0, 75), ortho=130, hide=("gantry_f", "elec")),
    "ortho_front": dict(set="work", cam=(2600, 0, 120), tgt=(650, 0, 120), ortho=480, hide=("elec",)),
    "ortho_top": dict(set="work", cam=(650, 0, 2500), tgt=(650, 0, 0), ortho=480, hide=("elec",)),
}


def shot(name, out, samples, res):
    man = json.load(open(os.path.join(MESH, "manifest.json")))
    reset()
    d = SHOTS[name]
    objs = import_set(d["set"], man, only_groups=set(d["only"]) if d.get("only") else None,
                      skip_groups=d.get("hide", ()))
    if d.get("extra"):
        import_set(d["extra"], man)
    setup_world(0.8)
    standard_lights()
    add_floor(man["params"]["Z_TABLE"])
    c = camera(mm(*d["cam"]), mm(*d["tgt"]), d.get("lens", 50))
    if d.get("ortho"):
        c.data.type = "ORTHO"
        c.data.ortho_scale = d["ortho"] * 2 * S
    render_settings(res, samples)
    bpy.context.scene.render.filepath = out
    bpy.ops.render.render(write_still=True)


# ------------------------------------------------------------------------------- Animation
def chain_objects(man, mat_key="black_plastic"):
    """Energiekette als Kurve + Array, Kontrollpunkte werden je Frame gesetzt."""
    p = man["params"]
    link = bpy.data.meshes.new("chainlink")
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= 0.0235
        v.co.y *= p["CHAIN_W"] * S
        v.co.z *= p["CHAIN_H"] * S
    bm.to_mesh(link)
    bm.free()
    lo = bpy.data.objects.new("chain", link)
    bpy.context.scene.collection.objects.link(lo)
    lo.data.materials.append(get_mat(mat_key))
    cu = bpy.data.curves.new("chainpath", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(63)
    co = bpy.data.objects.new("chainpath", cu)
    bpy.context.scene.collection.objects.link(co)
    arr = lo.modifiers.new("arr", "ARRAY")
    arr.fit_type = "FIT_CURVE"
    arr.curve = co
    arr.relative_offset_displace = (1.065, 0, 0)
    cm = lo.modifiers.new("crv", "CURVE")
    cm.object = co
    cm.deform_axis = "POS_X"
    return co, sp


def chain_points(man, xm):
    p = man["params"]
    zl = p["Z_TRAY_TOP"] + p["CHAIN_H"] / 2
    rc = p["CHAIN_R"] + p["CHAIN_H"] / 2
    zu = zl + 2 * rc
    xloop = (800.0 + p["CHAIN_FIX_X"] + xm) / 2
    y = p["CHAIN_Y"]
    pts = []
    n1 = 20
    for i in range(n1):
        pts.append((p["CHAIN_FIX_X"] + (xloop - p["CHAIN_FIX_X"]) * i / (n1 - 1), y, zl))
    n2 = 24
    for i in range(1, n2):
        a = -math.pi / 2 + math.pi * i / n2
        pts.append((xloop + rc * math.cos(a), y, (zl + zu) / 2 + rc * math.sin(a)))
    n3 = 64 - len(pts)
    for i in range(n3):
        pts.append((xloop + (xm - xloop) * i / (n3 - 1), y, zu))
    return pts


def smoothstep(a, b, t):
    if t <= a:
        return 0.0
    if t >= b:
        return 1.0
    u = (t - a) / (b - a)
    return u * u * (3 - 2 * u)


def anim_timeline(nf):
    """Liefert je Frame (xg, lifts) fuer: Park -> Vorfahrt -> Prozess -> Rueckfahrt (zeitgerafft)."""
    import params_anim as PA  # noqa
    return PA


def animate(out, nframes, samples, res, start=1, end=None):
    man = json.load(open(os.path.join(MESH, "manifest.json")))
    p = man["params"]
    reset()
    objs = import_set("anim", man)
    parents = {"gantry_f": "gantry", "he_solder": "gantry", "he_flux": "gantry", "he_hd": "gantry", "float_solder": "gantry",
               "float_flux": "gantry", "float_hd": "gantry", "lever_solder": "gantry", "lever_flux": "gantry",
               "lever_hd": "gantry"}
    emp = make_group_empties(objs, parents)
    # Hebel-Pivots: Empty fuer jeden Hebel an Servoachse (relativ Portal x=0)
    lever_piv = {}
    for k, ax in p["lever_axes"].items():
        g = "lever_" + k
        if g not in emp:
            continue
        piv = bpy.data.objects.new("PIV_" + k, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = emp["gantry"]
        piv.location = mm(*ax)
        for ob in objs[g]:
            # Mesh liegt in Weltkoordinaten (Portal bei x=0): lokal um -Achse verschieben -> Drehung um Servoachse
            ob.parent = piv
            ob.matrix_parent_inverse.identity()
            ob.location = (-ax[0] * S, -ax[1] * S, -ax[2] * S)
        lever_piv[k] = piv
    co, sp = chain_objects(man)
    setup_world(0.8)
    standard_lights()
    add_floor(p["Z_TABLE"])
    cam = camera(mm(-380, -1450, 760), mm(900, 20, 40), 30)
    if os.environ.get("NLM_CAMBACK"):
        cam = camera(mm(1100, 1300, 600), mm(1100, 150, 60), 35)
    render_settings(res, samples)
    sc = bpy.context.scene
    # Zeitplan (Frames): 0-10% Park, 10-20% Eilgang zur Startpos, 20-85% Prozess (geraffte Geschwindigkeit),
    # 85-100% Rueckfahrt.
    xpark, xs0, L = p["XG_PARK"], p["X_S0"], p["STRING_L"]
    off = {"flux": p["X_HE_FLUX"], "solder": p["X_HE_SOLDER"], "hd": p["X_HD_ROLL"]}
    xready = xs0 - off["flux"] - 10
    xend = p["XG_END"]
    def state(t):
        if t < 0.08:
            xg = xpark
        elif t < 0.18:
            xg = xpark + (xready - xpark) * smoothstep(0.08, 0.18, t)
        elif t < 0.86:
            xg = xready + (xend - xready) * (t - 0.18) / (0.86 - 0.18)
        else:
            xg = xend + (xpark - xend) * smoothstep(0.86, 0.99, t)
        lifts = {}
        for k in ("flux", "solder", "hd"):
            if 0.18 <= t < 0.86:
                c = xg + off[k]
                down = (xs0 + 3 <= c <= xs0 + L - 3)
                lifts[k] = 0.0 if down else 1.0
            elif t < 0.06 or t > 0.995:
                lifts[k] = 0.0 if k != "hd" else 1.0   # Park: Fluss/Loeten abgesenkt in Kappe/Wolle
            else:
                lifts[k] = 1.0
        return xg, lifts
    # Lift-Glaettung: Ziel je Frame mit Tiefpass
    cur = {"flux": 0.0, "solder": 0.0, "hd": 1.0}
    end = end or nframes
    sc.frame_start, sc.frame_end = 1, nframes
    frames = []
    for f in range(1, nframes + 1):
        t = (f - 1) / (nframes - 1)
        xg, tgt = state(t)
        for k in cur:
            cur[k] += (tgt[k] - cur[k]) * 0.35
        frames.append((f, xg, dict(cur)))
    park_z = {"flux": 6.0, "solder": 10.0}   # in Kappe / Wolle liegt Werkzeug hoeher als auf dem String
    for f, xg, lifts in frames:
        if f < start or f > end:
            continue
        sc.frame_set(f)
        emp["gantry"].location = mm(xg, 0, 0)
        for k in ("flux", "solder", "hd"):
            dz = lifts[k] * p["HE_LIFT"]
            if xg < xpark + 5 and k in park_z:
                dz = max(dz, park_z[k])
            emp["float_" + k].location = mm(0, 0, dz)
            if k in lever_piv:
                th = math.radians(120 * lifts[k])
                sgn = -1 if k == "hd" else 1
                lever_piv[k].rotation_euler = (sgn * th, 0, 0) if True else (0, 0, 0)
        pts = chain_points(man, xg)
        for i, q in enumerate(pts):
            sp.points[i].co = (q[0] * S, q[1] * S, q[2] * S, 1.0)
        co.data.update_tag()
        bpy.context.view_layer.update()
        if os.environ.get("NLM_DEBUG"):
            ev = bpy.data.objects["chain"].evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = ev.to_mesh()
            xs = [v.co.x for v in me.vertices]
            mw = bpy.data.objects["chain"].matrix_world
            print("CHAIN", len(me.vertices), min(xs) if xs else None, max(xs) if xs else None, tuple(mw.translation),
                  bpy.data.objects["chain"].parent, flush=True)
            ev.to_mesh_clear()
        sc.render.filepath = f"{out}{f:04d}.png"
        bpy.ops.render.render(write_still=True)
        print("frame", f, "xg", round(xg), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot")
    ap.add_argument("--anim", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--res", default="1920x1080")
    ap.add_argument("--frames", type=int, default=240)
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=0)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    res = tuple(int(v) for v in a.res.split("x"))
    if a.anim:
        animate(a.out, a.frames, a.samples, res, a.start, a.end or None)
    else:
        shot(a.shot, a.out, a.samples, res)
