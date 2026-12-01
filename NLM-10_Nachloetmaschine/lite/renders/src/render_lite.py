"""NLM-10 Lite - Renderings; nutzt render.py der Hauptmaschine als Modul.
Aufruf: python render_lite.py --shot hero --out ../final/hero.png [--samples 64] [--res 1920x1080]"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "renders", "src"))
import render as R  # noqa: E402

R.MESH = os.path.abspath(os.path.join(HERE, "..", "meshes"))
R.MATDEF["solder"] = dict(base=R.lin((0.92, 0.92, 0.94)), metal=1.0, rough=0.15)

SHOTS = {
    "hero": dict(set="work", cam=(-450, -1450, 720), tgt=(930, 20, 40), lens=34),
    "hero2": dict(set="work", cam=(2350, 1250, 650), tgt=(950, 0, 40), lens=36),
    "heater_detail": dict(set="work", cam=(380, -300, 110), tgt=(645, -40, 65), lens=45, hide=("gantry_f",)),
    "unit_detail": dict(set="work", cam=(380, -420, 230), tgt=(655, -60, 130), lens=45),
    "flux_detail": dict(set="work", cam=(1050, -400, 190), tgt=(800, -30, 75), lens=50),
    "park": dict(set="park", cam=(-120, -520, 330), tgt=(220, 0, 60), lens=45),
    "explode": dict(set="explode", cam=(-300, -2000, 1300), tgt=(900, 40, 280), lens=36),
    "explode_solder": dict(set="explode_solder", cam=(1250, -800, 640), tgt=(610, 0, 325), lens=55, floor=120),
    "top": dict(set="work", cam=(1000, -10, 2000), tgt=(1000, -10, 0), lens=32),
}


def shot(name, out, samples, res):
    man = json.load(open(os.path.join(R.MESH, "manifest.json")))
    R.reset()
    d = SHOTS[name]
    R.import_set(d["set"], man, only_groups=set(d["only"]) if d.get("only") else None,
                 skip_groups=d.get("hide", ()))
    R.setup_world(0.8)
    R.standard_lights()
    R.add_floor(d.get("floor", man["params"]["Z_TABLE"]))
    c = R.camera(R.mm(*d["cam"]), R.mm(*d["tgt"]), d.get("lens", 50))
    if d.get("ortho"):
        c.data.type = "ORTHO"
        c.data.ortho_scale = d["ortho"] * 2 * R.S
    R.render_settings(res, samples)
    R.bpy.context.scene.render.filepath = out
    R.bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--res", default="1920x1080")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    shot(a.shot, a.out, a.samples, tuple(int(v) for v in a.res.split("x")))
