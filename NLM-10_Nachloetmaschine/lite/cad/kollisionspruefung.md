# NLM-10 Lite – Kollisions- und Abstandspruefung (automatisch)

Erzeugt mit `lite/cad/src/check_collisions_lite.py`: 12 Stellungen. Gemeldet werden Durchdringungen > 0,5 mm³ und Abstaende < 2 mm zwischen relativ zueinander bewegten Baugruppen (bestimmungsgemaesse Kontakte ausgenommen). Kleinschrauben sind nicht modelliert.

## Durchdringungen

Keine.


## Abstaende < 2 mm (relativ bewegte Teile)

| Stellung | Teil A | Gruppe | Teil B | Gruppe | Abstand mm |
|---|---|---|---|---|---|
| Arbeitsstellung Stringmitte | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.15 |
| Beide angehoben, Pendel +1.5 Grad | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Patrone angehoben, Pendel -1.5 Grad | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Beide angehoben | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Fluss setzt auf (Stringanfang) | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Patrone setzt auf (Stringanfang) | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.15 |
| Fluss halb angehoben ueber Klemmleiste | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Fluss oben / Patrone unten (Stringende) | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.15 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Angehoben Prozessende | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |
| Parkstellung | K-F34 Zellstoffschwamm (Dochtpark) | park | L-501 Flussmitteltank | float_flux | 1.79 |
| Parkstellung | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.0 |
| Referenzpunkt (angehoben) | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift, eingeklebt) | float_solder | 1.01 |

## Tiefster Punkt der schwimmenden Module ueber Bettoberflaeche

| Stellung | Modul | Teil | Abstand mm |
|---|---|---|---|
| Arbeitsstellung Stringmitte | float_flux | L-505 | 0.68 |
| Arbeitsstellung Stringmitte | float_solder | L-402 | -4.32 |
| Beide angehoben, Pendel +1.5 Grad | float_flux | L-505 | 24.68 |
| Beide angehoben, Pendel +1.5 Grad | float_solder | L-402 | 17.07 |
| Patrone angehoben, Pendel -1.5 Grad | float_flux | L-505 | 0.68 |
| Patrone angehoben, Pendel -1.5 Grad | float_solder | L-402 | 17.07 |
| Beide angehoben | float_flux | L-505 | 24.68 |
| Beide angehoben | float_solder | L-402 | 20.68 |
| Fluss setzt auf (Stringanfang) | float_flux | L-505 | 0.68 |
| Fluss setzt auf (Stringanfang) | float_solder | L-402 | 20.68 |
| Patrone setzt auf (Stringanfang) | float_flux | L-505 | 0.68 |
| Patrone setzt auf (Stringanfang) | float_solder | L-402 | -4.32 |
| Fluss halb angehoben ueber Klemmleiste | float_flux | L-505 | 12.62 |
| Fluss halb angehoben ueber Klemmleiste | float_solder | L-402 | 20.68 |
| Fluss oben / Patrone unten (Stringende) | float_flux | L-505 | 24.68 |
| Fluss oben / Patrone unten (Stringende) | float_solder | L-402 | -4.32 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | float_flux | L-505 | 24.68 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | float_solder | L-402 | 17.07 |
| Angehoben Prozessende | float_flux | L-505 | 24.68 |
| Angehoben Prozessende | float_solder | L-402 | 20.68 |
| Parkstellung | float_flux | L-505 | 7.34 |
| Parkstellung | float_solder | L-402 | 2.68 |
| Referenzpunkt (angehoben) | float_flux | L-505 | 24.68 |
| Referenzpunkt (angehoben) | float_solder | L-402 | 20.68 |

Oberkante Vorderseitenribbon = Bett + 0.68 mm.

## Loetbaender auf der Heizpatrone (Mitte, gemessen von der Patronenmitte)

Bandbreite 4 mm. Kalt anzeichnen; warm (370 °C) liegen sie auf der Busbarteilung.

| Band | Y kalt mm | Y warm mm |
|---|---|---|
| 1 | -76.77 | -77.85 |
| 2 | -59.56 | -60.55 |
| 3 | -42.36 | -43.25 |
| 4 | -25.16 | -25.95 |
| 5 | -7.96 | -8.65 |
| 6 | 9.24 | 8.65 |
| 7 | 26.45 | 25.95 |
| 8 | 43.65 | 43.25 |
| 9 | 60.85 | 60.55 |
| 10 | 78.05 | 77.85 |
