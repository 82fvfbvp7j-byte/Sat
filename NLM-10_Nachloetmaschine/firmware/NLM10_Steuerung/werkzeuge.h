// ============================================================================
//  werkzeuge.h  -  die drei Werkzeugmodule (Fluss, Loeten, Niederhalter)
//  Jedes Modul wird von einem Servo gehoben ("auf") oder freigegeben ("ab").
//  Absenken laeuft ueber eine langsame Rampe (lower_ramp_ms), Anheben sofort.
// ============================================================================
#pragma once
#include <Arduino.h>

enum WerkzeugId : uint8_t { W_FLUSS = 0, W_LOETEN = 1, W_NIEDER = 2, W_ANZAHL = 3 };

class Werkzeuge {
 public:
  void begin();
  void update();                       // Rampen nachfuehren, in jedem loop()
  void senken(uint8_t i);              // langsam absenken
  void heben(uint8_t i);               // sofort anheben
  void alleHeben();
  void alleSenken();
  bool istUnten(uint8_t i) const { return _unten[i]; }   // Sollzustand
  bool einerUnten() const;
  bool beschaeftigt() const;           // Servo noch in Bewegung (Rampe)
  bool alleObenBereit() const;         // alle oben + Wartezeit abgelaufen
  void vorschau(uint8_t i, float winkel);   // Servo direkt auf Winkel (Menue/seriell)
  void neuSynchronisieren(uint8_t i);       // nach Vorschau: zurueck zum Sollzustand
  float winkel(uint8_t i) const { return _ist[i]; }
 private:
  void schreibe(uint8_t i);
  void setzeZiel(uint8_t i, bool unten);
  bool     _unten[W_ANZAHL] = {false, false, false};
  float    _ist[W_ANZAHL]   = {0, 0, 0};     // aktueller Winkel
  float    _ziel[W_ANZAHL]  = {0, 0, 0};
  float    _rate[W_ANZAHL]  = {0, 0, 0};     // Grad pro ms, 0 = sofort
  int      _lastUs[W_ANZAHL] = {0, 0, 0};
  uint32_t _tLetzt = 0;
  uint32_t _tAuf = 0;                        // Zeitpunkt des letzten Anhebens
};

extern Werkzeuge werkzeuge;
const char* werkzeugName(uint8_t i);
