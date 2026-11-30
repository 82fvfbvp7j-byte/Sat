# NLM-10 – Design-Review 2: Bericht des unabhängigen Reviewers

Stand: 2026-11-30 · Gegenstand: Prototyp-Konstruktion NLM-10 (CAD `cad/src/nlm10/*.py`, Berechnung `docs/02`, Elektrik `electrical/`, Firmware `firmware/`, Einkaufsrecherche `bom/research/`)
Prüfumfang: Anforderungserfüllung, Funktion, Thermik, Fertigbarkeit, Montage, Kompatibilität, Kollisionen, Sicherheit, Einfachheit, Dokumentation.
Methode: Durchsicht aller Unterlagen und Renderings, eigene Nachmessungen am CadQuery-Modell (Volumen/Massen, Bounding-Boxen, Mindestabstände, Materialprüfung an Bohrungen), Handrechnungen. Es wurde nichts gebaut oder getestet; alle Reibwerte und Temperaturen sind Abschätzungen.

---

## 1 Kurzurteil

**Das Konzept ist tragfähig, die Detailkonstruktion ist in diesem Stand nicht fertigungsreif.**

Gut gelöst und beizubehalten: stillliegender String mit fahrendem Portal auf V-Slot, Heizpatrone in einer Kupferwalze mit Stegen (thermisch sehr gutmütig: Temperaturabfall an den Walzenenden rechnerisch ≈ 1 K), motorischer Vorschub ab dem ersten Tag, Stringklemme, Tiefenanschlag, firmwareunabhängige Heizungs-Sicherheitskette, Totpunktlage des Hubhebels.

Vor der Fertigung zu beheben sind drei Gruppen von Mängeln:

1. **Echte Modellfehler, die im Kollisionscheck nicht auffallen**, weil dieser nur Durchdringungen prüft, nicht fehlendes Material und nicht modellierte Schrauben: Die Loslagerbohrung der hinteren Walzenwange ist weggeschnitten, die Gewinde für den Kettenhalter liegen im Fenster der Portalplatte, die Bohrbilder Stirnplatte/Motorhalter/Umlenkhalter passen nicht zusammen, und die Muttern der oberen Laufrollen haben zur Bettplatte praktisch keinen Platz.
2. **Die Schwebeeinheit funktioniert in der gezeichneten Form voraussichtlich nicht wie berechnet.** Kurze Gleitlagerführung (Stützlänge ≈ 30 mm), Servoangriff 48–72 mm außermittig und Werkzeugkontakt 108 mm unter der Führung ergeben Klemmneigung beim Heben und eine Reibhysterese von etwa ± 3,5–5 N bei 8 N Soll-Anpresskraft. Die „nahezu konstante Kraft ± 0,6 N“ aus der Auslegung wird so nicht erreicht.
3. **Sicherheit:** Heizkreis wird einpolig geschaltet, obwohl der Schuko-Stecker verpolbar ist. Der Schutzleiteranschluss sitzt in einem M4-Gewinde im 370 °C heißen Kupfer. Der Alarmwert 420 °C liegt über der Zündtemperatur von Isopropanol (≈ 399 °C), bei einem 166-ml-Flussmitteltank 82 mm neben der Walze.

Zusätzlich empfehle ich, das Niederhaltermodul für den ersten Prototyp wegzulassen: Es wirkt 26 mm (2,6 s bei 10 mm/s) hinter der Lötstelle, das Lot ist dann längst erstarrt. Das spart rund ein Drittel der Fertigungsteile.

Zählung: 6 kritische, 15 hohe, 20 mittlere, 7 geringe Befunde.

---

## 2 Befundtabelle

Schwere: **kritisch** = so nicht baubar oder nicht funktionsfähig · **hoch** = Funktion oder Sicherheit ernsthaft gefährdet · **mittel** = Nacharbeit oder Risiko im Betrieb · **gering** = Unstimmigkeit.

| ID | Kategorie | Schwere | Befund mit Nachweis | Empfehlung |
|---|---|---|---|---|
| R2-01 | Modellfehler / Lötmodul | kritisch | **NLM-404 Wange hinten:** Der Leitungsausschnitt (28 × 8, Z = ZB+5…ZB+13) schneidet die Loslagerbohrung Ø 5,1 (Mitte ZB+10) vollständig weg. Nachmessung: Um den Stift bleiben 42 von 259 mm³ Material, nur oberhalb. Der hintere Stützstift NLM-407 hängt frei, die Walze ist hinten nicht gelagert. | Ausschnitt nach unten legen (unterhalb ZB+5 ist die Wange ohnehin zu Ende) oder Wange 8 mm tiefer ziehen und nur zwei Schlitze für Heizleiter und TC fräsen. Bohrung als Langloch 5,1 × 7 in Y-Richtung nicht nötig, der Stift gleitet axial. |
| R2-02 | Funktion / Hubeinheit | kritisch | **Klemmgefahr beim Anheben.** Servohebel greift an der Hubnase bei Y = 48…72 mm an (NLM-304, Nase Y 36…80), Führung = 2 Wellen Ø 8 in 4 Bundbuchsen mit Stützlänge ≈ 30 mm (Buchsen Z 37…49 und 55…67 lokal, Mittenabstand 18 mm). Klemmbedingung μ ≥ L/(2e) = 30/(2·72) ≈ 0,21 (bzw. 0,14 mit Mittenabstand). Sinterbronze auf Stahl im Mischreibungsgebiet, warm und mit Flussmitteldampf: μ ≈ 0,15–0,25. Bei μ = 0,15 steigt die Servokraft bereits um Faktor ≈ 4. Die Auslegung (`02`, Abschnitt 4: Sicherheit 4,8) berücksichtigt das nicht. | Hubkraft in der Führungsmitte einleiten (Hebel zwischen den Wellen, Y = 0), **und** Führung ersetzen: eine Miniatur-Profilschiene MGN12H (≈ 100 mm, 3D-Drucker-Standardteil) je Modul statt NLM-302/303/304 mit Wellen und Buchsen. Alternativ LM8LUU (45 mm lang) mit ≥ 60 mm Stützlänge. |
| R2-03 | Funktion / Anpresskraft | hoch | **Reibhysterese der Schwebeeinheit.** Schleppkraft ≈ 3 N an der Walze greift 108 mm unter der Führungsmitte an (Kontakt Z 51,9, Buchsenmitte Z 160). Lagerreaktion ≈ 3·108/28 ≈ 11,6 N je Ende, Reibung 2·0,15·11,6 ≈ 3,5 N (bei μ = 0,2: 4,6 N). Soll-Anpresskraft 8 N gesamt. Die Kraft liegt damit je nach Bewegungsrichtung irgendwo zwischen ≈ 4 und 12 N. Die Buchsenachsabstände 44 ± 0,02 über drei Teile (NLM-302/303/304) verschärfen das. | Wie R2-02 (Wälzführung, μ ≈ 0,005 → Hysterese < 0,2 N). Führung so tief wie möglich setzen. Anpresskraft bei der Inbetriebnahme mit Küchenwaage unter der Walze in Heb- und Senkrichtung messen und dokumentieren. |
| R2-04 | Modellfehler / Rahmen | kritisch | **Bohrbilder Antrieb passen nicht.** Stirnplatte NLM-101/102: M5 bei (Y 192/214, Z −20/45). Motorhalter NLM-106: (214, **40**) statt 45. Umlenkhalter NLM-107: beide oberen Löcher bei Z **40**. Löcher bei Z 45 brechen zudem aus dem Schenkel aus (Schenkel endet Z 46, Loch Ø 5,5 bis 47,75). Außerdem überschneidet die Durchgangsbohrung der Kettenauflage (190, −18, Ø 5,5) die Gewindebohrung (192, −20, Ø 4,2): Mittenabstand 2,8 mm bei Radiensumme 4,85 mm. Die Schraubenköpfe der Kettenauflage lägen unter dem Motorhalter. | Bohrbild neu festlegen: Halter-Schenkel bis Z 55 verlängern, Löcher einheitlich z. B. Z −22 / +45, Y 196/216. Kettenauflage mit Winkeln K-F08 an der Stirnplatten-Innenseite befestigen oder Bohrungen auf Y 185/215, Z −18 mit ≥ 10 mm Abstand legen. Gleichteil-Anspruch NLM-101 = NLM-102 danach prüfen. |
| R2-05 | Modellfehler / Portal | kritisch | **NLM-201:** Die M5-Gewinde für den Kettenhalter NLM-203 bei (X ± 20, Z 118) liegen im Erleichterungsfenster (X ± 55, Z 80…140). Nachmessung: 0 mm³ Material um beide Bohrungen. | Fenster auf Z 80…108 verkleinern oder Kettenhalter an den Klemmenkasten-Bohrungen (Z 150) mit befestigen. Fenster wird als Kabeldurchführung gebraucht, also nicht streichen. |
| R2-06 | Kollision (nicht modellierte Schrauben) | kritisch | **Obere Laufrollen innen:** Rollen-Innenfläche Y 132,9, Bettplattenkante Y 125,0 → 7,9 mm. Rollenachse Z 49,85 liegt auf Höhe der Bettplatte (Z 43…51). M5-Sicherungsmutter 5 mm + Gewindeüberstand: Mit M5×30 greift die Mutter nicht voll (Paket 8+6+1+10,2+5 = 30,2 mm), mit M5×35 steht die Schraube 4,8 mm über → 9,8 mm > 7,9 mm, schleift über 1,7 m an der Bettkante. Schlüsselzugang zur Mutter fehlt ebenfalls. | Bettplatte auf 236–240 mm verschmälern (String 182 mm, Magnete Y ± 108 passen noch) oder RAIL_Y von 138 auf 145. Schrauben und Muttern der Rollen ins CAD aufnehmen und im Kollisionscheck mitprüfen. |
| R2-07 | Kollision / Thermik | hoch | **Niederhalterrollen gegen Hitzeschild:** Mindestabstand 0,5 mm in X (Rolle X bis 632,0, Schild ab 632,5), sobald Niederhalter gehoben und Walze gesenkt ist – das ist am Stringanfang der Normalfall. Beide Teile hängen an Pendelachsen mit Spiel. In Arbeitsstellung 3,9 mm zur 370 °C heißen Walze. Kugellager 625-2Z als Rolle direkt am Lot: Fett verkokt, Flussmittel dringt ein. | Falls der Niederhalter bleibt: X_HD_ROLL von −36 auf ≤ −45. Besser: Modul vorerst weglassen (R2-21). |
| R2-08 | Elektrische Sicherheit | kritisch | **Heizkreis einpolig geschaltet bei Schuko-Stecker** (Blatt 1: -F3, -K1 Pol 1 und -U1 nur in L; N direkt). Der Stecker ist verpolbar. Dann liegen Sicherung, Schütz und SSR im Neutralleiter und die Heizpatrone führt bei „Heizung aus“ und nach NOT-HALT volle Netzspannung gegen Erde. Die Aussage „allpolig“ im Elektrokonzept 2.1 stimmt nicht. | L und N der Heizpatrone über zwei Pole von -K1 schalten (3RT2015 hat drei Hauptkontakte). Für die Option Heizbett zweites Schütz. Alternativ unverwechselbarer CEE-Stecker 16 A blau oder Festanschluss. |
| R2-09 | Elektrische Sicherheit | hoch | **PE an der Walze:** M4 × 9 im Kupfer bei 370 °C (NLM-401, 9 Uhr hinten). Kupfer zundert, das Gewinde ist weich, Standard-Kabelschuhe und Silikonleitung (180 °C) sind dort nicht zulässig. Der Schutz gegen Körperschluss der 230-V-Patrone hängt an dieser einen Stelle; die Passung Patrone/Bohrung ist kein definierter PE-Kontakt. Walzenträger, Schlitten und Wangen sind nicht eigens geerdet (Pendelbolzen und Gleitlager sind keine PE-Verbindung). | Edelstahl-Stiftschraube M4 fest eingedreht, Nickel-Ringkabelschuh, Fächerscheiben, Leitung Nickel/Glasseide ≥ 400 °C bis zu einer kühlen Klemme am Walzenträger, von dort hochflexibel weiter. Walzenträger zusätzlich direkt erden. PE-Durchgang in den Wartungsplan (monatlich messen). Heizpatrone mit eigenem Erdleiter bestellen. Mittelfristig Kleinspannungsvariante prüfen. |
| R2-10 | Brandschutz | hoch | **Isopropanol neben 370 °C.** Tank NLM-501 fasst 166 ml (27 × 209 × 29,5 mm innen), Abstand zur Walze 82 mm, dazu IPA-feuchter Schwamm in der offenen Dochtkappe. Zündtemperatur IPA ≈ 399 °C, Flammpunkt 12 °C. Alarm AL1 steht auf 420 °C, also darüber. Ein gedruckter PETG-Tank ist an Schichtfugen nicht sicher dicht. | AL1 auf 395 °C, Sollwert-Obergrenze im Regler sperren. Tankvolumen auf 30–50 ml verkleinern. Tank aus Alu gefräst oder PP gedruckt, auf jeden Fall mit Auffangwanne aus Blech darunter. Schwamm nur mit Flussmittel tränken, nicht mit IPA nachfüllen, solange die Walze heiß ist. Löschdecke und CO₂-Löscher am Platz. |
| R2-11 | Funktion / Lötprozess | hoch | **Starre Walze auf 10 Ribbons, hartes Bett.** Vorder- und Rückseitenribbon liegen übereinander auf Aluminium + 0,25 mm PTFE. Höhenunterschiede (Ribbondicke, Bettebenheit 0,1 mm, Lotauftrag) können nicht ausgeglichen werden; die Pendelachse gleicht nur die Schräglage aus. Die Walze trägt dann auf 2–3 Ribbons, der Rest hängt am Lotmeniskus, und auf den Stegen ist nur das wenige vom Ribbon aufgenommene Lot. DR1 Punkt 4 (c) ist hier zu optimistisch. | Nachgiebige Unterlage als erste Versuchsvariante: Silikonmatte 1–2 mm (Vollmaterial, 40–60 Shore A) unter dem PTFE-Gewebe. Eine 180-µm-Zelle passt sich 50 µm zwischen zwei Ribbons mit < 0,1 N an (eigene Abschätzung). Nebeneffekt: weniger Wärmeabfluss ins Bett. Stege vor jedem Lauf gezielt mit Lot beladen (Lotdraht oder Tinner in der Parkstation). Plan B (Einzelspitzen) bereithalten. |
| R2-12 | Funktion / Ausrichtung | hoch | **Toleranzkette Steg ↔ Ribbon.** Zulässig ± 2,05 mm (Steg 5, Ribbon 0,9). Verbraucht werden: Wärmedehnung der Walze mit Festlager vorn 17·10⁻⁶ · 345 K · 201 mm ≈ 1,2 mm am hintersten Steg, dazu Einlegegenauigkeit und Säbeligkeit eines 1342 mm langen Strings. Ein seitlicher Anschlag für den String fehlt im Modell (die „Markierungsnuten“ sind nur ein Kommentar in `_bedplate`). | Stege 8 mm breit, Freistiche 10 mm. Walze mittig fixieren oder Teilung kalt 17,90 mm fertigen (ergibt 18,00 bei 370 °C). Anschlagleiste oder zwei Anschlagstifte am Bett plus Anschlag für die erste Zellkante. |
| R2-13 | Funktion / Verschleiß | hoch | **Blankes Kupfer bei 370 °C:** Zinn löst Kupfer, die Stege tragen ab; die nicht verzinnten Freistiche (nur 1 mm Stufe) verzundern, werden aber durch Flussmitteldampf wieder benetzbar, das Lot kriecht in die Freistiche. Standzeit unbekannt, eher Stunden als Wochen. | Freistiche 3 mm tief (Ø 24) und mit Lötstopp versehen (Hochtemperaturlack oder gezielt dunkel oxidiert, nach jedem Reinigen prüfen). Walze so lagern, dass sie um ihre Achse weitergedreht werden kann (frische Stegzone, siehe R2-14). Ausbaustufe: chemisch Nickel + Eisen (Lohnbeschichter) oder Kupferbalken mit 10 geklemmten, eisenbeschichteten Standard-Lötspitzen als Verschleißteil. Standzeitversuch in `06` aufnehmen. |
| R2-14 | Funktion / Lötmodul | hoch | **Walze hängt an zwei Stiften auf 12 Uhr (r = 10).** Gegen Verdrehen um die Stiftachse hält nur die M3-Klemmschraube vorn auf einem Ø-5-Edelstahlstift, der seinerseits mit M4 × 6 im Kupfer steckt. Die Schleppkraft (≈ 3 N · 25 mm = 0,075 Nm) wirkt bei jedem Lauf darauf, bei 370 °C und Temperaturwechseln. Löst sich die Verbindung, pendelt die Walze nach hinten und verdreht TC und Heizleiter. Die M3-Klemmschraube ist bei montiertem Träger nicht zugänglich (kein Loch in NLM-402 bei X 0, Y −126). | Walze beidseitig in der Mittelachse aufnehmen (Edelstahl-Zapfen oder Prismenauflage aus 1,5-mm-Edelstahlblech) mit formschlüssiger Verdrehsicherung, die in 30°-Schritten umsteckbar ist. Keine tragenden Gewinde in Kupfer. |
| R2-15 | Funktion / Kabel | hoch | **Kabelkräfte auf das schwimmende Werkzeug.** Mantelthermoelement Ø 3 (starr, 90° gebogen) und zwei Glasseide-Heizleiter gehen direkt von der pendelnden, 20 mm hebenden Walze zum festen Klemmenkasten. Das Mantel-TC wirkt als Feder mit mehreren Newton auf ein System, das 0,8 N je Ribbon einstellen soll. Die Heizleiter der BOM-Patrone H01 sind 250 mm lang und nicht für Dauerbiegung gebaut (typischer Bruch am Patronenaustritt). | TC kurz (≤ 80 mm) mit flexibler Anschlussleitung, Heizleiter und TC am Walzenträger zugentlasten. Der bewegte Abschnitt Träger → Klemmenkasten als freie Schlaufe aus hochflexibler Silikon- bzw. Thermoleitung. Patrone mit ≥ 500 mm Leitung und Knickschutz bestellen. |
| R2-16 | Fertigung / Lötwalze | hoch | **NLM-401 in Cu-ETP:** Patronenbohrung Ø 12,5 H7 × 221 (17,7 × D) und TC-Bohrung Ø 3,2 × 70 (22 × D) in schmierendem Reinkupfer. Wandstärken: TC-Bohrung 1,9 mm zum Außendurchmesser Ø 28 und 2,65 mm zur Patronenbohrung; M4-Kernloch 2,0 mm nach außen, 1,75 mm zur Patronenbohrung. Bohrerverlauf von 1 mm auf 70 mm führt zum Durchbruch. Die Patronenbohrung ist ein Sackloch: Eine festgebackene Patrone lässt sich nicht ausdrücken, die Walze ist dann Schrott. | Werkstoff CuTeP (CW118C) oder CuSP, beide gut zerspanbar bei ≈ 90 % der Leitfähigkeit. Patronenbohrung durchgehend oder Ausdrückbohrung Ø 5 von vorn. TC-Bohrung auf Ø 3,2 × 40 kürzen und auf r = 10 mit Grundkörper Ø 30 / Stege Ø 34 legen, oder TC in eine gefräste Längsnut mit Klemmblech. Reibahle 12,5 H7 in Überlänge einplanen; Bohrung erst nach Lieferung der Patrone auf Istmaß reiben. Patrone mit Hochtemperatur-Trennpaste montieren. |
| R2-17 | Kompatibilität / Einkauf | hoch | **PID-Regler:** Recherche fand bei RS nur E5CC-**CX**2ASM-800 (linearer Stromausgang, kein SSR-Spannungsausgang). Der Schaltplan verlangt E5CC-**QX**2ASM-800. Mit dem falschen Typ schaltet das SSR nicht. | Bestellnummer QX2ASM-800 beim Lieferanten verifizieren oder gleichwertigen Regler mit SSR-Ausgang und zwei Alarmrelais festlegen. In der Stückliste als „nicht ersetzen durch CX/RX“ markieren. |
| R2-18 | Elektrische Sicherheit | hoch | **RCBO:** Stückliste E08 nennt ABB DSE201 **C10, Typ AC**. Konzept verlangt C16, Typ A. Typ AC ist in Deutschland für Neuanlagen nicht zulässig und für Schaltnetzteile und SSR ungeeignet. Netzleitung E16 ist 3 × 1,0 mm² / 10 A, das Konzept rechnet mit 3G1,5 und bis 11,7 A (Heißluft). | Typ A (oder F) festlegen. Entweder durchgehend C10 + 1,0 mm² und die Heißluftoption streichen, oder C16 + 1,5 mm². |
| R2-19 | Kompatibilität / Federn | hoch | **Gewichtsausgleich:** Nachgemessene Schwebemasse Lötmodul 1,85 kg (18,1 N, ohne Kabel), passt zur Annahme 1,75 kg. Die recherchierte Feder F21 hat aber 0,13 N/mm bei 19 N Höchstkraft: Für 10 N wären ≈ 75 mm Federweg nötig, verfügbar sind ≈ 30 mm (Öse Schlitten Z ≈ 18 bis Augenschraube Z ≈ 109 lokal, L0 = 60). Flussmittelmodul wiegt nur 0,31 kg + Füllung (≈ 4,3 N), Niederhalter 0,76 kg (7,4 N): Drei identische Federn passen nicht zu drei so verschiedenen Massen. | Feder 0,3–0,4 N/mm, L0 ≈ 50, Fmax ≥ 20 N konkret auswählen (z. B. Gutekunst-Katalogfeder, als dritter Lieferant vertretbar). Flussmittelmodul ohne Feder betreiben. Federvorspannung je Modul in der Anleitung als Zahlenwert angeben. |
| R2-20 | Funktion / Parkstation | hoch | **Walze parkt heiß und abgesenkt auf Aluminium.** Firmware-Default `park_tools_down = 1` kennt nur zwei Servowinkel. In „unten“ liegt die Walze mit vollem Restgewicht in der Messingwolle auf der Alu-Wanne, die direkt auf der Bettplatte verschraubt ist. Das CAD zeigt dagegen eine Zwischenstellung (Hub 0,5 bzw. 0,3). Folgen: Dauerwärmeabfluss in das Bett, TEMP_OK kann abfallen, Wolle und Flussmittelreste verzundern. | Dritten Servowinkel „Park“ je Modul einführen oder Walze im Park grundsätzlich oben halten und nur für die Reinigungshübe eintauchen. Wanne auf FR4-Klötze setzen. Default `park_tools_down` für die Walze auf 0. |
| R2-21 | Funktion / Überdimensionierung | hoch | **Niederhaltermodul erfüllt seinen Zweck nicht.** Rollenkontakt 26 mm hinter der Lötlinie = 2,6 s bei 10 mm/s; die dünne Lotschicht auf kaltem Alu-Bett erstarrt in deutlich unter 0,5 s. Näher als ≈ 22 mm kann eine Ø-16-Rolle hinter einer Ø-30-Walze geometrisch nicht stehen. Zudem wiegt das Modul 7,4 N, soll aber 10 × 1 N aufbringen und wird durch die Zugfeder noch entlastet. DR1 nennt Aluminiumrollen, verbaut sind blanke Kugellager (NLM-604 ist definiert, aber nicht platziert). Kein Anschlag gegen Herabfallen der Wippen im Modell. | Für den ersten Prototyp weglassen (entfallen: 3. Hubeinheit, NLM-601…608, 10 Lager, 10 Federn, ein Servo). Schnittstelle am hinteren Quertraeger belassen. Wenn Versuche abhebende Ribbons zeigen: dünne Federstahl- oder Keramikfinger 2–4 mm hinter der Kontaktlinie am Walzenträger. |
| R2-22 | Modellfehler / Hubeinheit | mittel | **NLM-302:** Die M4-Gewinde für den Servohalter (X 0, Z 44/60, von Y 20 bis 34) laufen in die Buchsenbohrung Ø 12 (Y 16…28). Tragende Gewindelänge 4 mm, die Schraube drückt auf die Buchse. | Entfällt mit R2-02. Sonst Servohalter an der Grundplatte NLM-301 befestigen. |
| R2-23 | Modellfehler / Hubeinheit | mittel | **Tiefenanschlag:** M5-Schraube in NLM-304 bei Y −12 trifft den 2 mm überstehenden Bund der Buchse (Bund Y −30…−14, Schraube Y −14,5…−9,5; Überdeckung im Modell 1,8 mm³). Der Anschlag sitzt auf einer Kante. Weg nach unten ab Arbeitsstellung nur 3 mm. | Anschlag auf freie Blockfläche legen (z. B. X +8) oder Bund versenken. Mit gehärteter Druckscheibe. |
| R2-24 | Montage / Antrieb | mittel | **Riemenklemme NLM-202:** einteiliger Block mit Schlitz 11 × 2, kein Zahnprofil modelliert, keine Klemmung. Beide Riemenenden teilen sich 50 mm. | Zweiteilig (Grundkörper mit gedrucktem GT2-Negativ + Deckel, 2 × M5 durch beide) oder Riemen um einen Stift zurücklegen und mit Kabelbinder sichern. Je Riemenende ≥ 8 Zähne. |
| R2-25 | Fertigung / Antrieb | mittel | **NLM-107:** Spannschraube M5 (Kernloch 4,2) axial in der 6 mm dicken Schenkelplatte, 0,9 mm Restwand. Nicht sinnvoll herstellbar. Umlenkrolle fliegend auf M5 im Langloch. | Spannblock 12 mm dick oder Spannen über Verschieben des ganzen Halters in Langlöchern. Rolle beidseitig fassen (U-Bügel). |
| R2-26 | Kompatibilität / Endschalter | mittel | CAD modelliert Gehäuse 20 × 10 × 6,4 mit Lochabstand 9,5 mm (Bauform Omron SS-5GL), Befestigung „2 × M2.5“. Stückliste F20 ist Omron D2F-01L3 (12,8 × 6,5 × 5,8, Lochabstand 6,5 mm, Ø 2 mm). M2,5 passt in keine der beiden Bauformen (SS: Ø 2,35). | Auf SS-5GL2 (Rollenhebel) festlegen, Befestigung M2 × 10 mit Mutter oder M2,3. Bohrbild in NLM-101/102 entsprechend. |
| R2-27 | Kompatibilität / Profile | mittel | Winkel F08 und Nutensteine F09 sind Dold **B-Typ Nut 6**, Profile sind V-Slot (Amazon). Meist passend, aber nicht garantiert („schwer“-Nutensteine haben andere Schulterhöhe). V-Slot, Rollen, Exzenter, Riemen 10 mm kommen ohnehin als „Fallback“ von Amazon ohne Preis. | Einen V-Slot-Fachhändler als festen dritten Lieferanten wählen und Profile, Rollen, Exzenter, Nutensteine, Winkel, Riemenkomponenten dort als ein System bestellen. Profile mit M5-Stirngewinde und Sägeschnitt ± 0,2 bestellen. |
| R2-28 | Kompatibilität / Gleitlager | mittel | F17 Sinterbronze-Bundbuchse 8 × 12 × 12 bei Dold/RS nicht gefunden; Ersatz igus JSM ohne Bund. Vier eingepresste Buchsen auf zwei Wellen sind überbestimmt. | Entfällt mit MGN12. Sonst igus GFM-0812-12 (mit Bund), eine Seite mit Spiel. |
| R2-29 | Funktion / Stringklemme | mittel | **NLM-703:** Die Topfmagnete stehen 2 mm unter der Leiste vor und setzen auf dem Bett auf; der 2-mm-Silikonstreifen füllt den Spalt genau. Die Klemmkraft entsteht nur aus 0,25 mm Zusammendrückung über den Ribbons. Mit der Silikon**schwamm**-Matte aus der Stückliste (H11) sind das ≈ 1–2 N, nötig sind > 9 N Normalkraft für 4,5 N Schleppkraft. Magnete (NdFeB, meist bis 80 °C) werden von der heißen Walze in 8,7 mm Höhe überfahren. | Magnete 0,5 mm zurücksetzen, sodass sie über den Streifen ziehen. Vollsilikon 60 Shore A, 1 mm. Klemmkraft mit Federwaage am Probestring prüfen (Ziel ≥ 10 N Auszugskraft). |
| R2-30 | Funktion / Flussmittel | mittel | Lose Polyesterwatte hält den hydrostatischen Druck von ≈ 25 mm Flüssigkeitssäule kaum; Marker nutzen verdichtete Faserspeicher. Risiko Tropfen oder Austrocknen. Dochte 5 × 5 mm benetzen einen 5 mm breiten Streifen (Stift: 2–3 mm). Docht 40 mm lang stößt oben am Deckel an (0,07 mm Luft), keine Nachstellreserve. Tankboden mit 10 vorstehenden Dochtstutzen braucht Stützmaterial im Druck. Deckel: Einschmelzmuttern **und** Gewinde im Pendelbock widersprechen sich. | Vortest auf der Werkbank vor der Fertigung: Tank mit Docht 24 h über Papier hängen. Faserspeicher aus Marker-Nachfüllkernen oder dicht gestopftem Filz. Dochtspitze auf 2–3 mm anschrägen. Dochte 35 mm. Rückfallebene: 10 Flussmittelstifte in gedrucktem Halter. |
| R2-31 | Thermik | mittel | Kein Bauteil außer Schild und Rollen liegt näher als 30 mm an der Walze (Portalplatte 30 mm, POM-Rollen 49 mm, Riemen 51 mm, Buchsen 61 mm, Servohalter PC 63 mm, Servo 72 mm, PETG-Tank 82 mm). Kritisch ist nur die Konvektionsfahne: Servo, PC-Halter und Buchsen des Lötmoduls sitzen direkt über der Walze (≈ 90 W konvektiv). Servos sind typisch bis ≈ 60 °C spezifiziert. Die Annahme „Träger 110 °C“ ist nicht nachgewiesen. | Bei der Inbetriebnahme nach 30 min bei 370 °C mit Thermoelement messen: Servogehäuse, Träger, Schlitten, Tankwand, Rollen, Portalplatte. Grenzwerte in die Anleitung (Servo < 55 °C, PETG < 55 °C, POM < 80 °C). Vorsorglich Schild oben als Doppelblech mit Luftspalt und seitlich um den Träger hochziehen. |
| R2-32 | Sicherheit / Verbrennung, Dämpfe | mittel | Walze ist von beiden Fahrtrichtungen (X) unter dem Portal frei greifbar, das Schild endet 2 mm über der Achse. Der Bediener legt die Klemmleiste 140 mm neben der geparkten Walze ab. Eine Absaugung ist nur als Empfehlung im Text, im CAD gibt es weder Haube noch Anschluss. | Abdeckhaube aus Blech über dem Portal mit Schlauchstutzen Ø 50 für eine Lötrauchabsaugung. Parkposition mit festem Schutzblech. Warnschilder „heiße Oberfläche“. |
| R2-33 | Firmware / Unterlagen | mittel | DR1 Punkt 7 behauptet, die Firmware hebe die Walze bei **Stromausfall**. Ohne Energiespeicher ist das nicht möglich (ESP32 und Servos stromlos). Bei Schrittverlust mit abgesenkter Walze steht diese unbemerkt auf einer Zelle. Verlust von TEMP_OK führt nur zu einer Warnung. | Aussage korrigieren. Für den Prototyp akzeptieren und dokumentieren (Schaden: eine Zelle). Später: Hub federbelastet „oben“ und Servo drückt nach unten, oder Pufferkondensator am 5-V-Zweig. Bei TEMP_OK-Verlust > 3 s Lauf abbrechen und in der CSV markieren. |
| R2-34 | Montage / Portal | mittel | Quertraeger werden nur über je 2 × M5 in Stirngewinden durch 206 mm lange Langlöcher gehalten, ohne Anschlag oder Markierung. Die Werkzeugoffsets der Firmware (105 / −10 / −36) hängen an dieser Handeinstellung. Zwei 206-mm-Schlitze im Abstand von 20 mm schwächen die 8-mm-Platte. | Langlöcher auf je 2 × 40 mm kürzen, Raststellungen anreißen oder gravieren. Rechtwinkligkeit mit einem Winkel K-F08 je Ecke sichern. |
| R2-35 | Montage / Bett | mittel | 1700 × 250 × 8 Gussplatte auf 5 Quertraegern mit je 3 FR4-Klötzen: Die Platte folgt dem Rahmen, Ebenheit 0,1 mm ist eine Einstellaufgabe, keine Materialeigenschaft. Die Anleitung nennt Messuhr am Portal und Folien, das ist richtig, aber aufwendig bei 15 Auflagepunkten. | Nur 3 Quertraeger verschrauben (110/940/1770), die übrigen zwei als einstellbare Stützen mit Stellschraube von unten. Plattenlänge 1700 mm bei alu-verkauf vor Bestellung bestätigen lassen. |
| R2-36 | Antrieb | mittel | Eigenfrequenz Portal am Riemen 4,6 Hz, Versatz 0,84 mm bei 5 N Lastsprung. Mit schwankender Reibung der Walze (Flussmittel, Lot, Zellkanten) ist bei 5–10 mm/s Ruckgleiten möglich, also schwankende Verweilzeit. Einseitiger Riemen bei Y 168. Die 780 mm freitragende Energiekette in Parkstellung hängt durch und liegt auf. | Riemen stramm spannen, Glasfaser-GT2 10 mm ist in Ordnung. Im Versuch Geschwindigkeitsrippel beobachten (Video oder Beschleunigungssensor). Abhilfe bei Bedarf: Riemen 15 mm oder Motor mittig mit kurzer Schleife. Kette: Gleitauflage ist akzeptabel, im Betrieb prüfen. |
| R2-37 | Fertigung / Druckteile | mittel | STL-Export legt jedes Teil nur „auf Z = 0 in Modelllage“. Für NLM-305 (L-Winkel unter Federzug), NLM-306 (Servohalter) und NLM-307 (Hebel) entscheidet die Schichtrichtung über die Festigkeit. Servohalter: Bohrungen Ø 2,5, Text nennt M4. | Druckorientierung je Teil festlegen und in die Anleitung schreiben (Federbrücke und Servohalter liegend, Zugrichtung in der Schichtebene). Servo mit M3-Gewindeeinsätzen oder M4-Durchgangsschrauben und Muttern befestigen. |
| R2-38 | Unterlagen | mittel | Stückliste liegt nur als Rechercheliste vor: 25 von 72 Positionen ohne Preis, 4 nicht gefunden (F15, F17, E06, O01), mehrere technische Abweichungen (Motor 1 A, Druckfeder 54 mm lang, Passschraube Stahl 9,5 mm, Heizpatrone 800 W, PTFE 0,13 statt 0,25 mm, Filz 3 statt 5 mm). Mit Amazon und Gemmel sind es 6 Bezugsquellen statt 2–3. | Stückliste nach der Konstruktionsänderung neu aufsetzen, Zielbild: V-Slot-Fachhändler + RS + ein Metallhändler. Abweichungen einzeln entscheiden und im CAD nachziehen. |
| R2-39 | Unterlagen | gering | Widersprüche zwischen Dokumenten: Elektrokonzept spricht von „Stahlbalken, 500 W“ (CAD: Kupfer; Stückliste: 800 W). -F3 6,3 A passt für beide. Zeichnungsmaße NLM-101 „390 × 90 × 8“ (Modell: 390 × 125). NLM-108 und NLM-604 sind definiert, aber nicht verbaut. DR1 „Aluminiumrollen“. | Bereinigen. Nicht verbaute Teile aus Zeichnungssatz und Teileliste nehmen. |
| R2-40 | Fertigung | gering | NLM-405 Pendelbock: M5 von unten nur 6 mm tief, 2,9 mm neben der Passbohrung. NLM-302: M5 mit ≈ 1,5 mm Restwand zur Buchsenbohrung. Lager 625 läuft mit 0,5 mm Luft neben der Wippe ohne Passscheibe. | Pendelbock 20 mm hoch. Passscheiben 5 × 8 × 0,5 vorsehen. |
| R2-41 | Thermik / Maßhaltigkeit | gering | Walzenträger 40 × 8 Aluminium wird von unten einseitig erwärmt und wölbt sich. Bei 20 K Differenz über 8 mm und 266 mm Länge ≈ 0,5 mm Stich, das geht direkt in die Kontaktverteilung. | Träger als Hochkant-Profil (z. B. 20 × 20 Edelstahl-Vierkantrohr) oder mit Luftspalt und zweitem Schildblech. Im Versuch mit Haarlineal an der heißen Walze prüfen. |
| R2-42 | Firmware | gering | Absenkpunkt mit Vorhalt `v · t_servo` ist sauber gelöst. Es fehlt ein Zähler für Läufe und Walzenbetriebsstunden für den Standzeitversuch. STOP-Rampe und Referenzfahrt laut README ungetestet. | Zähler im NVS ergänzen. Trockenlauf-Checkliste wie in README Punkt 8 beibehalten. |
| R2-43 | Kompatibilität / Servo | gering | DS3218 gibt es als 180°- und 270°-Version. Der Hebel braucht 120° (−30° … +90°). Servoleitung des gedrehten Niederhalter-Servos (Y −48) reicht nicht bis zum Klemmenkasten (Y > 158). | 180°-Version in der Stückliste festschreiben. Servoverlängerungen 300 mm aufnehmen. |
| R2-44 | Heizpatrone | gering | 800 W statt 500 W ist unkritisch (10 W/cm², Reserve wächst), der Regler muss aber neu getunt werden und überschwingt eher. Unbeheizte Patronenenden: äußerste Stege enden bei ± 83,5 mm, beheizte Zone ≈ ± 90 mm. Passt knapp. | Patrone mit dokumentierter unbeheizter Zone ≤ 8 mm je Ende wählen. Stellgrößenbegrenzung 60 % im Regler bei 800 W. |
| R2-45 | Kollisionsprüfung | gering | Das Skript prüft 5 statische Stellungen und nur Durchdringungen > 0,5 mm³. Es fehlen: Mindestabstände, gemischte Hubzustände (z. B. Niederhalter oben, Walze unten), Pendelschräglage (bis 3,6° = ± 7,5 mm an den Walzenenden), alle Schrauben und Muttern, Kabel. | Abstandsprüfung mit Schwelle 2 mm ergänzen, alle 8 Hubkombinationen und Pendel ± 2° rechnen, Verbindungselemente der Rollen und Stirnplatten modellieren. |
| R2-46 | Bedienung | gering | Lichte Höhe unter der gehobenen Walze über der Klemmleiste 8,7 mm; bei voller Pendelschräglage bleiben ≈ 1 mm. | Pendelanschläge (2 × M4 in NLM-303) auf ± 1° einstellen und das in die Anleitung schreiben. |
| R2-47 | Elektrik | mittel | Fehlender Zweitschutz gegen Übertemperatur an der Walze ist im Elektrokonzept selbst als Restrisiko benannt. Bei einem durchlegierten SSR und hängendem Regler heizen 800 W ungebremst weiter. | Temperatursicherung oder Bimetall-Begrenzer am Walzenträger (kühle Seite, Ansprechwert im Versuch ermitteln) in Reihe zur -K1-Spule. |
| R2-48 | Sicherheit / Mechanik | gering | Servos bleiben bei NOT-HALT versorgt (bewusst). Hebelkraft bis ≈ 65 N an der Hubnase, Quetschstelle zwischen Lager und Nase. Für einen beaufsichtigten Prototyp vertretbar. | Entscheidung in der Risikobeurteilung festhalten, Hebelbereich mit der Haube aus R2-32 abdecken. |

---

## 3 Details je Prüfpunkt

### 3.1 Anforderungserfüllung

| Anforderung | Stand | Bemerkung |
|---|---|---|
| Einfach, günstig, schnell | teilweise | Rahmen und Antrieb ja. Kopf mit drei Schwebeeinheiten, 10 Wippen und rund 45 Fertigungsteil-Nummern ist für einen Erstversuch zu viel (R2-21). |
| 14 Halbzellen M10, 10 Busbars, 2 mm Spalt | erfüllt | Bett 1700 mm, String ab X 290, Prozessende XG 1678 < Softlimit 1850. Teilung 18,0 mm ist Annahme A1 und muss am String gemessen werden. |
| Alle 10 Ribbons in einem Durchlauf | konzeptionell erfüllt | Gleichmäßiger Kontakt nicht gesichert (R2-11), Kraft nicht definiert (R2-03). |
| Integrierter Flussmittelauftrag, gemeinsames Reservoir | erfüllt, Risiko | Filzdochte mit Tank wie vorgeschlagen. Dosierung und Brandschutz offen (R2-10, R2-30). |
| Benetzbare Lötfläche, nimmt Lot auf und gibt es ab | teilweise | Verzinnte Kupferstege ja. Lotvorrat klein, Standzeit und Lotkriechen offen (R2-13). |
| Lange zylindrische Heizpatrone mit verzinnter Oberfläche, alternativ Einzelwerkzeuge | abweichend, begründet | Patrone in Kupferwalze, Einzelspitzen als Plan B. |
| Temperaturregelung TC + PID | erfüllt | Reglertyp in der Stückliste falsch (R2-17). |
| Federnde Lagerung | teilweise | Prinzip gut, Ausführung klemmt (R2-02, R2-03). |
| Nachlaufende Niederhalter (optional) | formal erfüllt | Ohne Wirkung an dieser Position (R2-21). |
| Vorwärmung (optional) | vorbereitet | Heizbett und Heißlufthalter als Option. In Ordnung. |
| Manuell, vorbereitet für Automatik | übererfüllt | Schrittmotor von Anfang an, Tippbetrieb, Menü. |
| Vorder-/Rückseite durch Wenden | erfüllt | Bedienregel „Ende über Ende“ nachvollziehbar. Seitenanschlag fehlt (R2-12). |
| Flexible Heizungsversorgung | erfüllt | SSR und Patrone tauschbar. |
| Standardkomponenten, viele Druckteile | erfüllt | V-Slot nicht bei den gewählten Lieferanten (R2-27). |
| Leicht umbaubar | teilweise | Module an Nuten verschiebbar. Walzenwechsel braucht 4 Schrauben und das Lösen von PE, TC und Heizleitern. |
| Lieferumfang | teilweise | CAD, STEP/STL, Zeichnungen, Renderings, Elektrik, Firmware, Anleitung (`04`), Prozessoptimierung (`06`) vorhanden. Stückliste nur als Recherche (R2-38). Animation habe ich nicht gefunden (nur Meshes unter `renders/meshes/anim`). |

**Abweichungen laut DR1 Abschnitt 5**

| Nr. | Urteil |
|---|---|
| E1 Patrone in Kupfer-Stegwalze | Berechtigt. Thermisch die richtige Wahl. Verschleiß, Lotkriechen und Fertigung sind die offenen Punkte, nicht das Prinzip. |
| E2 Schwebeeinheit + Pendelachse | Prinzip berechtigt, Ausführung nicht (R2-02/03). |
| E3 Schrittmotor sofort | Berechtigt, klarer Gewinn für die Prozessentwicklung. |
| E4 Filzdochte mit Faserspeicher | Entspricht dem Kundenvorschlag. Vortest nötig. |
| E5 Heizbett statt Heißluft, Grundmaschine ohne | Berechtigt. Hinweis: Ein kaltes Alu-Bett ist eine starke Wärmesenke, die Silikonunterlage aus R2-11 hilft doppelt. |
| E6 Niederhalter als 10 Rollenwippen | Nicht berechtigt in dieser Form, erst nach Versuchsergebnis bauen. |
| E7 Stringklemme, Parkstation | Klemme berechtigt und nötig (Rutschsicherheit 0,70). Parkstation sinnvoll, Details R2-20. |
| E8 Tiefenanschlag | Berechtigt. Detail R2-23. |

### 3.2 Funktion und Physik

**Wärme.** Die Rechnung in `02` ist plausibel: 165 W Leerlauf, ≈ 270 W bei 10 mm/s. Querschnitt der Walze 493 mm² Kupfer: 10 W Endverlust über 20 mm unbeheizte Länge ergeben ≈ 1 K. Die TC-Lage (r = 10,5, 50 mm aus der Mitte) misst zwischen Patrone und Oberfläche und ist repräsentativ. Die Stege werden gleichmäßig warm; das Wärmeproblem liegt im Kontakt, nicht in der Walze.

**Kontakt.** Verweilzeit bei 2–3 mm Kontaktlänge und 10 mm/s: 0,2–0,3 s, das entspricht dem Handprozess. Über den 2-mm-Zellspalt sinkt die Ø-30-Walze rechnerisch nur 0,03 mm ein, das ist unkritisch. Absenken 3 mm hinter der ersten Kante und Abheben 3 mm vor der letzten lässt je 3 mm ungelötet; dem Kunden mitteilen.

**Kraft.** Soll 0,8 N je Ribbon. Tatsächlich bestimmen drei Störgrößen die Kraft: Führungsreibung (± 3,5–5 N), Kabelkräfte (einige N) und die Federrate (± 0,6 N). Nur die letzte ist in der Auslegung enthalten.

**Flussmittel.** 115 mm Vorlauf = 11,5 s bei 10 mm/s; der Alkohol ist dann abgetrocknet, das passt zum Stiftprozess.

**Antrieb.** Motormoment mit Faktor 8 reichlich. Der Dold-Motor mit 1 A ist für 60 mm/s ausreichend. Schwachpunkt ist die weiche Kopplung (4,6 Hz), nicht das Moment.

**Firmware-Ablauf.** Schlüssig: jedes Werkzeug mit eigenem Absenk- und Abhebepunkt, STOP hebt zuerst und bremst dann, Öffner-Logik drahtbruchsicher, Softlimits. Maschinenkoordinaten stimmen mit dem CAD überein (Home XG 130, Park x = 10, Stringanfang x = 160, Ende x = 1548, x_max 1720).

### 3.3 Thermische Belastung

Gemessene Mindestabstände zur Walze stehen in R2-31. Bewertung der Werkstoffe:

- PC-Druckteile (Tg ≈ 147 °C): Federbrücke, Servohalter, Hebel sitzen am festen Teil der Hubeinheit, voraussichtlich 50–70 °C. In Ordnung.
- PETG (Tg ≈ 80 °C): Tank und Deckel 82 mm seitlich, durch das Schild abgeschattet. Voraussichtlich in Ordnung, aber messen. Die Dochtkappe liegt 115 mm neben der geparkten Walze.
- Servos: größtes Risiko, weil in der Konvektionsfahne.
- Sinterbronze: Öl läuft ab ≈ 90 °C aus, die Reibung steigt. Ein weiterer Grund für die Wälzführung.
- POM-Rollen, Riemen: abgeschattet durch die Portalplatte, unkritisch.
- PTFE-Glasgewebe: 260 °C Dauer. Auf Silikonkleber achten (Acrylkleber nur ≈ 180 °C). Die Walze berührt das Bett dank Tiefenanschlag nicht.
- Kugellager 625-2Z als Rollen: 3,9 mm neben der Walze nicht haltbar.

Wärmedehnung: Fest-/Loslager ist richtig gedacht (Differenz 0,93 mm), das Loslager existiert im Modell aber nicht (R2-01). Die Stegverschiebung relativ zu den Ribbons fehlt in der Auslegung (R2-12).

### 3.4 Fertigbarkeit

| Teil | Urteil |
|---|---|
| NLM-401 Lötwalze | Schwierigstes Teil, siehe R2-16. In CuTeP mit durchgehender Bohrung auf einer konventionellen Drehmaschine machbar. |
| NLM-104 Bettplatte | Ohne CNC machbar wie angegeben. 15 Senkungen, 2 Taschen Ø 16,2 × 4 (Restboden 4 mm), 2 × M4. Senkköpfe liegen bei Y 0 und ± 90 zwischen den Ribbons (± 9, ± 81), gut. |
| NLM-101/102/106/107 | Bohrbilder fehlerhaft (R2-04), NLM-107 Spannschraube (R2-25). |
| NLM-201 | 2D-Fräsen problemlos. Fenster und Langlöcher ändern (R2-05, R2-34). |
| NLM-302/303/304 | Drei Teile mit Ø 8 / Ø 12 H7 im Abstand 44 ± 0,02, gemeinsam zu bohren. Machbar, aber der aufwendigste Teil der Maschine, dreimal. Entfällt mit Profilschiene. |
| NLM-406 Hitzeschild | 0,5 mm Edelstahl, zwei Kantungen, von Hand machbar. Kanten entgraten. |
| NLM-501 Tank | Dichtheit und Stützmaterial, siehe R2-30. Wandstärke 2,5 mm, 100 % Füllung, dennoch Dichtheitsprobe. |
| NLM-603 Wippen | 10 Stück, entfallen vorerst. |
| Übrige Säge- und Bohrteile | unkritisch. |

### 3.5 Montage und Wartung

- **Reihenfolge:** Portal kann nicht von der Stirnseite aufgeschoben werden, wenn die Stirnplatten montiert sind. Das ist mit Exzentern lösbar, sofern die Muttern zugänglich sind (R2-06). Die Anleitung sollte festlegen: Portalplatten mit oberen Rollen aufsetzen, dann untere Rollen mit Exzenter, dann Quertraeger.
- **Riemen spannen:** nur über NLM-107, siehe R2-25. Kein Maß für die Spannung angegeben; Vorschlag: Durchbiegung 10 mm bei 5 N in Feldmitte.
- **Schwebeeinheit einstellen:** Höhe ± 5 mm über Langlöcher in NLM-301, Feder über Rändelmutter, Tiefenanschlag. Alle drei von vorn oder oben erreichbar. Die Schrauben des Führungsblocks liegen unter dem Quertraeger (Z 152/168 gegenüber Trägerunterkante 178) und sind zugänglich.
- **Walzenwechsel:** 4 × M4 von oben durch den Träger, Walze mit Wangen nach unten herausnehmen. Vorher PE, TC und Heizleiter im Klemmenkasten lösen. Die Pendelbock-Schrauben sitzen unter dem Träger hinter dem Schild. Insgesamt akzeptabel, ein Steckverbinder für TC und Heizung (Keramik-Stecker) würde den Wechsel auf Minuten verkürzen.
- **Dochtwechsel:** Tank über Pendelbolzen abnehmbar, gut.
- **Kabelführung:** Das Fenster in der hinteren Portalplatte liegt richtig (Walzenende Y 120, Platte Y 150). Es fehlen Zugentlastung am Walzenträger, definierte Schlaufen und Trennung 230 V / Kleinspannung im Klemmenkasten (im Elektrokonzept gefordert, im CAD ein einfacher Alukasten 100 × 50 × 40, das ist eng für Keramikklemme, TC-Buchse, drei Servostecker und Elko).
- **Energiekette:** Länge 987 mm im Modell, Stückliste 1 m (40 Glieder). Der Verfahrweg XG 130…1850 geht auf, Reserve null. 1,2 m bestellen. Der Kettenhalter liegt im Modell mittig im Kettenquerschnitt (Z 118…124 gegen Kette 111…134), Anschlusselement konstruieren.

### 3.6 Komponentenkompatibilität

- **V-Rollen:** Geometrie stimmt (Achsabstand zur Profilfläche 9,85, vertikal 59,7, Distanz 6 + Passscheibe 1 mm; rechnerisch bleiben 0,885 mm Spalt, also 0,1 mm Luft). Beide Schienen führen seitlich, das ist überbestimmt; POM verzeiht ± 0,2 mm Schienenparallelität. In der Anleitung eine Schiene als Referenz festlegen.
- **Wellen/Buchsen, Federn, Endschalter, Regler, RCBO, Profile/Nutensteine:** siehe R2-28, R2-19, R2-26, R2-17, R2-18, R2-27.
- **Servo DS3218:** Lochbild 49,5 × 10 im Modell richtig. Kraft ausreichend, sobald die Führung nicht klemmt.
- **Heizpatrone:** 800 W, -F3 6,3 A und SSR 25 A passen. Leitungslänge zu kurz (R2-15).
- **Netzteile:** 24 V / 150 W bei ≈ 60–75 W Last, 5 V / 10 A bei 1–3 A typisch. Reichlich, ein 75-W-Netzteil genügte.
- **PID mit SSR-Ausgang:** 12 V / 21 mA auf SSR-Eingang 3–32 V passt.

### 3.7 Kollisionen und Kinematik

Was die automatische Prüfung nicht sieht, ist in R2-06, R2-07, R2-45 und R2-46 beschrieben. Weitere Prüfungen ohne Befund: Endschalter schalten bei XG ≈ 127–130 bzw. ≈ 1873, Softlimit 1850, Portalplatte bleibt auf der Schiene (Kante 1965 < 2000). Riemen (Y 163–173, Z 12 und 25) läuft frei an Portalplatte und Rollenschrauben vorbei. Hubhebel schwenkt innerhalb der Nase (Y 48…72 von 36…80). Kette und Klemmenkasten haben 6 mm Luft.

### 3.8 Sicherheit

Elektrik: R2-08, R2-09, R2-18, R2-47. Positiv: Selbsthaltung der Heizung mit Wiederanlaufsperre, AL1 in der Schützkette, 30 mA Fehlerstromschutz, eigener PE-Leiter zum Portal wegen der isolierenden POM-Rollen, klare Aussage „keine Sicherheitsfunktion“ in der Firmware.
Wärme, Dämpfe, Brand: R2-10, R2-32. Quetschstellen: R2-48; Portal mit ≈ 9 N Vorschubkraft und Riemen sind für einen Prototyp unkritisch, wenn Motor und Umlenkung eine einfache Abdeckung bekommen.
Die im Elektrokonzept empfohlene Risikobeurteilung sollte vor der ersten Inbetriebnahme tatsächlich geschrieben werden; die Punkte dieses Berichts liefern das Gerüst.

### 3.9 Einfachheit

Weglassen oder vereinfachen ohne Funktionsverlust für den ersten Prototyp:

1. Niederhaltermodul komplett (R2-21).
2. Eigene Gleitführungen durch je eine MGN12H-Schiene ersetzen: Aus NLM-301…304, 4 Buchsen und 2 Wellen je Modul werden Schiene, Wagen und eine Adapterplatte.
3. Zugfeder am Flussmittelmodul.
4. Langloch-Vorbereitung der Bettplatte für das Heizbett kann bleiben (kostet nichts), die FR4-Klötze ebenfalls.
5. Motor-/Umlenkhalter als gekaufte NEMA17-Winkel und GT2-Spanner aus dem 3D-Drucker-Zubehör statt Frästeilen.

Was dem Mitarbeiter fehlt:

- Seitenanschlag und Längsanschlag für den String.
- Haube mit Absaugstutzen, Auffangwanne unter dem Tank.
- Messmittel-Liste: Küchenwaage oder Federwaage für die Anpresskraft, Kontaktthermometer, Fühlerlehre, Haarlineal.
- Ersatzteile: zweite Walze, zweite Patrone, zweites TC, Dochte, Riemenstück.
- Eine Vorrichtung zum Verzinnen der Stege und eine Vorschrift dazu.

### 3.10 Dokumentation

- Anleitung `04` und Prozessdokument `06` sind vorhanden und brauchbar gegliedert. Sie müssen nach der Überarbeitung nachgezogen werden (Druckorientierung, Federvorspannung als Zahl, Riemenspannung, Temperaturmessstellen, Kraftmessung, PE-Prüfung als Wartungspunkt).
- Zeichnungen: Die Maßangaben kommen aus Freitextfeldern (`dims`), die teils vom Modell abweichen (R2-39). Toleranzen und Passungen nur als Text. Für die Bohrbilder der Platten sind Koordinatentabellen oder DXF hilfreicher als PDF.
- Schraubenliste fehlt: Im CAD sind fast keine Verbindungselemente modelliert, die Stückliste nennt nur Sortimente.
- `cad/README.md` wird in `build_all.py` genannt, existiert aber nicht.
- Stückliste: R2-38.

---

## 4 Priorisierte Maßnahmen

### Muss vor der Fertigung geändert werden

1. R2-01 hintere Wange: Loslagerbohrung wiederherstellen.
2. R2-02 / R2-03 Schwebeeinheit: Wälzführung, Hubkraft mittig.
3. R2-04 Bohrbilder Stirnplatten, Motorhalter, Umlenkhalter, Kettenauflage.
4. R2-05 Kettenhalter-Gewinde aus dem Fenster nehmen.
5. R2-06 Platz für die Rollenmuttern schaffen (Bett schmaler oder Schienen weiter außen).
6. R2-08 Heizkreis zweipolig schalten; R2-18 RCBO Typ A, Leitung und Sicherung abstimmen; R2-17 richtigen Regler festlegen.
7. R2-09 PE-Anschluss der Walze hochtemperaturfest und Träger zusätzlich erden.
8. R2-10 AL1 unter 399 °C, Tank verkleinern, Auffangwanne.
9. R2-16 Walze: zerspanbare Kupferlegierung, Ausdrückbohrung, TC-Bohrung entschärfen; R2-14 Lagerung ohne tragende Kupfergewinde und mit Verdrehsicherung.
10. R2-15 Kabel und TC am Walzenträger abfangen, Patrone mit langer Leitung.
11. R2-12 Stege verbreitern, Wärmedehnung in der Teilung berücksichtigen, Stringanschlag.
12. R2-19 Feder konkret auswählen; R2-26 Endschaltertyp; R2-24 / R2-25 Riemenklemme und Spanner.
13. R2-21 Entscheidung: Niederhalter weglassen (dann entfällt R2-07) oder Abstand vergrößern.

### Sollte geändert werden

- R2-11 Silikonunterlage als Versuchsvariante vorsehen und beschaffen.
- R2-13 Freistiche tiefer, Lötstopp, Walze umsteckbar; Standzeitversuch planen.
- R2-20 Parkwinkel in der Firmware, Wanne thermisch trennen.
- R2-22 / R2-23 (falls die Gleitführung bleibt), R2-27 / R2-28 Lieferantensystem V-Slot.
- R2-29 Klemmleiste, R2-30 Vortest Flussmitteltank.
- R2-31 Temperaturmessplan, R2-32 Haube mit Absaugung, R2-47 Zweitschutz Übertemperatur.
- R2-33 DR1-Aussage korrigieren, TEMP_OK-Abbruch.
- R2-34 / R2-35 Portal- und Betteinstellung vereinfachen.
- R2-37 Druckorientierung, R2-38 Stückliste neu, R2-45 Kollisionsprüfung erweitern.

### Kann geändert werden

- R2-36 Riemen/Kette beobachten.
- R2-39 bis R2-44, R2-46, R2-48 (Bereinigungen, Passscheiben, Servoversion, Zähler in der Firmware, Träger gegen Verzug).

---

## 5 Hinweis zur Belastbarkeit

Geometrische Befunde (R2-01, -04, -05, -06, -07, -22, -23) sind am Modell nachgemessen und sicher. Die Aussagen zu Reibung, Klemmen, Temperaturen, Lotverhalten und Standzeit sind Abschätzungen mit angenommenen Reibwerten (μ = 0,15–0,25) und müssen im Versuch bestätigt werden. Zündtemperatur und Flammpunkt von Isopropanol sind Literaturwerte; maßgeblich ist das Sicherheitsdatenblatt des tatsächlich verwendeten Flussmittels.
