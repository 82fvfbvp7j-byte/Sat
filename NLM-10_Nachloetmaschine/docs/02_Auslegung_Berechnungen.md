# NLM-10 - Auslegungsrechnungen (automatisch erzeugt)

Erzeugt mit `docs/calc/auslegung.py`. Alle Werte sind Abschaetzungen fuer die Konzeptauslegung; Annahmen sind im Skript dokumentiert und muessen im Versuch bestaetigt werden.

## 1 Waermehaushalt Loetwalze

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Oberflaeche Walze | 207 | cm2 |  |
| Strahlung | 3239 | W/m2 | eps=0.35 |
| Konvektion | 4140 | W/m2 | h=12.0 |
| Leerlaufverlust Walze (ohne Hitzeschild) | 152 | W |  |
| Verlust ueber 2 Edelstahl-Schellenstege | 12.2 | W | Waermebruecke zum Traeger |
| Energie je mm Vorschub (Ribbons+Zelle) | 6.79 | J/mm |  |
| Prozessleistung bei v = 10 mm/s | 136 | W | inkl. Verlustfaktor 2.0 |
| Gesamtbedarf bei 10 mm/s | 288 | W | Heizpatrone 800 W -> Reserve 2.8x |
| theor. max. Vorschub (80 % Heizleistung) | 36 | mm/s | Prozess, nicht Heizung, begrenzt v |
| Flaechenbelastung Heizpatrone | 10.2 | W/cm2 | unkritisch in H7-Bohrung |
| Masse Walze (Kupfer) | 0.88 | kg |  |
| Waermekapazitaet Walze | 337 | J/K |  |
| Anfangs-Temperaturgradient bei Lastsprung | 0.40 | K/s | -> sehr traege, PID problemlos |
| Aufheizzeit auf 370 degC (grob) | 2.7 | min |  |
| Spreizungs-Temperaturabfall je Kontakt, Kupfer | 12 | K | Q je Kontakt / (4 k a) |
| ... dto. Messing | 38 | K | Sollwert entsprechend hoeher waehlen |
| ... dto. Reineisen | 57 | K | Sollwert entsprechend hoeher waehlen |
| ... dto. Stahl C15 | 81 | K | Sollwert entsprechend hoeher waehlen |

## 2 Kraefte, Rutschsicherheit des Strings

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Kraft je Ribbon Loetwalze | 0.80 | N |  |
| Schleppkraft Werkzeuge auf String | 6.0 | N |  |
| Haftreibung String/Bett unter den Werkzeugen | 2.2 | N | mu_Bett=0.15 |
| Sicherheit gegen Rutschen ohne Klemmung | 0.36 | - | <1.5 -> Stringklemme erforderlich |
| Zugkraft je Ribbon an der Klemmung (worst case) | 0.60 | N | unkritisch |

## 3 Vorschubantrieb

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Vorschubkraft (Prozess + Rollen + Beschl.) | 10.4 | N |  |
| erforderl. Motormoment | 0.066 | Nm | Sicherheit 7x ggue. 0.45 Nm |
| Riemensteifigkeit worst case | 5.9 | N/mm |  |
| Eigenfrequenz Portal am Riemen | 4.6 | Hz |  |
| Positionsversatz bei Lastsprung 5 N | 0.84 | mm | fuer Prozess unkritisch |
| Schritte/mm (1/8 Mikroschritt) | 40.0 | 1/mm |  |
| Schrittfrequenz bei 10 / 60 mm/s | 400 / 2400 | Hz |  |
| Taktzeit je Seite (10 mm/s, Eilgang 60 mm/s) | 2.8 | min |  |

## 4 Schwebeeinheit Loetmodul (MGN12-Waelzfuehrung + Feder-Gewichtsausgleich)

Rev B: Waelzfuehrung MGN12H (Reibwert ~0.005) -> Reibhysterese der Anpresskraft < 0.2 N (Rev A mit Gleitlagern +/-3.5..5 N, DR2 R2-03). Hubkraft mittig ueber der Schiene.

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Federkraft fuer 4 N Anpresskraft | 13.7 | N | Federweg 46 mm bei 0.3 N/mm |
| Federkraft fuer 8 N Anpresskraft | 9.7 | N | Federweg 32 mm bei 0.3 N/mm |
| Federkraft fuer 12 N Anpresskraft | 5.7 | N | Federweg 19 mm bei 0.3 N/mm |
| Kraftschwankung bei +/-2 mm Hoehenversatz | +/-0.6 | N | nahezu konstante Kraft |
| Servomoment zum Anheben (20 mm Hub) | 0.35 | Nm | Servo 1.67 Nm -> 4.8x |

## 5 Waermedehnung Walze / Traeger

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Laengenzunahme Walze | 1.41 | mm |  |
| Laengenzunahme Traeger | 0.48 | mm |  |
| Differenz -> Loslager (Walze gleitet in hinterer Schelle) | 0.93 | mm | Festlager vorn, Loslager hinten |

## 6 Zellbelastung

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Linienlast je Ribbon (auf 5 mm Steg) | 0.10 | N/mm |  |
| Biegespannung beim Plattdruecken von 1 mm Bow | 2.8 | MPa | Si-Bruch typ. >100 MPa -> unkritisch |

Lastpfad: Vorder- und Rueckseitenribbon liegen deckungsgleich -> die Anpresskraft geht direkt ueber das Rueckseitenribbon ins Bett, die Zelle wird nicht auf Biegung beansprucht, solange das Bett eben ist.


## 7 Schwimmende Massen aus dem CAD und Federauslegung

Massen aus CAD-Volumen x Dichte (Druckteile mit Fuellgrad). Flussmitteltank inkl. 40 ml Flussmittel.

| Modul | Masse kg | Gewicht N | Ziel-Anpresskraft N | Federkraft N | Federweg bei 0,3 N/mm mm |
|---|---|---|---|---|---|
| float_flux | 0.65 | 6.4 | 2.5 | 3.9 | 13 |
| float_solder | 1.89 | 18.5 | 8.0 | 10.5 | 35 |

Folgerung: Federwege > ~40 mm passen nicht in die Hubeinheit (Federlaenge ~80 mm inkl. Haken). Fuer grosse Ausgleichskraefte steifere Feder (0,4-0,5 N/mm) oder zwei Federn parallel; Feinjustage ueber die Augenschraube (+/-15 mm). Die Kraftschwankung bleibt bei +/-2 mm Hoehenversatz < +/-1 N.


### Federspezifikation (Ergebnis, Rev B)

| Modul | Feder | Einstellung |
|---|---|---|
| Lötmodul | 2 Zugfedern parallel (je RS PRO L 44,6 / AD 9 / 0,19 N/mm, zusammen ≈ 0,38 N/mm) oder eine Feder L0 45–50, R ≈ 0,3–0,4 N/mm, F_max ≥ 16 N | Rändelmutter Augenschraube: 8 N Anpresskraft ≈ 10,5 N Federkraft (≈ 28 mm Federweg bei 0,38 N/mm) |
| Flussmittelmodul | **ohne Feder** (Federbrücke vorhanden, Feder nachrüstbar) | Eigengewicht 6,4 N → 0,64 N je Docht. Wenn die Dochte zu stark schleppen: Feder mit ≈ 4 N |

Hinweis: Der Tiefenanschlag begrenzt nur die Abwärtsbewegung (Schutz des Betts ohne String). Die Anpresskraft eines aufliegenden Moduls ist immer Gewicht minus Federkraft. Mit der MGN12-Wälzführung ist die Reibhysterese vernachlässigbar (< 0,2 N).

### Stringklemmung (Rev B)

Schleppkraft ≈ 6 N (Walze 2,8 N + Dochte 3,2 N), Haftreibung unter den Werkzeugen ≈ 2,2 N → Klemmleiste zwingend. Ziel-Auszugskraft der Klemmleiste ≥ 10 N (Prüfung mit Federwaage in der Inbetriebnahme). Zugkraft je Ribbon ≈ 0,6 N, unkritisch.
