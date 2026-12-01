# NLM-10 Lite – Konzept und Entscheidungen (Revision L1)

Stand 2026-12-01. Ergänzt die Hauptvariante NLM-10 Rev B, die unverändert bleibt. Revision L1 setzt das unabhängige Review um ([03](03_Review_Lite_Bericht.md), Umsetzung in [05](05_Review_Umsetzung_Lite.md)).

## 1 Auftrag

Eine möglichst stark vereinfachte Variante ohne CNC- und Drehteile, die trotzdem gut funktioniert:

- keine Walze,
- stattdessen eine lange Standard-Heizpatrone mit Edelstahlmantel,
- mit hartem Flussmittel verzinnt,
- federnd gelagert,
- über alle Ribbons gleichzeitig gezogen.

Zelle wie Rev B: Suniva ARTisun M10R 10BB als Halbzelle, Busbarteilung 17,30 mm, String 14 × 91,9 mm ≈ 1312 mm.

**Fertigungsregel Lite:** Es gibt nur

- Kaufteile,
- 3D-Druckteile (PC/PETG),
- Teile aus Halbzeug, die gesägt, auf der Säulenbohrmaschine gebohrt und von Hand mit Gewinde versehen werden.

Kein Fräs- und kein Drehteil. Die Bettplatte wird beim Händler auf Maß gesägt. Die Linearführung wird in fertiger Länge gekauft.

## 2 Prinzip

```
  Prozessrichtung +X  ───────────────────────────────────────────────►
   [Heizpatrone Ø10x250, 500 W, ≤ 380 °C]   Portal   [PETG-Tank am Servo-Schwenkarm,
    10 verzinnte Bänder à 4 mm                         10 Filzdochte Ø5 auf 17,30]
    Edelstahl dazwischen unbenetzt
   ═══ String auf PTFE, Bett = Stringbreite (Anlegekante), am Anfang geklemmt ═══
```

- **Lötwerkzeug:** Eine handelsübliche Heizpatrone Ø10 × 250 mm liegt quer über allen zehn Ribbons.
  - Der Mantel ist nur an zehn 4 mm breiten Bändern über den Ribbons verzinnt. Dort nimmt er wie eine Lötspitze Lot auf und gibt es ab.
  - Dazwischen bleibt der Edelstahl blank. Das normale Flussmittel aktiviert Edelstahl nicht, deshalb haftet dort kein Lot.
- **Aufhängung der Patrone:**
  - Sie hängt an einer **Pendelachse** an einem **senkrechten Linearschlitten** (MGN12-Set).
  - Sie liegt mit ihrem Eigengewicht auf dem String, im Wesentlichen dem der Schlittenplatte aus Flachstahl 60×10: **8,0 N**, gleich bei jeder Höhe.
  - Ein Servo hebt sie mit Hebel und Laufrolle an einem Stift an.
  - Abgesenkt steht die Rolle 0,5 mm unter dem Stift. Sie ist dann der Tiefenanschlag: Ohne String bleibt die Patrone über dem PTFE.
- **Flussmittel:**
  - Der Tank hängt direkt an einem gedruckten Schwenkarm auf dem Servohorn. Arm und Tankdeckel sind ein Teil.
  - Der Servo setzt die Filzdochte mit 0,5–1 mm Andruck auf. Die Dochte gleichen Höhenunterschiede selbst aus.
- **Rahmen, Antrieb, Steuerung und Ablauf** wie Rev B.

![Lite Gesamtansicht](../renders/final/hero.png)

## 3 Was gegenüber Rev B ersetzt wurde

| Rev B (Fräs-/Drehteil) | Lite | Fertigung Lite |
|---|---|---|
| Cu-Stegwalze Ø32 mit 10 Stegen, Patronenbohrung H7 | Standard-Heizpatrone Ø10 × 250, 500 W, 10 Bänder verzinnt | Kauf + Verzinnen |
| Walzenträger, Lagerschellen, 2 Hitzeschilde | Bügelträger Alu-Flachstab 30×5 + 2 Edelstahlwinkel 25×25×3 | Sägen/Bohren |
| Pendelbock + Zylinderstift | Passschulterschraube Ø6×10 direkt im Träger | Kauf |
| Hubeinheit mit gefräster Grundplatte und Adapter, Federbrücke, Zugfedern | Hubträger V-Slot 2020 + MGN12H-Set + Schlittenplatte Flachstahl (= Gewicht) | Kauf/Sägen/Bohren |
| zweite Hubeinheit für das Flussmittel | **Schwenkarm am Servo** (Arm = Tankdeckel) | Druck |
| Portalseitenplatten 8 mm gefräst | Ooznest Gantry Plate 127×88 + Säulen 2040 + Eckwinkel | Kauf |
| Stirnplatten, Motorhalter, Rollengabel, Fußadapter | Motor-/Umlenkrollenhalter PC-Druck mit Spannschraube, Gelenkfüße M6 | Druck/Kauf |
| Bettplatte 250 breit gefräst + FR4-Seitenanschlag | AlMg3 10 mm, Zuschnitt **182 −0,5/0 = Zellbreite** | Händlerzuschnitt + Bohren |
| Flussmitteltank Alu gefräst | Tank PETG-Druck (Dochtröhrchen, Faserspeicher) | Druck |
| Magnet-Klemmleiste mit Stahleinsatz | Flachstahl 10×3 + 2 Flachkopfschrauben M5 | Sägen/Bohren |
| Haube mit Absaugstutzen | Berührschutz Lochblech + mobiler Lötrauchabsauger | Kauf/Zuschnitt |
| Elektrik, Firmware | unverändert. Heizung 500 W, Firmware-Schalter `NLM_VARIANTE_LITE` | – |

Ergebnis:

- 21 Eigenfertigungspositionen, davon 8 aus Halbzeug und 13 gedruckt; 17 davon haben ein Zeichnungsblatt.
- Materialkosten ≈ 2,23 k€ netto, darin enthalten Lötrauchabsauger (≈ 180 €) und Berührschutz. Rev B kostet ≈ 2,9 k€.
- Der größte Posten ist die unveränderte Elektrik mit etwa 1,3 k€.

## 4 Entscheidungen

**L1 – Standard-Heizpatrone Ø10 × 250 mm, 500 W.**

- Für die zehn Ribbons auf 155,7 mm würden elektrisch 200 mm reichen.
- Die Halter müssen aber außerhalb des 182 mm breiten Strings sitzen. Mit 250 mm liegen sie bei ±113,5 mm.
- Ø10 × 250, 230 V ist eine Standardware ohne Sonderanfertigung, ca. 20 €. Drei Stück bestellen: Betrieb, Reserve, Verzinnungsversuche.
- Die Leistung ist 500 statt 400 W, weil die Bilanz nach dem Review etwa 280 W ergibt. Dazu MV-Grenze 75 % im E5CC.
- Upgrade: Patrone mit eingebautem Thermoelement und Schutzleiter, ca. 65 €, Sonderanfertigung.

**L2 – Selektiv verzinnte Bänder, 4 mm breit.**

- Breiter verzinnte Bänder würden mit dem Lotmeniskus neben dem Busbar die Silberfinger berühren. Deshalb nur 4 mm.
- Verzinnt wird mit Edelstahl-Lötwasser, bevorzugt auf Phosphorsäure-Basis. Kapton maskiert die Flächen dazwischen.
- Verzinnt wird **außerhalb der Maschine**. Danach wird die Patrone neutralisiert, mit hochgehaltenem Litzenende gewaschen, bei 120 °C getrocknet und die **Isolation gemessen**.
- Die Bandmitten werden kalt vom Festpunkt aus angezeichnet. Tabelle in Auslegung Kap. 5.
- Für eine andere Ribbonteilung reicht eine neu verzinnte Patrone.

**L3 – Thermoelement geklemmt, nicht geklebt.**

- Ein Mantelthermoelement Typ K Ø1,5 wird mit einer Edelstahl-Mini-Schlauchschelle auf den Mantel geklemmt, bei Y = +98 mm. Das liegt außerhalb der Zellbreite und 20 mm neben Band 10.
- Es kann sich nicht lösen und streift nicht in der Messingwolle.
- Der Offset zur Bandtemperatur wird einmal mit dem Kontaktthermometer kalibriert, auch unter Last.
- Dazu kommen der Regelkreisbruch-Alarm (LBA) des E5CC und ein Bimetall-Öffner im Keramikgehäuse. Damit wird auch ein loser oder defekter Fühler erkannt.

**L4 – „Federnd gelagert“: Schwerkraft auf einer Linearführung.**

- Das ist eine Feder mit Federrate null: Die Anpresskraft bleibt auch bei Höhenunterschieden konstant.
- Feinabstimmung mit Unterlegscheiben auf einem Gewindestift M6 (+). Eine Druckfeder ist als Option möglich.

**L5 – Festpunkt der Patrone.**

- Ein Edelstahl-Stellring sitzt innen am litzenseitigen Halter.
- Eine M3-Schraube durch den Halter in die Stirnseite des Stellrings erfüllt drei Aufgaben:
  - axialer Festpunkt,
  - Verdrehsicherung (Fühler und Litzen bleiben oben),
  - **Schutzleiteranschluss** mit Nickel-Kabelschuh und Nickel-Glasseideleitung.
- Am anderen Halter gleitet die Patrone frei. Die Wärmedehnung beträgt 1,4 mm.

**L6 – Bett genau so breit wie die Zelle.**

- Die Patrone ist ein glatter Zylinder. Ein Seitenanschlag würde sie anheben.
- Die Bettkanten (182 −0,5/0) sind deshalb die Anlegekante.
- Das Bett wird mit Messuhr am Portal auf ±0,2 mm eben ausgerichtet, passend zum Tiefenanschlag von 0,5 mm.

**L7 – Flussmittel am Schwenkarm statt eigener Hubeinheit.**

- Filzdochte sind selbst nachgiebig. Linearführung, Gewicht, Pendel und Hubträger entfallen.
- Der Servo stellt die Lage: Arbeitsstellung, angehoben (+23,6° = 25 mm) und Park.
- Füllmenge ≤ 20 ml.

**L8 – Geradheit der Patrone.**

- Kalt und warm prüfen, mit Glasplatte und Lineal bzw. zwei Prismen bei 370 °C.
- Die geradeste Patrone verwenden und in der besten Drehlage festlegen (L5).

**L9 – Elektrik wie Rev B.**

- Schütz K1 schaltet die Heizung allpolig, AL1 395 °C, FI/LS Typ A, NOT-HALT.
- Sollwerte **höchstens 380 °C**, weil der Abstand zur Abschaltung und zur Zündtemperatur von Isopropanol (≈ 399 °C) gewahrt bleiben muss.
- Heizung 500 W.
- Thermoelement-Eingang mit dem Ø1,5-Fühler.
- LBA auf die Abschaltkette legen.
- Bimetall am Bügelträger.
- Die Option Heizbett (K3) ist in der Lite-Elektrik nicht vorbereitet, lässt sich aber aus Rev B nachrüsten. Bei bleifreiem Lot ist das zu empfehlen.

**L10 – Firmware.**

- Gleicher Code. Der Schalter `NLM_VARIANTE_LITE` setzt die Standardwerte:

  | Parameter | Wert |
  |---|---|
  | Prozessgeschwindigkeit | 5 mm/s |
  | Absenken (margin_in) | 5 mm hinter der Zellkante |
  | Offsets | Fluss +85 / Patrone −83 mm |
  | Stringanfang x | 147 |
  | Servowinkel Patrone (auf / ab / Park) | 121 / 59 / 78° |
  | Servowinkel Fluss (auf / ab / Park) | 114 / 90 / 98° |
  | Reinigungshub | aus (5 mm, wenn aktiviert) |
  | TEMP_OK-Abbruch | nach 8 s |

- Kompilieren mit `--build-property "build.extra_flags=-DNLM_VARIANTE_LITE=1"`. Beide Varianten sind kompiliert.

## 5 Prozessfenster – was die Lite-Patrone kann und was nicht

Das Review hat gezeigt: Die blanke Edelstahlpatrone leitet die Wärme schlecht zur kleinen Kontaktstelle unter dem Ribbon. Die Auslegung ist korrigiert (Kap. 3).

- Als obere Abschätzung liegt die Kontaktstelle bei 5 mm/s 170–200 K und bei 3 mm/s 130–150 K unter der Fühlertemperatur.
- Der Lotmeniskus verbessert das in der Praxis, wie viel, zeigt nur der Versuch.

| Bedingung | Einschätzung |
|---|---|
| SnPb-Lot (183 °C), 3–5 mm/s, 370–380 °C | wahrscheinlich ausreichend |
| bleifreies Lot (217–221 °C) | grenzwertig → Bettvorwärmung oder Kupferringe |
| 10 mm/s | mit blanker Patrone nicht erreichbar |

**Freigabe vor dem Bau – Tischversuch** (½ Tag, ca. 60 €, Montage Kap. 0):

1. Zwei Patronen verzinnen.
2. Von Hand mit 8 N über einen Ausschuss-String ziehen, mit 3, 5 und 10 mm/s bei 370 °C.
3. Bewerten: Ablösetest, Lot neben den Ribbons, Zellkanten, Bänder nach 30 min.

Parallel wird die **Kupferring-Variante** getestet:

- 10 Ringe aus Installationsrohr Cu 12×1, Distanzhülsen aus Edelstahlrohr 12×1. Nur Rohrabschneider oder Säge, kein Drehteil.
- Der Spalt zum Mantel wird mit Lot gefüllt.
- Die Ringe stehen 1 mm erhaben wie die Stege der Walze. Die Patrone kann dann nicht mehr auf die Zellkante sinken, und das Kupfer verteilt die Wärme.

Der Bau lohnt mit der Variante, die 5 mm/s sicher lötet. Rahmen, Portal und Hubeinheit sind für beide gleich.

## 6 Vergleich Rev B ↔ Lite

| Kriterium | Rev B (Cu-Stegwalze) | Lite (Heizpatrone) |
|---|---|---|
| Fräs-/Drehteile | 24 (+ 5 Blechteile) | **0** |
| Eigenfertigung | 37 Positionen, CNC + Drehen | 21 Positionen: Säge/Bohrer + Druck |
| Materialkosten netto | ≈ 2,9 k€ | **≈ 2,2 k€** (inkl. Absauger) |
| Aufheizzeit | ≈ 8 min | **≈ 2–3 min** |
| Prozessgeschwindigkeit | 5–15 mm/s | **3–5 mm/s** (blank), mehr mit Cu-Ringen/Vorwärmung (Versuch) |
| Taktzeit je Seite | ≈ 3 min | ≈ 5–8 min |
| Temperatur an der Kontaktstelle | sehr gut (Kupfer, große Masse) | schwach (Edelstahlmantel) – Hauptrisiko |
| Andere Ribbonteilung | neue Walze drehen + Tank | neue Patrone verzinnen + Tank drucken |
| Bauzeit (Schätzung) | 2–3 Wochen | **3–5 Tage** |

**Empfehlung:**

1. Erst den Tischversuch machen.
2. Dann die Lite als ersten Prototyp bauen, um Prozessfenster, Flussmittel, Lot und Kraft schnell und billig zu ermitteln. Werkzeug: blanke Patrone oder Cu-Ringe, je nach Versuch.
3. Reicht die Taktzeit für die Serie nicht, wird nur das Lötwerkzeug durch die Rev-B-Walze ersetzt. Rahmen, Antrieb, Steuerung und Elektrik bleiben.

## 7 Risiken und offene Punkte

| Nr | Punkt | Maßnahme |
|---|---|---|
| R1 | Temperaturabfall an der Kontaktstelle | Tischversuch als Freigabe; 3–5 mm/s; Cu-Ringe, Bettvorwärmung |
| R2 | Haltbarkeit der Verzinnung | Reinigung nur bei Bedarf (Firmware), Bänder vor Pausen mit Lot benetzen, Standzeit im Versuch messen |
| R3 | Säure- und Chloridreste, Feuchte in der Patrone | Waschen mit hochgehaltenem Litzenende, trocknen bei 120 °C, Isolation ≥ 2 MΩ vor jedem Einbau, Chlorid-Wischtest |
| R4 | Patrone sinkt am Zellspalt auf die Zellkante (0,42 mm bei 4 mm Stützweite) | im Versuch Zellkanten prüfen (EL); Abhilfe Cu-Ringe oder Startkraft 4–5 N |
| R5 | Sicherheit: offene 380-°C-Patrone, Isopropanol | Berührschutz, Warnschild, Absaugung, ≤ 20 ml Flussmittel, Feuerlöscher, nie unbeaufsichtigt |
| R6 | Geradheit und Toleranz günstiger Patronen | Auswahl kalt und warm, Halterbohrung auf Istmaß |
| R7 | Lochbild der gekauften Portalplatte angenommen | Maßblatt prüfen, notfalls 4× Ø5,2 selbst bohren |

Weiter offen wie in Rev B: Ribbontyp, **Lotlegierung (SnPb oder bleifrei – entscheidet über das Prozessfenster)**, Flussmitteltyp und Ribbonüberstand (≥ 8 mm für die Klemmleiste).
