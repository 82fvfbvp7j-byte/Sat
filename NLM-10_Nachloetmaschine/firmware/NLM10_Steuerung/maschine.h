// ============================================================================
//  maschine.h  -  Schnittstelle der Ablaufsteuerung (in NLM10_Steuerung.ino)
//  fuer Anzeige/Menue.
// ============================================================================
#pragma once
#include <Arduino.h>

enum Zustand : uint8_t {
  Z_BOOT = 0,      // Start, wartet auf NOT-AUS frei
  Z_NOTAUS,        // NOT-AUS im Betrieb ausgeloest
  Z_NEED_HOME,     // Position unbekannt, Referenzfahrt noetig
  Z_HOMING,        // Referenzfahrt
  Z_ZUM_PARK,      // Fahrt zur Parkposition
  Z_PARKED,        // geparkt, bereit
  Z_REINIGUNG,     // Reinigungshuebe mit Loetbalken
  Z_START_VORB,    // Werkzeuge hoch, Eilgang zur Startposition
  Z_PROZESS,       // Nachloeten
  Z_RUECKFAHRT,    // Prozessende, Rueckfahrt zum Park
  Z_STOPPED,       // STOP-Taster
  Z_FEHLER         // Endschalter / Referenzfehler
};

Zustand     maschineZustand();
const char* maschineZustandText();      // Zeile 1 der Anzeige
const char* maschineHinweis();          // Hinweistext fuer Zeile 4
bool        maschineReferenziert();
float       maschineX();                // aktuelle Gantry-Position mm
float       maschineGeschwindigkeit();  // aktuelle Geschwindigkeit mm/s (Betrag)
bool        maschineTempOk();
bool        maschineMenueErlaubt();     // Menue nur ohne Fahrt/Ablauf
void        maschineTeachStringAnfang();
void        maschineTeachPark();
void        maschineMotorFrei();
void        maschineReinigenJetzt();
void        maschineParameterGeaendert(int idx);
void        maschineMeldung(const char* text);   // Serial + Anzeige
