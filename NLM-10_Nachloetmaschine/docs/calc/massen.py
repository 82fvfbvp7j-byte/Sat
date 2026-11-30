#!/usr/bin/env python3
"""Massen der schwimmenden Module aus dem CAD und erforderliche Gewichtsausgleichsfedern.
Aufruf: /home/user/venvs/cad/bin/python docs/calc/massen.py >> docs/02_Auslegung_Berechnungen.md"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "cad", "src"))
from nlm10 import machine as M  # noqa: E402

DENS = {  # g/cm3 je Render-Material (Naeherung)
    "alu": 2.7, "alu_profile": 2.7, "alu_dark": 2.7, "alu_bed": 2.66, "alu_bright": 2.7, "alu_cast": 2.7,
    "copper": 8.93, "steel": 7.85, "steel_dark": 7.85, "stainless": 7.9, "spring": 7.85, "brass": 8.5,
    "pc_print": 1.2 * 0.7, "petg_blue": 1.27 * 0.9, "felt": 0.35, "white_fiber": 0.05, "black": 1.5,
    "red": 1.2, "pom_black": 1.41,
}
R = M.build()
mass = {}
for inst in R.insts:
    if not inst.group.startswith("float_"):
        continue
    v = inst.pdef.shape().Volume() / 1000.0   # cm3
    m = v * DENS.get(inst.pdef.rmat, 2.0)
    if inst.pdef.pn == "K-F17":
        m = v * 1.46   # iglidur
    mass.setdefault(inst.group, []).append((inst.pdef.pn, m))
print("\n## 7 Schwimmende Massen aus dem CAD und Federauslegung\n")
print("Massen aus CAD-Volumen x Dichte (Druckteile mit Fuellgrad). Flussmitteltank inkl. 40 ml Flussmittel.\n")
print("| Modul | Masse kg | Gewicht N | Ziel-Anpresskraft N | Federkraft N | Federweg bei 0,3 N/mm mm |\n|---|---|---|---|---|---|")
target = {"float_solder": 8.0, "float_flux": 2.5, "float_hd": None}
for g, lst in sorted(mass.items()):
    m = sum(x[1] for x in lst) / 1000.0
    if g == "float_flux":
        m += 0.040 * 0.80   # Flussmittel (IPA-basiert, 0.8 g/ml)
    W = m * 9.81
    t = target[g]
    if t is None:
        print(f"| {g} | {m:.2f} | {W:.1f} | auf Tiefenanschlag, Kraft ueber Federleiste 10 x ~1 N | {max(W - 3.0, 0):.1f} (Rest 3 N auf Anschlag) | {max(W - 3.0, 0) / 0.3:.0f} |")
    else:
        Fs = W - t
        print(f"| {g} | {m:.2f} | {W:.1f} | {t:.1f} | {Fs:.1f} | {Fs / 0.3:.0f} |")
print("\nFolgerung: Federwege > ~40 mm passen nicht in die Hubeinheit (Federlaenge ~80 mm inkl. Haken). "
      "Fuer grosse Ausgleichskraefte steifere Feder (0,4-0,5 N/mm) oder zwei Federn parallel; Feinjustage "
      "ueber die Augenschraube (+/-15 mm). Die Kraftschwankung bleibt bei +/-2 mm Hoehenversatz < +/-1 N.\n")
