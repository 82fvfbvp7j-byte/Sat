# NLM-10 – Kollisions- und Abstandspruefung (automatisch, Rev B)

Erzeugt mit `cad/src/check_collisions.py`: 9 Stellungen (Arbeit, Pendel ±1°, angehoben, gemischte Hubzustaende, ueber Klemmleiste, Prozessende, Park). Gemeldet werden Durchdringungen > 0,5 mm³ und Abstaende < 2 mm zwischen relativ zueinander bewegten Baugruppen (bestimmungsgemaesse Kontakte ausgenommen, Listen `ALLOW`/`CONTACT_OK`). Laufrollen-Schrauben sind modelliert, uebrige Normschrauben nicht.

## Durchdringungen

Keine.


## Abstaende < 2 mm (relativ bewegte Teile)

| Stellung | Teil A | Gruppe | Teil B | Gruppe | Abstand mm |
|---|---|---|---|---|---|
| Arbeitsstellung Stringmitte | NLM-112 Seitenanschlag String | bed | NLM-409 Lagerschelle hinten (Loslager) | float_solder | 1.22 |
| Arbeitsstellung Stringmitte | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Arbeitsstellung Stringmitte | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Walze angehoben, Pendel +1 Grad | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Walze angehoben, Pendel +1 Grad | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Walze angehoben, Pendel +1 Grad | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Walze angehoben, Pendel -1 Grad | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Walze angehoben, Pendel -1 Grad | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Walze angehoben, Pendel -1 Grad | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Beide angehoben | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Beide angehoben | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Beide angehoben | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Beide angehoben | NLM-307 Hubhebel (auf Servohorn) | lever_flux | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_flux | 1.0 |
| Fluss unten / Walze oben (Stringanfang) | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Fluss unten / Walze oben (Stringanfang) | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Fluss unten / Walze oben (Stringanfang) | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Fluss oben / Walze unten (Stringende) | NLM-112 Seitenanschlag String | bed | NLM-409 Lagerschelle hinten (Loslager) | float_solder | 1.22 |
| Fluss oben / Walze unten (Stringende) | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Fluss oben / Walze unten (Stringende) | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Fluss oben / Walze unten (Stringende) | NLM-307 Hubhebel (auf Servohorn) | lever_flux | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_flux | 1.0 |
| Angehoben ueber Klemmleiste, Pendel +1 | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Angehoben ueber Klemmleiste, Pendel +1 | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Angehoben ueber Klemmleiste, Pendel +1 | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Angehoben ueber Klemmleiste, Pendel +1 | NLM-307 Hubhebel (auf Servohorn) | lever_flux | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_flux | 1.0 |
| Angehoben Prozessende | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Angehoben Prozessende | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Angehoben Prozessende | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Angehoben Prozessende | NLM-307 Hubhebel (auf Servohorn) | lever_flux | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_flux | 1.0 |
| Parkstellung | NLM-309 Anschlagklotz Tiefenanschlag | he_solder | K-F43 Fuehrungswagen MGN12H | float_solder | 1.0 |
| Parkstellung | NLM-307 Hubhebel (auf Servohorn) | lever_solder | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_solder | 1.0 |
| Parkstellung | NLM-309 Anschlagklotz Tiefenanschlag | he_flux | K-F43 Fuehrungswagen MGN12H | float_flux | 1.0 |
| Parkstellung | NLM-307 Hubhebel (auf Servohorn) | lever_flux | NLM-303 HE-Schlitten (Wagenadapter mit Pendelgabel und Hubnase) | float_flux | 1.0 |

## Tiefster Punkt der schwimmenden Module ueber Bettoberflaeche

| Stellung | Modul | Teil | Abstand mm |
|---|---|---|---|
| Arbeitsstellung Stringmitte | float_flux | NLM-503 | 0.68 |
| Arbeitsstellung Stringmitte | float_solder | NLM-401 | 0.68 |
| Walze angehoben, Pendel +1 Grad | float_flux | NLM-503 | 0.68 |
| Walze angehoben, Pendel +1 Grad | float_solder | NLM-401 | 19.21 |
| Walze angehoben, Pendel -1 Grad | float_flux | NLM-503 | 0.68 |
| Walze angehoben, Pendel -1 Grad | float_solder | NLM-401 | 19.23 |
| Beide angehoben | float_flux | NLM-503 | 20.68 |
| Beide angehoben | float_solder | NLM-401 | 20.68 |
| Fluss unten / Walze oben (Stringanfang) | float_flux | NLM-503 | 0.68 |
| Fluss unten / Walze oben (Stringanfang) | float_solder | NLM-401 | 20.68 |
| Fluss oben / Walze unten (Stringende) | float_flux | NLM-503 | 20.68 |
| Fluss oben / Walze unten (Stringende) | float_solder | NLM-401 | 0.68 |
| Angehoben ueber Klemmleiste, Pendel +1 | float_flux | NLM-503 | 20.68 |
| Angehoben ueber Klemmleiste, Pendel +1 | float_solder | NLM-401 | 19.21 |
| Angehoben Prozessende | float_flux | NLM-503 | 20.68 |
| Angehoben Prozessende | float_solder | NLM-401 | 20.68 |
| Parkstellung | float_flux | NLM-503 | 6.68 |
| Parkstellung | float_solder | NLM-401 | 17.68 |

Oberkante Vorderseitenribbon = Bett + 0.68 mm. Seitenanschlag = Bett + 1.2 mm. Klemmleiste Oberkante = Bett + 11 mm.

## Stegpositionen Loetwalze (kalt = Fertigungsmass)

| Steg | Y kalt mm | Y warm (370 °C) mm |
|---|---|---|
| 1 | -81.13 | -81.00 |
| 2 | -63.24 | -63.00 |
| 3 | -45.34 | -45.00 |
| 4 | -27.45 | -27.00 |
| 5 | -9.55 | -9.00 |
| 6 | 8.34 | 9.00 |
| 7 | 26.24 | 27.00 |
| 8 | 44.13 | 45.00 |
| 9 | 62.03 | 63.00 |
| 10 | 79.92 | 81.00 |
