# NLM-10 – Nachlötmaschine für Solarzellenstrings

Fertigungspaket für eine einfache, schnell zu bauende Maschine zur Nacharbeit verlöteter Strings aus M10-Halbzellen (182,2 × 94 mm, 10 Busbars, bis 14 Zellen / 1342 mm). Alle zehn Ribbons werden in **einem Durchlauf** zuerst mit Flussmittel benetzt, dann mit einer verzinnten, auf 370 °C geregelten **Kupfer-Stegwalze** nachgelötet und von Rollen bis zum Erstarren niedergehalten. Vorder- und Rückseite werden nacheinander bearbeitet; der String wird dazwischen Ende über Ende gewendet.

![NLM-10](renders/final/hero.png)

## Funktionsprinzip

```
  Bewegungsrichtung +X  ───────────────────────────────►
  [Niederhalter-Rollen]   [Cu-Stegwalze 370 °C]          [Filzdochte / Flussmitteltank]
        625-2Z, 0,7 N         10 Stege Ø30x5, Pendel        10 Dochte 5x5, Kapillarspeicher
   ════════════════════ String auf PTFE-Bett, am Anfang magnetisch geklemmt ════════════════
```

- **Portal** auf V-Slot-Schienen (POM-Rollen), Antrieb NEMA17 + GT2-Stahlcordriemen, 0,5–40 mm/s.
- **Drei identische Hubeinheiten** (Schwebeführung Ø8 + Gleitlager, Gewichtsausgleich per Zugfeder, Tiefenanschlag, Servo-Hub). Daran hängen die Werkzeugmodule an einer **Pendelachse**, die die Kraft gleichmäßig auf beide Hälften verteilt. Werkzeuge lassen sich über diese Schnittstelle schnell tauschen.
- **Lötwalze:** Heizpatrone Ø12,5 × 200 (800 W) in einer Kupferwalze, Thermoelement Typ K. PID-Regler Omron E5CC mit SSR. Unabhängige Übertemperaturabschaltung über Alarm-Relais und Schütz.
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
| **Fertigungszeichnungen** (38 Blätter + Index) | `cad/drawings/NLM-10_Fertigungszeichnungen.pdf` |
| Kollisionsprüfung (automatisch) | [cad/kollisionspruefung.md](cad/kollisionspruefung.md) |
| **Stückliste** mit Preisen und Bestelllinks (3 Hauptlieferanten) | `bom/NLM-10_Stueckliste.xlsx`, [bom/Zusammenfassung.md](bom/Zusammenfassung.md) |
| **Elektrik** (Konzept, Schaltplan 4 Blätter, Klemmen-/Kabelliste) | [electrical/Elektrokonzept.md](electrical/Elektrokonzept.md), `electrical/NLM10_Schaltplan.pdf` |
| **Software** (ESP32-Firmware, Arduino) | [firmware/README.md](firmware/README.md), `firmware/NLM10_Steuerung/` |
| **Renderings, Explosionsansichten, Animation** | `renders/final/` (Bilder), `renders/final/NLM-10_Animation.mp4` |

## Schnellstart für die Werkstatt

1. Bestellen: `bom/NLM-10_Stueckliste.xlsx`, Blätter „Lieferant A/B/C/S“. Vorher Ribbonteilung am realen String messen; Standard ist 18,0 mm, ggf. in `cad/src/nlm10/params.py` anpassen und neu erzeugen.
2. Fertigen: Frästeile nach STEP + Zeichnung, Lötwalze drehen, Druckteile nach Tabelle in der Montageanleitung.
3. Montieren und in Betrieb nehmen: `docs/04_Montage_und_Inbetriebnahme.md`.
4. Prozess einfahren: `docs/06_Prozessoptimierung.md`.

## Kennwerte

| Größe | Wert |
|---|---|
| Außenmaße (L × B × H) | ca. 2100 × 400 × 330 mm (+ Schaltschrank, Bedienpult) |
| Stringlänge / -breite | bis 1342 mm (+ Überstände) / 182,2 mm |
| Vorschub | 0,5–40 mm/s (Prozess typ. 5–15 mm/s), Eilgang 60 mm/s |
| Taktzeit je Seite | ≈ 3 min bei 10 mm/s |
| Löttemperatur | 200–450 °C regelbar (Start 370 °C) |
| Anpresskraft Walze | 3–15 N gesamt, einstellbar (Start 8 N = 0,8 N je Ribbon) |
| Anschluss | 230 V / 16 A Schuko, ≈ 1 kW (Grundmaschine) |
| Materialkosten | ≈ 2,6 k€ netto Grundmaschine, ≈ 1,1 k€ Optionen |

## Annahmen, die vor der Fertigung zu prüfen sind

Ribbonteilung (18,0 mm), Ribbontyp (Flach 0,9 × 0,25 / Runddraht), Ribbonüberstand am Stringanfang (≥ 8 mm für die Klemmleiste), Lotlegierung (Sollwert), Flussmitteltyp (Tankwerkstoff PETG): siehe DR1 Kap. 7.
