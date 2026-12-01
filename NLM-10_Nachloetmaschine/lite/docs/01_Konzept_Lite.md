# NLM-10 Lite – Konzept und Entscheidungen

Stand 2026-12-01. Ergänzt die Hauptvariante NLM-10 Rev B; diese bleibt unverändert.

## 1 Auftrag

Eine möglichst stark vereinfachte Variante der Nachlötmaschine ohne CNC- und Drehteile, die trotzdem gut funktioniert:

- keine Walze,
- stattdessen eine lange Heizpatrone, die mit hartem Flussmittel verzinnt wird,
- federnd gelagert und über alle Ribbons gleichzeitig gezogen.

Zelle wie Rev B: Suniva ARTisun M10R 10BB als Halbzelle, Busbarteilung 17,30 mm, String 14 × 91,9 mm ≈ 1312 mm.

**Fertigungsregel Lite:** Es gibt nur drei Teilearten.

- Kaufteile.
- 3D-Druckteile.
- Handfertigung aus Halbzeug: sägen, auf der Säulenbohrmaschine bohren, von Hand Gewinde schneiden.

Es gibt kein einziges Fräs- oder Drehteil. Die größte Platte (Bett) wird beim Händler auf Maß gesägt.

## 2 Prinzip

```
  Prozessrichtung +X  ───────────────────────────────────────────────►
   [Heizpatrone Ø10x250, 370-400 °C]   Portal   [PETG-Tank, 10 Filzdochte Ø5]
    10 verzinnte Bänder à 6 mm                    auf Teilung 17,30
    Edelstahl dazwischen unbenetzt
   ═══ String auf PTFE, Bett = Stringbreite, am Anfang geklemmt ═══
```

- Die Heizpatrone liegt quer über allen zehn Ribbons.
  - Der Mantel ist nur an zehn 6 mm breiten Bändern verzinnt, genau über den Ribbons.
  - Dort nimmt das Band Lot auf und gibt es wieder ab, wie eine Lötspitze.
  - Dazwischen bleibt der Edelstahl blank. Das normale Prozess-Flussmittel kann Edelstahl nicht aktivieren, deshalb haftet dort kein Lot und es tropft nichts auf die Zelle.
- Jedes Werkzeug hängt an einer **Pendelachse** an einem **senkrechten Linearschlitten**. Der Schlitten ist eine MGN12-Profilschiene mit Wagen.
  - Das Werkzeug liegt mit seinem Eigengewicht auf dem String.
  - Das Gewicht kommt hauptsächlich von der Schlittenplatte aus Flachstahl 60×10.
  - Ergebnis: 8,0 N an der Patrone und 5,3 N an den Dochten, gleich bei jeder Stringhöhe.
- Ein Servo hebt jedes Werkzeug mit einem Hebel und einer Laufrolle von unten an einem Stift an.
  - In Arbeitsstellung steht die Rolle 2 mm frei. Sie dient dann als Tiefenanschlag, falls kein String da ist.
- Rahmen, Antrieb, Steuerung und Ablauf entsprechen Rev B.

![Lite Gesamtansicht](../renders/final/hero.png)

## 3 Was gegenüber Rev B ersetzt wurde

| Rev B (Fräs-/Drehteil) | Lite | Fertigung Lite |
|---|---|---|
| Cu-Stegwalze Ø32 mit 10 Stegen, Patronenbohrung H7 | Standard-Heizpatrone Ø10 × 250, an 10 Bändern verzinnt | Kauf + Verzinnen |
| Walzenträger, Lagerschellen, 2 Hitzeschilde, Keramikklemme | Bügelträger Alu-Flachstab 30×5 + 2 Edelstahlwinkel 25×25×3 | Sägen/Bohren |
| Pendelbock + Zylinderstift | Passschulterschraube Ø6 direkt im Träger | Kauf |
| HE-Grundplatte, Wagenadapter, Federbrücke, Anschlagklotz, Zugfedern | Hubträger V-Slot 2020 + Schlittenplatte Flachstahl (= Gewicht) | Kauf/Sägen/Bohren |
| Hubhebel mit Hubnase | Druckhebel mit Kugellager-Rolle + eingepresster Zylinderstift | Druck/Kauf |
| Portalseitenplatten 8 mm gefräst | Ooznest Gantry Plate 127×88 + Säulen 2040 + Eckwinkel | Kauf |
| Stirnplatten, Motorhalter, Rollengabel, Fußadapter | Motor-/Umlenkrollenhalter gedruckt, Gelenkfüße M6 in Nutensteinen | Druck/Kauf |
| Bettplatte 250 breit gefräst + FR4-Seitenanschlag | Bettplatte AlMg3 10 mm, Zuschnitt **182 breit = Zellbreite** | Händlerzuschnitt + Bohren |
| Flussmitteltank Alu gefräst | Tank PETG gedruckt (Dochtröhrchen, Faserspeicher) | Druck |
| Magnet-Klemmleiste mit Stahleinsatz | Alu-Flachstab 10×3 + 2 Flachkopfschrauben M5 | Sägen/Bohren |
| Haube mit Absaugstutzen, Kettenauflage | entfällt (mobiler Lötrauchabsauger, Kette liegt auf der Werkbank) | – |
| Elektrik, Schaltschrank, Firmware | unverändert; Firmware mit Variantenschalter `NLM_VARIANTE_LITE` | – |

Ergebnis:

- 20 Eigenfertigungspositionen, davon 8 Handfertigungsteile (Säge/Bohrer) und 12 Druckteile.
- Materialkosten etwa 2,2 k€ netto statt 2,9 k€. Der größte Posten ist jetzt die unveränderte Elektrik mit etwa 1,3 k€.

## 4 Entscheidungen

**L1 – Standard-Heizpatrone Ø10 × 250 mm statt 200 mm.**

- Elektrisch würden 200 mm reichen: Die zehn Ribbons liegen auf 155,7 mm.
- Der String ist aber 182 mm breit. Die Halter müssen außerhalb liegen, weil sie die Patrone umschließen und unter ihre Unterkante reichen.
- Mit 250 mm sitzen die Halter bei Y ±113,5. Das sind 22 mm neben der Zellkante, und Stellringe sowie der Schutzleiteranschluss haben Platz.
- Ø10 × 250, 230 V, 400–500 W ist eine übliche Standardlänge (Formheizpatronen, Amazon/eBay/Fachhandel, ca. 15–25 €). Es ist keine Sonderanfertigung nötig.
- Bestellt werden drei Stück: eine für den Betrieb, eine Reserve und eine für Verzinnungsversuche.
- Beim Kauf prüfen: Ist-Durchmesser (Halterbohrung danach aufreiben), beheizte Länge ≥ 200 mm und Geradheit (siehe L8).

**L2 – Selektiv verzinnen, nicht die ganze Patrone.**

- Ist der Mantel durchgehend verzinnt, hängt zwischen den Ribbons Lot an der Patrone. Es berührt die Zellfinger oder tropft ab.
- Deshalb werden nur zehn Bänder je 6 mm verzinnt. Dazwischen wird mit Polyimidband (Kapton) abgeklebt. Verwendet wird ein Edelstahl-Lötwasser (säurehaltig).
- Danach wird die Patrone **gründlich neutralisiert und gewaschen**. Säurehaltiges Flussmittel darf nie an den String kommen.
- Die Bandmitten werden kalt um 0,57 % zur Mitte versetzt angezeichnet, damit sie bei 370 °C genau auf der Teilung 17,30 liegen. Die Tabelle steht in Auslegung Kap. 5.
- Edelstahl löst sich im Lot kaum, ähnlich wie die Eisenschicht einer Lötspitze. Der Mantel wird also nicht „aufgefressen“, wie es bei blankem Kupfer passieren würde.
- Entnetzt ein Band, wird es mit demselben Verfahren nachverzinnt.
- Für eine andere Zelle oder Ribbonteilung reicht eine neu verzinnte Patrone. Es muss keine neue Walze gedreht werden.

**L3 – Separates Thermoelement oben auf dem Mantel.**

- Günstige Patronen haben kein eingebautes Thermoelement.
- Ein Mantelthermoelement Typ K Ø1,5 wird in der Mitte **oben** auf den Mantel geklebt, zwischen die Bänder 5 und 6, mit Hochtemperatur-Keramikkleber.
- Die Oberseite berührt nie den String, und der Fühler misst dort, wo gelötet wird.
- Alternative: Das Thermoelement mit Edelstahl-Bindedraht am Patronenende befestigen und den Offset einmalig mit einem Kontaktthermometer kalibrieren.
- Patronen mit eingebautem Thermoelement gibt es nur als Sonderanfertigung (ca. 65 €). Damit ginge es ebenfalls.

**L4 – „Federnd gelagert“ als senkrechte Linearführung mit Schwerkraft.**

- Eine Feder bringt Kraftschwankungen mit sich: Bei ±2 mm Höhenunterschied und 0,3 N/mm sind es ±0,6 N.
- Die Schwerkraft auf einer reibungsarmen Linearführung ist eine Feder mit Federrate null. Die Anpresskraft bleibt konstant, ohne Feder, Federbrücke und Augenschraube.
- Die Schlittenplatte aus Flachstahl ist gleichzeitig Wagenadapter und Gewicht.
- Feinabstimmung:
  - Unterlegscheiben auf einem Gewindestift M6 oben in der Schlittenplatte (+).
  - Eine optionale Druckfeder (±).

**L5 – Pendel und MGN12 aus Rev B beibehalten.**

- Beides ist gekauft und hat sich in der Rev-B-Prüfung bewährt.
- Das Pendel gleicht ±1,5° Querneigung aus, also ±3 mm an den Haltern. Damit drückt die starre Patrone gleichmäßig auf alle zehn Ribbons.
- Ein reiner Schwenkhebel wäre ähnlich aufwendig, bräuchte aber eine eigene Lagerstelle und hätte mehr Spiel.

**L6 – Bett genau so breit wie die Zelle, kein Seitenanschlag.**

- Die Patrone ist ein glatter Zylinder. Ein Seitenanschlag über 0,4 mm Höhe würde sie anheben.
- Die Bettkanten bei 182 mm sind die Anlegekante: Der String wird bündig ausgerichtet, sicht- und fühlbar auf ±0,5 mm.
- Für andere Zellbreiten genügt ein neuer Zuschnitt.

**L7 – Hubmechanik.**

- Der Servo sitzt oben am Hubträger, 80 mm über der Patrone, also kühl.
- Der Hebel trägt eine Kugellager-Rolle und hebt einen seitlich eingepressten Zylinderstift Ø6 der Schlittenplatte an.
- Abgesenkt steht die Rolle 2 mm unter dem Stift. Das Werkzeug liegt dann frei auf, und die Rolle ist der Tiefenanschlag.
- Firmware und Ablauf (Teach-in der Servowinkel) sind wie in Rev B.

**L8 – Geradheit der Patrone.**

- Die Patrone ist starr. Weicht sie über die 156 mm Ribbonbreite um mehr als etwa 0,1 mm von der Geraden ab, berührt sie einzelne Ribbons schwächer.
- Die Patrone vor dem Verzinnen auf einer Glasplatte rollen und mit einer Fühlerlehre prüfen. Die geradeste verwenden.
- Ein Durchbiegen unter 8 N ist mit etwa 0,01 mm vernachlässigbar.

**L9 – Elektrik unverändert.**

- Schaltplan, Schütz K1 (Heizung allpolig), Alarm 395 °C, FI/LS Typ A und NOT-HALT bleiben wie in Rev B.
- Unterschiede:
  - Heizleistung 400–500 W statt 800 W (Strom 1,7–2,2 A).
  - Thermoelement-Eingang mit dem Ø1,5-Fühler.
  - Schutzleiter über eine Edelstahl-Mini-Schlauchschelle mit Ringkabelschuh an der Litzenseite des Patronenmantels.
  - Bimetall-Zweitschutz (Öffner) am Bügelträger. Die Schalttemperatur wird nach Messung gewählt, typisch 120–150 °C.
  - Option K3 (Heizbett) entfällt.
- Die Litzen der Patrone gehen in den Klemmenkasten Hammond 1590B auf dem Portal-Quertraeger und von dort durch die Energiekette.

**L10 – Firmware.**

- Gleicher Code. `config.h` hat einen Variantenschalter `NLM_VARIANTE_LITE`, der nur Standardwerte ändert:
  - Offsets Fluss +85 / Patrone −83 mm.
  - Stringanfang x = 147.
  - x_max 1680.
  - Servowinkel: auf 123°, ab 57°, Park 80°.
- Kompilieren:

  ```
  arduino-cli compile --fqbn esp32:esp32:esp32 --build-property "build.extra_flags=-DNLM_VARIANTE_LITE=1" firmware/NLM10_Steuerung
  ```

- Danach im Menü „Werkseinstellung“ laden. Beide Varianten sind kompiliert und geprüft.

## 5 Vergleich Rev B ↔ Lite

| Kriterium | Rev B (Cu-Stegwalze) | Lite (Heizpatrone) |
|---|---|---|
| Fräs-/Drehteile | 24 (+ 5 Blechteile) | **0** |
| Eigenfertigung | 35 Blätter, CNC + Drehen | 16 Blätter: 8 Säge-/Bohrteile + Druckteile |
| Materialkosten netto | ≈ 2,9 k€ | **≈ 2,2 k€** |
| Aufheizzeit | ≈ 8 min (1,5 kg Cu) | **≈ 2–3 min** |
| Temperaturkonstanz an der Kontaktstelle | sehr gut (Kupfer leitet nach, große Masse) | mäßig: 20–50 K Abfall unter Last → Sollwert höher / langsamer fahren |
| Lotreservoir je Ribbon | groß (Ø32-Steg) | klein (Band auf Ø10) |
| Kontaktlänge in Fahrtrichtung | länger (Ø32) | kürzer (Ø10) → kürzere Verweilzeit |
| Umstellung auf andere Zelle | neue Walze drehen + neuer Tank | neue Patrone verzinnen (≈ 20 € + 1 h) + neuer Tank (Druck) |
| Verschleißteil | Walze (Stege nacharbeiten) | Patrone (nachverzinnen / tauschen) |
| Bauzeit (Schätzung) | 2–3 Wochen inkl. Fertigung | **3–5 Tage** |

**Empfehlung:**

- Lite als ersten Prototyp bauen. Damit lassen sich Prozessfenster, Flussmittel, Lot, Kraft und Geschwindigkeit schnell und billig ermitteln.
- Reicht die Temperaturkonstanz nicht, steht Rev B bereit. Rahmen, Antrieb, Hubeinheiten-Konzept und Elektrik sind nahezu gleich; nur das Werkzeug wird getauscht.

## 6 Risiken und offene Punkte

| Nr | Punkt | Maßnahme |
|---|---|---|
| R1 | Temperaturabfall an der Kontaktstelle | Versuchsplan: Sollwert 370/390/410 °C × 5/7,5/10 mm/s, Ablösetest und Schliffbild. Option Heizbett 100 °C |
| R2 | Haltbarkeit der Verzinnung auf Edelstahl | Nach 50 Strings Bänder prüfen. Nachverzinnen dauert etwa 20 min. Mantelwerkstoff der gekauften Patrone erfragen (304/321/Incoloy – alle verzinnbar) |
| R3 | Reste von säurehaltigem Flussmittel | Waschanleitung (Montage Kap. 5): Sodalösung, Wasser, Isopropanol. Erst danach an den String |
| R4 | Geradheit/Toleranz günstiger Patronen | Auswahl auf der Glasplatte, Halterbohrung auf Istmaß |
| R5 | Thermoelement-Klebung löst sich | Zweites Thermoelement vorrätig. Alternative: Bindedraht am Patronenende + Offset |
| R6 | Lot benetzt mit der Zeit über die Bandränder hinaus | Bandränder mit Messingwolle sauber halten (Parkstation). Bei Bedarf Kapton erneut aufbringen und überschüssiges Lot abwischen |
| R7 | Stringlage ±1 mm ohne Anschlag | Bettkante als Anlegekante. Toleranz Band ±2,5 mm |

Weiter offen wie in Rev B: Ribbontyp, Lotlegierung, Flussmitteltyp und Ribbonüberstand am Stringanfang (≥ 8 mm für die Klemmleiste).
