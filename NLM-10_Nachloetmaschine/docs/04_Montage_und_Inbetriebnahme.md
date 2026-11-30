# NLM-10 – Montage- und Inbetriebnahmeanleitung (Revision B)

Für: Werkstattmitarbeiter (Mechanik) und Elektrofachkraft · Stand 2026-11-30

Begleitdokumente:
- Stückliste `bom/NLM-10_Stueckliste.xlsx`
- Fertigungszeichnungen `cad/drawings/NLM-10_Fertigungszeichnungen.pdf`
- STEP/STL `cad/step`, `cad/stl`
- Elektrokonzept `electrical/Elektrokonzept.md` und Schaltplan `electrical/NLM10_Schaltplan.pdf`
- Firmware `firmware/README.md`

![Gesamtansicht](../renders/final/hero.png)

---

## 0 Sicherheit (vor Beginn lesen)

- **Heiße Oberflächen:** Die Lötwalze hat ≈ 370 °C, Hitzeschilde, Schellen und Walzenträger > 100 °C. Nach dem Ausschalten mindestens 30 min abkühlen lassen. Hitzeschutzhandschuhe bereitlegen. Warnschild „Heiße Oberfläche“ an Haube und Portal.
- **230 V:** Die Heizpatrone sitzt in einer berührbaren Metallwalze.
  - Schutzleiter an Walze (Hochtemperatur-Anschluss), Walzenträger, Portal, Rahmen und Bett **müssen** angeschlossen sein.
  - Die POM-Rollen isolieren, deshalb braucht das Portal einen eigenen PE-Leiter.
  - Die Heizung wird allpolig geschaltet.
  - Elektrische Inbetriebnahme nur durch eine Elektrofachkraft, mit Prüfprotokoll.
- **Brand:** Das Flussmittel enthält Isopropanol (Flammpunkt ≈ 12 °C, Zündtemperatur ≈ 399 °C).
  - AL1 des Reglers steht auf 395 °C, Sollwertgrenze 390 °C.
  - Tank nur kalt befüllen. Schwamm der Dochtkappe nur mit Flussmittel tränken, nicht mit IPA bei heißer Walze.
  - CO₂-Löscher und Löschdecke am Arbeitsplatz.
- **Dämpfe:** Lötrauchabsaugung (Aktivkohle-/Partikelfilter) an den Haubenstutzen Ø50 anschließen.
- **Bewegung:** Portal und Servohebel können Finger quetschen. Bei Arbeiten am Portal NOT-HALT drücken. Bei NOT-HALT bleiben die Servos versorgt (die Firmware hebt die Walze). Bei Stromausfall fallen die Werkzeuge ab.
- Vor dem Betrieb ist eine **Risikobeurteilung** durch Soltrac durchzuführen (Eigenbau-Maschine).

## 1 Werkzeuge und Messmittel

Werkzeuge:
- Innensechskant 1,5–6 mm (Kugelkopf), Gabelschlüssel 5,5/7/8/13 mm, Drehmomentschlüssel 1–10 Nm,
- Gewindebohrer M2/M3/M4/M5/M8, Helicoil-Satz M4, Senker 90°,
- Lötkolben, Heißluft, Schraubensicherung mittelfest, Bornitrid-Trennmittel, Lot + Flussmittel zum Verzinnen.

Messmittel:
- Messschieber, Bügelmessschraube 25–50, Stahlmaß 2 m, Haarlineal, Fühlerlehre, Messuhr mit Magnetstativ,
- Präzisions-Küchenwaage (0,1 g, ≥ 2 kg), Federwaage 0–20 N,
- Lötspitzen-Thermometer (z. B. Hakko FG-100), Thermoelement-Messgerät mit 3 Anlegefühlern Typ K,
- Multimeter, Installationstester (Elektrofachkraft).

## 2 Vorbereitung

### 2.1 Bestellung
Nach `bom/NLM-10_Stueckliste.xlsx`, Blätter je Lieferant:

| Blatt | Lieferant | Bezug |
|---|---|---|
| A | Ooznest | V-Slot-System, Antrieb |
| B | RS Components | Elektrik, Wärme, Normteile |
| C | Gemmel Metalle | Halbzeug |
| S | Sonstige | Servos, ESP32, PTFE-Gewebe, Kleinteile |

Bei Ooznest die Profile **mit M5-Stirngewinde** bestellen:
- beidseitig: zwei Laufschienen 2000 mm, Kettenauflage 2000 mm, zwei Portal-Quertraeger 314 mm,
- ohne Gewinde: fünf Rahmen-Quertraeger 270 mm.

**Vorher prüfen:**
- Busbarteilung am realen String nachmessen (Suniva ARTisun M10R: 17,30 mm). Falls abweichend: `cad/src/nlm10/params.py` (`BB_PITCH`) anpassen und Walze, Tank und Zeichnungen neu erzeugen.
- Heizpatrone: Durchmesser messen, unbeheizte Endzone ≤ 8 mm.

### 2.2 Teilefertigung
- **CNC-Frästeile:** STEP-Datei (`cad/step/teile`) ist maßgebend, Zeichnung und Bohrungstabelle dienen der Kontrolle.
- **Lötwalze NLM-401:**
  - Werkstoff CuTeP (CW118C).
  - Stegpositionen **kalt** nach Zeichnung bzw. Tabelle in `cad/kollisionspruefung.md`. Teilung 17,199 mm; warm liegen die Stege auf 17,30 mm.
  - Heizpatronenbohrung erst nach Lieferung der Patrone auf deren Istmaß reiben, Spiel 0,02–0,08 mm, Reibahle Ø12,5 in Überlänge.
  - Ausdrückbohrung Ø5 von vorn. Radiale TC-Bohrung Ø3,1 im massiven Vorderende.
  - Helicoil M4 (Edelstahl) in der vorderen Stirnseite für den PE-Anschluss.
  - Stege fein drehen (Rz ≤ 6,3). Freistiche **nicht** verzinnen.
- **Bettplatte NLM-104:**
  - kein CNC nötig, Bohrbild mit Schablone auf dem Bohrständer,
  - 9 Senkbohrungen nur über den Quertraegern 110/940/1770,
  - Stahleinsätze NLM-109 mit Epoxid plan einkleben.
- **Blechteile:**
  - Lagerschellen NLM-408/409 aus Edelstahl 1,5 mm, zweiteilig, über Dorn Ø26 bzw. Ø26,3 biegen,
  - Hitzeschilde NLM-406/410 aus Edelstahl 0,5 mm,
  - Haube NLM-204 aus Alu 2 mm.
- **3D-Druckteile** (STL in `cad/stl`, alle PC außer der Dochtkappe):

| Teil | Werkstoff | Infill | Druckorientierung (R2-37) |
|---|---|---|---|
| NLM-305 Federbrücke | PC (PC Blend) | 60 %, 4 Perimeter | liegend, Zugrichtung in der Schichtebene |
| NLM-306 Servohalter | PC | 60 %, 4 Perimeter | Plattenebene auf dem Druckbett |
| NLM-307 Hubhebel | PC | 100 % | flach |
| NLM-202/208 Riemenklemme | PC | 100 % | Zahnprofil oben, ohne Stützmaterial |
| NLM-205 Absaugstutzen, NLM-110 Stützklotz | PC | 40–60 % | stehend |
| NLM-702 Dochtkappe | PETG oder PP | 100 % | Öffnung oben |

PC: geschlossener Bauraum, Bett 110 °C, Düse 270–290 °C. Gewinde M4 in Druckteilen nicht schneiden, sondern Durchgangsschrauben mit Mutter verwenden.

### 2.3 Vortest Flussmitteltank (R2-30, vor dem Einbau)
1. Tank fertigen, 10 Dochte Ø5 × 24 einsetzen (Spitze 30° auf 2–3 mm Breite angeschrägt, Überstand unter dem Röhrchen 4 mm), Faserspeicher einlegen.
2. Deckel mit Silikonschnur Ø2 und 10 × M3 verschließen, 40 ml Flussmittel einfüllen.
3. Tank 24 h über einem Papierbogen hängen lassen:
   - kein Tropfen,
   - kein Leck an Deckel und Röhrchen,
   - danach müssen alle 10 Dochte beim Ziehen über Papier eine gleichmäßige Linie zeichnen.
4. Rückfallebene: 10 handelsübliche Flussmittelstifte in einem gedruckten Halter.

## 3 Montage

Anzugsmomente (Richtwerte): M2 0,3 Nm · M3 1 Nm · M4 2 Nm · M5 in Alu/Nutenstein 4 Nm · M5 Rollenachsen 3 Nm · M8 Stellfüße handfest + Kontermutter.

### 3.1 Rahmen
![Rahmen](../renders/final/m1_rahmen.png)
1. Je Quertraeger (5 × 2040 L = 270) vier Eckwinkel mit Nutensteinen lose vormontieren. Lage im Raster 110 / 525 / 940 / 1355 / 1770 mm ab Schienenende Motorseite.
2. Quertraeger zwischen die stehenden Laufschienen (2040 L = 2000) setzen und die Winkel in die **inneren** Nuten der Schienen klemmen. Außenflächen, obere und untere Nut der Schienen bleiben frei: dort laufen die Rollen.
3. **Eine** Stirnplatte NLM-101 an die Motorseite schrauben (4 × M5 in die Profilenden). Die zweite noch nicht: Das Portal wird von dieser Seite aufgeschoben.
4. Ausrichten auf ebener Werkbank, dann alle Winkel festziehen:
   - Schienenmittenabstand **290,0 ± 0,2 mm**,
   - Diagonalen gleich (± 1 mm),
   - Schienenoberkanten in einer Ebene (± 0,2 mm).
   Die vordere Schiene (Bedienseite) ist die Referenz.
5. Fußadapter NLM-103 unter die Quertraeger 110 / 940 / 1770 (je 2 Stück, Y ± 70), Stellfüße einschrauben. Die Unterkante des Rahmens muss ≥ 30 mm über dem Tisch liegen.
6. Kettenauflage (2040, liegend) mit **Senkschrauben** M5 an die Stirnplatte; die Köpfe liegen bündig unter dem Motorhalter. Stützklotz NLM-110 in der Mitte.

### 3.2 Bett
![Bett](../renders/final/m2_bett.png)
1. Isolierklötze NLM-105 auf die Quertraeger **110 / 940 / 1770** legen (je 3, Y −90 / 0 / +90).
2. Bettplatte auflegen und mit 9 × M5 × 16 Senkschrauben (DIN 7991) + Nutensteinen verschrauben:
   - Mitte (940) fest,
   - außen in den Langlöchern mittig und handfest + Schraubensicherung (Wärmedehnung bei Option Heizbett).
3. Auf den Quertraegern **525 und 1355** je 3 Stellschrauben M5 × 16 (Gewindestift mit Kontermutter) von unten durch einen Nutenstein gegen die Platte drehen. So die Ebenheit einstellen: Messuhr auf dem Portal (nach 3.4), Ziel ± 0,1 mm über die Stringlänge.
4. PTFE-Glasgewebe ab X = 280 mm blasenfrei aufkleben. Optionale Versuchsvariante: 1 mm Vollsilikon (60 Shore A) unter dem PTFE (siehe `06`).
5. **Seitenanschlag** NLM-112 (FR4 1,2 × 4 mm) hinten bei Y = +91,6 mm mit Silikonkleber auf das PTFE, über X 300…1600. Maximal 1,2 mm hoch, sonst stößt die Walze an.

### 3.3 Antrieb und Endschalter
![Antrieb](../renders/final/m3_antrieb.png)
1. Motorhalter NLM-106 an die Stirnplatte (4 × M5, Bohrbild Y 198/226 × Z −5/+45). Motor mit 4 × M3 × 8, Kabel nach unten.
2. Zahnscheibe auf die Motorwelle: Zahnbereich mittig auf Riemenebene Y = 175. Madenschraube auf die Wellenabflachung, mit Schraubensicherung.
3. Endschalter Omron SS-5GL2 mit 2 × M2 × 12 + Mutter direkt an die Innenseite der Stirnplatten (Bohrungen Ø2,4). Der Rollenhebel zeigt zur Maschinenmitte.

### 3.4 Portal
![Portal](../renders/final/m4_portal.png)
1. Seitenplatten NLM-201 vormontieren, je vier Rollen:
   - **oben:** Distanzhülse 6 mm + Passscheibe 1 mm,
   - **unten:** Exzenterhülse + Passscheibe 1 mm,
   - Achsschraube M5 × 35 von außen, Sicherungsmutter innen.
   Die Muttern jetzt anziehen, später sind sie schlecht zugänglich.
2. Portal-Quertraeger (2 × 2040 L = 314) mit M5 × 12 + Scheiben durch die Langlöcher in die Profilenden schrauben:
   - Quertraeger Löten bei **XG − 53**, Quertraeger Flussmittel bei **XG + 72** (Maß ab Plattenmitte),
   - Nennlage auf der Platte anreißen.
3. Portal von der Spannseite auf die Schienen schieben, Rollen in die obere und untere Nut. Dann die zweite Stirnplatte NLM-101 montieren.
4. Exzenter so weit drehen, bis die Rollen kein Spiel mehr haben, sich aber mit zwei Fingern drehen lassen. Das Portal muss sich über die ganze Länge gleichmäßig leicht schieben lassen (< 5 N). Quertraeger festziehen, Rechtwinkligkeit über die Diagonalen prüfen.
5. Umlenkrollenhalter NLM-107 an die Stirnplatte (Spannseite). Rollengabel NLM-111 mit Umlenkrolle (M5-Achse) in die Langlöcher (2 × M4), Spannschraube M5 × 40 durch die Lippe in die Gabel.
6. Riemen (9 mm Stahlcord):
   - ein Ende mit ≥ 8 Zähnen in das Zahnprofil der Riemenklemme NLM-202 legen,
   - um Zahnscheibe und Umlenkrolle führen, das zweite Ende auf Länge schneiden und ebenso einlegen,
   - Oberteil NLM-208 aufschrauben (2 × M5 in die Portalplatte),
   - mit der Spannschraube spannen: Obertrum in Feldmitte mit 5 N um 8–10 mm eindrückbar.
7. Kettenhalter NLM-203 und Klemmenkasten Hammond 1590B an der hinteren Seitenplatte. Kabeldurchführung (90 × 38) mit Kantenschutz.
8. Haube NLM-204 erst nach 3.7 auf 4 Abstandsbolzen M5 × 45 auf die Quertraeger. Absaugstutzen NLM-205 aufsetzen.

### 3.5 Hubeinheiten (2 × identisch)
![Hubeinheit](../renders/final/m5_hubeinheit.png)
1. Profilschiene MGN12 (100 mm) mit 4 × M3 × 10 mittig auf die Grundplatte NLM-301. Mit einem Winkel senkrecht zu den Langlöchern ausrichten.
2. Wagen MGN12H auf die Schiene schieben. **Den Wagen nie ohne Schiene abziehen, die Kugeln fallen heraus.**
3. Schlitten NLM-303 mit 4 × M3 × 10 auf den Wagen. Prüfung: Er läuft ohne Spiel und ohne Ruckeln über den ganzen Hub.
4. Anschlagklotz NLM-309 (2 × M4 von hinten) an die Grundplatte. Gehärtete Scheibe Ø8 als Anschlagfläche auf den Klotz kleben. Tiefenanschlagschraube M5 × 16 + Kontermutter in die Lasche des Schlittens.
5. **Nur Lötmodul:** Federbrücke NLM-305 (2 × M4 + Mutter), Augenschraube M5 mit Rändelmutter, Zugfeder zwischen Augenschraube und M4-Ringöse im Schlitten (Gewinde oben links).
6. Servo (DS3218 **180°**):
   - vor dem Einbau an der Steuerung auf „oben“ (Hebel senkrecht) fahren,
   - in den Servohalter NLM-306 setzen (4 × M4 + Mutter), Servohalter mit 2 × M4 an die Grundplatte,
   - Hubhebel NLM-307 mit Lager 623-2Z (M3 × 10) auf die runde Servoscheibe schrauben, Hebel senkrecht nach oben aufstecken.
7. Grundplatte mit 4 × M5 + Nutensteinen an die **+X-Seite** des jeweiligen Quertraegers. Höhe in 4.4.

### 3.6 Lötmodul
![Lötmodul Explosion](../renders/final/explode_solder.png)
1. **Walze vorbereiten:**
   - Stege mit Schleifvlies blank machen,
   - Walze auf ≈ 300 °C erwärmen (Heißluft oder später im Gerät) und die Stege mit Flussmittel und Lot verzinnen,
   - Freistiche sauber halten und nicht verzinnen.
2. Heizpatrone dünn mit Bornitrid einsprühen, von hinten (+Y) bis zum Anschlag einschieben.
3. Thermoelement Ø3 × 50 radial in die Bohrung (3-Uhr-Lage, vorn) bis zum Grund stecken und mit einem Edelstahl-Bindedraht um das Walzenende sichern. Die flexible Leitung außen am Hitzeschild nach oben führen.
4. PE:
   - Edelstahl-Stiftschraube M4 in das Helicoil der vorderen Stirnseite,
   - Nickel-Ringkabelschuh + Fächerscheiben,
   - Nickel/Glasseide-Leitung zur vorderen Keramikklemme auf dem Walzenträger.
5. Lagerschellen:
   - Unterteile unter die Walze bei Y ± 104,
   - Oberteile mit Steg und Fuß an den Walzenträger NLM-402 (2 × M4 je Schelle),
   - die Hitzeschilde NLM-406 (unten) und NLM-410 (oben) mit Distanzhülsen 3 / 5,5 mm dazwischen klemmen, die Schellenstege laufen durch die Schlitze,
   - Ohren verschrauben: **vorn klemmend** (Festlager), **hinten** mit Distanzhülse nicht klemmen (Loslager, Walze muss axial gleiten).
6. Keramikklemmen vorn (PE, TC-Kupplung) und hinten (Heizleiter), Bimetallschalter NLM-F41 bei Y +40 auf den Walzenträger. Heizleiter mit Glasseideschlauch auf die hintere Klemme, Zugentlastung mit Edelstahl-Bindedraht.
7. Pendelbock NLM-405 auf den Träger (2 × M5). Zylinderstift Ø6 × 24 durch Gabel und Pendelbock einpressen; der Bock läuft im Ø6-F7-Spiel.
   **Prüfung:** Das Modul pendelt frei. Pendelanschläge (2 × M4 im Schlitten) auf ± 1° einstellen, das sind ≈ 0,35 mm Spalt am Anschlag.
8. Von den Keramikklemmen eine freie Schlaufe (≥ 60 mm Hub-Reserve) aus hochflexibler Silikonleitung, TC-Ausgleichsleitung und PE durch die Kabeldurchführung zum Klemmenkasten. Walzenträger separat mit PE verbinden.

### 3.7 Flussmittelmodul
1. Tank nach Vortest (2.3) mit Deckel, zwei Abstandsbolzen M5 × 15 an den Tankträger NLM-505.
2. Pendelbock auf den Tankträger und mit Zylinderstift in die Gabel der zweiten Hubeinheit. Keine Ausgleichsfeder (Modulgewicht 6,4 N = 0,64 N je Docht).

### 3.8 Parkstation, Klemmleiste, Elektrik
![Parkstation](../renders/final/m7_park.png)
1. Reinigungswanne NLM-701 auf 2 FR4-Klötze bei X = 130 (2 × M4), mit Messingwolle füllen.
2. Dochtkappe NLM-702 bei X = 255 mit hitzefestem Doppelklebeband, darin der Zellstoffschwamm.
3. Klemmleiste NLM-703:
   - 1 mm Vollsilikon unten aufkleben,
   - Topfmagnete mit M4-Senkschrauben einschrauben (0,5 mm zurückgesetzt),
   - **Prüfung:** Ein Ribbonüberstand unter der Leiste muss sich erst mit ≥ 10 N herausziehen lassen (Federwaage).
4. Energiekette (1,2 m): Fixpunkt auf der Kettenauflage bei X = 900, beweglicher Anschluss am Kettenhalter.
5. Schaltschrank, Bedienpult und Klemmenkasten nach Schaltplan verdrahten (Elektrofachkraft). Bimetall -F10 in der K1-Kette, Servoverlängerungen 300 mm.

## 4 Inbetriebnahme

### 4.1 Mechanische Prüfung (stromlos)
- [ ] Portal über die volle Länge leichtgängig, Riemen läuft mittig auf Zahnscheibe und Umlenkrolle.
- [ ] Beide Hubeinheiten von Hand bis zum Anschlag heben: leichtgängig, Feder sicher eingehängt.
- [ ] Endschalter schalten hörbar, bevor die Portalplatte die Stirnplatte erreicht (Reserve ≥ 5 mm).
- [ ] Portal mit angehobenen Werkzeugen langsam über Klemmleiste und Parkstation schieben (≥ 5 mm Luft).

### 4.2 Elektrische Prüfung (Elektrofachkraft)
- [ ] PE-Durchgang < 0,3 Ω: Walze (am Helicoil-Anschluss), Walzenträger, beide Portalplatten, Rahmen, Bett, Schaltschrank.
- [ ] Isolationswiderstand Heizkreis ≥ 1 MΩ (nach dem Trockenheizen, siehe 4.5).
- [ ] FI-Test (Typ A). NOT-HALT-Test:
  - Heizung fällt **allpolig** ab,
  - Motor stromlos,
  - die Firmware hebt die Werkzeuge.
- [ ] Heizung startet nur über „HEIZUNG EIN“. Wiederanlaufsperre nach NOT-HALT und Netzwiederkehr.
- [ ] Bimetall -F10 abklemmen (simuliert Übertemperatur): K1 muss abfallen.

### 4.3 Firmware und Achsen
1. Firmware v1.1 nach `firmware/README.md` flashen.
2. Parameter `hd_enabled = 0` (ohne Niederhalter) setzen und prüfen.
3. Servo-Teach-in im Menü „Servo-Winkel“, je Modul:
   - **oben:** Hebel senkrecht, Modul 20 mm angehoben,
   - **unten:** Hebel ≈ 30° unter der Waagerechten, Lager ≥ 3 mm unter der Hubnase,
   - **Park:** Walze ≈ 2 mm über der Messingwolle, Dochte im Schwamm der Kappe.
4. Referenzfahrt (START). 1000 mm verfahren, nachmessen, `steps_per_mm` korrigieren.
5. Teach „Park“: Walze mittig über der Wanne. Teach „Stringanfang“: Walzenkontaktlinie auf die erste Zellkante. Offsets prüfen: `off_flux = +115`, `off_solder = −10`.

### 4.4 Höhe, Kraft, Parallelität
1. String (Ausschuss) einlegen. Grundplatten der Hubeinheiten in den Langlöchern so einstellen, dass der Wagen bei aufliegendem Werkzeug **mittig im Hub** steht: Lasche des Schlittens 5 mm über dem Anschlagklotz.
2. Tiefenanschlagschraube so einstellen, dass das Werkzeug ohne String **0,5 mm tiefer** als auf dem String steht. So fällt die Walze nie auf das PTFE. Kontern.
3. **Anpresskraft Lötmodul:**
   - Küchenwaage auf das Bett, Werkzeug kalt absenken,
   - Rändelmutter verstellen bis **8 N** (0,8 N je Ribbon; Federweg ≈ 35 mm),
   - in Heb- und Senkrichtung messen, der Unterschied soll < 0,5 N sein (Wälzführung).
4. Gleichmäßigkeit: Waage nur unter der linken, dann unter der rechten Walzenhälfte, Abweichung ≤ 15 %. Haarlineal auf die Stege: Spalt ≤ 0,05 mm.

### 4.5 Heizung und Temperaturmessplan (R2-31)
1. PID-Regler parametrieren:
   - Eingang Typ K, Ausgang SSR, Stellgrößengrenze 60 %,
   - SP-Grenze 390 °C,
   - AL1 = Absolutwert 395 °C + Fühlerbruch, AL2 = Band ± 10 K.
2. **Trockenheizen:** 120 °C 15 min (Feuchte aus der Patrone), Isolationsmessung, dann 250 °C 10 min, dann 370 °C.
3. Autotuning bei 370 °C, Walze in Parkstellung (schwebend).
4. Stegtemperatur an allen 10 Stegen messen (Lötspitzen-Thermometer), Offset notieren. Gleichmäßigkeit soll ± 10 K sein.
5. Nach 30 min bei 370 °C mit Anlegefühlern messen und die Grenzwerte prüfen:

| Messstelle | Grenzwert | bei Überschreitung |
|---|---|---|
| Servo-Gehäuse Lötmodul | < 55 °C | Schildbleche verlängern, Haube mit Absaugung betreiben |
| Walzenträger (Bimetall-Stelle) | Messwert notieren | Bimetall-Ansprechwert = Messwert + 30 K wählen |
| Schlitten/Wagen MGN12 | < 70 °C | wie Servo |
| Flussmitteltank-Wand | < 45 °C | Abstand / Schild |
| Portalplatte, POM-Rollen | < 60 °C | – |

### 4.6 Flussmittel
Tank **kalt** über die Einfüllöffnung mit Flussmittel füllen (Spritze, max. 40 ml). Dochte auf Papier prüfen: Alle zehn ziehen eine gleichmäßige Linie. Dochtkappe mit Flussmittel befeuchten.

### 4.7 Erster Durchlauf
1. **Kaltlauf** (Heizung aus): String einlegen, START. Prüfen:
   - Reihenfolge Absenken und Anheben,
   - kein Anstoßen an Zellkanten,
   - Flussmittellinien liegen auf den Ribbons.
2. **Heißlauf** auf Ausschuss-String mit Startparametern: 370 °C, 8 mm/s, 0,8 N je Ribbon.
3. Danach Abzugstest, EL und Sichtprüfung. Weiter nach `docs/06_Prozessoptimierung.md`.

## 5 Bedienung (Kurzanleitung)

1. HEIZUNG EIN, warten bis „Temp OK“ (≈ 4 min).
2. String einlegen: Am **Stringanfang** (Motorseite) liegen die Ribbonüberstände **oben**. Zellkante leicht an den Seitenanschlag legen, Klemmleiste auf die Überstände setzen.
3. START: Die Maschine fährt den Durchlauf. Am Ende fährt sie in die Parkstation und reinigt die Walze in der Messingwolle.
4. String **Ende über Ende wenden**, nicht um die Längsachse. Dann liegen auch auf der Rückseite die Überstände oben am Stringanfang, und die Walze läuft vom verlöteten zum freien Ribbonende.
5. Klemmleiste setzen, START.
6. Pausen > 15 min: Sollwert 250 °C. Feierabend: HEIZUNG AUS, Dochte bleiben in der Kappe.

**STOP** hebt sofort alle Werkzeuge und hält an. **NOT-HALT** schaltet Heizung und Antrieb ab, die Walze bleibt heiß.

## 6 Wartung

| Intervall | Tätigkeit |
|---|---|
| je String | automatische Reinigung in Messingwolle |
| täglich | Benetzung der Stege prüfen, ggf. Tip-Tinner. Flussmittelstand. Dochte. Klemmleiste und PTFE mit IPA reinigen (kalt) |
| wöchentlich | Messingwolle ausklopfen oder tauschen, Dochte tauschen, Riemenspannung und Rollenspiel |
| alle 50 Strings | Stegdurchmesser messen. Bei sichtbarer Abtragung an der Kontaktzone: vordere Schelle lösen, Walze um 30–60° weiterdrehen, Schelle klemmen. Bei > 0,3 mm Abtrag nachdrehen oder tauschen |
| monatlich | **PE-Durchgang Walze/Träger/Portal messen (< 0,3 Ω)**. Schienen MGN12 reinigen, einen Tropfen Öl (nicht über der Walze) |

## 7 Fehlersuche

| Symptom | Ursache | Abhilfe |
|---|---|---|
| Portal ruckelt | Exzenter zu fest, Riemen zu locker | Exzenter nachstellen, Riemen spannen, Motorstrom prüfen |
| Werkzeug hebt nicht an | Servo ohne 5 V, Winkel falsch, Hebel lose | Sicherung -F9, Servo-Teach-in, Hebelschrauben |
| Lauf bricht ab „TEMP_VERLOREN“ | Temperatur > 3 s außerhalb ± 10 K | Regler, TC-Kontakt, Stellgrößengrenze prüfen |
| Heizung schaltet nicht ein | NOT-HALT, AL1 (Übertemperatur/Fühlerbruch), Bimetall -F10 | Ursache beheben, HEIZUNG EIN |
| Walze ungleich warm | Patrone nicht voll eingeschoben, TC lose | Patrone bis Anschlag, TC bis Bohrungsgrund |
| Walze verdreht sich | vordere Schelle nicht geklemmt | Ohren-Schraube nachziehen |
| String wandert mit | Klemmleiste fehlt oder Kraft < 10 N | Klemmleiste setzen, Magnete/Silikon prüfen |
| Prozessfehlerbilder | siehe `docs/06_Prozessoptimierung.md`, Kap. 6 | |
