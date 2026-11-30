# NLM-10 - Auslegungsrechnungen (automatisch erzeugt)

Erzeugt mit `docs/calc/auslegung.py`. Alle Werte sind Abschaetzungen fuer die Konzeptauslegung; Annahmen sind im Skript dokumentiert und muessen im Versuch bestaetigt werden.

## 1 Waermehaushalt Loetwalze

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Oberflaeche Walze | 223 | cm2 |  |
| Strahlung | 3239 | W/m2 | eps=0.35 |
| Konvektion | 4140 | W/m2 | h=12.0 |
| Leerlaufverlust Walze (ohne Hitzeschild) | 165 | W |  |
| Verlust ueber 2 Edelstahl-Stuetzstifte | 8.7 | W | Waermebruecke zum Traeger |
| Energie je mm Vorschub (Ribbons+Zelle) | 5.22 | J/mm |  |
| Prozessleistung bei v = 10 mm/s | 104 | W | inkl. Verlustfaktor 2.0 |
| Gesamtbedarf bei 10 mm/s | 269 | W | Heizpatrone 800 W -> Reserve 3.0x |
| theor. max. Vorschub (80 % Heizleistung) | 45 | mm/s | Prozess, nicht Heizung, begrenzt v |
| Flaechenbelastung Heizpatrone | 10.2 | W/cm2 | unkritisch in H7-Bohrung |
| Masse Walze (Kupfer) | 1.06 | kg |  |
| Waermekapazitaet Walze | 407 | J/K |  |
| Anfangs-Temperaturgradient bei Lastsprung | 0.26 | K/s | -> sehr traege, PID problemlos |
| Aufheizzeit auf 370 degC (grob) | 3.3 | min |  |
| Spreizungs-Temperaturabfall je Kontakt, Kupfer | 8 | K | Q je Kontakt / (4 k a) |
| ... dto. Messing | 29 | K | Sollwert entsprechend hoeher waehlen |
| ... dto. Reineisen | 44 | K | Sollwert entsprechend hoeher waehlen |
| ... dto. Stahl C15 | 62 | K | Sollwert entsprechend hoeher waehlen |

## 2 Kraefte, Rutschsicherheit des Strings

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Kraft je Ribbon Loetwalze | 0.80 | N |  |
| Schleppkraft Werkzeuge auf String | 4.5 | N |  |
| Haftreibung String/Bett unter den Werkzeugen | 3.1 | N | mu_Bett=0.15 |
| Sicherheit gegen Rutschen ohne Klemmung | 0.70 | - | <1.5 -> Stringklemme erforderlich |
| Zugkraft je Ribbon an der Klemmung (worst case) | 0.45 | N | unkritisch |

## 3 Vorschubantrieb

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Vorschubkraft (Prozess + Rollen + Beschl.) | 8.9 | N |  |
| erforderl. Motormoment | 0.057 | Nm | Sicherheit 8x ggue. 0.45 Nm |
| Riemensteifigkeit worst case | 5.9 | N/mm |  |
| Eigenfrequenz Portal am Riemen | 4.6 | Hz |  |
| Positionsversatz bei Lastsprung 5 N | 0.84 | mm | fuer Prozess unkritisch |
| Schritte/mm (1/8 Mikroschritt) | 40.0 | 1/mm |  |
| Schrittfrequenz bei 10 / 60 mm/s | 400 / 2400 | Hz |  |
| Taktzeit je Seite (10 mm/s, Eilgang 60 mm/s) | 2.9 | min |  |

## 4 Schwebeeinheit Loetmodul (Feder-Gewichtsausgleich)

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Federkraft fuer 4 N Anpresskraft | 13.2 | N | Federweg 44 mm bei 0.3 N/mm |
| Federkraft fuer 8 N Anpresskraft | 9.2 | N | Federweg 31 mm bei 0.3 N/mm |
| Federkraft fuer 12 N Anpresskraft | 5.2 | N | Federweg 17 mm bei 0.3 N/mm |
| Kraftschwankung bei +/-2 mm Hoehenversatz | +/-0.6 | N | nahezu konstante Kraft |
| Servomoment zum Anheben (20 mm Hub) | 0.35 | Nm | Servo 1.67 Nm -> 4.8x |

## 5 Waermedehnung Walze / Traeger

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Laengenzunahme Walze | 1.41 | mm |  |
| Laengenzunahme Traeger | 0.48 | mm |  |
| Differenz -> Loslager (Stift gleitet axial) | 0.93 | mm | Festlager vorn, Loslager hinten |

## 6 Zellbelastung

| Groesse | Wert | Einheit | Bemerkung |
|---|---|---|---|
| Linienlast je Ribbon (auf 5 mm Steg) | 0.16 | N/mm |  |
| Biegespannung beim Plattdruecken von 1 mm Bow | 2.8 | MPa | Si-Bruch typ. >100 MPa -> unkritisch |

Lastpfad: Vorder- und Rueckseitenribbon liegen deckungsgleich -> die Anpresskraft geht direkt ueber das Rueckseitenribbon ins Bett, die Zelle wird nicht auf Biegung beansprucht, solange das Bett eben ist.


## 7 Schwimmende Massen aus dem CAD und Federauslegung

Massen aus CAD-Volumen x Dichte (Druckteile mit Fuellgrad). Flussmitteltank inkl. 40 ml Flussmittel.

| Modul | Masse kg | Gewicht N | Ziel-Anpresskraft N | Federkraft N | Federweg bei 0,3 N/mm mm |
|---|---|---|---|---|---|
| float_flux | 0.34 | 3.4 | 2.5 | 0.9 | 3 |
| float_hd | 0.75 | 7.4 | auf Tiefenanschlag, Kraft ueber Federleiste 10 x ~1 N | 4.4 (Rest 3 N auf Anschlag) | 15 |
| float_solder | 1.83 | 17.9 | 8.0 | 9.9 | 33 |

Folgerung: Federwege > ~40 mm passen nicht in die Hubeinheit (Federlaenge ~80 mm inkl. Haken). Fuer grosse Ausgleichskraefte steifere Feder (0,4-0,5 N/mm) oder zwei Federn parallel; Feinjustage ueber die Augenschraube (+/-15 mm). Die Kraftschwankung bleibt bei +/-2 mm Hoehenversatz < +/-1 N.


### Federspezifikation (Ergebnis)

| Modul | Feder | Einstellung |
|---|---|---|
| Lötmodul | Zugfeder L0 45–50 mm inkl. Ösen, Ø9–10, R ≈ 0,3 N/mm, zul. Federweg ≥ 50 mm (F_max ≥ 16 N). Alternativ zwei Federn 0,15–0,2 N/mm parallel | Rändelmutter Augenschraube: 8 N Anpresskraft ≈ 33 mm Federweg |
| Flussmittelmodul | sehr weiche Zugfeder (≈ 1 N) oder keine Feder | 2–3 N Gesamtkraft auf 10 Dochte |
| Niederhalter | **keine Ausgleichsfeder** (optional zur Reduzierung) | Rollenkraft = Modulgewicht / 10 ≈ 0,7 N je Rolle; Druckfedern der Wippen gleichen die Rollen untereinander aus. Mehr Kraft: Zusatzgewicht auf den Träger |

Hinweis: Der Tiefenanschlag begrenzt nur die Abwärtsbewegung (Schutz des Betts bei fehlendem String). Die Anpresskraft eines aufliegenden Moduls ist immer Gewicht − Federkraft.
