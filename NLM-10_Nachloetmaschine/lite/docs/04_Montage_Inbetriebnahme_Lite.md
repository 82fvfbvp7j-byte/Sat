# NLM-10 Lite – Montage, Verzinnen der Heizpatrone, Inbetriebnahme

Stand 2026-12-01. Alle Maße stehen in `cad/drawings/NLM-10L_Fertigungszeichnungen.pdf`, maßgebend sind die STEP-Dateien in `cad/step/teile/`. Teilenummern L-xxx sind Eigenfertigung, K-xxx Kaufteile (`bom/NLM-10L_Stueckliste.xlsx`). Elektrik und Firmware wie NLM-10 Rev B (`electrical/`, `firmware/`) mit den Unterschieden aus Konzept L9/L10.

![Explosionsdarstellung](../renders/final/explode.png)

## 1 Werkzeug und Material

| Wofür | Werkzeug |
|---|---|
| Profile, Flachstäbe, Winkel ablängen | Kapp- oder Bandsäge mit Alu/Stahl-Blatt, Feile |
| alle Bohrungen | Säulenbohrmaschine, HSS-Co-Bohrer 2,5–10,5, Stufenbohrer, Kegelsenker 90°, Anschlag/Schraubstock |
| Gewinde M3/M4/M5/M6 | Handgewindebohrer + Windeisen, Schneidöl |
| Lage der Bohrungen | Anreißen (Höhenreißer, Körner) oder 3D-gedruckte Bohrlehre aus dem STEP |
| Druckteile | FDM-Drucker, PC (bevorzugt) oder PETG |
| Verzinnen | PID der Maschine (oder Prüfaufbau), Edelstahl-Lötwasser, Pinsel, Lötdraht, Kapton 10 mm, Schleifvlies P240, Natronlösung |
| Prüfen | Fühlerlehre, Glasplatte, Federwaage 0–20 N, Kontaktthermometer bis 450 °C, Installationstester (PE, Isolation) |

## 2 Teile herstellen

### 2.1 Handfertigung (Sägen/Bohren)

| Teil | Halbzeug | Arbeitsgänge | Hinweise |
|---|---|---|---|
| L-101 Bettplatte | AlMg3 10, Zuschnitt 1600 × 182 (Händler) | 8× Ø5,5 + Senkung 90°, 2× M5 (Klemmleiste), 4× M4 (Parkwannen) | Lage der Quertraeger von der fertigen Rahmenmontage abnehmen (Bohrungen dann passend anreißen) |
| L-102 Klemmleiste | Alu-Flach 10×3 | ablängen 182, 2× Ø5,5 | Unterseite 1 mm Silikon aufkleben |
| L-103 Reinigungswanne | Alu-U 30×20×2 | ablängen 180, 2× Ø4,5 | Enden offen; mit Messingwolle füllen |
| L-301 Schlittenplatte (2×) | Flachstahl blank 60×10 | ablängen 80; 4× Ø3,4 + Senkung (Lochbild 20×20); M5 durch; seitlich Ø6 × 13 tief; oben M6 × 15 | Seitliche Bohrung: Platte hochkant spannen, mit Ø6,0 bohren und Stift Ø6×20 mit Fügekleber (z. B. Loctite 648) einkleben – keine Reibahle, keine Presse nötig |
| L-401 Bügelträger | Alu-Flach 30×5 | ablängen 290; Mitte Ø6,2; 4× Ø4,5 (Y ±127,5); 2× Ø3,4 (Bimetall); 1× Ø4,5 | Löcher symmetrisch zur Mitte anreißen |
| L-402 Patronenhalter (2×) | Edelstahlwinkel 25×25×3 | ablängen 60; **in beiden Schenkeln** je Ø10,3 (10 von unten) + 2× Ø4,5 | Ø10,3 nach Istmaß der Patrone +0,2–0,4; Grat innen entfernen; Halter mit eingesteckter Patrone an den Träger schrauben → Bohrungen fluchten von selbst |
| L-503/504 Dochte, Faserspeicher | Filz Ø5, Polyesterwatte | Dochte 28 lang | wie Rev B |

### 2.2 Druckteile

| Teil | Material | Lage beim Druck | Einstellungen |
|---|---|---|---|
| L-105 Motorhalter, L-106 Umlenkrollenhalter | PC (PETG geht) | große Fläche auf dem Bett | 5 Perimeter, 50 % Gyroid; Riemenzug ~30 N |
| L-201 Riemenklemme, L-202 Schaltfahne, L-107 Schalterhalter | PETG | flach | 4 Perimeter, 40 % |
| L-302 Servohalter (2×), L-303 Hubhebel (2×) | PC | Servoplatte flach | 5 Perimeter, 60 %; Hebel liegend |
| L-501 Tank, L-502 Deckel | PETG | Tank Öffnung nach oben, Dochtröhrchen nach unten mit Stützen | Wände ≥ 2,5 mm, 100 % Füllung im Boden; Dichtheit mit Isopropanol prüfen (1 h) |
| L-104 Parkwanne Dochte, L-203 Kettenhalter, L-108 Kettenfestpunkt | PETG | flach | Standard |

STL-Dateien: `cad/stl/` (Druckteile, auf Z=0 gesetzt) und `cad/stl/handfertigung/` (zur Kontrolle).

## 3 Mechanische Montage

1. **Rahmen.**
   - Vier Quertraeger 2040 (L=270) mit je 4 Eckwinkeln zwischen die Laufschienen schrauben.
   - Die Quertraeger stehen bei X = 120 / 650 / 1180 / 1690, gemessen vom Schienenende auf der Motorseite.
   - Diagonalen messen: Abweichung ≤ 1 mm.
   - 8 Gelenkfüße M6 in die Unterseite der Quertraeger setzen (Y ±80) und die Oberkante der Schienen mit der Wasserwaage ausrichten.
2. **Bett.**
   - Bettplatte auf die Quertraeger legen, mittig und parallel zu den Schienen (±0,5 mm).
   - Bohrungen anreißen, bohren, mit Senkschrauben M5 und Nutensteinen befestigen.
   - PTFE-Glasgewebe ab X 320 in zwei Bahnen à 100 mm auf 182 mm aufkleben, ohne Blasen. Die Kanten bündig zur Bettkante schneiden.
   - An den Klemmschrauben das PTFE ausschneiden.
3. **Portal.**
   - Je 4 V-Rollen an die Portalplatten: oben Distanzhülsen, unten Exzenter, dazu Schrauben M5×25 mit Sicherungsmutter.
   - Platten aufsetzen und die Exzenter so einstellen, dass die Rollen gerade nicht mehr von Hand durchrutschen.
   - Säulen 2040 (L=120) außen an die Platten schrauben.
   - Quertraeger (L=360) auf die Säulen setzen und mit je 2 Eckwinkeln befestigen.
   - Rechtwinkligkeit Quertraeger ↔ Schiene mit dem Winkel prüfen.
4. **Antrieb.**
   - Motorhalter und Umlenkrollenhalter an die +Y-Schiene schrauben.
   - Riemenschleife montieren, beide Enden in die Riemenklemme an der +Y-Säule legen.
   - Riemen spannen: Umlenkrollenhalter in der Nut nach +X ziehen. Der Riemen soll in der Mitte mit 5 N etwa 5 mm durchhängen.
   - Schalterhalter auf den ersten Quertraeger setzen, Schaltfahne unter den Portal-Quertraeger.
5. **Hubeinheiten (2× gleich).**
   - Hubträger 2020 (L=110) mit 2 Eckwinkeln senkrecht an den Portal-Quertraeger schrauben: Patrone hinten (−X), Flussmittel vorn (+X).
   - Mit dem Winkel zum Bett ausrichten (≤ 0,3 mm auf 100 mm).
   - MGN12-Schiene mit M3-Nutensteinen an den Hubträger, Wagen leichtgängig prüfen.
   - Schlittenplatte an den Wagen schrauben (Senkschrauben M3), Hubstift steht nach außen zum Servo.
   - Servohalter seitlich an den Hubträger schrauben, Servo einsetzen.
   - Hebel mit Laufrolle 623 erst nach dem Teach-in (Kap. 6) auf das Alu-Horn setzen.
6. **Werkzeuge.**
   - Flussmitteltank mit Dochten und Faserspeicher füllen, Deckel aufsetzen.
   - Tank mit Passschulterschraube Ø6, PTFE-Scheibe und Schulterlänge 8 an die Schlittenplatte. Das Pendel muss frei schwingen.
   - Den Bügelträger der Patrone genauso anbringen, Patrone erst nach Kap. 4.
7. **Kette und Kabel.**
   - Energiekette lose auf die Werkbank legen und den Festpunkt anschrauben.
   - Klemmenkasten 1590B auf den Portal-Quertraeger setzen.
   - Leitungen für Heizung (Silikon 3×0,75 inkl. PE), Thermoelement-Ausgleichsleitung, 2× Servo und Endschalter durch die Kette führen.

## 4 Heizpatrone vorbereiten und verzinnen

![Patrone mit Lötbändern](../renders/final/heater_detail.png)

**Sicherheit beim Verzinnen:**

- Säurehaltiges Flussmittel und seine Dämpfe sind ätzend: Schutzbrille, Nitrilhandschuhe, Absaugung.
- **Nicht** in der Maschine verzinnen, weil die Dämpfe Linearführung und Rollen korrodieren.
- Die Patrone ist an 230 V angeschlossen. Den Schutzleiter am Mantel immer anschließen, auch im Prüfaufbau mit FI/LS.

1. **Eingangsprüfung (jede Patrone).**
   - Durchmesser an drei Stellen messen.
   - Widerstand messen. Sollwert R = 230² / P: 132 Ω bei 400 W, 106 Ω bei 500 W, ±10 %.
   - Isolationswiderstand Leiter → Mantel ≥ 2 MΩ bei 500 V DC.
   - Geradheit prüfen: Patrone auf einer Glasplatte rollen und den Spalt mit der Fühlerlehre messen. Höchstens 0,1 mm auf 160 mm. Die geradeste Patrone verwenden.
2. **Anzeichnen.**
   - Patronenmitte markieren.
   - Bandmitten kalt nach der Tabelle in Auslegung Kap. 5 anzeichnen: ±8,60 / ±25,80 / ±43,01 / ±60,21 / ±77,41 mm von der Mitte. Dafür einen Messschieber oder eine gedruckte Lehre verwenden.
   - Die Litzenseite kommt später nach hinten (+Y). Die Tabelle ist symmetrisch, das ist also egal.
3. **Maskieren.**
   - Zwischen den Bändern Kapton 10 mm umlaufend aufkleben, ein- bis zweilagig, sodass genau 6 mm breite Bänder frei bleiben.
   - Die Patronenenden außerhalb ±85 mm ganz abkleben.
4. **Vorbereiten.**
   - Die Bänder mit Schleifvlies P240 anrauen, bis der Glanz weg ist, und mit Isopropanol entfetten.
5. **Verzinnen.**
   - Die Patrone im Verzinnungsbock lagern: zwei Stahlwinkel auf einem Blech, darunter eine Auffangwanne.
   - Am Klemmenkasten oder in einem Prüfaufbau mit FI/LS und PE anschließen. Die PID-Regelung mit dem Ø1,5-Thermoelement (zunächst angebunden) auf **280–300 °C** stellen.
   - Ein Band mit dem Pinsel dünn mit Edelstahl-Lötwasser benetzen.
   - Sofort Lötdraht (gleiches Lot wie im Prozess) zuführen und mit einem Edelstahlspatel oder einem Messingbürstchen verreiben, bis das Band vollständig glänzend verzinnt ist.
   - Band für Band so vorgehen. Überschüssiges Lot mit einem feuchten Schwamm abwischen. Ziel ist eine dünne, gleichmäßige Schicht.
6. **Neutralisieren und waschen.**
   - Abkühlen lassen und das Kapton entfernen.
   - Die ganze Patrone mit warmer Natronlösung (1 Esslöffel auf 0,5 l) bürsten, mit klarem Wasser abspülen, mit Isopropanol nachwischen und trocknen.
   - Prüfen: kein weißer Belag (Zinkchlorid), Edelstahl zwischen den Bändern blank. Danach die Patrone nur noch mit Handschuhen anfassen.
7. **Thermoelement aufkleben.**
   - Die Spitze des Ø1,5-Fühlers in der Mitte oben auf den Mantel legen (Y = 0, zwischen Band 5 und 6).
   - Mit Hochtemperatur-Keramikkleber in einer etwa 10 × 8 mm großen Raupe nur auf der Oberseite fixieren und nach Herstellerangabe aushärten. Oft ist das ein stufenweises Aufheizen.
   - Die Leitung am Bügelträger zugentlasten (Bohrung Ø4,5).
8. **Einbauen.**
   - Die Patrone durch beide Halter schieben, Litzenseite nach **hinten (+Y)**.
   - Festpunkt: Stellring innen am hinteren Halter anliegend.
   - Vorderer Stellring innen mit **2 mm Luft** zum Halter (Wärmedehnung 1,4 mm).
   - Mini-Schlauchschelle mit Ringkabelschuh (PE, grün-gelb) hinter dem hinteren Halter auf den Mantel setzen.
   - Litzen zum Klemmenkasten führen.
9. **Einbrennen.**
   - Auf Betriebstemperatur heizen. Die Bänder mit Prozessflussmittel und Lot benetzen und in der Messingwolle abstreifen.
   - Die Bänder sollen eine dünne glänzende Lotschicht tragen. Auf dem Edelstahl dazwischen darf kein Lot bleiben.

Nachverzinnen, wenn ein Band stumpf wird oder kein Lot mehr annimmt: Schritte 3–6 und 9 wiederholen (ca. 20 min). Wechsel der Patrone ca. 10 min.

## 5 Elektrische Prüfungen vor dem ersten Einschalten

Gemäß Elektrokonzept Rev B (EN 60204-1):

- Schutzleiterdurchgang Netzstecker → Patronenmantel, Portal und Rahmen.
- Isolationsmessung der Heizung.
- Funktion FI/LS (Prüftaste).
- NOT-HALT: Heizung und Antrieb aus.
- Alarm 395 °C: Sollwert kurzzeitig auf 400 °C stellen, oder AL1 vorübergehend auf 50 K über Ist. K1 muss abfallen.
- Bimetall: Kontakt auf Durchgang prüfen.

## 6 Inbetriebnahme

1. **Firmware.**
   - Mit `-DNLM_VARIANTE_LITE=1` kompilieren und flashen (siehe Konzept L10).
   - Im Menü „Werkseinstellung“ laden. Die Anzeige zeigt `NLM10L v1.1`.
2. **Referenzfahrt.**
   - Endschalter und Schaltfahne so einstellen, dass das Portal bei XG ≈ 198 schaltet.
   - Parkposition x = 10: Die Patrone steht über der Messingwolle.
3. **Servowinkel einlernen** (Menü Servo, je Modul).
   - *ab* (57°): Die Rolle steht 2 mm unter dem Stift, das Werkzeug liegt auf einem eingelegten String.
   - *auf* (123°): 25 mm Hub.
   - *Park* (80°): Patrone in der Wolle, Dochte 2 mm im Schwamm.
   - Ist die Drehrichtung umgekehrt, die Winkel spiegeln (180 − Wert).
   - Danach den Hebel endgültig festschrauben.
4. **Kräfte prüfen** mit der Federwaage am abgesenkten Werkzeug: Patrone 7,5–8,5 N, Fluss 4,5–6 N. Feinabstimmung siehe Konzept L4.
5. **Klemmleiste.** Auszugskraft eines geklemmten Ribbonendes ≥ 10 N (Federwaage).
6. **Offsets einlernen.**
   - `x_string_start` mit Tippbetrieb auf die erste Zellkante setzen.
   - `off_flux` / `off_solder` mit einem Papierstreifen prüfen: Dochte bzw. Patrone senken und die Lage zur Zellkante messen. Standard +85 / −83.
7. **Temperatur kalibrieren.**
   - Bei Sollwert 370 °C mit dem Kontaktthermometer an Band 1, 5 und 10 messen, Patrone in der Luft.
   - Die Abweichung zum Regler notieren. Ist sie > 10 K, als Offset im E5CC eintragen.
8. **Erster Prozesslauf** mit einem Ausschuss-String bei 390 °C und 5 mm/s. Danach Versuchsplan (Tab. unten).

| Versuch | Sollwert °C | v mm/s | Bewertung |
|---|---|---|---|
| V1–V3 | 370 / 390 / 410 | 5 | Sichtprüfung (glatte Lötstelle, kein Lot zwischen den Ribbons), 90°-Ablösetest ≥ 1 N/mm, EL-Bild (keine neuen Risse) |
| V4–V6 | bester Wert aus V1–V3 | 7,5 / 10 / 12,5 | wie oben, schnellste gute Geschwindigkeit wählen |
| V7 | wie V4–V6 | – | 20 Strings Dauerlauf: Bänder, Lotverbrauch, Temperaturverlauf beobachten |

Reicht die Geschwindigkeit nicht, folgende Maßnahmen in dieser Reihenfolge (siehe Auslegung Kap. 3):

1. 500-W-Patrone.
2. Bettvorwärmung 100 °C.
3. Umstieg auf das Rev-B-Werkzeug. Der Rahmen bleibt.

## 7 Betrieb und Wartung

| Intervall | Tätigkeit |
|---|---|
| jeder Takt | Patrone parkt in der Messingwolle (automatische Reinigung), Dochte im feuchten Schwamm |
| täglich | Bänder sichtprüfen, Messingwolle aufschütteln, Flussmittelstand ≤ 40 ml, Schwamm befeuchten |
| wöchentlich | Dochte kürzen oder tauschen, Riemen und Rollen prüfen, Lot zwischen den Bändern? → abwischen |
| bei Bedarf | Band nachverzinnen (Kap. 4), Patrone tauschen |

**Sicherheit:**

- Die Patrone ist offen und bis 400 °C heiß. Warnschild „Heiße Oberfläche“ am Portal anbringen. Bei Betrieb nicht ins Portal greifen.
- Lötrauch mit einem mobilen Absauger mit Aktivkohle direkt über dem Werkzeug absaugen.
- NOT-HALT schaltet Heizung und Antrieb ab. Die Servos bleiben bestromt, damit die Werkzeuge nicht herabfallen.
