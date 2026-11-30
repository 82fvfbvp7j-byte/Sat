// ============================================================================
//  anzeige.h  -  OLED-Anzeige (nicht blockierend) und Encoder-Menue
// ============================================================================
#pragma once
#include <Arduino.h>

void anzeigeBegin();
void anzeigeUpdate();                       // in jedem loop() aufrufen
void anzeigeMeldung(const char* text);      // kurze Meldung in Zeile 4
void anzeigeMenueAbbrechen();               // z.B. bei Fahrtbeginn / STOP
bool anzeigeMenueOffen();
