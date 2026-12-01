# NLM-10 Lite – Kollisions- und Abstandspruefung (automatisch)

Erzeugt mit `lite/cad/src/check_collisions_lite.py`: 10 Stellungen. Gemeldet werden Durchdringungen > 0,5 mm³ und Abstaende < 2 mm zwischen relativ zueinander bewegten Baugruppen (bestimmungsgemaesse Kontakte ausgenommen). Kleinschrauben sind nicht modelliert.

## Durchdringungen

Keine.


## Abstaende < 2 mm (relativ bewegte Teile)

| Stellung | Teil A | Gruppe | Teil B | Gruppe | Abstand mm |
|---|---|---|---|---|---|
| Beide angehoben, Pendel +1.5 Grad | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.03 |
| Beide angehoben, Pendel +1.5 Grad | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |
| Patrone angehoben, Pendel -1.5 Grad | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |
| Beide angehoben | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.03 |
| Beide angehoben | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |
| Fluss unten / Patrone oben (Stringanfang) | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |
| Fluss oben / Patrone unten (Stringende) | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.03 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.03 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |
| Angehoben Prozessende | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.03 |
| Angehoben Prozessende | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |
| Parkstellung | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.01 |
| Parkstellung | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.01 |
| Referenzpunkt (angehoben) | L-303 Hubhebel (auf Servohorn) | lever_flux | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_flux | 1.03 |
| Referenzpunkt (angehoben) | L-303 Hubhebel (auf Servohorn) | lever_solder | K-L21 Zylinderstift ISO 8734 Ø6 m6 x 20 (Hubstift) | float_solder | 1.03 |

## Tiefster Punkt der schwimmenden Module ueber Bettoberflaeche

| Stellung | Modul | Teil | Abstand mm |
|---|---|---|---|
| Arbeitsstellung Stringmitte | float_flux | L-503 | 0.68 |
| Arbeitsstellung Stringmitte | float_solder | L-402 | -4.32 |
| Beide angehoben, Pendel +1.5 Grad | float_flux | L-503 | 23.59 |
| Beide angehoben, Pendel +1.5 Grad | float_solder | L-402 | 17.07 |
| Patrone angehoben, Pendel -1.5 Grad | float_flux | L-503 | 0.68 |
| Patrone angehoben, Pendel -1.5 Grad | float_solder | L-402 | 17.07 |
| Beide angehoben | float_flux | L-503 | 25.68 |
| Beide angehoben | float_solder | L-402 | 20.68 |
| Fluss unten / Patrone oben (Stringanfang) | float_flux | L-503 | 0.68 |
| Fluss unten / Patrone oben (Stringanfang) | float_solder | L-402 | 20.68 |
| Fluss oben / Patrone unten (Stringende) | float_flux | L-503 | 25.68 |
| Fluss oben / Patrone unten (Stringende) | float_solder | L-402 | -4.32 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | float_flux | L-503 | 23.59 |
| Angehoben ueber Klemmleiste, Pendel +1.5 | float_solder | L-402 | 17.07 |
| Angehoben Prozessende | float_flux | L-503 | 25.68 |
| Angehoben Prozessende | float_solder | L-402 | 20.68 |
| Parkstellung | float_flux | L-503 | 7.68 |
| Parkstellung | float_solder | L-402 | 2.68 |
| Referenzpunkt (angehoben) | float_flux | L-503 | 25.68 |
| Referenzpunkt (angehoben) | float_solder | L-402 | 20.68 |

Oberkante Vorderseitenribbon = Bett + 0.68 mm.

## Loetbaender auf der Heizpatrone (Mitte, gemessen von der Patronenmitte)

Bandbreite 6 mm. Kalt anzeichnen; warm (370 °C) liegen sie auf der Busbarteilung.

| Band | Y kalt mm | Y warm mm |
|---|---|---|
| 1 | -77.41 | -77.85 |
| 2 | -60.21 | -60.55 |
| 3 | -43.01 | -43.25 |
| 4 | -25.80 | -25.95 |
| 5 | -8.60 | -8.65 |
| 6 | 8.60 | 8.65 |
| 7 | 25.80 | 25.95 |
| 8 | 43.01 | 43.25 |
| 9 | 60.21 | 60.55 |
| 10 | 77.41 | 77.85 |
