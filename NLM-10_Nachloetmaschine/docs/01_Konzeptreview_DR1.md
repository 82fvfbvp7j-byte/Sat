# NLM-10 – Design-Review 1: Kritischer Konzeptreview

Projekt: Nachlötmaschine für Solarzellenstrings (NLM-10, „10 Ribbons gleichzeitig“)
Stand: 2026-11-30 · Status: abgeschlossen, Grundlage der Detailkonstruktion

> **Hinweis Revision B:** Nach dem unabhängigen Design-Review 2 wurden einige hier getroffene Detailentscheidungen geändert:
> - Hubeinheit mit MGN12-Profilschiene statt Gleitführung,
> - Lötwalze in Edelstahl-Bandschellen, Stege 8 mm, Werkstoff CuTeP,
> - Niederhaltermodul im ersten Prototyp gestrichen,
> - Aluminium-Flussmitteltank.
>
> Siehe [05_DR2_Umsetzung.md](05_DR2_Umsetzung.md). Die Konzeptentscheidungen E1–E5 und E7–E8 bleiben gültig. E6 (Niederhalter) ist zurückgestellt.
Zahlenwerte: siehe [02_Auslegung_Berechnungen.md](02_Auslegung_Berechnungen.md) (erzeugt mit `docs/calc/auslegung.py`)

---

## 1 Aufgabe in einem Satz

Ein fertig verlöteter String (bis 14 M10-Halbzellen, laut Auftrag 182,2 × 94 mm, 2 mm Spalt, ≈ 1342 mm; umgesetzt für Suniva ARTisun M10R 10BB halbiert: 182,2 × 91,9 mm, ≈ 1312 mm) soll in **einem kontinuierlichen Durchlauf** auf allen zehn Ribbons gleichzeitig mit Flussmittel benetzt und mit einer verzinnten, temperaturgeregelten Lötfläche nachgelötet werden. So wird der bewährte manuelle Prozess (Flussmittelstift, dann Lötkolben bei ≈ 370 °C) nachgebildet.

## 2 Was der manuelle Prozess eigentlich leistet (und die Maschine nachbilden muss)

| Funktion im Handprozess | Physik | Konsequenz für die Maschine |
|---|---|---|
| Flussmittelstift entlang Ribbon | dünner, linienförmiger Flussmittelfilm nur auf dem Ribbon | selektiver Auftrag je Ribbon (keine vollflächige Benetzung der Zelle) |
| Lötspitze (Cu-Kern, Fe-beschichtet, verzinnt) | hohe Wärmestromdichte am Kontakt; flüssiges Lot an der Spitze nimmt Lot auf und gibt es an den Pads wieder ab | **Kupfer-Wärmeleiter** und **benetzbare Fläche nur im Bereich der Ribbons** |
| Hand führt die Spitze nachgiebig | gleichmäßige, kleine Kraft trotz Zellwölbung | nahezu **konstante, kleine Kraft** (≈ 0,5–1,5 N je Ribbon), unabhängig von Höhenunterschieden |
| Ziehgeschwindigkeit ~ 5–20 mm/s | Verweilzeit am Pad ~ 0,2–0,5 s | **reproduzierbarer, motorischer Vorschub**, fein einstellbar |

## 3 Kritische Punkte des vorgeschlagenen Konzepts

1. **Glatte, freiliegende Heizpatrone als Lötfläche.**
   Heizpatronen sind für den Einbau in eine H7-Passbohrung ausgelegt. Frei betrieben überhitzt der Mantel (keine Wärmeabfuhr), die Mantel-Oberfläche (meist CrNi-Stahl) benetzt schlecht, und als Verschleißteil wäre sie teuer.
   → **Entscheidung:** Die Heizpatrone sitzt in einer gedrehten **Kupferwalze**. Die Walze ist das Lötwerkzeug, die Patrone arbeitet unter Nennbedingungen. Damit entfällt die interne Qualifikation „freiliegender Betrieb“ weitgehend.
2. **Durchgehend benetzte Zylinderfläche über die ganze Zellbreite.**
   Zwischen den Ribbons liegt die Walze nur ≈ 0,25 mm über der Zelle. Ein Lotmeniskus kann diesen Spalt überbrücken und Lot auf die Ag-Finger verschmieren. Zellwölbung verschärft das.
   → **Entscheidung:** **Stegwalze**. Zehn verzinnte Lötstege (Ø 30, 5 mm breit) sitzen auf den Ribbonpositionen, dazwischen liegt ein 1 mm tiefer, nicht verzinnter Freistich (Ø 28). Jeder Steg wirkt wie eine breite Meißelspitze. Ribbon-Lageabweichungen bis ± 2 mm werden toleriert. Die glatte Walze bleibt als Variante (nur ein Drehparameter).
3. **Wärmeübergang am Kontakt.**
   Je Ribbon fließen ≈ 10 W über eine Kontaktfläche von etwa 1 × 3 mm. Der Spreizungs-Temperaturabfall beträgt bei Kupfer ≈ 8 K, bei Stahl ≈ 60 K (siehe Berechnung). Eine Stahlwalze bräuchte also ≈ 430 °C Sollwert, um wie ein 370-°C-Lötkolben zu wirken.
   → **Entscheidung:** **Kupfer (CW004A)** als Standard. Variante **C15/Reineisen** für Verschleißversuche. Als Ausbaustufe Cu mit galvanischer Fe- oder chemischer Ni-Schicht (Prinzip Lötspitze). Die Stege sind Verschleißteile; sie lassen sich 2–3 × nachdrehen oder die Walze wird neu gefertigt (≈ 1 h Drehteil).
4. **Höhenausgleich.**
   Eine starre Walze auf 10 Ribbons ist statisch überbestimmt. Die eigentliche Aufgabe ist aber nicht „10 unabhängige Höhen“, sondern:
   (a) Verkippung um die Längsachse (Schienen nicht exakt gleich hoch, Zelle leicht keilig),
   (b) Wölbung des Strings längs und quer,
   (c) Ribbondicke ± 20 µm.
   (a) löst eine **zentrale Pendelachse**: Die Kraft wird mittig eingeleitet und verteilt sich automatisch gleich auf beide Hälften.
   (b) gleicht die Zelle selbst aus. Zum Plattdrücken von 1 mm Bow reichen ≈ 3 MPa Biegespannung, der Bruch liegt bei > 100 MPa.
   (c) gleicht der Lotmeniskus aus. Der Kraftpfad verläuft Vorderribbon → Zelle → deckungsgleiches Rückseitenribbon → Bett, die Zelle wird nicht auf Biegung belastet.
   → **Entscheidung:** **Schwebeeinheit** (vertikale Linearführung + Zugfeder als Gewichtsausgleich) mit Pendelachse. Die Kraft ist nahezu konstant (± 0,6 N bei ± 2 mm) und über die Federvorspannung einstellbar (≈ 4–12 N gesamt).
   Einzeln gefederte Spitzen (z. B. 10 × T12-Patronen mit je eigenem Regler) sind als **Plan B** beschrieben (Kap. 6). Sie bedeuten 10 Regelkreise und eine exakte seitliche Ausrichtung je Ribbon. Für die erste Maschine überwiegen die Nachteile.
5. **String rutscht mit.**
   Die Schleppkraft der Werkzeuge (≈ 4,5 N) übersteigt die Haftreibung String/Bett unter den Werkzeugen (≈ 3 N bei PTFE). Der String würde mitgeschleppt.
   → **Ergänzung:** Eine **Stringklemme** am Anfang des Strings klemmt die Ribbonüberstände magnetisch auf das Bett. Der String ist dann während des Durchlaufs nur auf Zug belastet (≈ 0,45 N je Ribbon), nie auf Druck: Druck würde die Ribbonbögen im Zellspalt ausknicken.
6. **Freie Ribbonenden.**
   Auf jeder Zelle endet das eigene Ribbon frei an einer Zellkante. Ein gleitendes Werkzeug, das auf ein angehobenes freies Ende *zuläuft*, kann es aufschieben.
   → **Bedienregel:** Der String wird so eingelegt, dass die Werkzeuge vom verlöteten zum freien Ende hin laufen. Beim Wenden wird er „Ende über Ende“ gedreht, damit das auch auf der Rückseite gilt (siehe Montage- und Bedienanleitung). Die runde Walze (R = 15 mm) läuft zusätzlich gutmütig über Kanten.
7. **Reihenfolge Flussmittel → (Vorwärmen) → Löten → Niederhalten.**
   Alle Werkzeuge an *einem* Hubmechanismus geht nicht: Am Stringanfang muss das Flussmittel 110 mm vor der Walze schon aufsetzen, am Ende muss es vor ihr abheben.
   → **Entscheidung:** Jedes Modul hat einen **eigenen Hub (Servo)**. Die Steuerung senkt und hebt positionsabhängig. Handbetrieb läuft über Tasten. Wird der NOT-HALT betätigt, hebt die Firmware die Walze an (die Servos bleiben bewusst versorgt), damit sie nicht auf einer Zelle verweilt. *Korrektur nach DR2 (R2-33):* Bei Netzausfall sind auch die Servos stromlos, die Werkzeuge fallen auf den String. Restrisiko: eine Zelle.
8. **Vorwärmung (Heißluft auf dem Wagen).**
   Hauptproblem: Unter der Zelle liegt das Bett als Wärmesenke (Luftspalt ≈ 0,25 mm → h ≈ 120 W/m²K). Lokale Vorwärmung muss dagegen ankämpfen. Heißluft kann das (h ≈ 100–300 W/m²K), bläst aber Flussmittel und Lösemittel auf und kühlt die Walze an. Drei Geräte auf dem Wagen bringen Gewicht und dicke Kabel in die Energiekette.
   IR-Halogenstrahler (R7s, 189 mm) wären gleichmäßig und billig. Der Kolben wird aber > 400 °C heiß und liegt damit im Bereich der Zündtemperatur von Isopropanol-Dämpfen: nicht ohne Weiteres.
   → **Entscheidung:** Die Grundmaschine läuft **ohne Vorwärmung** (wie der Handprozess). **Empfohlene Ausbaustufe** ist ein **beheizbares Bett** (Silikon-Heizmatten unter der Bettplatte, PID, Sicherheitsthermostat): gleichmäßig über den ganzen String, kein Luftstrom, keine Zündquelle, keine Kabel am Wagen, Industriestandard bei Stringern. Bettplatte, Isolierauflage und Elektrik sind dafür vorbereitet. **Alternativ** ist auf dem Portal Platz für 2–3 Heißluft-Handstücke vorgesehen (vorderer Querträger, Halter als Druckteil). Wichtig für die Reihenfolge: Flussmittel auf kalte Zelle, dann Vorwärmen (trocknet das Lösemittel ab), dann Löten.
9. **„Manuelle Bedienung, vorbereitet für Automatik“.**
   Ein von Hand geschobener Wagen liefert keine konstante Geschwindigkeit. Gerade die Geschwindigkeit bestimmt aber Verweilzeit und Lötergebnis und muss für die Prozessentwicklung reproduzierbar sein.
   → **Entscheidung:** Der Schrittmotor-Vorschub (≈ 60 € inkl. Treiber) ist **ab dem ersten Tag** eingebaut. „Manuell“ heißt: Tippbetrieb, einzelne Module per Taste heben und senken, Motor stromlos schalten und schieben. „Automatik“ heißt: String einlegen, START drücken. Ein extra Umbau für die Automatik entfällt.
10. **Heizungsversorgung flexibel.**
    PID-Regler mit SSR-Spannungsausgang. Das SSR (AC oder DC) und die Patronenspannung (230 V AC oder 24/48 V DC mit eigenem Netzteil) sind tauschbar, ohne die Mechanik oder den Regler zu ändern. Bei 230 V ist die Walze schutzleiterverbunden (eigener PE-Leiter über die Energiekette, da die POM-Rollen isolieren).

## 4 Betrachtete Alternativen (Bewertung)

Bewertung: ++ sehr gut · + gut · o neutral · − schlecht · −− sehr schlecht. Fett = gewählt.

### 4.1 Grundkinematik

| Variante | Einfachheit | Schonung String | Platz | Automatisierbar | Urteil |
|---|---|---|---|---|---|
| **String liegt still, Portal fährt (V-Rollen, Zahnriemen)** | ++ | ++ | + | ++ | **gewählt** |
| String auf Förderband unter festen Werkzeugen | − | − (Transport fragiler Strings) | − (2 × Stringlänge) | ++ | verworfen |
| Ausleger (C-Wagen) auf einer Schiene | + | ++ | ++ (offene Front) | + | Kipp-/Torsionssteifigkeit schlechter, verworfen |

### 4.2 Lötwerkzeug

| Variante | Höhenausgleich | Wärme am Kontakt | Ausrichtung | Regelkreise | Kosten | Urteil |
|---|---|---|---|---|---|---|
| Heizpatrone frei, glatt | o | − (Edelstahlmantel) | ++ | 1 | + | verworfen (Lebensdauer, Benetzung) |
| Glatte Kupferwalze mit Patrone | + (Pendel) | ++ | ++ (beliebiger Ribbonabstand) | 1 | + | Variante (Fingerverschmieren prüfen) |
| **Kupfer-Stegwalze mit Patrone** | + (Pendel) | ++ | + (± 2 mm) | 1 | + | **gewählt** |
| 10 einzeln gefederte Lötspitzen (T12) | ++ | ++ | − (exakte Teilung) | 10 | o | Plan B |
| Rotierende Lötrolle | + | + | ++ | 1 | − (Schleifring) | verworfen |

### 4.3 Kraftaufbringung

| Variante | Kraft über Höhe | Einstellbarkeit | Urteil |
|---|---|---|---|
| Druckfeder steif | stark höhenabhängig | + | verworfen |
| Reines Eigengewicht | konstant | − (Gewichte) | Eigengewicht 17 N zu hoch |
| **Eigengewicht + weiche Zugfeder (Gewichtsausgleich)** | ≈ konstant (± 0,6 N / ± 2 mm) | ++ (Rändelmutter) | **gewählt** |

### 4.4 Flussmittelauftrag

| Variante | Selektiv | Dosierung | Wartung | Urteil |
|---|---|---|---|---|
| 10 handelsübliche Flussmittelstifte | ++ | o (Ventilstifte fluten bei Dauerdruck) | − (10 Stifte tauschen) | Rückfallebene |
| **Filzdochte aus gemeinsamem Tank mit Faserspeicher (Marker-Prinzip)** | ++ | + (Kapillar, tropffrei) | + | **gewählt** |
| Dosiernadeln + Ventil | + | ++ | o (Tropfen, Ventil) | Ausbau für Automatik |
| Sprühen/Schwamm vollflächig | −− | o | + | verworfen (Rückstände auf aktiver Fläche) |

### 4.5 Vorwärmung

| Variante | Gleichmäßig | Flussmittel/Brand | Aufwand | Urteil |
|---|---|---|---|---|
| keine | – | ++ | ++ | **Grundmaschine** |
| **Beheiztes Bett 80–120 °C** | ++ | + | o | **empfohlene Ausbaustufe** (vorbereitet) |
| 2–3 Heißluft-Handstücke auf dem Wagen | o | o (Luftstrom) | o | Alternative (Halter vorgesehen) |
| IR-Halogenstrahler auf dem Wagen | + | − (Kolben > 400 °C) | + | nur mit Schutzscheibe/Versuch |

### 4.6 Niederhalter

| Variante | Urteil |
|---|---|
| **10 Rollen auf Wippen, einzeln gefedert, 26 mm hinter der Walze** | **gewählt** (optional, abschaltbar). Aluminiumrollen benetzen nicht und ziehen Wärme → schnelleres Erstarren |
| gleitende Kufen | verworfen (verschmieren flüssiges Lot) |

## 5 Getroffene Entscheidungen und Abweichungen von der Aufgabenstellung

| Nr. | Aufgabenstellung | Entscheidung | Begründung |
|---|---|---|---|
| E1 | lange zylindrische Heizpatrone mit verzinnter Außenfläche | Patrone **in** Kupfer-Stegwalze Ø 30 × 240 | Lebensdauer, Benetzung, Wärmeleitung, kein Fingerverschmieren |
| E2 | federnde Lagerung | Schwebeeinheit mit Gewichtsausgleichsfeder + Pendelachse | konstante Kraft, statisch bestimmte Lastverteilung |
| E3 | manuell, vorbereitet für Automatik | Schrittmotor-Vorschub sofort, Handbetrieb per Tasten | reproduzierbare Geschwindigkeit ist der wichtigste Prozessparameter |
| E4 | Flussmittel über Filz/Schwämme, gemeinsames Reservoir | 10 Filzdochte, gemeinsamer Tank mit Faserspeicher, schwimmend gelagert | wie gefordert, tropffrei |
| E5 | Vorwärmung per Heißluft (optional) | Grundmaschine ohne. Empfohlen: beheiztes Bett (vorbereitet). Heißluft-Halter als Alternative | Wärmesenke Bett, Luftstrom, Gewicht am Wagen |
| E6 | optional Niederhalter | 10 Rollenwippen, Modul abnehmbar | wie gefordert |
| E7 | – | **zusätzlich:** Stringklemme, Parkstation mit Messingwolle (Walzenreinigung) und Dochtkappe | String rutscht sonst mit; Werkzeugpflege automatisierbar |
| E8 | – | **zusätzlich:** Tiefenanschlag je Modul | Walze kann nie auf das Bett fallen (PTFE verträgt keine 370 °C) |

## 6 Plan B: Einzelspitzen

Zeigt die Stegwalze unlösbare Probleme beim Höhenausgleich, wird auf die zweite Schwebeeinheit ein Modul mit 10 handelsüblichen T12-Lötspitzen gesetzt: Heizung und Thermoelement sind in der Spitze integriert, die Spitzen sind eisenbeschichtet, je ≈ 70 W. Jede Spitze sitzt in einem eigenen gefederten Halter (Druckteil + Druckfeder), die Teilung ist einstellbar, geregelt wird mit 10 T12-Reglerplatinen aus einem 24-V-Netzteil (750 W). Schnittstelle zur Maschine: identische Pendelaufnahme wie die Walze. Kosten ≈ 400–500 €.

## 7 Annahmen – vor der Fertigung am realen String prüfen

| Nr. | Annahme | Wirkung, falls falsch |
|---|---|---|
| A1 | Busbarteilung **17,30 mm** (Suniva ARTisun M10R 10BB, Datenblatt: Rand 12,49 mm bezogen auf 180,68 mm, symmetrisch; ursprüngliche Annahme 18,0 mm) | Stegpositionen der Walze und Dochtpositionen ändern (ein Parameter `BB_PITCH` im CAD) |
| A2 | Flachribbon ≈ 0,9 × 0,25 mm. Bei Runddraht (≈ 0,3 mm) bleibt der Steg 5 mm breit | keine Änderung, ggf. Stegbreite 4 mm |
| A3 | Ribbonüberstand am Stringanfang ≥ 8 mm (Klemmfläche) | sonst Klemmung auf erster Zelle mit PTFE-Kufe (Variante beschrieben) |
| A4 | Lot SnPb oder SAC, Sollwert 370 °C (Kupferwalze ≈ Lötkolben) | bei SnBi-Niedertemperaturlot ≈ 250–280 °C |
| A5 | Flussmittel: alkoholbasiertes No-Clean (wie im Stift) | Tank-Werkstoff (PETG) und Filz ggf. anpassen |
| A6 | Zelldicke ≥ 150 µm, Anpresskraft ≤ 1,5 N je Ribbon zulässig | Federvorspannung reduzieren |

## 8 Nächste Schritte (nach DR1)

1. Detailkonstruktion als parametrisches CAD (CadQuery/Python) → STEP/STL, Zeichnungen.
2. Elektrik, Firmware, Stückliste mit Bezugsquellen.
3. Design-Review 2 durch unabhängigen Reviewer (Fertigbarkeit, Montage, Kompatibilität, Thermik, Kollisionen, Funktion), danach Überarbeitung.
