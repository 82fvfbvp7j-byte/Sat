# NLM-10 - Kollisionspruefung (automatisch)

Erzeugt mit `cad/src/check_collisions.py`. Gemeldet: Durchdringungen > 0.5 mm3 zwischen Bauteilen (gewollte Presssitze/Gewinde ausgenommen, Liste `ALLOW` im Skript).

## Durchdringungen

Keine.


## Tiefster Punkt der schwimmenden Module ueber Bettoberflaeche

| Stellung | Modul | tiefstes Teil | Abstand zur Bettoberflaeche mm |
|---|---|---|---|
| Arbeitsstellung Stringmitte | float_flux | NLM-503 | 0.68 |
| Arbeitsstellung Stringmitte | float_hd | K-F24 | 0.68 |
| Arbeitsstellung Stringmitte | float_solder | NLM-401 | 0.68 |
| Angehoben Stringmitte | float_flux | NLM-503 | 20.68 |
| Angehoben Stringmitte | float_hd | K-F24 | 20.68 |
| Angehoben Stringmitte | float_solder | NLM-401 | 20.68 |
| Angehoben ueber Klemmleiste | float_flux | NLM-503 | 20.68 |
| Angehoben ueber Klemmleiste | float_hd | K-F24 | 20.68 |
| Angehoben ueber Klemmleiste | float_solder | NLM-401 | 20.68 |
| Angehoben Prozessende | float_flux | NLM-503 | 20.68 |
| Angehoben Prozessende | float_hd | K-F24 | 20.68 |
| Angehoben Prozessende | float_solder | NLM-401 | 20.68 |
| Parkstellung | float_flux | NLM-503 | 6.68 |
| Parkstellung | float_hd | K-F24 | 20.68 |
| Parkstellung | float_solder | NLM-401 | 10.68 |

String: Oberkante Vorderseitenribbon = Bett + 0.68 mm; Klemmleiste Oberkante = Bett + 12.0 mm.
