# NLM-10 Lite – stark vereinfachte Nachlötmaschine (ohne Fräs- und Drehteile)

Vereinfachte Variante der NLM-10 für dieselbe Aufgabe: zehn Ribbons von Strings aus Halbzellen (Suniva ARTisun M10R 10BB, Teilung 17,30 mm, 14 Zellen ≈ 1312 mm) in einem Durchlauf mit Flussmittel benetzen und nachlöten.

Statt der Kupfer-Stegwalze liegt eine **handelsübliche Heizpatrone Ø10 × 250 mm** quer über allen Ribbons. Ihr Edelstahlmantel ist nur an den zehn Ribbonpositionen mit Edelstahl-Lötwasser verzinnt (Bänder à 4 mm). Die Patrone hängt pendelnd an einem senkrechten Linearschlitten und liegt mit ihrem Eigengewicht von 8 N auf dem String. Der Flussmitteltank sitzt an einem Schwenkarm direkt am Servo.

**Stand: Revision L1** nach unabhängigem Review. Vor dem Bau ist ein halbtägiger **Tischversuch** vorgesehen (Montage Kap. 0). Er zeigt, ob die blanke Patrone schnell genug lötet oder ob die Kupferring-Variante gebraucht wird.

**Es gibt nur Kaufteile, 3D-Druckteile und einfache Säge- und Bohrteile aus Halbzeug.** Die Hauptvariante Rev B (Ordner darüber) bleibt unverändert.

![NLM-10 Lite](renders/final/hero.png)

| | |
|---|---|
| Konzept, Entscheidungen, Vergleich mit Rev B | [docs/01_Konzept_Lite.md](docs/01_Konzept_Lite.md) |
| Auslegung (Massen aus CAD, Wärme, Temperaturabfall, Kräfte, Bandlagen) | [docs/02_Auslegung_Lite.md](docs/02_Auslegung_Lite.md), Skript `docs/calc/` |
| Unabhängiges Review + Umsetzung | [docs/03_Review_Lite_Bericht.md](docs/03_Review_Lite_Bericht.md), [docs/05_Review_Umsetzung_Lite.md](docs/05_Review_Umsetzung_Lite.md) |
| **Tischversuch**, Montage, **Verzinnen der Patrone**, Inbetriebnahme, Versuchsplan | [docs/04_Montage_Inbetriebnahme_Lite.md](docs/04_Montage_Inbetriebnahme_Lite.md) |
| 3D-CAD parametrisch (CadQuery), STEP, STL | `cad/src/nlm10l/`, `cad/step/`, `cad/stl/` |
| Fertigungszeichnungen (17 Blätter + Index) | `cad/drawings/NLM-10L_Fertigungszeichnungen.pdf` |
| Kollisionsprüfung (12 Stellungen) | [cad/kollisionspruefung.md](cad/kollisionspruefung.md) |
| Stückliste mit Preisen und Links | `bom/NLM-10L_Stueckliste.xlsx`, [bom/Zusammenfassung.md](bom/Zusammenfassung.md) |
| Renderings | `renders/final/` |
| Elektrik / Firmware | wie Rev B (`../electrical/`, `../firmware/`); Firmware mit `-DNLM_VARIANTE_LITE=1` |

## Kennwerte

| Größe | Rev B | Lite |
|---|---|---|
| Lötwerkzeug | Cu-Stegwalze Ø32, 800 W | Heizpatrone Ø10 × 250, 500 W, 10 verzinnte Bänder à 4 mm |
| Fräs-/Drehteile | 24 | 0 |
| Materialkosten netto | ≈ 2,9 k€ | ≈ 2,2 k€ (davon Elektrik ≈ 1,3 k€, inkl. Lötrauchabsauger) |
| Flussmittel | 2. Hubeinheit mit Pendel | Tank am Servo-Schwenkarm |
| Aufheizzeit | ≈ 8 min | ≈ 2–3 min |
| Anpresskraft | 8 N (Feder-Gewichtsausgleich) | 8,0 N (Eigengewicht, Federrate 0) |
| Prozessgeschwindigkeit | 5–15 mm/s | 3–5 mm/s (blanke Patrone); mehr mit Cu-Ringen/Bettvorwärmung – Tischversuch entscheidet |
| Andere Ribbonteilung | neue Walze drehen | neue Patrone verzinnen |

## Neu erzeugen

```bash
cd lite/cad/src
/home/user/venvs/cad/bin/python build_lite.py --all          # STEP, STL, Render-Meshes
/home/user/venvs/cad/bin/python check_collisions_lite.py     # Kollisionsprüfung
/home/user/venvs/cad/bin/python make_drawings_lite.py        # Zeichnungen
cd ../.. && /home/user/venvs/cad/bin/python bom/make_bom_lite.py
/home/user/venvs/cad/bin/python docs/calc/auslegung_lite.py > docs/02_Auslegung_Lite.md
```

Hauptparameter in `cad/src/nlm10l/params.py`: `BB_PITCH`, `HT_L` (Patronenlänge), `BED_W` (= Zellbreite), Lage der Werkzeuge. Die Normteilmodelle stammen aus `../cad/src/nlm10/`.
