# NLM-10 – Montage- und Inbetriebnahmeanleitung

Für: Werkstattmitarbeiter (Mechanik) und Elektrofachkraft · Stand 2026-11-30
Begleitdokumente: Stückliste `bom/NLM-10_Stueckliste.xlsx` · Fertigungszeichnungen `cad/drawings/NLM-10_Fertigungszeichnungen.pdf` · STEP/STL `cad/step`, `cad/stl` · Elektrokonzept `electrical/Elektrokonzept.md` + Schaltplan `electrical/NLM10_Schaltplan.pdf` · Firmware `firmware/README.md`

![Gesamtansicht](../renders/final/hero.png)

---

## 0 Sicherheit (vor Beginn lesen)

- **Heiße Oberflächen:** Die Lötwalze hat ≈ 370 °C, Hitzeschild und Wangen > 100 °C. Nach dem Ausschalten mindestens 30 min abkühlen lassen. Hitzeschutzhandschuhe bereitlegen.
- **230 V:** Die Heizpatrone sitzt in einer berührbaren Metallwalze. Schutzleiter an Walze, Portal, Rahmen und Bett **müssen** angeschlossen sein. Die POM-Rollen isolieren, deshalb braucht das Portal einen eigenen PE-Leiter in der Energiekette. Inbetriebnahme der Elektrik nur durch eine Elektrofachkraft, mit Prüfprotokoll.
- **Dämpfe:** Flussmittel- und Lötrauch absaugen (Lötrauchabsaugung mit Aktivkohle- oder Partikelfilter am Portal oder Arbeitsplatz).
- **Bewegung:** Portal (Riemenantrieb) und Servohebel können Finger quetschen. Bei Arbeiten am Portal NOT-HALT drücken.
- **Brand:** Flussmittel ist entzündlich (Isopropanol). Kein offener Behälter in der Nähe der heißen Walze, Tank nur kalt befüllen.
- Vor dem Betrieb ist eine **Risikobeurteilung** durch Soltrac durchzuführen (Eigenbau-Maschine).

## 1 Werkzeuge und Hilfsmittel

Innensechskantschlüssel 1,5–6 mm (Kugelkopf), Gabelschlüssel 7/8/13 mm, Drehmomentschlüssel 2–10 Nm, Gewindebohrer M2,5/M3/M4/M5/M8, Senker 90°, Messschieber, Bügelmessschraube 25–50, Stahlmaß 2 m, Wasserwaage oder Neigungsmesser, Messuhr mit Magnetstativ, Präzisions-Küchenwaage (0,1 g, ≥ 2 kg), Lötspitzen-Thermometer (z. B. Hakko FG-100), Multimeter, Installationstester (Elektrofachkraft), Lötkolben, Heißluft für Einschmelzmuttern, Schraubensicherung mittelfest, Hochtemperatur-Trennmittel (Bornitrid-Spray), Lot + Flussmittel zum Verzinnen.

## 2 Vorbereitung

### 2.1 Bestellung
Nach `bom/NLM-10_Stueckliste.xlsx`, Blätter je Lieferant (A Ooznest, B RS Components, C Gemmel Metalle, Sonstige). Bei Ooznest mitbestellen:
- **Zuschnitt mit M5-Gewinde an beiden Enden** für die beiden Laufschienen (2000 mm), die Kettenauflage (2000 mm) und die zwei Portal-Quertraeger (300 mm),
- die fünf Rahmen-Quertraeger (256 mm) **ohne** Gewinde.

### 2.2 Teilefertigung
- **CNC-Frästeile** (Platten, Blöcke): Maßgebend ist die STEP-Datei (`cad/step/teile`), Zeichnungen und Bohrungstabellen dienen der Kontrolle. Passungen (H7) und Gewinde stehen auf dem jeweiligen Blatt.
  Die drei Hubeinheiten **gemeinsam** fertigen: NLM-302, -303 und -304 brauchen den Wellenabstand 44,00 mm mit gleichem Programm und gleicher Aufspannung.
- **Drehteile:** Lötwalze NLM-401 (Kupfer). Heizpatronenbohrung Ø12,5 auf das **Istmaß der gelieferten Patrone** reiben, Ziel: Spiel 0,02–0,08 mm. Patrone erst ausmessen, dann reiben. TC-Bohrung Ø3,2 × 70 mit Überlängenbohrer, in mehreren Stufen entspanen. Stützstifte NLM-407.
- **Bettplatte NLM-104:** Kein CNC nötig. Bohrbild mit Bohrschablone (Papierausdruck 1:1 oder Anreißen) auf dem Bohrständer. Senkungen 90°. Stahleinsätze NLM-109 mit Epoxid plan einkleben.
- **Blechteil** Hitzeschild NLM-406: Zuschnitt + zwei 90°-Kantungen (Kante mit Schraubstock und Holzklotz ist ausreichend).
- **3D-Druckteile** (STL in `cad/stl`):

| Teil | Werkstoff | Infill | Hinweis |
|---|---|---|---|
| NLM-305 Federbrücke, NLM-306 Servohalter, NLM-307 Hubhebel | PC (PC Blend) | 60–100 %, 4 Perimeter | Bauraum geschlossen, Bett 110 °C. PC wegen Wärme (≈ 60–80 °C an der Lötmodul-Hubeinheit) |
| NLM-202 Riemenklemme, NLM-110 Stützklotz, NLM-606/607/608 Hülsen | PC oder PETG | 100 % | |
| NLM-501 Tank, NLM-502 Deckel, NLM-702 Dochtkappe | PETG (alternativ PP) | Boden/Wände 100 % | Tank auf Dichtheit prüfen: mit Isopropanol füllen, 1 h stehen lassen |
| NLM-801 Heißluft-Halter (Option) | PC | 60 % | |

## 3 Montage

Anzugsmomente (Richtwerte): M3 1 Nm · M4 2 Nm · M5 in Alu/Nutenstein 4 Nm · M5 V-Rollen-Achsen 3 Nm · M8 Stellfüße handfest + Kontermutter.

### 3.1 Rahmen
![Rahmen](../renders/final/m1_rahmen.png)
1. Je Quertraeger (5 × 2040 L = 256) vier Winkel mit Hammermuttern lose vormontieren, Lage nach X-Raster 110 / 525 / 940 / 1355 / 1770 mm ab Schienenende Motorseite.
2. Quertraeger zwischen die stehenden Laufschienen (2040 L = 2000) setzen und die Winkel in die **inneren** Nuten der Schienen klemmen. Die äußeren Flächen und die obere und untere Nut der Schienen bleiben frei: Dort laufen die Rollen.
3. Stirnplatte Motorseite NLM-101 anschrauben (4 × M5 in die Profilenden). Stirnplatte Spannseite NLM-102 **noch nicht montieren**: Das Portal wird später von diesem Ende aufgeschoben.
4. Ausrichten auf einer ebenen Werkbank:
   - Schienenmittenabstand 276,0 ± 0,2 mm an allen Quertraegern,
   - Diagonalen gleich (± 1 mm),
   - Schienenoberkanten in einer Ebene (Wasserwaage quer an jedem Quertraeger, ± 0,2 mm).
   Dann alle Winkel festziehen.
5. Fußadapter NLM-103 unter die Quertraeger bei 110 / 940 / 1770 (je 2 Stück, Y ± 70), Stellfüße einschrauben. Die Unterkante Rahmen muss **≥ 30 mm** über dem Tisch liegen, sonst schleifen die unteren Rollen.
6. Kettenauflage (2040 L = 2000, liegend) an die Stirnplatten schrauben, Stützklotz NLM-110 in der Mitte unterlegen.

### 3.2 Bett
![Bett](../renders/final/m2_bett.png)
1. Isolierklötze NLM-105 (15 Stück) auf die Quertraeger legen (Y −90 / 0 / +90).
2. Bettplatte NLM-104 auflegen und mit 15 × M5 × 16 Senkschrauben (DIN 7991) und Hammermuttern verschrauben. Mittlerer Quertraeger fest, die anderen in den Langlöchern **mittig und nur handfest + Schraubensicherung**, damit die Platte sich bei Option Heizbett dehnen kann.
3. Ebenheit mit Messuhr auf dem Portal prüfen (nach 3.4), Ziel ± 0,1 mm über die Stringlänge. Bei Bedarf Isolierklötze unterlegen (Folie 0,05/0,1 mm).
4. PTFE-Glasgewebe ab X = 266 mm blasenfrei aufkleben: Schutzpapier schrittweise abziehen, mit Rakel andrücken. Die Parkstation (X < 266) bleibt blank.

### 3.3 Antrieb und Endschalter
![Antrieb](../renders/final/m3_antrieb.png)
1. Motorhalter NLM-106 an die Stirnplatte Motorseite (4 × M5). Motor mit 4 × M3 × 8 anschrauben, Anschlusskabel nach unten.
2. Zahnscheibe auf die Motorwelle: Zahnbereich mittig auf Riemenebene Y = 168. Madenschraube auf die Wellenabflachung, mit Schraubensicherung.
3. Endschalter (Rollenhebel) mit 2 × M2,5 direkt an die Innenseite der Stirnplatten (Y = 154, Z = 68). Der Hebel zeigt zur Maschinenmitte.

### 3.4 Portal
![Portal](../renders/final/m4_portal.png)
1. Seitenplatten NLM-201 vorbereiten, je vier Rollen:
   - **oben** mit Distanzhülse 6 mm + 1 mm Passscheibe,
   - **unten** mit Exzenterhülse + 1 mm Passscheibe.
   Achsschrauben M5 × 35 von außen, Sicherungsmutter innen.
2. Portal-Quertraeger (2 × 2040 L = 300) mit M5 × 12 + Scheiben durch die Langlöcher in die Profilenden schrauben: Quertraeger Flussmittel bei XG + 75, Quertraeger Löten bei XG − 40 (Maß ab Plattenmitte). Erst handfest.
3. Das Portal von der Spannseite auf die Schienen schieben, Rollen in die obere und untere Nut. Dann Stirnplatte Spannseite NLM-102 montieren.
4. Exzenter einstellen: so weit drehen, bis die Rollen kein Spiel mehr haben, sich aber mit zwei Fingern gegen leichten Widerstand drehen lassen. Das Portal muss sich über die ganze Länge gleichmäßig leicht schieben lassen (< 5 N). Dann Quertraeger festziehen (Portal rechtwinklig: Diagonalen messen).
5. Umlenkrollenhalter NLM-107 + Umlenkrolle montieren.
6. Riemen (9 mm Stahlcord):
   - ein Ende in der Riemenklemme NLM-202 einklemmen,
   - um die Zahnscheibe und die Umlenkrolle führen,
   - das zweite Ende auf Länge schneiden und ebenfalls einklemmen.
   Mit der Spannschraube spannen, bis sich das Obertrum in der Mitte mit ca. 5 N um ≈ 8–10 mm eindrücken lässt.
7. Energiekettenhalter NLM-203 und Klemmenkasten (Hammond 1590B) an der hinteren Seitenplatte. Kante des Durchbruchs (Kabeldurchführung) mit Kantenschutz versehen.

### 3.5 Hubeinheiten (3 × identisch)
![Hubeinheit](../renders/final/m5_hubeinheit.png)
1. Vier Flanschgleitlager in den Führungsblock NLM-302 einpressen, je Bohrung eins von oben und eins von unten (Schraubstock mit Schutzbacken).
2. Wellen Ø8 × 80 in den Schlitten NLM-303 stecken, mit M4-Gewindestiften klemmen.
3. Wellen durch die Lager führen, Kopfleiste NLM-304 aufsetzen und klemmen.
   **Prüfung:** Der Schlitten gleitet ohne Klemmen über 25 mm Hub. Klemmt er, Gewindestifte der Kopfleiste lösen, Schlitten hin- und herbewegen und neu klemmen.
4. Tiefenanschlagschraube M5 × 20 mit Kontermutter in die Kopfleiste (vorerst weit herausgedreht).
5. Führungsblock mit 4 × M5 × 16 von hinten an die Grundplatte NLM-301 schrauben.
6. Federbrücke NLM-305 (2 × M4) montieren, Augenschraube M5 mit Rändelmutter einsetzen, Zugfeder zwischen Augenschraube und M4-Ringöse im Schlitten einhängen.
7. Servo:
   - **vor dem Einbau** an der Steuerung auf den Winkel „oben“ fahren (siehe 4.3),
   - in den Servohalter NLM-306 setzen, Servohalter mit 2 × M4 an die +Y-Seite des Führungsblocks,
   - Hubhebel NLM-307 mit Kugellager 623 auf die runde Metall-Servoscheibe schrauben und so aufstecken, dass der Hebel **senkrecht nach oben** steht.
8. Die Grundplatte mit 4 × M5 + Hammermuttern an den Portal-Quertraeger schrauben:
   - Lötmodul und Flussmittelmodul auf die **+X-Seite** (Prozessrichtung),
   - Niederhalter auf die **−X-Seite**, um 180° gedreht (Servo zeigt dann zur Bedienseite).
   Höhe: Pendelachse 108 mm über Rahmenunterkante. Endgültig in 4.4 einstellen.

### 3.6 Lötmodul
![Lötmodul Explosion](../renders/final/explode_solder.png)
1. **Walze vorbereiten:**
   - Stege mit feinem Schleifvlies blank machen,
   - mit Flussmittel und Lot verzinnen (Heißluft oder großer Lötkolben, Walze vorgewärmt). Die Freistiche zwischen den Stegen dürfen kein Lot annehmen.
2. Heizpatrone dünn mit Bornitrid-Trennmittel einsprühen (erleichtert späteres Ziehen) und bis zum Anschlag in die Walze schieben, Anschlussleitungen auf der +Y-Seite.
3. Thermoelement Ø3 bis zum Bohrungsgrund (70 mm) einschieben. Direkt am Walzenende mit Radius ≥ 6 mm um 90° nach oben biegen.
4. Stützstifte NLM-407 (M4) in beide Stirnseiten schrauben (12-Uhr-Position).
5. Wangen NLM-403 (vorn, Festlager, M3-Klemmschraube) und NLM-404 (hinten, Loslager, **nicht** klemmen) auf die Stifte schieben und an den Walzenträger NLM-402 schrauben. Hitzeschild NLM-406 mit 2 Abstandsbolzen M4 am Träger.
6. Pendelbock NLM-405 auf den Träger (2 × M5), mit der Passschulterschraube Ø6 × 20 in die Pendelgabel des Schlittens.
   **Prüfung:** Das Modul pendelt frei um ± 2°, die Anschlagschrauben M4 begrenzen.
7. Anschlussleitungen und Thermoelement senkrecht hoch, mit Glasseide-Schlauch geschützt, durch den Durchbruch der hinteren Portalplatte zum Klemmenkasten:
   - Keramikklemme für die Heizleitungen,
   - Thermoelement-Miniaturstecker,
   - **PE-Leitung mit Ringöse M4 an die Walze (Gewinde 9-Uhr-Position hinten).**
   20 mm Schlaufe für den Hub lassen.

### 3.7 Flussmittelmodul
1. Dochte 5 × 5 × 40 aus Filzplatte schneiden, Spitze 30° anschrägen und von unten in die Schächte drücken. Überstand 4 mm.
2. Tank mit Faserwatte füllen, sodass die Dochtenden in der Watte stecken.
3. Einschmelzmuttern M5 in den Deckel, Silikondichtschnur Ø2 in die Fuge legen, Deckel mit 8 Schrauben aufschrauben.
4. Pendelbock aufschrauben und mit der Passschulterschraube einhängen.

### 3.8 Niederhaltermodul
1. Kugellager 625-2Z mit DIN 7984 M5 × 10 und Passscheibe an die Wippen NLM-603 schrauben. Das Lager muss frei drehen, die Scheibe liegt nur am Innenring an.
2. Welle Ø8 × 204 durch:
   - eine Seitenplatte,
   - die Hülse 6,
   - Wippe, Hülse 12, Wippe … (9 × Hülse 12),
   - die Hülse 18 und die zweite Seitenplatte.
   Die Rollen liegen danach mittig auf den Ribbonpositionen (Raster 18 mm, Prüfmaß).
3. Federleiste NLM-605 mit Druckfedern und M3-Führungsschrauben zwischen die Seitenplatten schrauben, Träger NLM-601 aufsetzen, Pendelbock montieren und einhängen.

### 3.9 Parkstation, Klemmleiste, Elektrik
![Parkstation](../renders/final/m7_park.png)
1. Reinigungswanne NLM-701 (2 × M4) bei X = 130 auf das Bett, mit Messingwolle füllen. Dochtkappe NLM-702 bei X = 245 mit hitzefestem Doppelklebeband, mit Zellstoffschwamm.
2. Klemmleiste NLM-703: Silikonstreifen unten aufkleben, Topfmagnete mit M4-Senkschrauben einschrauben.
3. Energiekette: Fixpunkt auf der Kettenauflage bei X = 900, beweglicher Anschluss am Kettenhalter des Portals.
   Leitungen:
   - Heizung 3 × 1 mm² Silikon (L, N, PE),
   - separater PE für das Portal,
   - Thermoelement-Ausgleichsleitung Typ K,
   - 3 Servoleitungen.
4. Schaltschrank und Bedienpult nach `electrical/NLM10_Schaltplan.pdf` verdrahten (Elektrofachkraft).

## 4 Inbetriebnahme

### 4.1 Mechanische Prüfung (stromlos)
- [ ] Portal über die volle Länge leichtgängig, kein Rattern, Riemen läuft mittig auf Zahnscheibe und Umlenkrolle.
- [ ] Alle drei Hubeinheiten von Hand bis zum Anschlag heben: gleichmäßig, ohne Klemmen, Federn hängen sicher.
- [ ] Endschalter schalten hörbar, bevor die Portalplatte die Stirnplatte erreicht (Reserve ≥ 5 mm).
- [ ] Kollisionsfreiheit: Portal mit angehobenen Werkzeugen langsam über Klemmleiste und Parkstation schieben.

### 4.2 Elektrische Prüfung (Elektrofachkraft)
- [ ] Schutzleiterdurchgang: Walze, Portal (beide Seitenplatten), Rahmen, Bettplatte, Schaltschrank < 0,3 Ω.
- [ ] Isolationswiderstand Heizkreis ≥ 1 MΩ. Neue Heizpatronen können Feuchte gezogen haben: siehe 4.5.
- [ ] RCD-Auslösetest, NOT-HALT:
  - Heizung fällt ab,
  - Motor stromlos,
  - die Firmware hebt die Werkzeuge.
- [ ] Heizungsfreigabe nur über Taster „HEIZUNG EIN“. Nach NOT-HALT oder Netzwiederkehr bleibt die Heizung aus.

### 4.3 Firmware und Achsen
1. Firmware nach `firmware/README.md` flashen (Arduino IDE, Board ESP32-DevKitC).
2. Servo-Teach-in im Menü „Servo-Winkel“ für jedes Modul:
   - **oben** = Hebel senkrecht, Modul 20 mm angehoben,
   - **unten** = Hebel ≈ 30° unter der Waagerechten, Lager berührt die Hubnase **nicht** mehr (≥ 3 mm Luft, wenn das Werkzeug auf dem String liegt).
3. Referenzfahrt (START). Dann im Menü 1000 mm verfahren und nachmessen, `steps_per_mm` korrigieren.
4. Teach „Park“: Walze mittig über der Reinigungswanne. Teach „Stringanfang“: Walzenkontaktlinie auf erste Zellkante eines eingelegten Strings.

### 4.4 Kraft, Höhe, Parallelität
1. String (Ausschuss) einlegen. Hubeinheit-Grundplatte in der Höhe so einstellen, dass mit aufliegendem Werkzeug der Spalt Kopfleiste–Führungsblock **3 ± 1 mm** beträgt (Lehrenblock 3 mm).
2. Tiefenanschlagschraube so einstellen, dass das Werkzeug ohne String **0,5 mm tiefer** als auf dem String stehen bleibt. So kann die Walze nie auf das PTFE fallen. Kontern.
3. **Anpresskraft** mit der Küchenwaage auf dem Bett (Werkzeug kalt):
   - Rändelmutter der Augenschraube verstellen,
   - Startwerte: Lötwalze 8 N (0,8 N je Ribbon; Lötmodul wiegt ≈ 17,9 N → Feder ≈ 10 N), Flussmittel 2–3 N (Modul ≈ 3,4 N, sehr weiche oder keine Feder), Niederhalter ohne Ausgleichsfeder ≈ 7 N (≈ 0,7 N je Rolle; mehr Kraft durch Zusatzgewicht auf dem Träger).
4. Gleichmäßigkeit: Waage nur unter der linken, dann unter der rechten Walzenhälfte. Abweichung ≤ 15 %, sonst Pendel auf Leichtgängigkeit prüfen.

### 4.5 Heizung
1. PID-Regler nach Elektrokonzept parametrieren:
   - Eingang Typ K,
   - Ausgang SSR,
   - AL1 = absolute Obergrenze 420 °C + Fühlerbruch,
   - AL2 = Band ± 10 K (TEMP_OK).
2. **Erstes Aufheizen:** Sollwert 120 °C, 15 min halten (Feuchte aus der Patrone). Dann 250 °C 10 min, dann 370 °C.
3. Autotuning bei 370 °C (Walze in Parkstellung, frei).
4. Stegtemperatur mit Lötspitzen-Thermometer an allen 10 Stegen messen. Die Abweichung zum Sollwert notieren (Offset). Gleichmäßigkeit soll ± 10 K sein.
5. Stege nachverzinnen.

### 4.6 Flussmittel
Tank **kalt** über die Einfüllöffnung mit Flussmittel füllen (Spritze, ca. 40 ml), Watte vollsaugen lassen. Dochte am Rand eines Papierstreifens prüfen: Alle zehn müssen gleichmäßig eine feuchte Linie ziehen. Dochtkappe befeuchten.

### 4.7 Erster Durchlauf
1. **Kaltlauf** (Heizung aus): String einlegen, START. Prüfen:
   - Reihenfolge Absenken und Anheben,
   - kein Anstoßen an Zellkanten,
   - Flussmittellinien liegen auf den Ribbons.
2. **Heißlauf** auf Ausschuss-String mit Startparametern: 370 °C, 8 mm/s, 0,8 N je Ribbon.
3. Danach Abzugstest, EL und Sichtprüfung. Weitere Optimierung nach `docs/06_Prozessoptimierung.md`.

## 5 Bedienung (Kurzanleitung)

1. HEIZUNG EIN, warten bis „Temp OK“ (≈ 5 min).
2. String einlegen. Am **Stringanfang** (Motorseite) liegen die Ribbonüberstände **oben**.
   Ausrichtung quer nach Markierung, Klemmleiste auf die Überstände setzen.
3. START: Die Maschine fährt den Durchlauf, hebt am Ende alle Werkzeuge und fährt in die Parkstation (Walzenreinigung).
4. String **Ende über Ende wenden**, nicht um die Längsachse. Die zweite Seite liegt dann wieder mit ihren Überständen oben am Stringanfang, und die Werkzeuge laufen auf beiden Seiten vom verlöteten zum freien Ribbonende.
   Wenden mit zwei Wendebrettern (Sandwich) oder zu zweit.
5. Klemmleiste setzen, START.
6. Pausen > 15 min: Sollwert auf 250 °C senken (Stege verzinnt lassen).
   Feierabend: HEIZUNG AUS, Dochte bleiben in der Kappe.

**STOP** hebt sofort alle Werkzeuge und hält an. **NOT-HALT** schaltet Heizung und Antrieb ab. Die Walze bleibt heiß.

## 6 Wartung

| Intervall | Tätigkeit |
|---|---|
| je String | automatische Reinigung in Messingwolle (Firmware) |
| täglich | Stege auf Benetzung prüfen, ggf. mit Tip-Tinner reaktivieren. Flussmittelstand. Dochte auf Verkrustung prüfen. Klemmleiste und PTFE reinigen (IPA) |
| wöchentlich | Messingwolle ausklopfen oder tauschen. Dochte tauschen. Riemenspannung und Rollenspiel prüfen |
| alle 50 Strings | Stegdurchmesser messen (Verschleiß). Bei > 0,3 mm Abtrag Walze nachdrehen oder tauschen |
| monatlich | Gleitlager und Wellen der Hubeinheiten reinigen (trocken laufen lassen, kein Öl in der Nähe der Walze). PE-Durchgang prüfen |

## 7 Fehlersuche

| Symptom | Ursache | Abhilfe |
|---|---|---|
| Portal ruckelt | Exzenter zu fest, Riemen zu locker, Schrittverluste | Exzenter nachstellen, Riemen spannen, Motorstrom am TMC2209 prüfen |
| Werkzeug hebt nicht an | Servo ohne 5 V, Winkel falsch, Hebel lose | Sicherung -F9, Servo-Teach-in, Hebelschrauben |
| „Temp nicht OK“ | Regler noch nicht im Band, AL2 falsch parametriert | warten oder Bandbreite/Alarmtyp prüfen |
| Heizung schaltet nicht ein | NOT-HALT gedrückt, AL1 ausgelöst (Übertemperatur/Fühlerbruch) | Ursache beheben, HEIZUNG EIN drücken |
| Walze ungleich warm | Patrone nicht mittig/voll eingeschoben, TC lose | Patrone bis Anschlag, TC bis Bohrungsgrund |
| String wandert mit | Klemmleiste fehlt | Klemmleiste setzen |
| Dochte trocken | Tank leer, Watte ohne Kontakt zu Dochten | nachfüllen, Dochte weiter einschieben |
| Prozessfehlerbilder | siehe `docs/06_Prozessoptimierung.md`, Kap. 6 | |
