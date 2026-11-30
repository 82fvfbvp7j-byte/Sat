#!/usr/bin/env python3
"""
NLM-10 Nachloetmaschine - Auslegungsrechnungen (Abschaetzungen, Groessenordnungen).

Aufruf:  python3 auslegung.py  > ../02_Auslegung_Berechnungen_Ergebnisse.md
Alle Eingabewerte stehen oben und koennen fuer Variantenrechnungen geaendert werden.
Die Rechnungen sind bewusst einfach gehalten (Handrechnungs-Niveau) und dienen der
Plausibilisierung der Konstruktion, nicht als Ersatz fuer Versuche.
"""
import math

SIGMA = 5.670e-8  # Stefan-Boltzmann

# ------------------------------------------------------------------ Eingaben
T_amb = 25.0            # Umgebung [degC]
T_bar = 370.0           # Solltemperatur Loetwalze [degC]
T_melt = 220.0          # Ziel-Temperatur Ribbon/Pad (SAC ~217-221 degC, SnPb 183 degC) [degC]
T_pre = 25.0            # Zelltemperatur vor dem Loeten (ohne Vorwaermung) [degC]

# Loetwalze (Standard: Kupfer Cu-ETP CW004A, Variante Stahl C15)
D_land = 32.0e-3        # Durchmesser Lotstege [m] (Rev B)
D_body = 26.0e-3        # Grundkoerper [m] (Rev B)
L_bar = 240.0e-3        # Laenge [m]
d_heater = 12.5e-3      # Heizpatrone [m]
L_heater = 200.0e-3
P_heater = 800.0        # [W] (RS 374-2460, 800 W; 500-600 W waere ebenfalls ausreichend)
rho_st, c_st, k_st = 8940.0, 385.0, 355.0   # CuTeP CW118C (Cu-ETP 390; Stahl: 7850, 470, 51)
k_steel, k_fe, k_brass = 51.0, 73.0, 110.0
eps_bar = 0.35          # Emissionsgrad (teils verzinnt, teils oxidiert) - Annahme
h_conv = 12.0           # freie Konvektion horizontaler Zylinder bei ~350 K Uebertemperatur [W/m2K]

# String
n_rib = 10
rib_w, rib_t = 0.9e-3, 0.25e-3     # Flachribbon [m] (bei Runddraht ~0.3 mm Durchmesser anpassen)
cell_t = 0.18e-3
land_w = 8.0e-3
rho_cu, c_cu = 8930.0, 385.0
rho_si, c_si = 2330.0, 712.0

# Prozess
v = 10.0e-3             # Vorschub [m/s]
mu_bar = 0.35           # Reibung Walze/verzinntes Ribbon (mit Flussmittel, teils fluessiges Lot) - Annahme
mu_felt = 0.5           # Filz auf Zelle - Annahme
mu_bed = 0.15           # Zelle/Ribbon auf PTFE-Glasgewebe - Annahme (ungünstig)
F_bar = 8.0             # Anpresskraft Loetwalze gesamt [N]
F_felt = 6.4            # Flussmittelmodul gesamt [N] (Rev B: Alu-Tank, ohne Feder)
F_hd = 0.0              # Niederhalter (Rev B: entfaellt im ersten Prototyp)
c_roll = 0.02           # Rollwiderstandsbeiwert Niederhalterrollen

# Portal / Antrieb
m_gantry = 7.0          # bewegte Masse Portal inkl. Module [kg]
a_proc = 0.2            # Beschleunigung Prozess [m/s2]
r_pulley = 12.73e-3 / 2 # GT2 20Z Teilkreisradius [m]
T_motor = 0.45          # NEMA17 Haltemoment [Nm]
F_wheels = 3.0          # Rollwiderstand 8 V-Rollen gesamt, Schaetzung [N]
EA_belt = 11000.0       # GT2 10 mm Glasfaser, Dehnsteifigkeit EA [N] (Schaetzwert; Stahlcord ~3x)
L_belt_max = 1.85       # max. freie Trumlaenge zwischen Motor und Schlitten [m]

# Schwebeeinheit (HE) Loetmodul
m_float_solder = 1.80   # schwimmende Masse Loetmodul [kg] (Rev B, aus CAD, siehe Kap. 7)
k_spring = 0.30         # Zugfeder [N/mm]
z_lift = 20.0           # Hubweg [mm]
r_servo = 25.0e-3       # Servohebel [m]
T_servo = 17.0 * 0.0981 # DS3218 bei 5 V ~17 kg*cm -> Nm

# Waermedehnung
alpha_st, alpha_al = 17.0e-6, 23.5e-6   # Kupfer / Aluminium (Stahl: 12e-6)
T_carrier = 110.0       # geschaetzte Temperatur Walzentraeger [degC] (im Versuch messen)
stub_d, stub_L = 5.3e-3, 15.0e-3  # Ersatzquerschnitt Schellensteg 1.5x15 (A=22.5 mm2), Laenge 15 mm
k_ss = 16.0


def line(name, val, unit, note=""):
    print(f"| {name} | {val} | {unit} | {note} |")


print("# NLM-10 - Auslegungsrechnungen (automatisch erzeugt)\n")
print("Erzeugt mit `docs/calc/auslegung.py`. Alle Werte sind Abschaetzungen fuer die Konzeptauslegung; "
      "Annahmen sind im Skript dokumentiert und muessen im Versuch bestaetigt werden.\n")

# ---------------------------------------------------------------- 1 Waermehaushalt Walze
print("## 1 Waermehaushalt Loetwalze\n")
print("| Groesse | Wert | Einheit | Bemerkung |\n|---|---|---|---|")
A_bar = math.pi * D_body * L_bar + 2 * math.pi * (D_body / 2) ** 2
Tb, Ta = T_bar + 273.15, T_amb + 273.15
q_rad = eps_bar * SIGMA * (Tb ** 4 - Ta ** 4)
q_conv = h_conv * (T_bar - T_amb)
P_idle = A_bar * (q_rad + q_conv)
line("Oberflaeche Walze", f"{A_bar*1e4:.0f}", "cm2")
line("Strahlung", f"{q_rad:.0f}", "W/m2", f"eps={eps_bar}")
line("Konvektion", f"{q_conv:.0f}", "W/m2", f"h={h_conv}")
line("Leerlaufverlust Walze (ohne Hitzeschild)", f"{P_idle:.0f}", "W")
P_stub = 2 * k_ss * math.pi * (stub_d / 2) ** 2 / stub_L * (T_bar - T_carrier)
line("Verlust ueber 2 Edelstahl-Schellenstege", f"{P_stub:.1f}", "W", "Waermebruecke zum Traeger")

# Prozesswaerme: Aufheizen Front-Ribbons + Zellstreifen unter Steg + halbe Rueckseitenribbons
A_rib = rib_w * rib_t
E_rib = n_rib * A_rib * rho_cu * c_cu * (T_melt + 30 - T_pre)            # J/m
E_cell = n_rib * land_w * cell_t * rho_si * c_si * (T_melt - 20 - T_pre)  # J/m
E_back = 0.5 * E_rib
E_proc = (E_rib + E_cell + E_back)
f_loss = 2.0   # Faktor fuer Waermeabfluss ins Bett / laterale Leitung waehrend der Kontaktzeit (Annahme)
P_proc = E_proc * v * f_loss
line("Energie je mm Vorschub (Ribbons+Zelle)", f"{E_proc/1000:.2f}", "J/mm")
line("Prozessleistung bei v = 10 mm/s", f"{P_proc:.0f}", "W", f"inkl. Verlustfaktor {f_loss}")
P_total = P_idle + P_proc
line("Gesamtbedarf bei 10 mm/s", f"{P_total:.0f}", "W", f"Heizpatrone {P_heater:.0f} W -> Reserve {P_heater/P_total:.1f}x")
v_max = (P_heater * 0.8 - P_idle) / (E_proc * f_loss)
line("theor. max. Vorschub (80 % Heizleistung)", f"{v_max*1e3:.0f}", "mm/s", "Prozess, nicht Heizung, begrenzt v")
pd = P_heater / (math.pi * d_heater * L_heater) / 1e4
line("Flaechenbelastung Heizpatrone", f"{pd:.1f}", "W/cm2", "unkritisch in H7-Bohrung")
m_bar = rho_st * (math.pi / 4 * D_body ** 2 - math.pi / 4 * d_heater ** 2) * L_bar
C_bar = m_bar * c_st
line("Masse Walze (Kupfer)", f"{m_bar:.2f}", "kg")
line("Waermekapazitaet Walze", f"{C_bar:.0f}", "J/K")
line("Anfangs-Temperaturgradient bei Lastsprung", f"{P_proc/C_bar:.2f}", "K/s", "-> sehr traege, PID problemlos")
t_heat = C_bar * (T_bar - T_amb) / (P_heater - P_idle / 2)
line("Aufheizzeit auf 370 degC (grob)", f"{t_heat/60:.1f}", "min")
# lokale Spreizung am Kontakt
a_c = 0.5 * math.sqrt(rib_w * 3e-3)   # aequivalenter Radius Kontaktflaeche ~0.9x3 mm
Q_c = P_proc / n_rib
dT_spread = Q_c / (4 * k_st * a_c)
line("Spreizungs-Temperaturabfall je Kontakt, Kupfer", f"{dT_spread:.0f}", "K", "Q je Kontakt / (4 k a)")
for nm, kk in (("Messing", k_brass), ("Reineisen", k_fe), ("Stahl C15", k_steel)):
    line(f"... dto. {nm}", f"{Q_c/(4*kk*a_c):.0f}", "K", "Sollwert entsprechend hoeher waehlen")
print()

# ---------------------------------------------------------------- 2 Kraefte / Rutschen des Strings
print("## 2 Kraefte, Rutschsicherheit des Strings\n")
print("| Groesse | Wert | Einheit | Bemerkung |\n|---|---|---|---|")
F_drag = mu_bar * F_bar + mu_felt * F_felt + c_roll * F_hd
F_hold = mu_bed * (F_bar + F_felt + F_hd)
line("Kraft je Ribbon Loetwalze", f"{F_bar/n_rib:.2f}", "N")
line("Schleppkraft Werkzeuge auf String", f"{F_drag:.1f}", "N")
line("Haftreibung String/Bett unter den Werkzeugen", f"{F_hold:.1f}", "N", f"mu_Bett={mu_bed}")
line("Sicherheit gegen Rutschen ohne Klemmung", f"{F_hold/F_drag:.2f}", "-", "<1.5 -> Stringklemme erforderlich")
line("Zugkraft je Ribbon an der Klemmung (worst case)", f"{F_drag/n_rib:.2f}", "N", "unkritisch")
print()

# ---------------------------------------------------------------- 3 Antrieb
print("## 3 Vorschubantrieb\n")
print("| Groesse | Wert | Einheit | Bemerkung |\n|---|---|---|---|")
F_x = F_drag + F_wheels + m_gantry * a_proc
T_req = F_x * r_pulley
line("Vorschubkraft (Prozess + Rollen + Beschl.)", f"{F_x:.1f}", "N")
line("erforderl. Motormoment", f"{T_req:.3f}", "Nm", f"Sicherheit {T_motor/T_req:.0f}x ggue. {T_motor} Nm")
k_belt = 2 * EA_belt / L_belt_max   # beide Trume parallel (Schlitten zwischen Motor und Umlenkung) -> grob
k_belt_worst = EA_belt / L_belt_max
f_n = 1 / (2 * math.pi) * math.sqrt(k_belt_worst * 1e0 / m_gantry)
line("Riemensteifigkeit worst case", f"{k_belt_worst/1000:.1f}", "N/mm")
line("Eigenfrequenz Portal am Riemen", f"{f_n:.1f}", "Hz")
line("Positionsversatz bei Lastsprung 5 N", f"{5/k_belt_worst*1e3:.2f}", "mm", "fuer Prozess unkritisch")
spm = 200 * 8 / (2 * math.pi * r_pulley * 1e3)
line("Schritte/mm (1/8 Mikroschritt)", f"{spm:.1f}", "1/mm")
line("Schrittfrequenz bei 10 / 60 mm/s", f"{spm*10:.0f} / {spm*60:.0f}", "Hz")
t_cycle = (1342 + 103 + 33 + 20) / 10 + 2 * (1342 + 200) / 60 / 2
line("Taktzeit je Seite (10 mm/s, Eilgang 60 mm/s)", f"{t_cycle/60:.1f}", "min")
print()

# ---------------------------------------------------------------- 4 Schwebeeinheit / Federn / Servo
print("## 4 Schwebeeinheit Loetmodul (MGN12-Waelzfuehrung + Feder-Gewichtsausgleich)\n")
print("Rev B: Waelzfuehrung MGN12H (Reibwert ~0.005) -> Reibhysterese der Anpresskraft < 0.2 N (Rev A mit Gleitlagern "
      "+/-3.5..5 N, DR2 R2-03). Hubkraft mittig ueber der Schiene.\n")
print("| Groesse | Wert | Einheit | Bemerkung |\n|---|---|---|---|")
W = m_float_solder * 9.81
for F_target in (4.0, 8.0, 12.0):
    Fs = W - F_target
    line(f"Federkraft fuer {F_target:.0f} N Anpresskraft", f"{Fs:.1f}", "N", f"Federweg {Fs/k_spring:.0f} mm bei {k_spring} N/mm")
line("Kraftschwankung bei +/-2 mm Hoehenversatz", f"+/-{2*k_spring:.1f}", "N", "nahezu konstante Kraft")
F_lift = W - (W - 8.0 - z_lift * k_spring)
T_lift = F_lift * r_servo
line("Servomoment zum Anheben (20 mm Hub)", f"{T_lift:.2f}", "Nm", f"Servo {T_servo:.2f} Nm -> {T_servo/T_lift:.1f}x")
print()

# ---------------------------------------------------------------- 5 Waermedehnung
print("## 5 Waermedehnung Walze / Traeger\n")
print("| Groesse | Wert | Einheit | Bemerkung |\n|---|---|---|---|")
dL_bar = alpha_st * (T_bar - T_amb) * L_bar
dL_car = alpha_al * (T_carrier - T_amb) * L_bar
line("Laengenzunahme Walze", f"{dL_bar*1e3:.2f}", "mm")
line("Laengenzunahme Traeger", f"{dL_car*1e3:.2f}", "mm")
line("Differenz -> Loslager (Walze gleitet in hinterer Schelle)", f"{(dL_bar-dL_car)*1e3:.2f}", "mm", "Festlager vorn, Loslager hinten")
print()

# ---------------------------------------------------------------- 6 Zellbelastung
print("## 6 Zellbelastung\n")
print("| Groesse | Wert | Einheit | Bemerkung |\n|---|---|---|---|")
p_line = F_bar / n_rib / (land_w * 1e3)
line("Linienlast je Ribbon (auf 5 mm Steg)", f"{p_line:.2f}", "N/mm")
E_si = 130e9
bow = 1.0e-3
L_cell = 0.1822
kappa = 8 * bow / L_cell ** 2
sigma_flat = E_si * kappa * cell_t / 2 / 1e6
line("Biegespannung beim Plattdruecken von 1 mm Bow", f"{sigma_flat:.1f}", "MPa", "Si-Bruch typ. >100 MPa -> unkritisch")
print("\nLastpfad: Vorder- und Rueckseitenribbon liegen deckungsgleich -> die Anpresskraft geht direkt ueber das "
      "Rueckseitenribbon ins Bett, die Zelle wird nicht auf Biegung beansprucht, solange das Bett eben ist.\n")
