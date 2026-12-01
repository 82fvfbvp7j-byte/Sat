# NLM-10 – Nachlötmaschine für Solarzellenstrings

Fertigungspaket für eine einfache, schnell zu bauende Maschine zur Nacharbeit verlöteter Strings aus M10-Halbzellen, ausgelegt für **Suniva ARTisun M10R 10BB, halbiert** (182,2 × 91,9 mm, 10 Busbars, Teilung 17,30 mm, bis 14 Zellen / 1312 mm; andere Zellen über einen Parameter). Alle zehn Ribbons werden in **einem Durchlauf** zuerst mit Flussmittel benetzt und dann mit einer verzinnten, auf 370 °C geregelten **Kupfer-Stegwalze** nachgelötet. Revision B nach unabhängigem Design-Review; das Niederhaltermodul ist im ersten Prototyp zurückgestellt. Vorder- und Rückseite werden nacheinander bearbeitet; der String wird dazwischen Ende über Ende gewendet.

![NLM-10](renders/final/hero.png)

## Funktionsprinzip

```
  Bewegungsrichtung +X  ─────────────────────────────────────────►
        [Cu-Stegwalze 370 °C, 800 W]                 [Flussmitteltank Alu, 10 Filzdochte Ø5]
     10 Stege Ø32x8, Pendel ±1°, 8 N                    Kapillarspeicher, ≤ 40 ml, 0,6 N/Docht
   ═══════ String auf PTFE-Bett, Seitenanschlag, am Anfang magnetisch geklemmt ═══════
```

- **Portal** auf V-Slot-Schienen (POM-Rollen), Antrieb NEMA17 + GT2-Stahlcordriemen, 0,5–40 mm/s.
- **Zwei identische Hubeinheiten** (Profilschiene MGN12 + Wagen, Gewichtsausgleich per Zugfeder, Tiefenanschlag, Servo-Hub mittig). Daran hängen die Werkzeugmodule an einer **Pendelachse**, die die Kraft gleichmäßig auf beide Hälften verteilt. Werkzeuge lassen sich über diese Schnittstelle schnell tauschen; eine dritte Position für Niederhalter oder andere Werkzeuge ist frei.
- **Lötwalze:**
  - Heizpatrone Ø12,5 × 200 (800 W) in einer CuTeP-Walze, gelagert in Edelstahl-Bandschellen (umsetzbar, thermisch entkoppelt), Thermoelement Typ K,
  - PID-Regler Omron E5CC mit SSR, Heizung allpolig geschaltet,
  - Übertemperatur (395 °C) über Alarm-Relais und Schütz, dazu ein Bimetall-Zweitschutz.
- **Steuerung:** ESP32 + TMC2209 mit Automatikablauf (String einlegen → START) und Handbetrieb (Tippen, Module einzeln heben/senken). Parameter per Drehgeber/OLED oder USB-Seriell. NOT-HALT fest verdrahtet.
- **Parkstation:** Messingwolle (automatische Walzenreinigung) und Dochtkappe (Feuchthaltung).

## Inhalt des Pakets

| Bereich | Datei/Ordner |
|---|---|
| **Design-Review 1** (Konzept, Alternativen, Entscheidungen) | [docs/01_Konzeptreview_DR1.md](docs/01_Konzeptreview_DR1.md) |
| Auslegungsrechnungen (Wärme, Kräfte, Antrieb, Massen/Federn) | [docs/02_Auslegung_Berechnungen.md](docs/02_Auslegung_Berechnungen.md), Skripte in `docs/calc/` |
| **Design-Review 2** (unabhängiger Reviewer) + Umsetzung | [docs/03_Designreview_DR2_Bericht.md](docs/03_Designreview_DR2_Bericht.md), [docs/05_DR2_Umsetzung.md](docs/05_DR2_Umsetzung.md) |
| **Montage- und Inbetriebnahmeanleitung** (bebildert) | [docs/04_Montage_und_Inbetriebnahme.md](docs/04_Montage_und_Inbetriebnahme.md) |
| **Prozessoptimierung** (Versuchsplan, Ideen, Fehlerbilder) | [docs/06_Prozessoptimierung.md](docs/06_Prozessoptimierung.md) |
| **3D-CAD** parametrisch (CadQuery), STEP, STL | [cad/README.md](cad/README.md), `cad/step/`, `cad/stl/` |
| **Fertigungszeichnungen** (35 Blätter + Index) | `cad/drawings/NLM-10_Fertigungszeichnungen.pdf` |
| Kollisions- und Abstandsprüfung (9 Stellungen) | [cad/kollisionspruefung.md](cad/kollisionspruefung.md) |
| **Stückliste** mit Preisen und Bestelllinks (3 Hauptlieferanten) | `bom/NLM-10_Stueckliste.xlsx`, [bom/Zusammenfassung.md](bom/Zusammenfassung.md) |
| **Elektrik** (Konzept, Schaltplan 4 Blätter, Klemmen-/Kabelliste) | [electrical/Elektrokonzept.md](electrical/Elektrokonzept.md), `electrical/NLM10_Schaltplan.pdf` |
| **Software** (ESP32-Firmware, Arduino) | [firmware/README.md](firmware/README.md), `firmware/NLM10_Steuerung/` |
| **Renderings, Explosionsansichten, Animation** | `renders/final/` (Bilder), `renders/final/NLM-10_Animation.mp4` |

## Vereinfachte Variante NLM-10 Lite

Im Ordner [`lite/`](lite/README.md) liegt eine stark vereinfachte Variante **ohne Fräs- und Drehteile**:
- Eine handelsübliche Heizpatrone Ø10 × 250 mm, nur an den zehn Ribbonpositionen verzinnt, ersetzt die Kupferwalze.
- Das Portal besteht aus Kaufplatten und Profilen; der Rest sind Druckteile und einfache Säge- und Bohrteile.
- Elektrik und Firmware sind gleich, die Firmware hat einen Variantenschalter.
- Materialkosten ≈ 2,2 k€ statt 2,9 k€, Bauzeit einige Tage. Empfohlen als erster Prototyp zur Ermittlung des Prozessfensters.
- Das unabhängige Review hat sie freigegeben, mit Auflagen: Revision L1, Tischversuch vor dem Bau. Prozessgeschwindigkeit 3–5 mm/s statt bis 15 mm/s.

## Schnellstart für die Werkstatt

1. Bestellen: `bom/NLM-10_Stueckliste.xlsx`, Blätter „Lieferant A/B/C/S“. Die Busbarteilung ist auf 17,30 mm (Suniva M10R) eingestellt; für andere Zellen in `cad/src/nlm10/params.py` anpassen und neu erzeugen.
2. Fertigen: Frästeile nach STEP + Zeichnung, Lötwalze drehen, Druckteile nach Tabelle in der Montageanleitung.
3. Montieren und in Betrieb nehmen: `docs/04_Montage_und_Inbetriebnahme.md`.
4. Prozess einfahren: `docs/06_Prozessoptimierung.md`.

## Kennwerte

| Größe | Wert |
|---|---|
| Außenmaße (L × B × H) | ca. 2150 × 420 × 330 mm (+ Schaltschrank, Bedienpult) |
| Stringlänge / -breite | 1312 mm (14 × Suniva M10R halb), max. ≈ 1350 mm (+ Überstände) / 182,2 mm |
| Vorschub | 0,5–40 mm/s (Prozess typ. 5–15 mm/s), Eilgang 60 mm/s |
| Taktzeit je Seite | ≈ 3 min bei 10 mm/s |
| Löttemperatur | 200–450 °C regelbar (Start 370 °C) |
| Anpresskraft Walze | 3–15 N gesamt, einstellbar (Start 8 N = 0,8 N je Ribbon) |
| Anschluss | 230 V / 16 A Schuko, ≈ 1 kW (Grundmaschine) |
| Materialkosten | ≈ 2,9 k€ netto Grundmaschine, ≈ 1,3 k€ Optionen (ohne Einfuhr/Versand) |

## Annahmen, die vor der Fertigung zu prüfen sind

Busbarteilung 17,30 mm laut Suniva-Datenblatt (am String nachmessen), Ribbontyp (Flach 0,9 × 0,25 / Runddraht), Ribbonüberstand am Stringanfang (≥ 8 mm für die Klemmleiste), Lotlegierung (Sollwert), Flussmitteltyp (Tankwerkstoff PETG): siehe DR1 Kap. 7.
