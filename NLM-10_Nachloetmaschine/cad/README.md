# NLM-10 – CAD-Modell

Das Modell ist **vollständig parametrisch in Python (CadQuery 2.x)** aufgebaut. Daraus werden STEP (für jedes CAD-System), STL (3D-Druck), Fertigungszeichnungen, Render-Meshes und die Stückliste automatisch erzeugt.

| Ordner/Datei | Inhalt |
|---|---|
| `src/nlm10/params.py` | **alle Hauptmaße** (Stringgeometrie, Ribbonteilung `BB_PITCH`, Rahmen, Portal, Hubeinheit, Walze, Positionen) |
| `src/nlm10/machine.py` | alle Bauteile (Teilenummer, Werkstoff, Verfahren, Hinweise) und die Gesamtbaugruppe `build()` |
| `src/nlm10/lib.py` | Normteile (V-Slot-Profil, V-Rolle, NEMA17, Servo, Federn …) und Registry |
| `src/build_all.py` | Export STEP/STL/Render-Meshes |
| `src/check_collisions.py` | automatische Kollisionsprüfung in 5 Maschinenstellungen → `kollisionspruefung.md` |
| `src/make_drawings.py` | Fertigungszeichnungen → `drawings/` |
| `step/NLM-10_Gesamtbaugruppe.step` | Gesamtbaugruppe, farbig, nach Baugruppen strukturiert (frame, bed, gantry, he_*, float_*, …) |
| `step/teile/*.step` | jedes Eigenfertigungsteil einzeln (Teil-Koordinaten = Einbaulage) |
| `stl/*.stl` | 3D-Druckteile (auf Z=0 gesetzt; Druckorientierung siehe Montageanleitung) |
| `stl/eigenfertigung/*.stl` | übrige Eigenfertigungsteile als STL (Ansicht/CAM-Kontrolle) |
| `drawings/NLM-10_Fertigungszeichnungen.pdf` | Index + 1 Blatt je Eigenfertigungsteil (3 Ansichten, Gesamtmaße, Bohrungstabelle, Hinweise) |

## Bearbeiten

**In einem kommerziellen CAD (SolidWorks, Inventor, Fusion, Creo, FreeCAD):** STEP importieren. Gesamtbaugruppe und Einzelteile sind als Volumenkörper editierbar (Direktmodellierung/Feature-Erkennung).

**Parametrisch (empfohlen für Varianten):**

```bash
# einmalig: Python 3.12 + CadQuery
python -m venv venv && source venv/bin/activate
pip install cadquery openpyxl reportlab svglib pypdf
# Parameter ändern, z. B. Ribbonteilung oder Walzendurchmesser:
nano src/nlm10/params.py          # z. B. BB_PITCH = 17.30 (Suniva M10R) -> andere Zelle
python src/build_all.py --all     # STEP + STL + Render-Meshes (~1-2 min)
python src/check_collisions.py    # Kollisionsprüfung (~1 min)
python src/make_drawings.py       # Zeichnungen (~20 s)
python ../bom/make_bom.py         # Stückliste
```

### Typische Änderungen

| Was | Wo |
|---|---|
| Ribbonteilung, Ribbonbreite, Zellmaße | `params.py` – `BB_PITCH`, `RIB_W`, `CELL_*` (Walzenstege, Dochte, Niederhalterhülsen folgen automatisch) |
| andere Stegbreite/-durchmesser, Walzenlänge | `params.py` – `LAND_W`, `BAR_D_LAND`, `BAR_D_BODY`, `BAR_L` |
| andere Heizpatrone | `params.py` – `HEATER_D`, `HEATER_L`, `HEATER_BORE_DEPTH` |
| neues Werkzeug ausprobieren | neue Teile in `machine.py` definieren und wie beim Löt-/Flussmittelmodul an eine Hubeinheit hängen: Schnittstelle ist der Pendelbock NLM-405, Pendelachse `Z_PIV` |
| Position der Module zueinander | `CB_X_SOLDER`, `CB_X_FLUX` (Quertraeger in den Langlöchern verschiebbar) |
| Stringlänge / Lage | `N_CELLS`, `X_S0` (Firmware-Parameter `string_length`, `x_string_start` entsprechend) |

**Koordinatensystem:** X = Maschinenlängsachse (0 = Schienenende Motorseite, Prozessrichtung +X), Y quer (−Y = Bedienerseite), Z hoch (0 = Unterkante Rahmen).
