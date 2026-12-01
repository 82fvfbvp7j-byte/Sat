# NLM-10 Lite – Auslegungsrechnungen (automatisch erzeugt, Revision L1)

Erzeugt mit `lite/docs/calc/auslegung_lite.py`. Abschätzungen auf Handrechnungs-Niveau; sie ersetzen keine Versuche, zeigen aber, wo die Grenzen der vereinfachten Bauweise liegen.


## 1 Schwimmende Massen und Anpresskraft (aus CAD)

Patrone: Die Anpresskraft entsteht nur aus dem Gewicht des schwimmenden Teils (Wagen, Schlittenplatte aus Flachstahl, Werkzeug). Eine Linearführung mit Schwerkraft ist eine „Feder mit Federrate 0“: Die Kraft bleibt bei Höhenunterschieden des Strings gleich. Flussmittel (Rev. L1): Tank am Servo-Schwenkarm, lagegeregelt – die Filzdochte werden per Teach-in 0,5–1 mm angedrückt und gleichen Höhenfehler selbst aus.


**float_flux**

| Teil | Benennung | Masse g |
|---|---|---|
| L-501 | Flussmitteltank | 47 |
| L-503 | Schwenkarm mit Tankdeckel | 25 |
| L-506 | Faserspeicher (Markerkern/Watte) | 4 |
| K-F26h | Alu-Rundhorn 25T Ø25 (Servo-Zubehoer) | 4 |
| L-505 | Filzdochte Ø5 x 28 (10 Stk) | 2 |
| – | Flussmittel 20 ml | 16 |
| **Summe** | | **97 g → 1.0 N** |

**float_solder**

| Teil | Benennung | Masse g |
|---|---|---|
| L-301 | Schlittenplatte (Wagenadapter + Gewicht) | 367 |
| L-402 | Patronenhalter (Gleichteil 2x) | 122 |
| L-401 | Buegeltraeger Heizpatrone | 116 |
| K-L01 | Heizpatrone Ø10x250 230 V 400-500 W Edelstahlmantel (Standar | 108 |
| K-F43 | Fuehrungswagen MGN12H | 37 |
| K-L14 | Stellring DIN 705 A10 Edelstahl | 19 |
| K-L18 | Mini-Schlauchschelle Edelstahl 8-12 mm W4 (klemmt Thermoelem | 8 |
| K-F41 | Bimetall-Temperaturschalter NC, Keramikgehaeuse (Zweitschutz | 8 |
| K-L15 | Passschulterschraube ISO 7379 Ø6x10 M5 (Pendelachse) | 6 |
| K-L21 | Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | 4 |
| S-BAND | Verzinnung (10 Baender) - Teil der Heizpatrone | 1 |
| K-L22 | Mantelthermoelement Typ K Ø1,5 (unter Schelle geklemmt) | 1 |
| K-L15w | PTFE-Scheibe 6,2x12x1 | 0 |
| **Summe** | | **796 g → 7.8 N** |

Anpresskraft Heizpatrone ≈ **7.8 N** = 0.78 N je Ribbon (Rev B: 8 N). Feinabstimmung: Unterlegscheiben auf einem Gewindestift M6 oben in der Schlittenplatte (+), Druckfeder (Option) oder leichtere Schlittenplatte (−). Für den Start an den Zellkanten (RL-04) kann die Kraft vorübergehend mit einer Feder auf 4–5 N gesenkt werden. Das Flussmittelmodul wiegt 97 g (Tank, Arm, Faserspeicher, 20 ml Flussmittel) und wird vom Servo gehalten.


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
| Zuschläge nach Review (Stellring, ε = 0,7, Silizium neben dem Busbar) | +50 | W | RL-08 |
| **Bedarf mit Zuschlägen** | **273** | W |  |
| Gewählte Patrone (Rev. L1) | 500 | W | Reserve ×1.8 |
| Stellgrößenbegrenzung E5CC (MV-Grenze) | 75 | % | = 375 W verfügbar; Rev B 60 % (800 W) |
| Aufheizen auf 370 °C (500 W, MV 75 %) | 2.6 | min | Rev B: ≈ 8 min (1,5 kg Kupfer) |
| Strom | 2.17 | A | Absicherung wie Rev B ausreichend |

Folgerung: Die mittlere Leistung reicht mit 500 W. Wegen der kleinen Masse heizt die Lite-Patrone in etwa 2–3 Minuten auf; Rev B braucht etwa 8 Minuten. Begrenzend ist nicht die Leistung, sondern der Wärmetransport zur Kontaktstelle (Kapitel 3).


## 3 Temperaturabfall an der Kontaktstelle (wichtigster Unterschied zu Rev B, korrigiert nach Review RL-01)

Die Wärme wird nicht über den ganzen Umfang eines Bandes entnommen, sondern an einem Fleck von etwa 0,9 × 1,5–3 mm unten an der Patrone. Im dünnen Edelstahlmantel (λ ≈ 18 W/mK, s ≈ 0,8 mm) entsteht dort ein Einschnürwiderstand. Die erste Fassung dieser Rechnung hatte nur das MgO-Gefälle berücksichtigt und den Abfall dadurch um den Faktor 3–5 unterschätzt.

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Widerstand MgO (Wendel → Mantel) je 4-mm-Band | 6.5 | K/W |  |
| Einschnürwiderstand im Mantel (Fleck Ø1,3–2 mm) | 18–23 | K/W | Review RL-01 |
| Wärmeentzug je Ribbon / Abfall bei 10 mm/s | 10.3 W / 249–297 | W / K | Ribbonanteil ∝ v, Bett/Zelle ∝ √v |
| Wärmeentzug je Ribbon / Abfall bei 5 mm/s | 6.9 W / 168–201 | W / K | Ribbonanteil ∝ v, Bett/Zelle ∝ √v |
| Wärmeentzug je Ribbon / Abfall bei 3 mm/s | 5.2 W / 127–152 | W / K | Ribbonanteil ∝ v, Bett/Zelle ∝ √v |

Der Lotmeniskus vergrößert die Kontaktfläche, das Lot auf dem Band leitet etwas um den Umfang. Die Werte sind deshalb eine obere Abschätzung. Sie zeigen aber: **10 mm/s sind mit der blanken Patrone nicht erreichbar. Realistisch sind 3–5 mm/s** (Taktzeit etwa 5–8 min je Seite). Mit SnPb-Lot (Liquidus 183 °C) ist das Fenster größer als mit bleifreiem Lot (217–221 °C).

Gegenmaßnahmen – **nicht** über den Sollwert (max. 380 °C wegen AL1 395 °C und Zündtemperatur Isopropanol ≈ 399 °C, RL-11):

1. Geschwindigkeit 3–5 mm/s (Firmware-Standard Lite: 5 mm/s).
2. 500-W-Patrone (Standard L1) – hilft beim Mittelwert, nicht beim Einschnürwiderstand.
3. Bett vorwärmen (Option Heizmatte 100 °C) – halbiert etwa den Bedarf von Bett und Zelle.
4. Kupferringe auf der Patrone (Option RL-01 b): Ringe aus Installationsrohr Cu 12×1, 6–8 mm lang, Distanzhülsen aus Edelstahlrohr 12×1. Kupfer (λ ≈ 390) senkt den Einschnürwiderstand um etwa Faktor 20; der Spalt Ring–Patrone muss mit Lot gefüllt sein (Patrone unter den Ringen verzinnen).

**Freigabe:** Tischversuch vor dem Bau (Montage Kap. 0): verzinnte Patrone mit 8 N von Hand über einen Ausschuss-String ziehen, 3/5/10 mm/s bei 370 °C, Ablösetest; parallel die Cu-Ring-Variante.


## 4 Kräfte, Stringhaltung, Servo

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Schleppkraft Patrone + Dochte (μ ≈ 0,3) | 2.6 | N |  |
| Haftung des Strings unter den Werkzeugen (μ PTFE ≈ 0,15) | 1.3 | N | reicht nicht |
| → Klemmleiste am Stringanfang, Ziel-Auszugskraft | ≥ 10 | N | wie Rev B |
| Zugkraft je Ribbon | 0.26 | N | unkritisch |
| Servomoment zum Heben (Hebel 25 mm) | 0.21 | N·m | DS3218: ≈ 2 N·m → Faktor ~10 |
| Hub / Hebelwinkel Patrone | 25 / ±30.7 | mm / ° |  |
| Tiefenanschlag Patrone (Rolle unter dem Stift) | 0.5 | mm | ohne String bleibt die Patrone 0.18 mm über dem PTFE (RL-14) |
| Servomoment Flussmittel-Schwenkarm | 0.04 | N·m | Armwinkel 23.6° für 25 mm Hub |
| Moment auf Wagen MGN12H (Werkzeug-Schwerpunkt ~35 mm vor der Schiene) | 0.27 | N·m | zulässig ≈ 20 N·m |
| Pendel: Ausgleich bei ±1,5° Neigung an den Haltern | ±3.0 | mm |  |

## 5 Wärmedehnung und Lage der Lötbänder

Längenzunahme der Patrone bei 370 °C: 1.42 mm. Der Bügelträger aus Aluminium (~100 °C) dehnt sich nur um ≈ 0.44 mm. Festpunkt (Rev. L1, RL-16/17): Ein Stellring sitzt innen am litzenseitigen Halter (Y = +113.5) und ist mit einer M3-Schraube durch den Halter angeschraubt – Festpunkt, Verdrehsicherung und Schutzleiteranschluss zugleich. Am anderen Halter gleitet die Patrone frei. Die Bänder werden kalt vom Festpunkt aus um den Faktor 1/1.00569 versetzt angezeichnet:

| Band | Mitte kalt mm | Mitte warm mm |
|---|---|---|
| 1 | -76.77 | -77.85 |
| 2 | -59.56 | -60.55 |
| 3 | -42.36 | -43.25 |
| 4 | -25.16 | -25.95 |
| 5 | -7.96 | -8.65 |
| 6 | +9.24 | +8.65 |
| 7 | +26.45 | +25.95 |
| 8 | +43.65 | +43.25 |
| 9 | +60.85 | +60.55 |
| 10 | +78.05 | +77.85 |

Toleranz: Band 4 mm (Rev. L1, RL-03), Ribbon 0.9 mm → ±1.55 mm. Festpunkt ohne Axialspiel; Stringlage an der Bettkante ±0,5 mm, Anzeichnen ±0,3 mm – ausreichend.


## 6 Temperaturen der Anbauteile (Abschätzung)

| Größe | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Bügelträger Aluminium | ≈ 84 | °C | plus Abwärme der Patrone; messen! |
| Schlittenplatte / Wagen | ≈ 50–70 | °C | Pendelschraube + PTFE-Scheibe trennen |
| Servo, Hubhebel (PC-Druck) | < 45 | °C | ≥ 80 mm über der Patrone |
| Flussmitteltank (PETG) | < 35 | °C | 168 mm vor der Patrone |

Bimetall-Zweitschutz (Öffner) am Bügelträger: Im Normalbetrieb die Trägertemperatur messen und einen Schalter wählen, der etwa 40 K darüber öffnet (typisch 120–150 °C). Hauptschutz ist wie in Rev B der Alarmausgang des PID-Reglers (Schütz K1, 395 °C).

