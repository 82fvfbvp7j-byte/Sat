# NLM-10 Lite – Tischversuch, Montage, Verzinnen, Inbetriebnahme (Revision L1)

Stand 2026-12-01.

- Maße: `cad/drawings/NLM-10L_Fertigungszeichnungen.pdf`. Maßgebend sind die STEP-Dateien in `cad/step/teile/`.
- Teilenummern: L-xxx = Eigenfertigung, K-xxx = Kaufteil (`bom/NLM-10L_Stueckliste.xlsx`).
- Elektrik und Firmware wie NLM-10 Rev B (`../electrical/`, `../firmware/`), mit den Unterschieden aus Konzept L9/L10.

![Explosionsdarstellung](../renders/final/explode.png)

## 0 Tischversuch vor der Bestellung (Freigabe)

Aufwand etwa ½ Tag, rund 60 €. Ziel: nachweisen, dass die verzinnte Patrone mit 5 mm/s sicher lötet (Review RL-01, Konzept Kap. 5).

1. Zwei Patronen beschaffen, je 3–4 Bänder nach Kap. 4 verzinnen, waschen und die Isolation messen.
2. Prüfaufbau:
   - Patrone an einem vorhandenen PID-Regler mit FI und Schutzleiter.
   - Fühler wie in Kap. 4.7 geklemmt.
   - Ausschuss-String auf einer Alu-Platte mit PTFE.
3. Die Patrone mit etwa 8 N (Gewicht 0,8 kg) von Hand über den String ziehen: 370 und 380 °C, jeweils 3, 5 und 10 mm/s (Lineal und Stoppuhr).
4. Bewerten:
   - Ablösetest jedes Ribbons, Ziel ≥ 1 N/mm.
   - Lot neben den Ribbons.
   - Zellkanten unter der Lupe oder im EL-Bild.
   - Bänder nach 30 min bei 370 °C und 20 Abstreifhüben in Messingwolle.
5. Parallel die Kupferring-Variante testen:
   - Ringe aus Cu-Rohr 12×1, 6 mm lang, mit dem Rohrabschneider.
   - Distanzhülsen aus Edelstahlrohr 12×1.
   - Die Patrone unter den Ringen verzinnen, dann Ringe und Hülsen aufschieben und warm verlöten.

**Weiter nur, wenn mindestens 5 mm/s sicher löten** (blanke Patrone oder Cu-Ringe). Das Ergebnis, die Lotlegierung und den Sollwert ins Versuchsprotokoll eintragen.

## 1 Werkzeug und Material

| Wofür | Werkzeug |
|---|---|
| Profile, Flachstäbe, Winkel ablängen | Kapp- oder Bandsäge mit Alu/Stahl-Blatt, Feile |
| Bohrungen | Säulenbohrmaschine; Handbohrmaschine mit gedruckter Bohrlehre (Bettplatte); HSS-Co-Bohrer 2,5–10; Stufenbohrer; Rundfeile; Kegelsenker 90° |
| Gewinde M3/M4/M5/M6 | Handgewindebohrer, Windeisen, Schneidöl |
| Lage der Bohrungen | Anreißen (Höhenreißer, Körner) oder gedruckte Bohrlehre aus dem STEP |
| Druckteile | FDM-Drucker, **PC** für alle Halter, Hebel und den Arm; PETG für Tank und Wannen |
| Verzinnen | Prüfaufbau mit PID und FI, Edelstahl-Lötwasser (Phosphorsäure-Basis), Pinsel, Lötdraht, Kapton 10 mm, Schleifvlies P240, Natronlösung, Silikonkappe für das Litzenende |
| Prüfen | Messuhr mit Magnetfuß, Fühlerlehre, Glasplatte, 2 Prismen, Federwaage 0–20 N, Kontaktthermometer bis 450 °C, Installationstester (PE, Isolation 500 V) |

## 2 Teile herstellen

### 2.1 Handfertigung (Sägen/Bohren)

| Teil | Halbzeug | Arbeitsgänge | Hinweise |
|---|---|---|---|
| L-101 Bettplatte | AlMg3 10, Zuschnitt 1600 × 182 −0,5/0 | 8× Ø5,5 + Senkung; 2× M5; 4× M4 | Mit Handbohrmaschine und gedruckter Bohrlehre. Lage der Quertraeger am montierten Rahmen abnehmen |
| L-102 Klemmleiste | Flachstahl blank 10×3 | ablängen 182, 2× Ø5,5 | Unterseite 1 mm Silikon aufkleben |
| L-103 Reinigungswanne | Alu-U 30×20×2 | ablängen 180, 2× Ø4,5 | mit Messingwolle füllen |
| L-301 Schlittenplatte | Flachstahl blank 60×10 | ablängen 80; 4× Ø3,4 + Senkung 1,7 tief; M5 durch; seitlich Ø6,0 × 13; oben M6 × 15 | Seitliche Bohrung: Platte hochkant spannen, vorbohren Ø3, dann Ø6,0. Stift Ø6×20 mit Fügekleber (Loctite 648) einkleben; keine Reibahle, keine Presse |
| L-401 Bügelträger | Alu-Flach 30×5 | ablängen 290; Mitte Ø6,2; 4× Ø4,5 (Y ±127,5); 2× Ø3,4; 1× Ø4,5 | symmetrisch zur Mitte anreißen |
| L-402 Patronenhalter (2×) | Edelstahlwinkel 25×25×3 | ablängen 60; **in beiden Schenkeln** Ø10,3 (10 von unten), Ø3,4 (6/6 mm diagonal daneben), 2× Ø4,5 | Ø10,3: Stufenbohrer auf 10, dann mit Rundfeile auf Istmaß der Patrone +0,2–0,4. Niedrige Drehzahl, Schneidöl |
| Stellring (Kaufteil) | DIN 705 A10 Edelstahl | Stirnseite: Ø2,5 × 8, M3 | Nach dem Halter anreißen: Stellring auf die Patrone, Patrone in den Halter, durch die Ø3,4 körnen |
| L-505/506 Dochte, Faserspeicher | Filz Ø5, Polyesterwatte | Dochte 28 lang | – |

### 2.2 Druckteile

| Teil | Material | Lage beim Druck | Einstellungen |
|---|---|---|---|
| L-105 Motorhalter, L-106 Umlenkrollenhalter | **PC** | große Fläche auf dem Bett | 5 Perimeter, 50 % Gyroid; Spannschraube M5×20 in die Lasche von L-106 (Gewinde schneiden) |
| L-302 Servohalter Patrone, L-304 Servohalter Fluss | PC | Servoplatte flach | 5 Perimeter, 60 % |
| L-303 Hubhebel | PC | liegend | 100 %; Lochkreis der Nabe vorher am gelieferten Alu-Rundhorn abgleichen |
| L-503 Schwenkarm mit Tankdeckel | PC | Deckel auf dem Bett, Arm mit Stützen | 5 Perimeter, 50 %; Lochkreis wie L-303 |
| L-501 Tank | PETG | Öffnung nach oben, Dochtröhrchen mit Stützen | Wände ≥ 2,5 mm, Boden 100 %; **Dichtheit 24 h** mit Isopropanol prüfen |
| L-104 Parkwanne, L-107 Schalterhalter, L-201 Riemenklemme, L-202 Schaltfahne, L-203/L-108 Kettenhalter | PETG | flach | 4 Perimeter, 40 % |

STL-Dateien: `cad/stl/` (Druckteile) und `cad/stl/handfertigung/` (zur Kontrolle).

## 3 Mechanische Montage

1. **Rahmen.**
   - Vier Quertraeger 2040 (L=270) bei X = 120 / 650 / 1180 / 1690 mit je 4 Eckwinkeln zwischen die Laufschienen setzen. Diagonalen gleich lang auf ±1 mm.
   - 8 Gelenkfüße M6 in die Quertraeger setzen. Die Schienen mit der Wasserwaage ausrichten.
2. **Portal.**
   - Je 4 V-Rollen an die Portalplatten: oben Distanzhülse, unten Exzenter, Schraube M5×25 mit Sicherungsmutter. Vorher das Lochbild der Platte mit dem Modell vergleichen.
   - Exzenter einstellen, bis die Rollen gerade nicht mehr durchrutschen.
   - Säulen 2040 (L=120) außen an die Platten, Quertraeger (L=360) mit je 2 Eckwinkeln obenauf. Rechtwinkligkeit prüfen.
3. **Bett.**
   - Bettplatte mittig auflegen, bohren, mit Senkschrauben M5 befestigen.
   - **Ebenheit zum Portal:** Messuhr am Portal-Quertraeger, Bett über die ganze Länge abfahren, unter den Quertraegern mit Folie unterlegen, bis die Abweichung ≤ ±0,2 mm ist. Das ist nötig für den Tiefenanschlag von 0,5 mm.
   - PTFE-Glasgewebe 0,25 mm ab X 320 in zwei Bahnen à 100 mm aufkleben, bündig zur Bettkante schneiden, an den Klemmschrauben ausschneiden.
   - Zwei dünne Anrisslinien oder Kaptonstreifen als Anlegehilfe setzen.
4. **Antrieb.**
   - Motorhalter und Umlenkrollenhalter an die +Y-Schiene schrauben, Riemenschleife einlegen, Enden in die Riemenklemme.
   - Mit der Spannschraube spannen: 5 N in der Mitte ergeben etwa 5 mm Durchhang.
   - Schalterhalter und Schaltfahne montieren.
5. **Hubeinheit Patrone.**
   - Hubträger 2020 (L=110) mit 2 Eckwinkeln senkrecht hinter den Portal-Quertraeger (−X), mit dem Winkel zum Bett ausrichten.
   - MGN12H-Set mit M3-Nutensteinen anbringen. Die Schiene nicht kürzen.
   - Schlittenplatte mit Senkschrauben M3×12 an den Wagen. Prüfen, dass die Schrauben nicht auf die Schiene drücken.
   - Servohalter und Servo montieren, den Hebel erst beim Teach-in (Kap. 6).
6. **Pendel.**
   - Bügelträger mit Passschulterschraube Ø6×10 an die Schlittenplatte. Hinten eine PTFE-Scheibe, vorn eine Passscheibe.
   - Axialspiel auf **0,2–0,3 mm** einstellen.
   - Halter anschrauben.
7. **Flussmittelmodul.**
   - Servohalter L-304 vorn (+X) an den Portal-Quertraeger, Servo einsetzen.
   - Tank mit Dochten (4 mm Überstand) und Faserspeicher füllen, Schwenkarm L-503 als Deckel aufschrauben (Silikonschnur, 2 Blechschrauben M3).
   - Arm auf das Rundhorn schrauben (Teach-in, Kap. 6). **Höchstens 20 ml Flussmittel.**
8. **Kette, Kabel, Berührschutz.**
   - Energiekette lose auf die Werkbank, Klemmenkasten auf den Portal-Quertraeger.
   - Leitungen in einer weichen Schlaufe nahe der Pendelachse zum Klemmenkasten führen, damit sie die Kraftverteilung nicht verschieben (RL-28).
   - Lochblech so zuschneiden und biegen, dass es die Patrone von der Bedienerseite und von oben abdeckt. Ein zweites Blech über die Parkstation. Mit Nutensteinen an Quertraeger und Säule schrauben. Warnschild anbringen.

## 4 Heizpatrone vorbereiten und verzinnen

![Patrone mit Lötbändern](../renders/final/heater_detail.png)

**Sicherheit:**

- Säurehaltiges Lötwasser ist ätzend: Schutzbrille, Nitrilhandschuhe, Absaugung.
- **Nie in der Maschine verzinnen.**
- Die Patrone liegt an 230 V: Prüfaufbau nur mit FI/LS und angeschlossenem Schutzleiter.

1. **Eingangsprüfung.**
   - Durchmesser an drei Stellen messen.
   - Widerstand: 106 Ω bei 500 W, 132 Ω bei 400 W, jeweils ±10 %.
   - Isolationswiderstand Leiter → Mantel ≥ 2 MΩ bei 500 V DC.
   - Geradheit **kalt** auf der Glasplatte: ≤ 0,1 mm auf 160 mm.
2. **Anzeichnen.**
   - Festpunkt = Innenseite des litzenseitigen Halters. Er liegt 11,5 mm von der Litzenseite der Patrone entfernt, bei 250 mm Patronenlänge.
   - Bandmitten nach der Tabelle in Auslegung Kap. 5 anzeichnen, kalt und vom Festpunkt aus. Dafür Messschieber oder gedruckte Lehre verwenden.
3. **Maskieren.**
   - Zwischen den Bändern Kapton umlaufend in 1–2 Lagen aufkleben. Es bleiben genau **4 mm** breite Bänder frei.
   - Patronenenden außerhalb ±85 mm abkleben.
   - **Das Litzenende mit einer Silikonkappe abdichten.**
4. **Vorbereiten.** Die Bänder mit Schleifvlies P240 anrauen und mit Isopropanol entfetten.
5. **Verzinnen.**
   - Die Patrone waagrecht im Verzinnungsbock lagern, Litzenende leicht nach oben, darunter eine Auffangwanne.
   - Auf 280–300 °C regeln.
   - Ein Band dünn mit Lötwasser bestreichen und sofort Lot zuführen. Mit dem Spatel oder einem Messingbürstchen verreiben, bis das Band glänzt.
   - Überschuss mit dem Schwamm abwischen. Ziel ist eine dünne, gleichmäßige Schicht.
6. **Neutralisieren, waschen, trocknen.**
   - Abkühlen lassen und das Kapton entfernen.
   - Mit warmer Natronlösung **abbürsten, nicht tauchen**. Das Litzenende bleibt oben und abgedeckt.
   - Mit klarem Wasser abwischen und mit Isopropanol nachwischen.
   - **1 h bei 120 °C trocknen**, z. B. im Prüfaufbau mit Sollwert 120 °C.
   - **Isolation erneut messen: ≥ 2 MΩ, sonst nicht einbauen.**
   - Bei Zinkchlorid-Lötwasser einen Chlorid-Wischtest machen.
   - Danach nur mit Handschuhen anfassen.
7. **Thermoelement klemmen.**
   - Die Spitze des Ø1,5-Fühlers bei Y = +98 mm oben auf den Mantel legen. Das ist zwischen Band 10 und dem Stellring, außerhalb der Zellbreite.
   - Mit der Edelstahl-Mini-Schlauchschelle W4 fest klemmen, das Schloss seitlich.
   - Die Leitung am Bügelträger zugentlasten.
8. **Einbauen.**
   - Den Stellring innen an den litzenseitigen Halter setzen (hinten, +Y).
   - Die Patrone durch beide Halter schieben, sodass die Bänder auf den Anrissen über den Ribbons stehen.
   - Den Gewindestift des Stellrings anziehen.
   - Eine M3-Schraube von außen durch den Halter in die Stirnseite des Stellrings schrauben. Unter dem Kopf: Nickel-Ringkabelschuh des Schutzleiters und Fächerscheibe.
   - Den Schutzleiter (Nickel-Glasseide) zur Keramikklemme im Klemmenkasten führen.
   - Den Bügelträger zusätzlich mit einer eigenen Schutzleiterader anschließen: M4-Schraube durch die Bohrung Ø4,5, mit Fächerscheibe.
   - Am vorderen Halter gleitet die Patrone frei.
9. **Warmprüfung.**
   - Auf 370 °C heizen. Geradheit warm prüfen: Lichtspalt gegen ein Lineal, Patrone auf zwei Prismen.
   - Die Bänder mit Prozessflussmittel und Lot benetzen. Auf dem Edelstahl dazwischen darf kein Lot bleiben.

**Nachverzinnen**, wenn ein Band stumpf wird: Patrone ausbauen und die Schritte 3–6 und 9 wiederholen (ca. 45 min mit Trocknen). **Wechsel** ca. 10 min.

## 5 Elektrische Prüfungen vor dem ersten Einschalten (EN 60204-1)

- **Schutzleiterdurchgang** Netzstecker → Patronenmantel, Bügelträger, Portal und Rahmen: < 0,3 Ω. Kalt und warm messen, später monatlich.
- **Isolationsmessung** der Heizung: ≥ 2 MΩ.
- **FI/LS** mit der Prüftaste auslösen.
- **NOT-HALT:** Heizung und Antrieb gehen aus.
- **AL1 395 °C:** AL1 vorübergehend auf Ist + 20 K setzen, K1 muss abfallen.
- **LBA:**
  - Den Regelkreisbruch-Alarm des E5CC aktivieren und auf die Abschaltkette legen. Die Ausgangszuordnung steht im E5CC-Handbuch.
  - Test: Thermoelement-Spitze bei 100 °C aus der Schelle ziehen. Die Heizung muss innerhalb der LBA-Zeit abschalten.
- **Bimetall:** Durchgang prüfen. Die Schalttemperatur erst nach der Messung der Trägertemperatur in Kap. 6.8 festlegen.

## 6 Inbetriebnahme

1. **Firmware.**
   - Mit `-DNLM_VARIANTE_LITE=1` flashen, „Werkseinstellung“ laden. Die Anzeige zeigt `NLM10L v1.1`.
   - Im E5CC: Sollwertgrenze **380 °C**, MV-Grenze 75 %.
2. **Referenzfahrt.**
   - Der Schalter soll bei XG ≈ 198 auslösen.
   - Parkposition x = 10: Die Patrone steht über der Messingwolle.
3. **Servowinkel Patrone** (Teach-in, Hebel noch lose).
   - *ab* 59°: Rolle 0,5 mm unter dem Stift, Patrone auf einem eingelegten String. Mit Fühlerlehre prüfen.
   - *auf* 121°: 25 mm Hub.
   - *Park* 78°: Patrone in der Wolle.
   - Ist der Drehsinn umgekehrt, gilt 180 − Wert.
   - Danach den Hebel festschrauben.
4. **Servowinkel Flussmittel.**
   - *ab* 90°: Dochte setzen auf. Dann 1–2° nachstellen, bis die Dochte 0,5–1 mm angedrückt sind.
   - *auf* 114°.
   - *Park* 98°: Dochte im Schwamm.
5. **Kraft** an der abgesenkten Patrone mit der Federwaage messen, links und rechts getrennt: zusammen 7,5–8,5 N.
6. **Klemmleiste:** Auszugskraft an einem mittleren Ribbon ≥ 10 N.
7. **Offsets.**
   - `x_string_start` auf die erste Zellkante teachen.
   - `off_flux` +85 und `off_solder` −83 mit einem Papierstreifen prüfen.
   - Absenken 5 mm hinter der Zellkante (`margin_in`).
8. **Temperaturen.**
   - Bänder 1, 5 und 10 mit dem Kontaktthermometer messen, einmal in Luft und einmal unter Last (direkt nach 20 s auf dem String). Den Offset im E5CC eintragen.
   - Nach 30 min im Park und im Prozess messen: Bügelträger, Wagen (≤ 80 °C), Servo (≤ 60 °C).
   - Bimetall-Schaltpunkt = Trägertemperatur + 40 K.
   - Bei Überschreitung einen Alu-Blechschirm an den Träger schrauben.
9. **Versuchsplan** mit Ausschuss-Strings. Der String wird **über Kopf gewendet**: Anfang und Ende tauschen und neu klemmen (RL-10).

| Versuch | Sollwert °C | v mm/s | Bewertung |
|---|---|---|---|
| V1–V3 | 360 / 370 / 380 | 3 | Sichtprüfung (glatte Lötstelle, kein Lot neben den Ribbons), 90°-Ablösetest ≥ 1 N/mm **an allen 10 Ribbons**, EL-Bild (Zellkanten, keine neuen Risse) |
| V4–V5 | bester Wert aus V1–V3 | 5 / 7,5 | wie oben, schnellste gute Geschwindigkeit wählen |
| V6 | wie V4–V5 | – | 20 Strings Dauerlauf: Bänder, Lotverbrauch, Temperaturverlauf |

**Nie über 380 °C.** Reserven kommen aus langsamerer Fahrt, Bettvorwärmung oder Cu-Ringen, nicht aus dem Sollwert.

## 7 Betrieb und Wartung

| Intervall | Tätigkeit |
|---|---|
| jeder Takt | Patrone parkt in der Messingwolle (Reinigungshub nur bei Bedarf einschalten), Dochte im feuchten Schwamm |
| vor Pausen > 15 min | Bänder kurz mit Lotdraht benetzen, Temperatur absenken (Sollwert 250 °C) |
| täglich | Bänder sichtprüfen, Flussmittel ≤ 20 ml nachfüllen, Schwamm nur feucht halten |
| wöchentlich | Dochte kürzen oder tauschen, Riemen und Rollen prüfen, Schutzleiter und Schellen sichtprüfen |
| monatlich | Schutzleiterdurchgang messen (< 0,3 Ω) |
| bei Bedarf | Band nachverzinnen (Kap. 4), Patrone tauschen |

**Sicherheit:**

- Die Patrone ist offen und bis 380 °C heiß. Berührschutz und Warnschild anbringen, nicht ins Portal greifen.
- Isopropanol-Flussmittel ist brennbar:
  - höchstens 20 ml im Tank,
  - nicht brennbare Unterlage,
  - Feuerlöscher in Reichweite,
  - **nie unbeaufsichtigt betreiben**.
- Lötrauch mit dem mobilen Absauger direkt über dem Werkzeug absaugen.
- **Ohne eingelegten String nicht starten.** Der Tiefenanschlag hält die Patrone 0,18 mm über dem PTFE.
  - Bei Netzausfall können die Servos nachgeben und die Patrone liegt auf.
  - Lag die Patrone heiß auf dem PTFE: PTFE-Bahn tauschen und lüften.
- NOT-HALT schaltet Heizung und Antrieb ab. Die Servos bleiben bestromt.
