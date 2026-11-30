# NLM-10 Nachlötmaschine – Elektrisches Steuerungskonzept

Stand: 2026-11-30 · **Entwurf – vor Inbetriebnahme durch Elektrofachkraft prüfen**

Zugehörige Unterlagen: `NLM10_Schaltplan.pdf` (4 Blätter, A3 quer), Einzelblätter als SVG (`svg/`) und PNG (`png/`), Zeichnungsskript `src/make_schematics.py` (schemdraw; Aufruf: `/home/user/venvs/cad/bin/python src/make_schematics.py`).

| Blatt | Inhalt |
|---|---|
| 1/4 | 230-V-Leistungskreise (Einspeisung, Heizkreis Lötwalze, Option Heizbett / Heißluft, Netzteile, PID-Versorgung) |
| 2/4 | 24-V-Steuer- und Sicherheitskreis (NOT-HALT, -K1 Heizungsfreigabe, -K2 Antriebsfreigabe, ESTOP_OK, TEMP_OK, -G2) |
| 3/4 | ESP32 (-A3), TMC2209 (-A4), Motor, Servos, Taster/Geber, OLED, Pull-ups |
| 4/4 | Übersicht/Blockschaltbild: Schaltschrank, Bedienfeld, Portal-Klemmkasten, Schleppkette, Leitungen, PE-Konzept |

---

## 1 Konzeptbeschreibung

Die NLM-10 fährt einen Portalwagen (V-Rollen aus POM, Zahnriemen, NEMA17-Schrittmotor) entlang eines 2 m langen Aluminium-Profilrahmens. Auf dem Wagen sitzt der Lötwalze (Kupfer-Stegwalze mit Heizpatrone Ø12,5 × 200, 230 V / 800 W, 370 °C, Thermoelement Typ K) und drei Hobby-Servos für die Werkzeugmodule Flux, Lot und Niederhalter.

**Aufteilung**

* **Schaltschrank** am Motorende: Netzeinspeisung, Schutzorgane, Netzteile, PID-Regler, SSR auf Kühlkörper, Relais -K1/-K2, ESP32 + TMC2209 auf kleiner Trägerplatine.
* **Bedienfeld** an der Bedienerseite: NOT-HALT -S0, Taster -S1…-S6, Drehgeber -S7, Display -P1, Leuchtmelder -H1.
* **Portal-Klemmkasten -X4** auf dem Wagen: Keramikklemmen für die Heizpatrone, Thermoelement-Steckverbinder, Servo-Steckverbinder.
* **Schleppkette** (Festpunkt in Rahmenmitte): Heizerleitung, PE-Ausgleichsleiter, Thermoleitung, drei Servoleitungen (optional: Handstückleitungen der Heißluftstationen).

**Energiepfade**

* Netz 230 V AC (1~ N PE, Schuko 16 A) → `-X0` → `-Q1` (Hauptschalter 2-polig, abschließbar) → `-F1` (RCBO C16, 30 mA) → Verteilung `-X1`.
* `-F2` (2 A T) → `-G1` (24 V DC / 150 W, Mean Well HDR-150-24).
* `-F5` (1 A T) → Versorgung der PID-Regler `-A1` (Lötwalze) und `-A2` (Heizbett, optional).
* Heizkreis Lötwalze: L → `-F3` (6,3 A T) → `-K1` Pol 1 → `-U1` (SSR, Lastseite) → `-E1` (Heizpatrone 800 W) → N. PE von `-E1`/Lötwalzekörper an PE.
* Option Heizbett: L → `-F4` (6,3 A T) → `-K1` Pol 2 → `-U2` (SSR) → `-F6` (Bimetall-Thermostat 130 °C, Öffner) → `-E2` (4 × 250 W parallel) → N.
* Alternative Heißluft: `-K1` Pol 2 schaltet statt des Heizbetts eine Steckdose `-X5` für bis zu 3 Heißluftstationen (je bis 700 W); `-F4` ist dann ein Leitungsschutzschalter 16 A. **Heizbett oder Heißluft – nie beides gleichzeitig** (Leistung, Pol 2 und -F4 sind nur für eine Variante ausgelegt).
* `-H1` (Leuchtmelder „Heizung aktiv“) liegt parallel hinter `-K1` Pol 1.

**Steuerlogik 24 V DC** (Blatt 2)

* Heizungsfreigabe: `-G1 +24 V` → `-F7` (2 A) → `-S0` Kanal 1 (Öffner) → `-S2` „Heizung AUS“ (Öffner) → [`-S1` „Heizung EIN“ (Schließer) ∥ `-K1` Hilfskontakt 13/14 (Selbsthaltung)] → `-A1` AL1-Kontakt (im Normalbetrieb geschlossen) → (optional `-A2` AL1) → `-K1`-Spule → 0 V. Nach jedem Abfallen (NOT-HALT, AUS, Übertemperatur, Fühlerbruch, Netzausfall) ist zum Wiedereinschalten **immer** `-S1` zu betätigen.
* Antriebsfreigabe: `-S0` Kanal 2 (Öffner) → `-K2`-Spule („Antrieb frei“). `-K2` Kontakt 13/14 schaltet +24 V über `-F8` (2 A) auf die Motorversorgung VM von `-A4` (TMC2209). `-K2` Kontakt 23/24 meldet ESTOP_OK an den ESP32 (GPIO36, schließt gegen GND wenn alles in Ordnung).
* `-G2` (DC/DC 24 V → 5 V, 10 A, Mean Well DDR-60G-5) versorgt den ESP32 (5-V-Pin) und die drei Servos `-M2`…`-M4` über `-F9` (5 A). `-G2` wird **bewusst nicht** vom NOT-HALT geschaltet (siehe 2.3).
* `-A1` AL2-Kontakt (schließt, wenn Ist-Temperatur im Band ±10 K um den Sollwert) → TEMP_OK (GPIO39, gegen GND).
* Alle 0-V-/GND-Punkte sind gemeinsam (`-G1` 0 V, `-G2` 0 V, ESP32-GND, TMC2209-GND). Die 24-V-/5-V-Seite ist als SELV/PELV (Schutzkleinspannung) betrieben; ob 0 V an PE gelegt wird (PELV) ist bewusst festzulegen – Entwurfsstand: 0 V potentialfrei gegen PE, Gehäuse/Montageplatte an PE.

**ESP32-Belegung** (Blatt 3)

| Funktion | GPIO | Anmerkung |
|---|---|---|
| STEP / DIR / EN | 25 / 26 / 27 | an `-A4` TMC2209; MS1 = MS2 = GND → 1/8-Schritt; VIO = 3,3 V vom ESP32 |
| Servo FLUX / SOLDER / HOLDDOWN | 18 / 19 / 23 | `-M2` / `-M3` / `-M4` |
| HOME / END | 32 / 33 | `-B1` / `-B2`, Öffner gegen GND (interner Pull-up) |
| START / STOP | 13 / 14 | `-S3` Schließer / `-S4` Öffner gegen GND |
| JOG− / JOG+ | 16 / 17 | `-S5` / `-S6` Schließer gegen GND |
| Encoder A / B / Push | 4 / 34 / 35 | `-S7`; B und Push mit externem 10-k-Pull-up (`-R3`, `-R4`), A interner Pull-up |
| OLED SDA / SCL | 21 / 22 | `-P1` SSD1306, 3,3 V |
| ESTOP_OK | 36 | ext. 10 k Pull-up (`-R1`), `-K2` 23/24 gegen GND |
| TEMP_OK | 39 | ext. 10 k Pull-up (`-R2`), `-A1` AL2 gegen GND |

GPIO34/35/36/39 sind reine Eingänge ohne internen Pull-up, daher die externen 10-k-Widerstände (`-R1`…`-R4`, im Plan als „10 k“ an +3V3 gezeichnet). Alle Öffner-Signale (STOP, HOME, END) sind drahtbruchsicher ausgelegt: Drahtbruch = HIGH = wird als Stopp/Fehler gewertet.

---

## 2 Sicherheitskonzept

### 2.1 NOT-HALT (Stopp-Kategorie 0)
* `-S0` (Pilzdrucktaster, 2 Öffnerkontakte, zwangsöffnend, rastend) trennt mit Kanal 1 die Heizungsfreigabe (`-K1` fällt ab → beide 230-V-Heizkreise werden allpolig durch -K1 Pol 1/2 unterbrochen) und mit Kanal 2 die Antriebsfreigabe (`-K2` fällt ab → VM des Treibers spannungslos, Motor ohne Moment; ESTOP_OK öffnet, Firmware wird informiert).
* Stopp-Kategorie 0 = sofortiges Abschalten der Energiezufuhr der Aktoren (Heizer, Antrieb). Kein Wiederanlauf von selbst: Heizung nur über `-S1`, Antrieb nach Entriegeln von `-S0` durch Firmware-Quittierung (START).
* Die Heizungsabschaltung beruht auf elektromechanischen Kontakten und ist unabhängig von Firmware und SSR.

### 2.2 Übertemperaturschutz unabhängig vom SSR
* Der PID-Regler `-A1` führt zwei Alarmausgänge. **AL1** (absolute Obergrenze **420 °C** plus Fühlerbruch) liegt als Schließer in der Haltekette von `-K1`. Er ist als „öffnet im Alarm“ zu konfigurieren (Relais im Normalbetrieb angezogen, daher fällt es auch bei Ausfall der Reglerversorgung ab).
* Ein im Durchlasszustand ausgefallenes SSR (Standardfehlerbild: Kurzschluss) kann den Regler nicht mehr abschalten. Die Temperatur steigt, AL1 öffnet bei 420 °C, `-K1` fällt ab und unterbricht den Heizkreis **vor** dem SSR (Kontakt `-K1` Pol 1 liegt zwischen `-F3` und `-U1`). Der Schutz ist damit unabhängig von SSR-Ausfall, Firmware und Regelalgorithmus.
* **Restrisiko:** Fällt der Regler selbst so aus, dass er weder regelt noch AL1 öffnet (z. B. Firmware-Hänger mit weiter geschlossenem Alarmrelais), greift nur noch der Hauptschalter/NOT-HALT. Empfehlung: zusätzlich einen vom Regler unabhängigen Übertemperaturschutz am Lötwalze (Temperatursicherung/STB, z. B. 450 °C, in Reihe in der L-Zuleitung der Heizpatrone, Auslösung irreversibel oder mit Handrückstellung). Für das Heizbett ist dies bereits durch `-F6` (130 °C, in Reihe mit `-E2`) umgesetzt.
* Zweite Alarmfunktion AL2 (Band ±10 K) ist reine Betriebsmeldung (TEMP_OK) und keine Sicherheitsfunktion.

### 2.3 Begründung: 5-V-Servoversorgung nicht über NOT-HALT
`-G2` bleibt nach NOT-HALT versorgt (nur Hauptschalter `-Q1` trennt alles). Grund: Die Servos halten die Werkzeugmodule; nach NOT-HALT ist der heiße Lötwalze (bis 370 °C) noch am Produkt (Solarzellen-String). Die Firmware kann – solange der ESP32 läuft – die Servos ansteuern und den Balken abheben. Die Servokräfte sind klein (Hobby-Servos, Hebelarm klein), eine Quetsch- oder Schergefahr entsteht nicht in sicherheitsrelevanter Größenordnung. Die gefährliche Energie (Heizung 230 V, Schrittmotor 24 V) ist abgeschaltet. Dies ist eine bewusste Entwurfsentscheidung und in der Risikobeurteilung zu dokumentieren; sie ist hinfällig, wenn Servomodule mit größeren Kräften verwendet werden.

### 2.4 Fehlerstromschutz (RCD)
`-F1` ist ein RCBO (1P+N, C16, 30 mA, Typ A empfohlen wegen der Gleichanteile von Netzteilen und SSR; Typ F/B nur bei Bedarf). 30 mA schützt auch den Bediener bei Berühren der PE-gebundenen Metallteile gegen Isolationsfehler der Heizpatrone. Hinweis: Entstörkondensatoren der Netzteile sowie SSR-Leckströme (typ. 1–10 mA) addieren sich; bei Fehlauslösungen Ableitströme messen.

### 2.5 PE-Konzept inklusive POM-Rollen-Problem
* **Alle** berührbaren Metallteile werden explizit mit dem Schutzleiter verbunden: Schaltschrankgehäuse bzw. Montageplatte, Kühlkörper der SSR, Bedienfeldblende (falls Metall), Alu-Profilrahmen, Portalwagenplatten, Lötwalze (Heizpatrone) und Heizbettplatte.
* **POM-Laufrollen sind elektrisch isolierend.** Der Portalwagen hat daher über Rollen/Schienen keinerlei PE-Verbindung. Er wird deshalb über einen eigenen, flexiblen **PE-Ausgleichsleiter** (W6, 1 × 2,5 mm² grün-gelb, hochflexibel, in der Schleppkette) an `-X4:4` und den PE-Punkt `-X1:13` angeschlossen. Die Heizerleitung W5 führt zusätzlich einen PE-Leiter (`-X4:3`); beide PE-Klemmen im Klemmkasten sind gebrückt (Redundanz).
* Der Rahmen wird über W14 (1 × 4 mm² grün-gelb, Ringkabelschuh, Zahnscheibe) an `-X1:12` angeschlossen. Eloxierte Alu-Profile isolieren: Anschlusspunkt blank machen oder Kontaktscheibe/Schneidmutter verwenden; Rahmenteile untereinander durch Zahnscheiben/Verbindungsleitung überbrücken.
* Lötwalze: PE über Ring-/Gabelkabelschuh unmittelbar am Balkenkörper (nicht über die Heizpatrone allein); Durchgang vom Balken bis `-X1` PE messen.
* Thermoelement: ungeerdet (isoliertes Mantelthermoelement) einbauen oder Isolation Messstelle/Balken sicherstellen; Eingangs-Potentialtrennung des Reglers laut Herstellerangabe prüfen.
* Im Klemmkasten -X4 sind 230-V-Klemmen (keramisch, Kriech-/Luftstrecken beachten) räumlich von den Kleinspannungsklemmen (Servo, TC) getrennt (Trennsteg/≥ 6 mm); Deckel mit Berührschutz, Zugentlastungen an allen Leitungen.

### 2.6 Restrisiken
| Restrisiko | Maßnahme / Hinweis |
|---|---|
| Heiße Oberflächen (Lötwalze 370 °C, Heizbett, Heißluftdüsen) | Warnkennzeichnung (heiße Oberfläche), Abkühlzeit abwarten; Abdeckung/Schutzhaube prüfen |
| Verbrennungsgefahr beim Zugriff nach NOT-HALT (Balken bleibt heiß) | Servo-Abheben nach NOT-HALT (siehe 2.3); Restwärmeanzeige am Regler; Unterweisung |
| Lot-/Flussmitteldämpfe | **Absaugung dringend empfohlen** (Punktabsaugung am Lötwalze, Aktivkohle/HEPA-Filter), Arbeitsplatzbewertung |
| Einzugs-/Quetschstellen Portal/Riemen | mechanische Risikobeurteilung (nicht Teil dieses Dokuments), Endschalter, Not-Halt erreichbar |
| Berühren 230-V-Teile bei geöffnetem Schrank / Klemmkasten | Berührschutz, Abdeckungen, Schloss/Werkzeug zum Öffnen, `-Q1` abschließbar |
| Single-Channel-Auslegung pro Funktion (Heizen: Kanal 1/-K1; Antrieb: Kanal 2/-K2; keine Rückführung/Überwachung der Kontakte) | Für höhere Anforderungen nach EN ISO 13849-1 Kategorie/PL ermitteln, ggf. Sicherheitsrelais mit Rückführkreis |
| SSR-Leckstrom, SSR-Kurzschluss | -K1 trennt Heizkreis; Spannungsfreiheit nach `-Q1` aus prüfen |
| Firmware-Fehler | Heizung ist firmwareunabhängig (PID + Hardwarekette); Antrieb hat Endschalter + NOT-HALT |
| Rückspeisung 5 V beim USB-Flashen | beim Programmieren `-F9` ziehen oder 5-V-Schottky-Diode im 5-V-Zweig |

---

## 3 Leistungsbilanz

230-V-Seite (Annahmen: Wirkungsgrad Netzteile ≈ 85–90 %; PID je ≈ 5 VA):

| Verbraucher | Leistung | Strom bei 230 V | Basis | Option Heizbett | Option Heißluft |
|---|---|---|---|---|---|
| `-E1` Heizpatrone Lötwalze | 800 W | 3,48 A | x | x | x |
| Steuerung (G1 ≈ 60 W DC → ≈ 70 W AC, G2 im G1-Strom enthalten, A1 ≈ 5 VA, K1/K2/H1) | ≈ 90 W | ≈ 0,4 A | x | x | x |
| `-E2` Heizmatten 4 × 250 W | 1000 W | 4,35 A | – | x | – |
| 3 Heißluftstationen à ≤ 700 W | 2100 W | 9,13 A | – | – | x |
| `-A2` + `-U2` (Steuerung Option) | ≈ 10 W | < 0,1 A | – | x | – |
| **Summe** | | | **≈ 0,6 kW / ≈ 2,6 A** | **≈ 1,6 kW / ≈ 7,0 A** | **≈ 2,7 kW / ≈ 11,7 A** |

Alle Varianten bleiben unter 16 A / 3,68 kW (Netzstecker, `-F1` C16, `-Q1`, Netzleitung 3G1,5 mm²). Bei Heißluft ist die Summe (11,7 A) im Dauerbetrieb nahe an dem, was eine 16-A-Steckdose/ein Netzstecker dauerhaft ohne Erwärmung trägt: Steckverbindung prüfen, Stecker nicht überlasten.

24-V-Seite (`-G1` 150 W / 6,25 A):

| Verbraucher | Leistung |
|---|---|
| NEMA17 über TMC2209 (z. B. 1,5 A Phase, 24 V) | ≈ 36 W Spitze |
| `-G2` (5 V/4 A typ., Eingang) | ≈ 23 W |
| `-K1`, `-K2` Spulen | ≈ 2 W |
| ESP32 Logik, Sonstiges | im 5-V-Zweig enthalten |
| **Summe typ. / Spitze** | ≈ 60 W / ≈ 75 W → 40–50 % Auslastung von `-G1` |

5-V-Seite (`-G2` 10 A, `-F9` 5 A T): ESP32 ≈ 0,25 A, OLED ≈ 0,02 A, 3 Servos im Stand je ≈ 0,1 A, bewegt je 0,5–0,8 A, Blockierstrom je nach Servo bis > 2 A (Netzteil und -F9 nicht für 3 gleichzeitig blockierte Servos ausgelegt; typ. Betrieb ≈ 1–3 A).

---

## 4 Bauteilliste (Kennzeichnung nach IEC 81346, funktionsbezogen)

| Kennz. | Bauteil | Daten / Hinweis |
|---|---|---|
| -X0 | Netzstecker (Schuko) | 16 A / 250 V, mit Netzleitung W1 H05VV-F 3G1,5 |
| -Q1 | Hauptschalter 2-polig, abschließbar | ≥ 20 A, trennt L und N |
| -F1 | RCBO 1P+N, C16, 30 mA | Typ A, Schaltvermögen ≥ 6 kA |
| -F2 | Feinsicherung 2 A T | Eingang -G1 |
| -F3 | Feinsicherung 6,3 A T | Heizkreis Lötwalze |
| -F4 | Feinsicherung 6,3 A T (Heizbett) oder LS-Schalter B16 (Heißluft) | Variante A / B |
| -F5 | Feinsicherung 1 A T | Versorgung -A1/-A2 |
| -F6 | Bimetall-Thermostat 130 °C, Öffner, ≥ 10 A / 250 V | in Reihe zu -E2 (Heizbett), auf Bettplatte |
| -F7 | Sicherung 2 A (T) 24 V DC | Steuerkreis NOT-HALT |
| -F8 | Sicherung 2 A T 24 V DC | Motorversorgung VM |
| -F9 | Sicherung 5 A T | 5-V-Zweig (ESP32 + Servos) |
| -G1 | Netzteil 24 V DC / 150 W | Mean Well HDR-150-24 |
| -G2 | DC/DC 24 V → 5 V, 10 A | Mean Well DDR-60G-5 |
| -K1 | Installationsschütz 2 S + Hilfskontakt 1 S, Spule 24 V DC, ≥ 16 A AC-1 | Heizungsfreigabe; Pol 1 Lötwalze, Pol 2 Heizbett/-X5, Hilfskontakt 13/14 Selbsthaltung |
| -K2 | Relais 24 V DC, 2 Schließer (13/14, 23/24), zwangsgeführt empfohlen | „Antrieb frei“ |
| -D1, -D2 | Freilaufdioden 1N4007 | parallel zu -K1/-K2-Spule |
| -U1 | Halbleiterrelais 25 A, Last 24–280 VAC, Eingang 4–32 VDC | Heizpatrone Lötwalze, auf Kühlkörper |
| -U2 | Halbleiterrelais 25 A | Heizbett (optional), gemeinsamer Kühlkörper |
| -A1 | PID-Regler Omron E5CC-QX2ASM-800 | TC-Eingang, SSR-Ausgang, AL1/AL2 |
| -A2 | PID-Regler (gleicher Typ), optional | Heizbett |
| -A3 | ESP32-DevKitC | 3,3 V Logik |
| -A4 | Schrittmotortreiber TMC2209 | Modul, VIO 3,3 V |
| -B1 / -B2 | Endschalter HOME / END | Öffner (Mikroschalter), Anschlüsse GND/Signal |
| -B3 | Thermoelement Typ K im Lötwalze | ungeerdet; IEC-Farbcode + grün / − weiß |
| -B4 | Thermoelement Typ K Heizbett (optional) | |
| -E1 | Heizpatrone 230 V / 800 W (RS 374-2460, Ø12,5 × 200) | im Lötwalze, Balkenkörper an PE |
| -E2 | Silikon-Heizmatten 4 × 250 W, parallel (optional) | |
| -H1 | LED-Leuchtmelder 230 V „Heizung aktiv“ | Bedienfeld |
| -M1 | Schrittmotor NEMA17 | Spulen A1/A2 und B1/B2 |
| -M2 / -M3 / -M4 | Servos FLUX / SOLDER / HOLDDOWN | 5 V |
| -P1 | OLED-Display SSD1306, I²C | 3,3 V |
| -S0 | NOT-HALT-Taster, 2 Öffner, rastend | Bedienfeld |
| -S1 | Taster „Heizung EIN“ (Schließer) | |
| -S2 | Taster „Heizung AUS“ (Öffner) | |
| -S3 / -S4 | START (Schließer) / STOP (Öffner) | |
| -S5 / -S6 | JOG− / JOG+ (Schließer) | |
| -S7 | Drehgeber mit Taster (z. B. EC11) | |
| -X1 | Reihenklemmen 230 V: Verteilung, Abgänge, PE | Tabelle 5.1 |
| -X2 | Reihenklemmen 24 V/Signale Bedienfeld | Tabelle 5.2 |
| -X3 | Reihenklemmen Feldseite (Motor, Endschalter, Servos) | Tabelle 5.3 |
| -X4 | Klemmkasten am Portalwagen (Keramikklemmen, Stecker) | Tabelle 5.4 |
| -X5 | Steckdose 230 V / 16 A (Option Heißluft) | schaltet -K1 Pol 2 |
| -C1 | Elko 100 µF / 50 V an VM/GND des TMC2209 | möglichst nah am Treiber |
| -C2 | Elko ≈ 1000 µF / 10 V im Klemmkasten -X4 (Servo-Puffer, empfohlen) | |
| -R1…-R4 | Widerstände 10 k nach 3,3 V | Pull-ups GPIO36, 39, 34, 35 |
| – | Kühlkörper für -U1/-U2 (≤ 2,5 K/W), an PE | siehe Abschnitt 7 |

---

## 5 Klemmenplan

(`●` = PE-Klemme; Klemmennummern entsprechen den Schaltplanblättern.)

### 5.1 -X1 (230 V, Schaltschrank)

| Klemme | Signal | von / nach | Ader |
|---|---|---|---|
| 1…4 | L Verteilung (gebrückt) | -F1 Ausgang → -F2, -F5, -F3, -F4 | braun 1,5 mm² |
| 5…9 | N Verteilung (gebrückt) | -F1 N → -G1, -A1, -A2, -U/-E-Rückführung, -X5 | blau 1,5 mm² |
| 10 ● | PE Netz | -X0/W1 PE | grün-gelb 1,5 mm² |
| 11 ● | PE Gehäuse/Montageplatte, Kühlkörper | PE-Schiene | grün-gelb |
| 12 ● | PE Rahmen | W14 (1 × 4 mm²) | grün-gelb |
| 13 ● | PE Portal | W6 (1 × 2,5 mm²) → -X4:4 | grün-gelb |
| 14 ● | PE -G1 / -G2 / Bedienfeldgehäuse | | grün-gelb |
| 15 ● | PE Reserve | | |
| 20 | L' Lötwalze (nach -U1) | W5 braun → -X4:1 | 1,0 mm² |
| 21 | N Lötwalze | W5 blau → -X4:2 | 1,0 mm² |
| 22 ● | PE Lötwalze | W5 grün-gelb → -X4:3 | 1,0 mm² |
| 23 | L' Heizbett (nach -U2), Option | W15 braun | 1,0 mm² |
| 24 | N Heizbett, Option | W15 blau | 1,0 mm² |
| 25 ● | PE Heizbett, Option | W15 grün-gelb | 1,0 mm² |
| 26 | L' für -H1 (hinter -K1 Pol 1) | W4 braun | 0,75 mm² |
| 27 | N für -H1 | W4 blau | 0,75 mm² |
| 28 ● | PE Bedienfeld/-H1 | W4 grün-gelb | 0,75 mm² |

### 5.2 -X2 (24 V / Signale Bedienfeld)

| Klemme | Signal | von → nach |
|---|---|---|
| 1 | +24 V_S (nach -F7) | → -S0 Kanal 1 (11) |
| 2 | Knoten hinter -S2 | -S2 (2) / -S1 (3) ↔ -K1 13 |
| 3 | Knoten hinter -S1 | -S1 (4) ↔ -K1 14, Kette → -A1 AL1 |
| 4 | +24 V_S | → -S0 Kanal 2 (21) |
| 5 | -S0 Kanal 2 (22) | → -K2 A1 |
| 6 | GND / 0 V Bedienfeld (gemeinsam für S3…S7, P1) | 0 V |
| 7 | START | -S3 → GPIO13 |
| 8 | STOP | -S4 → GPIO14 |
| 9 | JOG− | -S5 → GPIO16 |
| 10 | JOG+ | -S6 → GPIO17 |
| 11 | ENC_A | -S7 A → GPIO4 |
| 12 | ENC_B | -S7 B → GPIO34 |
| 13 | ENC_SW | -S7 Push → GPIO35 |
| 14 | +3,3 V | → -P1 |
| 15 | SDA | GPIO21 ↔ -P1 |
| 16 | SCL | GPIO22 ↔ -P1 |
| 17 | Reserve | |
| 18 ● | Schirm W3 / PE | |
| 20…22 | +24 V Verteilung | |
| 23…25 | 0 V Verteilung | |

### 5.3 -X3 (Feldseite Kleinspannung)

| Klemme | Signal | Ziel |
|---|---|---|
| 1 / 2 | Motor A1 / A2 (Spule A) | -M1 (W11) |
| 3 / 4 | Motor B1 / B2 (Spule B) | -M1 (W11) |
| 5 | HOME-Signal | -B1 → GPIO32 (W12) |
| 6 | HOME-GND | -B1 (W12) |
| 7 | END-Signal | -B2 → GPIO33 (W13) |
| 8 | END-GND | -B2 (W13) |
| 10 / 11 / 12 | +5 V / GND / PWM FLUX | -M2 (W8) → -X4:10…12 |
| 13 / 14 / 15 | +5 V / GND / PWM SOLDER | -M3 (W9) → -X4:13…15 |
| 16 / 17 / 18 | +5 V / GND / PWM HOLDDOWN | -M4 (W10) → -X4:16…18 |
| 19 ● | Schirm W11 / PE | |

Thermoleitung W7 (Typ K) wird ohne Klemmenzwischenstufe direkt an `-A1` (TC+/TC−) angeschlossen (Thermo-Mini-Stecker oder Ausgleichsklemmen; keine Messing-/Kupferklemmen im TC-Pfad).

### 5.4 -X4 (Klemmkasten Portalwagen)

| Klemme | Signal | Ziel |
|---|---|---|
| 1 | L' Heizpatrone (Keramik) | W5 braun → -E1 |
| 2 | N Heizpatrone (Keramik) | W5 blau → -E1 |
| 3 ● | PE Lötwalze | W5 grün-gelb → Balkenkörper |
| 4 ● | PE Portalbleche | W6 → Wagenplatten (mit 3 gebrückt) |
| 5 | TC+ (grün) | W7 → -B3 (Thermo-Buchse Typ K) |
| 6 | TC− (weiß) | W7 → -B3 |
| 10 / 11 / 12 | +5 V / GND / PWM FLUX | -M2 (Servo-Stecker) |
| 13 / 14 / 15 | +5 V / GND / PWM SOLDER | -M3 |
| 16 / 17 / 18 | +5 V / GND / PWM HOLDDOWN | -M4 |

-C2 (≈ 1000 µF / 10 V) zwischen +5 V und GND im Klemmkasten, 230-V-Bereich und Kleinspannung räumlich trennen.

---

## 6 Leitungsliste

Längen sind Schätzwerte (Entwurf); Schleppkettenleitungen mit Biegeradius ≥ 10 × Außendurchmesser verlegen, Kettenlänge ≈ 1,2–1,5 m, Festpunkt Rahmenmitte.

| Nr. | von | nach | Typ | Adern | Länge |
|---|---|---|---|---|---|
| W1 | -X0 (Netzstecker) | -Q1 | H05VV-F | 3G1,5 | ≈ 2,0 m |
| W2 | -X2 (1…5) | Bedienfeld (-S0, -S1, -S2) | YSLY-JZ (Steuerleitung) | 5G0,75 | ≈ 1,5 m |
| W3 | -X2 (6…16, 18) | Bedienfeld (-S3…-S7, -P1) | LiYCY (geschirmt) | 12 × 0,25 | ≈ 1,5 m |
| W4 | -X1 (26…28) | -H1 | H05VV-F | 3G0,75 | ≈ 1,5 m |
| W5 | -X1 (20…22) | -X4 (1…3) | Silikon-Heizleitung, schleppkettentauglich | 3G1,0 (L, N, PE) | ≈ 3,5 m |
| W6 | -X1:13 (PE) | -X4:4 | flexible Einzelader grün-gelb, hochflexibel/Kettenleitung | 1 × 2,5 | ≈ 3,5 m |
| W7 | -A1 (TC+/TC−) | -X4:5/6 → -B3 | Thermoleitung Typ K (IEC grün, + grün / − weiß), Silikon/PTFE, kettentauglich | 2 × 0,5 | ≈ 3,5 m |
| W8 | -X3 (10…12) | -X4 (10…12) → -M2 | Kettenleitung (z. B. LiYY/PUR) | 3 × 0,5 | ≈ 3,5 m |
| W9 | -X3 (13…15) | -X4 (13…15) → -M3 | wie W8 | 3 × 0,5 | ≈ 3,5 m |
| W10 | -X3 (16…18) | -X4 (16…18) → -M4 | wie W8 | 3 × 0,5 | ≈ 3,5 m |
| W11 | -X3 (1…4, 19) | -M1 | LiYCY (geschirmt, Schirm einseitig PE) | 4 × 0,5 | ≈ 1,0 m |
| W12 | -X3 (5, 6) | -B1 HOME | LiYY | 2 × 0,25 | ≈ 1,0 m |
| W13 | -X3 (7, 8) | -B2 END | LiYY (ggf. geschirmt) | 2 × 0,25 | ≈ 3,0 m |
| W14 | -X1:12 (PE) | Alu-Rahmen | H07V-K grün-gelb | 1 × 4 | ≈ 1,0 m |
| W15 (opt.) | -X1 (23…25) | Heizbett-Anschlusskasten (-F6, -E2) | Silikon-Heizleitung | 3G1,0 | ≈ 2,0 m |
| W16 (opt.) | -A2 (TC+/TC−) | -B4 | Thermoleitung Typ K | 2 × 0,5 | ≈ 2,0 m |
| W17 (opt.) | -X5 / Stationen | Handstücke am Portal | Herstellerleitungen der Heißluftstationen | – | je nach Gerät |

Spannungsabfall Servoleitung (3 × 0,5 mm², 3,5 m hin/zurück ≈ 0,25 Ω): ≈ 0,25 V bei 1 A, ≈ 0,5 V bei 2 A. Maßnahmen: `-G2` ggf. auf ≈ 5,2 V trimmen, `-C2` im Klemmkasten, nur Servos mit Betriebsbereich bis 6 V verwenden. Innenverdrahtung Schaltschrank: 230 V 1,0–1,5 mm² H07V-K (braun/blau/grün-gelb), 24 V und 5 V 0,75–1,0 mm² (rot +24 V/+5 V, blau 0 V), Signale 0,25–0,5 mm².

---

## 7 SSR-Kühlkörper-Dimensionierung

* `-U1`: Laststrom `I = P / U = 800 W / 230 V = 3,48 A`. Durchlassverlust ≈ `1,5 V × 3,48 A ≈ 5,2 W`.
* `-U2` (Option): `I = 1000 W / 230 V = 4,35 A`, Verlust ≈ `1,5 V × 4,35 A ≈ 6,5 W`. Beide zusammen ≈ 9,8 W.
* Annahme: Schaltschrank-Innentemperatur 45 °C, zulässige Gehäuse-/Bodenplattentemperatur des SSR mit Reserve 80 °C → ΔT = 35 K.
  * nur `-U1`: `R_th,ges ≤ 35 K / 5,2 W ≈ 6,7 K/W`, abzüglich Übergang SSR–Kühlkörper (Wärmeleitpaste ≈ 0,2 K/W) → Kühlkörper ≤ ≈ 6,5 K/W (gewählter Crydom HS501DR: ca. 1,5 K/W – ausreichend).
  * `-U1` + `-U2` auf gemeinsamem Kühlkörper: `35 K / 9,8 W ≈ 3,6 K/W` → Kühlkörper ≤ ≈ 3,3 K/W.
* **Empfehlung:** Kühlkörper ≤ 2,5 K/W (z. B. Profil ≈ 100 × 80 mm mit Rippen, senkrecht montiert, freie Konvektion; ggf. kleiner Lüfter), mit Wärmeleitpaste, Anzugsmoment lt. Datenblatt, Kühlkörper an PE. Die 25-A-Typen sind weit überdimensioniert (Reserve für Lastkurzschluss-Anlauf, Verschleiß); SSR-Datenblatt mit Derating-Kurve gegenprüfen.
* Das SSR (Nullspannungsschalter) erzeugt im Betrieb Oberschwingungen im Burst-Mode; Steuerperiode ≈ 2 s (siehe 8).

---

## 8 Konfiguration der PID-Regler (Omron E5CC-QX2ASM-800)

> **Hinweis:** Parameternamen und -werte nachfolgend sind sinngemäß aus dem Handbuch-Wissen zusammengestellt und **vor der Inbetriebnahme gegen das aktuelle Omron-E5CC-Handbuch (Digital Temperature Controller, User's Manual) zu prüfen** (Menü-Ebenen: Initial Setting Level, Advanced Function Setting Level, Adjustment Level). Klemmennummern/Pins des Geräts sind im Schaltplan funktionsbezogen dargestellt und aus dem Handbuch zu ergänzen.

| Funktion | Einstellung |
|---|---|
| Eingangstyp (Input Type) | Thermoelement **Typ K**, Messbereich so wählen, dass 420 °C sicher darstellbar sind (z. B. 0…500 °C oder −200…1300 °C) |
| Temperatureinheit | °C |
| Sollwert SP | **370 °C** (Set Point, ggf. später Rezeptwert) |
| Regelart | 2-PID (PID mit Autotuning) |
| Ausgang 1 (Control Output 1) | Spannungsausgang für SSR (12 V DC, max. ≈ 21 mA); SSR-Eingang muss ≥ 4 V bei < 20 mA zulässig sein (Datenblatt SSR prüfen) |
| Steuerperiode (Control Period) | ≈ 2 s (SSR) |
| Alarm 1 (AL1) | Typ **absolute Obergrenze** (Absolute-value upper-limit alarm), Alarmwert **420 °C**; Ausgabelogik **„öffnet im Alarm“** (Alarm Output Logic / „Open in alarm“) damit der Kontakt im Normalbetrieb geschlossen und bei Alarm **oder Netzausfall** offen ist; **Fühlerbruch/Input Error** muss den Alarm 1 ebenfalls auslösen (je nach Firmware „Alarm Output Assignment“ bzw. Verhalten bei Input Error, am Gerät mit abgezogenem Fühler testen). Alarm-Standby-Sequenz für AL1 so einstellen, dass auch beim Anfahren keine unsichere Zeitspanne entsteht (testen). Latching optional: Wiederanlauf erfolgt ohnehin nur über -S1 |
| Alarm 2 (AL2) | Typ **Abweichungsband** (Deviation range) ±**10 K** um SP; der Kontakt (Schließer) muss **innerhalb** des Bandes geschlossen sein (je nach Typ „Upper/Lower limit range“ mit „schließt im Alarm“ bzw. „Upper/Lower limit“ mit „öffnet im Alarm“ – nach Handbuch wählen), Standby-Sequenz aktiv (kein TEMP_OK vor erstem Erreichen) |
| Sensorfehlerverhalten | Stellgröße bei Fühlerbruch auf 0 % (MV at error) |

**Autotuning-Ablauf (Lötwalze)**
1. Mechanik fertig montiert (Balken in Betriebslage, Haube/Absaugung wie später), Umgebung ruhig, SP = 370 °C.
2. Hauptschalter ein, `-S1` drücken (Heizung frei, `-K1` angezogen), Regler im Run-Mode.
3. Autotuning starten („AT Execute“; bei kleinen Massen bevorzugt „40 % AT“ bzw. 100 % AT laut Handbuch), dabei Balken nicht berühren/verändern, Überschwinger beobachten (AL1 bei 420 °C bleibt als Hardwaregrenze aktiv).
4. Nach Abschluss P/I/D-Werte notieren; mit realer Last (Lötbetrieb, Wärmeentzug durch Zellen) validieren: Überschwingen < ≈ 5 K, Einschwingzeit akzeptabel; bei Bedarf manuell nachführen (P erhöhen bei Schwingen, I verringern bei Überschwingen).
5. Werte dokumentieren; beim Heizbett (`-A2`) entsprechend mit eigenem SP (typ. 60–120 °C) und -F6 (130 °C) als Hardwarereserve.

---

## 9 Inbetriebnahme-Checkliste Elektrik

Nur durch Elektrofachkraft; Prüfmittel und Verfahren nach DIN VDE 0100-600, DIN EN 60204-1 (Abschn. 18) bzw. DIN EN 50699 / VDE 0701-0702 anwenden; Messwerte protokollieren.

1. **Sichtprüfung:** Verdrahtung gegen Schaltplan, Aderfarben, Klemmenbeschriftung, Zugentlastungen, Quetschstellen in der Schleppkette, Sicherungswerte (F1…F9), Berührschutz, Beschriftungen/Warnschilder (heiß, 230 V).
2. **Durchgängigkeit des Schutzleiters** (spannungsfrei): von `-X0` PE zu Schaltschrankgehäuse/Montageplatte, Kühlkörper, Bedienfeldblende, Alu-Rahmen, **Portalwagenplatten** (über W6, Rollen nicht mitzählen!), Lötwalze, Heizbettplatte, Gehäuse `-X5`; Richtwert < 0,3 Ω bzw. Spannungsfallgrenze nach Prüfnorm. Alle bewegten Positionen des Portals prüfen (Kette in beiden Endlagen).
3. **Isolationswiderstand** (500 V DC): L+N gegen PE ≥ 1 MΩ (Elektronik/Netzteile/SSR nach Herstellerangabe abklemmen oder Ableitstrommessung); Heizpatrone gegen Balkenkörper/PE ≥ 1 MΩ (kalt, ggf. Heizpatrone trocknen/Ausheizen), Heizmatten gegen Platte ≥ 1 MΩ.
4. **Spannungsfreier Funktionstest:** Schaltstellung `-Q1`, Verdrahtung der Hilfsstromkreise (NOT-HALT-Kette durchgängig bei nicht gedrücktem -S0), keine Kurzschlüsse 24 V/0 V, 5 V/0 V.
5. **Erstes Einschalten stufenweise:** zuerst nur Steuerteil (`-G1`, `-G2`, ESP32, Regler; Heizerleitungen abgeklemmt oder -F3/-F4 gezogen): Spannungen 24 V ± 5 %, 5 V ± 5 % (ggf. justieren), 3,3 V am ESP32.
6. **RCD-Test:** Prüftaste (T) am RCBO, außerdem Messung mit RCD-Tester: Auslösung ≤ 300 ms bei IΔn, Nichtauslösung bei 0,5 × IΔn, bei 5 × IΔn ≤ 40 ms.
7. **Polung des Thermoelements:** `-B3` erwärmen (z. B. Heißluft/Hand): Anzeige am Regler steigt und liegt im plausiblen Bereich; bei fallender Anzeige beim Erwärmen sind TC+/TC− vertauscht (Farbe + grün, − weiß, IEC). Messstelle mit Referenzthermometer plausibilisieren. Fühlerbruch-Test: TC abziehen → AL1 öffnet, `-K1` fällt ab, Heizung aus.
8. **Funktionstest NOT-HALT:** Heizung mit `-S1` einschalten (K1 zieht an, H1 leuchtet, Strommessung am Heizer), `-S0` drücken: `-K1` fällt ab, H1 aus, **kein** Heizerstrom, Spannungsfreiheit am Lastausgang von `-U1` (nur Messung durch Fachkraft); `-K2` fällt ab, VM = 0 V, ESTOP_OK im Firmware-Log = offen, Motor lässt sich von Hand drehen. Nach Entriegeln von `-S0` darf die Heizung **nicht** selbst wieder anlaufen – erst nach `-S1`.
9. **Funktionstest Selbsthaltung:** `-S2` betätigen → Heizung aus, bleibt aus; Netz aus/ein (Spannungsunterbrechung) → Heizung bleibt aus bis `-S1`.
10. **Test AL1:** Alarmwert vorübergehend auf ≈ 60 °C setzen, Balken erwärmen → AL1 öffnet, `-K1` fällt ab; danach auf **420 °C** zurücksetzen und Wert überprüfen/protokollieren; Regler-Tastensperre aktivieren. Test AL2: TEMP_OK erscheint nur innerhalb ±10 K um SP.
11. **Regler-Autotuning** gemäß Abschnitt 8; Aufheizkurve und Regelgüte dokumentieren; SSR-Kühlkörpertemperatur nach 30 min Volllast < 70 °C.
12. **Antrieb:** Endschalter-Logik (Öffner) prüfen (Drahtbruch = Stopp), Treiberstrom (Vref) einstellen, Schrittverluste/Fahrtrichtung, JOG-Tasten; Servos einzeln mit Bereichsbegrenzung testen, Servoabhebung nach NOT-HALT als Firmware-Funktion prüfen.
13. **Heizbett/Heißluft (nur gewählte Variante):** `-F6`-Auslösung (130 °C) separat prüfen (ohne Regler, mit Referenzthermometer), Heißluft: `-X5` Schutzkontakt/Spannung, Gesamtstrom messen.
14. **Dokumentation:** Prüfprotokoll, Schaltplan-Revisionsstand, Parameterliste Regler, Risikobeurteilung (siehe 10) beilegen.

---

## 10 Hinweis zu EU-Maschinenverordnung und Niederspannungsrichtlinie (keine Rechtsberatung)

* Die Maschinenrichtlinie 2006/42/EG wird durch die **Verordnung (EU) 2023/1230 (Maschinenverordnung)** ersetzt, die ab **20. Januar 2027** gilt. Für ein **selbst gebautes Gerät** gelten – abhängig davon, ob es nur im eigenen Betrieb eingesetzt oder in Verkehr gebracht wird – je nach Rolle (Hersteller / Betreiber) Pflichten zur **Risikobeurteilung**, zur Einhaltung der grundlegenden Sicherheits- und Gesundheitsanforderungen, zur technischen Dokumentation und ggf. zur Konformitätserklärung/CE-Kennzeichnung.
* Elektrische Betriebsmittel unterliegen der **Niederspannungsrichtlinie 2014/35/EU** (hier 230 V AC) und der **EMV-Richtlinie 2014/30/EU**; für die Elektrik von Maschinen ist **DIN EN 60204-1** maßgeblich (u. a. Schutzmaßnahmen, NOT-HALT, Stopp-Kategorien, Prüfungen). Für Steuerungsfunktionen mit Sicherheitsbezug ggf. **DIN EN ISO 13849-1**, für NOT-HALT **DIN EN ISO 13850**.
* Beim Einsatz im Betrieb zusätzlich Betriebssicherheitsverordnung und Unfallverhütungsvorschriften (z. B. DGUV Vorschrift 3: regelmäßige Prüfung elektrischer Anlagen), Gefahrstoffbewertung (Lötdämpfe/Flussmittel, Absaugung).
* **Empfehlung:** vor Inbetriebnahme eine dokumentierte **Risikobeurteilung** (Gefährdungen Elektrik, Wärme, Mechanik, Dämpfe, Brand) durchführen und die Annahmen dieses Entwurfs (Stopp-Kategorie 0, Servoversorgung, Single-Channel-NOT-HALT je Funktion, fehlender Zweitschutz am Lötwalze) bewusst bewerten. Dieses Dokument ersetzt weder die Prüfung durch eine Elektrofachkraft noch eine Konformitätsbewertung; alle Normen-/Rechtsangaben sind vom Anwender auf Aktualität zu prüfen.
