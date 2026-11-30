#!/usr/bin/env bash
# NLM-10 - alle Renderings erzeugen (Blender/Cycles, CPU).
# Voraussetzung: cad/src/build_all.py --meshes wurde ausgefuehrt; Python mit bpy (pip install bpy, Python 3.11).
# Aufruf: BPY=/pfad/zu/python-mit-bpy ./render_all.sh [stills|anim|all]
set -euo pipefail
cd "$(dirname "$0")"
BPY=${BPY:-/home/user/venvs/bl/bin/python}
OUT=../final
FR=${FRAMES_DIR:-../anim_frames}
mkdir -p "$OUT" "$FR"
MODE=${1:-all}

if [[ $MODE == stills || $MODE == all ]]; then
  for s in hero hero2 head head_back solder_detail park explode explode_solder top options; do
    $BPY render.py --shot $s --out $OUT/$s.png --samples ${SAMPLES:-96} --res 1920x1080
  done
  for s in m1_rahmen m2_bett m3_antrieb m4_portal m5_hubeinheit m6_module m7_park; do
    $BPY render.py --shot $s --out $OUT/$s.png --samples ${SAMPLES_M:-48} --res 1600x900
  done
fi

if [[ $MODE == anim || $MODE == all ]]; then
  N=${NFRAMES:-240}
  $BPY render.py --anim --out $FR/f_ --frames $N --samples ${SAMPLES_A:-24} --res ${RES_A:-1280x720}
  ffmpeg -y -framerate 24 -i $FR/f_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 20 $OUT/NLM-10_Animation.mp4
  ffmpeg -y -i $OUT/NLM-10_Animation.mp4 -vf "fps=12,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
    $OUT/NLM-10_Animation.gif
fi
