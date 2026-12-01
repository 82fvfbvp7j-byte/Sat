# NLM-10 Lite – Umsetzung des Reviews (Revision L1)

Bezug: [03_Review_Lite_Bericht.md](03_Review_Lite_Bericht.md), unabhängiger Reviewer, Urteil „Go mit Auflagen“. Alle 36 Punkte sind bearbeitet:

- **U** = umgesetzt in CAD, Zeichnungen, Stückliste, Firmware oder Doku.
- **D** = in der Doku als Prüf- oder Arbeitsanweisung umgesetzt.
- **O** = als Option vorbereitet.

Nach den Änderungen:

- CAD, Kollisionsprüfung (12 Stellungen, keine Durchdringungen), 17 Zeichnungsblätter, Stückliste, Auslegung und Firmware (beide Varianten kompiliert) sind neu erzeugt.
- Die Renderings werden neu erzeugt.

| ID | Schwere | Umsetzung | Status |
|---|---|---|---|
| RL-01 | kritisch | Auslegung Kap. 3 mit Einschnürwiderstand im Mantel neu gerechnet (obere Abschätzung 170–200 K bei 5 mm/s). Prozessgeschwindigkeit Lite 3–5 mm/s, Firmware-Standard `DEF_V_PROCESS` 5 mm/s, Taktzeit 5–8 min je Seite. Tischversuch als Freigabe (Montage Kap. 0, Konzept Kap. 5). Kupferring-Variante aus Cu-Rohr 12×1 beschrieben, Material als Option O01 in der Stückliste | U |
| RL-02 | wichtig | Reinigungshub für Lite aus (`DEF_CLEAN_ENABLED 0`). Bänder vor Pausen mit Lot benetzen, Absenktemperatur 250 °C. Standzeit im Tischversuch und in V6 messen. Nachverzinnen realistisch mit 45 min angesetzt | U/D |
| RL-03 | wichtig | Bandbreite 4 statt 6 mm (`BAND_W`); Toleranz ±1,55 mm mit echtem Festpunkt (RL-17) | U |
| RL-04 | wichtig | Zellkanten im Tischversuch und in V1–V3 im EL-Bild prüfen. Abhilfen: Cu-Ringe (erhaben) oder Startkraft 4–5 N mit Feder | D/O |
| RL-05 | kritisch | Waschanleitung neu: Litzenende mit Silikonkappe, oben halten, nicht tauchen, 1 h bei 120 °C trocknen, Isolation ≥ 2 MΩ **vor jedem Einbau** (Pflichtschritt), Chlorid-Wischtest, Lötwasser auf Phosphorsäure-Basis bevorzugt (Stückliste L02, L26) | U |
| RL-06 | wichtig | Geradheit zusätzlich warm prüfen (Prismen, Lineal); beste Drehlage über den Festpunkt-Stellring sichern. Ablösetest an allen 10 Ribbons | D |
| RL-07 | wichtig | Fühler jetzt bei Y = +98 neben Band 10 (nicht gegenüber der Kontaktlinie); Kalibrierung an Band 1/5/10 in Luft **und unter Last**; nur noch ein Stellring, kein „Kühlrippen“-Ring an der Gegenseite | U/D |
| RL-08 | Hinweis | Bilanz mit Zuschlägen 273 W, Patrone 500 W als Standard, MV-Grenze 75 % (Auslegung Kap. 2, Montage 6.1) | U |
| RL-09 | Hinweis | entfällt durch RL-34: Dochte werden vom Servo lagegeregelt 0,5–1 mm angedrückt (Teach-in) | U |
| RL-10 | Hinweis | Wenden „über Kopf“ festgelegt (Montage Kap. 6.9) | D |
| RL-11 | kritisch | Versuchsplan auf 360/370/380 °C begrenzt; Sollwertgrenze 380 °C, AL1 395 °C; Reserve nur über Geschwindigkeit, Vorwärmung und Cu-Ringe. Tank ≤ 20 ml, Schwamm nur feucht, Feuerlöscher, nicht brennbare Unterlage, nie unbeaufsichtigt (Konzept L9, Montage Kap. 7) | U |
| RL-12 | kritisch | Fühler geklemmt statt geklebt (Edelstahl-Mini-Schlauchschelle bei Y = +98, außerhalb der Zellbreite und der Messingwolle; CAD `K-L18`/`K-L22`). Zusätzlich LBA des E5CC auf die Abschaltkette mit Funktionsprüfung (Fühler ziehen); Bimetall im Keramikgehäuse, Schaltpunkt nach Messung. Upgrade: Patrone mit eingebautem Thermoelement (Stückliste L01) | U |
| RL-13 | kritisch | Schutzleiter nicht mehr über eine Schelle: M3-Schraube durch den Halter in den Festpunkt-Stellring (Gewindestift kontaktiert den Mantel), Nickel-Ringkabelschuh und Fächerscheibe, Nickel-Glasseideleitung bis zur Keramikklemme (Stückliste F45). Bügelträger mit eigener Schutzleiterader. Durchgang kalt und warm < 0,3 Ω, monatlich | U |
| RL-14 | wichtig | Tiefenanschlag `GAP_FREE` 0,5 mm: Ohne String bleibt die Patrone 0,18 mm über dem PTFE. Dafür Bett mit Messuhr auf ±0,2 mm zum Portal ausrichten. Checkliste „nicht ohne String starten“, Hinweis zum Netzausfall | U/D |
| RL-15 | wichtig | Berührschutz aus Lochblech für Portal und Parkstation sowie mobiler Lötrauchabsauger in der Stückliste (L25, L24). Montage Kap. 3.8. Das Blech ist nicht modelliert und wird bei der Inbetriebnahme angepasst | U/D |
| RL-16 | wichtig | Verdrehsicherung durch die Schraube Halter → Stellring (Festpunkt) | U |
| RL-17 | Hinweis | Echtes Festlager am litzenseitigen Halter, Gegenseite frei. Bandlagen vom Festpunkt gerechnet (`band_positions_cold`) | U |
| RL-18 | wichtig | Passschulterschraube Ø6×10 (Normlänge), Axialspiel mit Passscheiben 0,2–0,3 mm, Menge 2 (inkl. Reserve) | U |
| RL-19 | wichtig | Hubhebel neu: Nabe Ø24, 4× Ø3,2 auf Lochkreis Ø16 + Mitte Ø9, 5 mm dick, nur PC. Lochkreis vor dem Druck am gelieferten Horn abgleichen | U |
| RL-20 | wichtig | Zeichnung und Anleitung einheitlich: Ø6,0 (keine Passung), Stift mit Fügekleber eingeklebt (Loctite 648 in der Stückliste) | U |
| RL-21 | wichtig | MGN12H-Set 100 mm in fertiger Länge aus dem 3D-Drucker-Handel (keine gehärtete Schiene kürzen), nur noch 1 Set + Reserve | U |
| RL-22 | wichtig | Reinigungshub Lite 5 mm (`DEF_CLEAN_STROKE`) und standardmäßig aus | U |
| RL-23 | Hinweis | Maßblatt der Ooznest-Platte vor der Bestellung prüfen, notfalls 4× Ø5,2 selbst bohren (Stückliste, Montage 3.2) | D |
| RL-24 | Hinweis | belassen; Eilgangbeschleunigung niedrig, Rechtwinkligkeit nach den ersten Fahrten prüfen | D |
| RL-25 | wichtig | Motor- und Umlenkrollenhalter nur noch aus PC; Umlenkrollenhalter mit Spannlasche und Spannschraube M5 gegen die Schienenstirn (CAD). Kaufbare Alternativen sind in der Doku genannt | U |
| RL-26 | Hinweis | Klemmleiste aus Flachstahl 10×3 (3× steifer); `CLAMP_X0` 2 mm zur Zelle → 8 mm Klemmlänge. Patrone senkt 5 mm hinter der Zellkante ab (`MARGIN_IN`, Firmware `DEF_MARGIN_IN` 5) | U |
| RL-27 | Hinweis | Zuschnitt 182 −0,5/0, Sägekanten parallel; Anrisslinien als Anlegehilfe | U/D |
| RL-28 | Hinweis | Leitungen in weicher Schlaufe nahe der Pendelachse; Kraft links und rechts getrennt messen | D |
| RL-29 | Hinweis | Temperaturen von Träger, Wagen und Servo bei der Inbetriebnahme messen (Grenzen 80/60 °C), bei Bedarf Blechschirm | D |
| RL-30 | Hinweis | Bohrhinweise ergänzt (Stufenbohrer + Rundfeile, Bohrlehre für die Bettplatte) | D |
| RL-31 | Hinweis | Füllmenge ≤ 20 ml, Dichtheitstest 24 h | U/D |
| RL-32 | wichtig | Stückliste korrigiert, auch die aus Rev B übernommenen Fehler in Rev B selbst: F02-Text 270 mm, E08 Typ A (RS 136-7785 statt Typ-AC-Artikel), F19 zwei 1-m-Stücke. Ergänzt: Absauger, Berührschutz, Nickel-PE, Fügekleber, Kleinteile (M5×40, Spannschraube, Gewindestift M6, Blechschrauben), Patrone 500 W mit Datenblattanforderung, M3×12 für den Wagen | U |
| RL-33 | Hinweis | Widersprüche bereinigt: K3/Heizbett nur als Nachrüstoption, `params.py`-Kopf, PTFE 0,25 mm einheitlich, Dochte 28 mm, Kapitelverweise, TEMP_OK-Abbruch Lite 8 s | U |
| RL-34 | Hinweis | **Umgesetzt:** Flussmittelmodul als Schwenkarm am Servo (Arm = Tankdeckel L-503, Servohalter L-304). Es entfallen Schiene und Wagen, Schlittenplatte, Hubstift, Hubträger, Pendelschraube und Servohalter der zweiten Einheit | U |
| RL-35 | Hinweis | Cu-Ringe und Patrone mit eingebautem Thermoelement und Schutzleiter als Optionen beschrieben. Der Grundentwurf bleibt die selektiv verzinnte Standardpatrone (Kundenwunsch), Entscheidung im Tischversuch | O |
| RL-36 | Hinweis | Teilweise: Flussmittelmodul vereinfacht (RL-34). Der Hubstift bleibt ein Zylinderstift, weil eine Passschulterschraube mit Kopf neben dem Hebel keinen Platz hat | U |

**Nicht übernommen und warum:**

- Kauf-Motorhalter und Kauf-Riemenspanner (RL-25, Alternative): Die gedruckten Halter in PC mit Spannschraube passen ohne Geometrieänderung. Die Kaufteile sind gleichwertige Ersatzlösung.
- Passschulterschraube als Hubstift (RL-20/36): Platzgründe, siehe RL-36.
