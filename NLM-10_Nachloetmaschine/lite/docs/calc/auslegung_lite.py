#!/usr/bin/env python3
"""
NLM-10 Lite - Auslegungsrechnungen (Handrechnungs-Niveau, zur Plausibilisierung).
  /home/user/venvs/cad/bin/python lite/docs/calc/auslegung_lite.py > lite/docs/02_Auslegung_Lite.md
Massen werden aus dem CAD (Volumen x Dichte) bestimmt.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "cad", "src")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "cad", "src")))
from nlm10l import machine as M  # noqa: E402
from nlm10l import params as P  # noqa: E402

SIGMA = 5.670e-8
G = 9.81
out = []


def h(t):
    out.append(f"\n## {t}\n")


def line(name, val, unit="", note=""):
    out.append(f"| {name} | {val} | {unit} | {note} |")


def table():
    out.append("| Größe | Wert | Einheit | Bemerkung |\n|---|---|---|---|")


out.append("# NLM-10 Lite – Auslegungsrechnungen (automatisch erzeugt)\n")
out.append("Erzeugt mit `lite/docs/calc/auslegung_lite.py`. Abschätzungen auf Handrechnungs-Niveau; sie ersetzen "
           "keine Versuche, zeigen aber, wo die Grenzen der vereinfachten Bauweise liegen.\n")

# ------------------------------------------------------------------ 1 Massen / Anpresskraft
DENS = {"steel": 7.85, "steel_dark": 7.85, "stainless": 7.9, "alu": 2.70, "alu_profile": 2.70, "pc_print": 1.2 * 0.55,
        "petg_blue": 1.27 * 0.9, "felt": 0.35, "white_fiber": 0.05, "solder": 7.4, "black": 1.4, "pom_black": 1.4}
OVR = {"K-L01": 5.2, "K-F43": None}   # Heizpatrone: Mantel + MgO + Wendel ~5.2 g/cm3; Wagen: Datenblatt 37 g
R = M.build(P.XG_PARK + 520.0, {"flux": 0.0, "solder": 0.0}, chain=False)
mass = {}
for inst in R.insts:
    if not inst.group.startswith("float_"):
        continue
    pn = inst.pdef.pn
    if pn == "K-F43":
        m = 0.037
    else:
        rho = OVR.get(pn) or DENS.get(inst.pdef.rmat, 2.7)
        m = inst.pdef.shape().Volume() / 1000.0 * rho / 1000.0
    mass.setdefault(inst.group, {}).setdefault(pn, [inst.pdef.name, 0.0])
    mass[inst.group][pn][1] += m
flux_fill = 0.040 * 0.79      # 40 ml Flussmittel (Isopropanol-Basis)
h("1 Schwimmende Massen und Anpresskraft (aus CAD)")
out.append("Die Anpresskraft entsteht nur aus dem Gewicht des schwimmenden Teils (Wagen, Schlittenplatte aus "
           "Flachstahl, Werkzeug). Eine Linearführung mit Schwerkraft ist eine „Feder mit Federrate 0“: Die Kraft "
           "bleibt bei Höhenunterschieden des Strings gleich. Eine Druckfeder (Option) dient nur zur Feinabstimmung.\n")
F_tool = {}
for g, parts in sorted(mass.items()):
    out.append(f"\n**{g}**\n\n| Teil | Benennung | Masse g |\n|---|---|---|")
    tot = 0.0
    for pn, (nm, m) in sorted(parts.items(), key=lambda kv: -kv[1][1]):
        out.append(f"| {pn} | {nm[:60]} | {m * 1000:.0f} |")
        tot += m
    if g == "float_flux":
        out.append(f"| – | Flussmittel 40 ml | {flux_fill * 1000:.0f} |")
        tot += flux_fill
    F_tool[g] = tot * G
    out.append(f"| **Summe** | | **{tot * 1000:.0f} g → {tot * G:.1f} N** |")
Fs, Ff = F_tool["float_solder"], F_tool["float_flux"]
out.append(f"\nAnpresskraft Heizpatrone ≈ **{Fs:.1f} N** = {Fs / P.N_BB:.2f} N je Ribbon (Rev B: 8 N). "
           f"Flussmittel ≈ **{Ff:.1f} N** = {Ff / P.N_BB:.2f} N je Docht (Rev B: 0,6 N). Feinabstimmung: Unterlegscheiben "
           "auf einem Gewindestift M6 oben in der Schlittenplatte (+), Druckfeder oder leichtere Schlittenplatte (−).\n")

# ------------------------------------------------------------------ 2 Waermehaushalt
h("2 Wärmehaushalt Heizpatrone Ø10 × 250")
T, Ta = P.T_WORK, 25.0
D, Lh = P.HT_D / 1000, P.HT_L / 1000
A = math.pi * D * Lh
eps = 0.5
dT = T - Ta
h_conv = 1.32 * (dT / D) ** 0.25
q_rad = eps * SIGMA * ((T + 273.15) ** 4 - (Ta + 273.15) ** 4)
P_free = A * (q_rad + h_conv * dT)
G_leg = 16.0 * (3e-3 * 47e-3) / 0.045          # Edelstahlwinkel, Querschnitt 3x47, Laenge ~45 bis Traeger
P_leg = 2 * G_leg * 300.0
P_idle = P_free + P_leg + 5.0
v = 10.0  # mm/s
A_rib = P.N_BB * P.RIB_W * P.RIB_T                 # mm2
P_rib = A_rib * v * 1e-9 * 8.9e6 * 0.385 * 195.0   # Ribbon + Lot von 25 auf 220 degC
P_bed = P.N_BB * (3e-3 * 15e-3) * (0.25 / 0.25e-3) * 150.0   # Waermeabfluss durch PTFE unter der heissen Zone
P_cell = 20.0
P_proc = P_rib + P_bed + P_cell
P_need = P_idle + P_proc
m_ht = mass["float_solder"].get("K-L01", ["", 0.11])[1]
E_up = m_ht * 650.0 * dT + 0.25 * 500 * 200        # Patrone + Anteil Halter/Stellringe/Buegel
table()
line("Mantelfläche", f"{A * 1e4:.0f}", "cm²")
line("Strahlung (ε = 0,5) + freie Konvektion (h ≈ {:.0f} W/m²K)".format(h_conv), f"{P_free:.0f}", "W", "bei 370 °C")
line("Wärmeabfluss über die Halter (Edelstahl, schlecht leitend)", f"{P_leg:.0f}", "W", "Abschätzung, obere Grenze")
line("**Leerlaufverlust gesamt**", f"**{P_idle:.0f}**", "W")
line("Ribbons + Lot auf 220 °C bei 10 mm/s", f"{P_rib:.0f}", "W")
line("Abfluss durch PTFE/Bett unter der heißen Zone", f"{P_bed:.0f}", "W", "Bett wirkt als Wärmesenke")
line("Zelle (seitliche Wärmeleitung im Silizium)", f"{P_cell:.0f}", "W", "Schätzwert")
line("**Bedarf im Prozess (10 mm/s)**", f"**{P_need:.0f}**", "W")
line("Gewählte Patrone", "400–500", "W", f"Reserve ×{400 / P_need:.1f} (400 W)")
line("Aufheizen auf 370 °C (400 W)", f"{E_up / (400 - P_idle / 2) / 60:.1f}", "min", "Rev B: ≈ 8 min (1,5 kg Kupfer)")
line("Strom", f"{400 / 230:.2f}", "A", "Absicherung wie Rev B ausreichend")
out.append("\nFolgerung: Die Leistung reicht mit Faktor ~1,5–2. Wegen der kleinen Masse heizt die Lite-Patrone "
           "in etwa 2–3 Minuten auf; Rev B braucht dafür etwa 8 Minuten.\n")

# ------------------------------------------------------------------ 3 lokaler Temperaturabfall
h("3 Temperaturabfall an der Kontaktstelle (wichtigster Unterschied zu Rev B)")
q_band = (P_rib + P_bed + P_cell) / P.N_BB            # W je Ribbon
k_mgo = 2.5
R_mgo = math.log(4.5 / 3.0) / (2 * math.pi * k_mgo) / (P.BAND_W / 1000)    # K/W je Band (Wendel -> Mantel)
dT_mgo = q_band * R_mgo
P_lin = 400.0 / (P.HT_L - 10)       # W/mm beheizte Laenge
table()
line("Wärmeentzug je Ribbon im Prozess", f"{q_band:.1f}", "W", "aus Abschnitt 2")
line("Heizleistung je Band (6 mm) bei Volllast 400 W", f"{P_lin * P.BAND_W:.1f}", "W")
line("Temperaturgefälle Wendel → Mantel (MgO) je Band", f"{dT_mgo:.0f}", "K", "lokal, nur unter Last")
out.append("\nDer Kupferwalze von Rev B entspricht hier nur ein dünner Edelstahlmantel. Er leitet Wärme kaum in "
           "Längsrichtung nach. Unter Last ist die Kontaktstelle deshalb **um geschätzt 20–50 K kälter** als der "
           "Regelfühler. Das Lot auf dem Band und der Lotmeniskus gleichen nur teilweise aus.\n\nGegenmaßnahmen, nach "
           "Aufwand sortiert:\n\n1. Sollwert 380–400 °C statt 370 °C (Fühler sitzt oben, nicht an der Kontaktstelle).\n"
           "2. Langsamer fahren: 5 statt 10 mm/s halbiert den Wärmeentzug je mm.\n"
           "3. 500-W-Patrone.\n4. Bett vorwärmen (Option aus Rev B, Heizmatte 100 °C) – senkt den Bedarf am stärksten.\n\n"
           "Der Versuchsplan in der Inbetriebnahme beginnt deshalb mit Ablösetest und Schliffbild bei 5, 7,5 und "
           "10 mm/s.\n")

# ------------------------------------------------------------------ 4 Kraefte
h("4 Kräfte, Stringhaltung, Servo")
mu_h, mu_w = 0.3, 0.3
F_drag = mu_h * Fs + mu_w * Ff
F_hold = 0.15 * (Fs + Ff)
M_servo = (Fs + 0.5) * P.LEV_R / 1000
table()
line("Schleppkraft Patrone + Dochte (μ ≈ 0,3)", f"{F_drag:.1f}", "N")
line("Haftung des Strings unter den Werkzeugen (μ PTFE ≈ 0,15)", f"{F_hold:.1f}", "N", "reicht nicht")
line("→ Klemmleiste am Stringanfang, Ziel-Auszugskraft", "≥ 10", "N", "wie Rev B")
line("Zugkraft je Ribbon", f"{F_drag / P.N_BB:.2f}", "N", "unkritisch")
line("Servomoment zum Heben (Hebel 25 mm)", f"{M_servo:.2f}", "N·m", "DS3218: ≈ 2 N·m → Faktor ~10")
line("Hub / Hebelwinkel", f"{P.LIFT:.0f} / ±{math.degrees(math.asin((P.LIFT + P.GAP_FREE) / 2 / P.LEV_R)):.1f}", "mm / °")
line("Moment auf Wagen MGN12H (Werkzeug-Schwerpunkt ~35 mm vor der Schiene)", f"{Fs * 0.035:.2f}", "N·m",
     "zulässig ≈ 20 N·m")
line("Pendel: Ausgleich bei ±1,5° Neigung an den Haltern", f"±{math.tan(math.radians(1.5)) * 115:.1f}", "mm")

# ------------------------------------------------------------------ 5 Waermedehnung / Baender
h("5 Wärmedehnung und Lage der Lötbänder")
dL = P.HT_L * P.ALPHA_SS * (T - 25)
out.append(f"Längenzunahme der Patrone bei 370 °C: {dL:.2f} mm. Der Bügelträger aus Aluminium (~100 °C) dehnt sich "
           f"nur um ≈ {255 * 23e-6 * 75:.2f} mm. Die Patrone ist deshalb zwischen zwei innen liegenden Stellringen gefangen: am rückseitigen Halter "
           f"anliegend (Festpunkt, Litzenseite), am vorderen mit {P.COLLAR_PLAY:.0f} mm Luft. Die Bänder werden kalt um den Faktor 1/{P.HT_HOT_K:.5f} "
           "zur Mitte hin versetzt angezeichnet:\n")
out.append("| Band | Mitte kalt mm | Mitte warm mm |\n|---|---|---|")
for i, (yc, yh) in enumerate(zip(P.band_positions_cold(), P.bb_positions()), 1):
    out.append(f"| {i} | {yc:+.2f} | {yh:+.2f} |")
out.append(f"\nToleranz: Band {P.BAND_W:.0f} mm, Ribbon {P.RIB_W} mm → ±{(P.BAND_W - P.RIB_W) / 2:.1f} mm "
           "(Axialspiel ±1 mm + Stringlage ±1 mm) – ausreichend.\n")

# ------------------------------------------------------------------ 6 Temperatur der Anbauteile
h("6 Temperaturen der Anbauteile (Abschätzung)")
G_cb = 2 * 0.290 * 0.030 * 12.0          # Buegeltraeger beidseitig, h ~12 W/m2K
T_cb = 25 + P_leg / (G_cb + 0.3)
table()
line("Bügelträger Aluminium", f"≈ {min(T_cb, 160):.0f}", "°C", "plus Abwärme der Patrone; messen!")
line("Schlittenplatte / Wagen", "≈ 50–70", "°C", "Pendelschraube + PTFE-Scheibe trennen")
line("Servo, Hubhebel (PC-Druck)", "< 45", "°C", "≥ 80 mm über der Patrone")
line("Flussmitteltank (PETG)", "< 35", "°C", "168 mm vor der Patrone")
out.append("\nBimetall-Zweitschutz (Öffner) am Bügelträger: Im Normalbetrieb die Trägertemperatur messen und einen "
           "Schalter wählen, der etwa 40 K darüber öffnet (typisch 120–150 °C). Hauptschutz ist wie in Rev B der "
           "Alarmausgang des PID-Reglers (Schütz K1, 395 °C).\n")

print("\n".join(out))
