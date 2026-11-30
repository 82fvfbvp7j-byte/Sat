// ============================================================================
//  zaehler.h  -  dauerhafte Zaehler im NVS (Namespace "nlm10cnt")
//  runs_total        abgeschlossene Laeufe (Prozess bis Ende, ohne Abbruch)
//  solder_contact_m  Weg in Metern, den der Loetbalken im Prozess unten war
//  Heizstunden gibt es nicht (kein Eingang dafuer vorhanden).
//  Geschrieben wird erst im Stillstand des Motors (Flash-Schreiben nicht waehrend
//  einer Fahrt), spaetestens kurz nach Laufende bzw. STOP.
// ============================================================================
#pragma once
#include <Arduino.h>

void     zaehlerLade();
void     zaehlerLaufEnde(bool fertig, float kontaktMm);  // Lauf zaehlen + Kontaktweg addieren (mm)
void     zaehlerTick(bool motorRuht);                    // in loop(): ausstehendes Speichern
void     zaehlerReset();                                 // beide Zaehler auf 0 (sofort gespeichert)
uint32_t zaehlerLaeufe();
double   zaehlerKontaktM();
