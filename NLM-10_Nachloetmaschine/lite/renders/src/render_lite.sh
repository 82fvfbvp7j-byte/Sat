#!/usr/bin/env bash
# NLM-10 Lite - alle Renderings erzeugen. Aufruf: BPY=... SAMPLES=64 ./render_lite.sh
set -euo pipefail
cd "$(dirname "$0")"
BPY=${BPY:-/home/user/venvs/bl/bin/python}
OUT=../final
mkdir -p "$OUT"
for s in hero hero2 explode top; do
  $BPY render_lite.py --shot $s --out $OUT/$s.png --samples ${SAMPLES:-64} --res 1920x1080
done
for s in heater_detail unit_detail flux_detail park explode_solder; do
  $BPY render_lite.py --shot $s --out $OUT/$s.png --samples ${SAMPLES:-64} --res 1600x900
done
