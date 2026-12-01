# NLM-10 Lite – Auslegungsrechnungen (automatisch erzeugt)

Erzeugt mit `lite/docs/calc/auslegung_lite.py`. Abschätzungen auf Handrechnungs-Niveau; sie ersetzen keine Versuche, zeigen aber, wo die Grenzen der vereinfachten Bauweise liegen.


## 1 Schwimmende Massen und Anpresskraft (aus CAD)

Die Anpresskraft entsteht nur aus dem Gewicht des schwimmenden Teils (Wagen, Schlittenplatte aus Flachstahl, Werkzeug). Eine Linearführung mit Schwerkraft ist eine „Feder mit Federrate 0“: Die Kraft bleibt bei Höhenunterschieden des Strings gleich. Eine Druckfeder (Option) dient nur zur Feinabstimmung.


**float_flux**

| Teil | Benennung | Masse g |
|---|---|---|
| L-301 | Schlittenplatte (Wagenadapter + Gewicht) | 367 |
| L-501 | Flussmitteltank mit Pendelflansch | 64 |
| K-F43 | Fuehrungswagen MGN12H | 37 |
| L-502 | Tankdeckel | 22 |
| K-L15 | Passschulterschraube ISO 7379 Ø6x8 M5 (Pendelachse) | 6 |
| K-L21 | Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | 4 |
| L-504 | Faserspeicher (Markerkern/Watte) | 4 |
| L-503 | Filzdochte Ø5 x 24 (10 Stk) | 2 |
| K-L15w | PTFE-Scheibe 6,2x12x1 | 0 |
| – | Flussmittel 40 ml | 32 |
| **Summe** | | **538 g → 5.3 N** |

**float_solder**

| Teil | Benennung | Masse g |
|---|---|---|
| L-301 | Schlittenplatte (Wagenadapter + Gewicht) | 367 |
| L-402 | Patronenhalter (Gleichteil 2x) | 123 |
| L-401 | Buegeltraeger Heizpatrone | 116 |
| K-L01 | Heizpatrone Ø10x250 230 V 400-500 W Edelstahlmantel (Standar | 108 |
| K-L14 | Stellring DIN 705 A10 Edelstahl | 37 |
| K-F43 | Fuehrungswagen MGN12H | 37 |
| K-F41 | Bimetall-Temperaturschalter NC (Zweitschutz) | 8 |
| K-L15 | Passschulterschraube ISO 7379 Ø6x8 M5 (Pendelachse) | 6 |
| K-L18 | Mini-Schlauchschelle Edelstahl 8-12 mm (Schutzleiter an Patr | 6 |
| K-L21 | Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | 4 |
| K-L22 | Mantelthermoelement Typ K Ø1,5 + Keramikkleber (oben mittig) | 2 |
| S-BAND | Verzinnung (10 Baender) - Teil der Heizpatrone | 1 |
| K-L15w | PTFE-Scheibe 6,2x12x1 | 0 |
| **Summe** | | **815 g → 8.0 N** |

Anpresskraft Heizpatrone ≈ **8.0 N** = 0.80 N je Ribbon (Rev B: 8 N). Flussmittel ≈ **5.3 N** = 0.53 N je Docht (Rev B: 0,6 N). Feinabstimmung: Unterlegscheiben auf einem Gewindestift M6 oben in der Schlittenplatte (+), Druckfeder oder leichtere Schlittenplatte (−).


## 2 Wärmehaushalt Heizpatrone Ø10 × 250

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Mantelfläche | 79 | cm² |  |
| Strahlung (ε = 0,5) + freie Konvektion (h ≈ 18 W/m²K) | 85 | W | bei 370 °C |
| Wärmeabfluss über die Halter (Edelstahl, schlecht leitend) | 30 | W | Abschätzung, obere Grenze |
| **Leerlaufverlust gesamt** | **120** | W |  |
| Ribbons + Lot auf 220 °C bei 10 mm/s | 15 | W |  |
| Abfluss durch PTFE/Bett unter der heißen Zone | 68 | W | Bett wirkt als Wärmesenke |
| Zelle (seitliche Wärmeleitung im Silizium) | 20 | W | Schätzwert |
| **Bedarf im Prozess (10 mm/s)** | **223** | W |  |
| Gewählte Patrone | 400–500 | W | Reserve ×1.8 (400 W) |
| Aufheizen auf 370 °C (400 W) | 2.4 | min | Rev B: ≈ 8 min (1,5 kg Kupfer) |
| Strom | 1.74 | A | Absicherung wie Rev B ausreichend |

Folgerung: Die Leistung reicht mit Faktor ~1,5–2. Wegen der kleinen Masse heizt die Lite-Patrone in etwa 2–3 Minuten auf; Rev B braucht dafür etwa 8 Minuten.


## 3 Temperaturabfall an der Kontaktstelle (wichtigster Unterschied zu Rev B)

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Wärmeentzug je Ribbon im Prozess | 10.3 | W | aus Abschnitt 2 |
| Heizleistung je Band (6 mm) bei Volllast 400 W | 10.0 | W |  |
| Temperaturgefälle Wendel → Mantel (MgO) je Band | 44 | K | lokal, nur unter Last |

Der Kupferwalze von Rev B entspricht hier nur ein dünner Edelstahlmantel. Er leitet Wärme kaum in Längsrichtung nach. Unter Last ist die Kontaktstelle deshalb **um geschätzt 20–50 K kälter** als der Regelfühler. Das Lot auf dem Band und der Lotmeniskus gleichen nur teilweise aus.

Gegenmaßnahmen, nach Aufwand sortiert:

1. Sollwert 380–400 °C statt 370 °C (Fühler sitzt oben, nicht an der Kontaktstelle).
2. Langsamer fahren: 5 statt 10 mm/s halbiert den Wärmeentzug je mm.
3. 500-W-Patrone.
4. Bett vorwärmen (Option aus Rev B, Heizmatte 100 °C) – senkt den Bedarf am stärksten.

Der Versuchsplan in der Inbetriebnahme beginnt deshalb mit Ablösetest und Schliffbild bei 5, 7,5 und 10 mm/s.


## 4 Kräfte, Stringhaltung, Servo

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Schleppkraft Patrone + Dochte (μ ≈ 0,3) | 4.0 | N |  |
| Haftung des Strings unter den Werkzeugen (μ PTFE ≈ 0,15) | 2.0 | N | reicht nicht |
| → Klemmleiste am Stringanfang, Ziel-Auszugskraft | ≥ 10 | N | wie Rev B |
| Zugkraft je Ribbon | 0.40 | N | unkritisch |
| Servomoment zum Heben (Hebel 25 mm) | 0.21 | N·m | DS3218: ≈ 2 N·m → Faktor ~10 |
| Hub / Hebelwinkel | 25 / ±32.7 | mm / ° |  |
| Moment auf Wagen MGN12H (Werkzeug-Schwerpunkt ~35 mm vor der Schiene) | 0.28 | N·m | zulässig ≈ 20 N·m |
| Pendel: Ausgleich bei ±1,5° Neigung an den Haltern | ±3.0 | mm |  |

## 5 Wärmedehnung und Lage der Lötbänder

Längenzunahme der Patrone bei 370 °C: 1.42 mm. Der Bügelträger aus Aluminium (~100 °C) dehnt sich nur um ≈ 0.44 mm. Die Patrone ist deshalb zwischen zwei innen liegenden Stellringen gefangen: am rückseitigen Halter anliegend (Festpunkt, Litzenseite), am vorderen mit 2 mm Luft. Die Bänder werden kalt um den Faktor 1/1.00569 zur Mitte hin versetzt angezeichnet:

| Band | Mitte kalt mm | Mitte warm mm |
|---|---|---|
| 1 | -77.41 | -77.85 |
| 2 | -60.21 | -60.55 |
| 3 | -43.01 | -43.25 |
| 4 | -25.80 | -25.95 |
| 5 | -8.60 | -8.65 |
| 6 | +8.60 | +8.65 |
| 7 | +25.80 | +25.95 |
| 8 | +43.01 | +43.25 |
| 9 | +60.21 | +60.55 |
| 10 | +77.41 | +77.85 |

Toleranz: Band 6 mm, Ribbon 0.9 mm → ±2.5 mm (Axialspiel ±1 mm + Stringlage ±1 mm) – ausreichend.


## 6 Temperaturen der Anbauteile (Abschätzung)

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Bügelträger Aluminium | ≈ 84 | °C | plus Abwärme der Patrone; messen! |
| Schlittenplatte / Wagen | ≈ 50–70 | °C | Pendelschraube + PTFE-Scheibe trennen |
| Servo, Hubhebel (PC-Druck) | < 45 | °C | ≥ 80 mm über der Patrone |
| Flussmitteltank (PETG) | < 35 | °C | 168 mm vor der Patrone |

Bimetall-Zweitschutz (Öffner) am Bügelträger: Im Normalbetrieb die Trägertemperatur messen und einen Schalter wählen, der etwa 40 K darüber öffnet (typisch 120–150 °C). Hauptschutz ist wie in Rev B der Alarmausgang des PID-Reglers (Schütz K1, 395 °C).

