// ============================================================================
//  werkzeuge.h  -  die drei Werkzeugmodule (Fluss, Loeten, Niederhalter)
//  Jedes Modul wird von einem Servo gehoben ("auf") oder freigegeben ("ab").
//  Pro Modul gibt es drei Winkel: oben, unten (Kontakt am Produkt) und Park
//  (Parkposition, z.B. Dochte in der Kappe bzw. Balken schwebt ueber der Messingwolle).
//  Absenken und Parken laufen ueber eine langsame Rampe (lower_ramp_ms), Anheben sofort.
//  Ist das Niederhaltermodul abgeschaltet (hd_enabled = 0), faehrt der Niederhalter
//  nie nach unten/Park, sondern bleibt oben (nur die Winkel-Vorschau ist moeglich).
// ============================================================================
#pragma once
#include <Arduino.h>

enum WerkzeugId : uint8_t { W_FLUSS = 0, W_LOETEN = 1, W_NIEDER = 2, W_ANZAHL = 3 };

class Werkzeuge {
 public:
  void begin();
  void update();                       // Rampen nachfuehren, in jedem loop()
  void senken(uint8_t i);              // langsam auf Winkel "unten" (Kontakt)
  void parken(uint8_t i);              // langsam auf Parkwinkel
  void heben(uint8_t i);               // sofort anheben
  void alleHeben();
  void alleParken();
  bool istUnten(uint8_t i) const { return _modus[i] != MODUS_OBEN; }    // Sollzustand: nicht oben
  bool istKontakt(uint8_t i) const { return _modus[i] == MODUS_UNTEN; } // Sollzustand: Kontaktwinkel
  const char* zustandText(uint8_t i) const;                             // "auf" / "ab" / "pk"
  bool einerUnten() const;
  bool beschaeftigt() const;           // Servo noch in Bewegung (Rampe)
  bool alleObenBereit() const;         // alle oben + Wartezeit abgelaufen
  void vorschau(uint8_t i, float winkel);   // Servo direkt auf Winkel (Menue/seriell)
  void neuSynchronisieren(uint8_t i);       // nach Vorschau: zurueck zum Sollzustand
  float winkel(uint8_t i) const { return _ist[i]; }
 private:
  void schreibe(uint8_t i);
  enum : uint8_t { MODUS_OBEN = 0, MODUS_UNTEN = 1, MODUS_PARK = 2 };
  void setzeZiel(uint8_t i, uint8_t modus);
  uint8_t  _modus[W_ANZAHL] = {MODUS_OBEN, MODUS_OBEN, MODUS_OBEN};
  float    _ist[W_ANZAHL]   = {0, 0, 0};     // aktueller Winkel
  float    _ziel[W_ANZAHL]  = {0, 0, 0};
  float    _rate[W_ANZAHL]  = {0, 0, 0};     // Grad pro ms, 0 = sofort
  int      _lastUs[W_ANZAHL] = {0, 0, 0};
  uint32_t _tLetzt = 0;
  uint32_t _tAuf = 0;                        // Zeitpunkt des letzten Anhebens
};

extern Werkzeuge werkzeuge;
const char* werkzeugName(uint8_t i);
