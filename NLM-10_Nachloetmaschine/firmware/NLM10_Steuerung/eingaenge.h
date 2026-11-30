// ============================================================================
//  eingaenge.h  -  entprellte digitale Eingaenge (Taster, Endschalter, Meldekontakte)
//  "aktiv" bedeutet die logisch ausgeloeste Bedeutung des Eingangs, unabhaengig
//  davon, ob der Pegel HIGH oder LOW ist (siehe Aktiv-Pegel je Eingang).
// ============================================================================
#pragma once
#include <Arduino.h>

class Eingang {
 public:
  void begin(uint8_t pin, uint8_t modus, bool aktivPegel, uint16_t entprellMs);
  void update();                       // in jedem loop() aufrufen
  bool aktiv() const { return _stabil; }
  bool flanke();                       // true genau einmal je Wechsel inaktiv -> aktiv
 private:
  uint8_t  _pin = 0;
  bool     _aktivPegel = false;
  uint16_t _entprellMs = 20;
  bool     _roh = false, _stabil = false, _flanke = false;
  uint32_t _tWechsel = 0;
};

extern Eingang inStart;      // aktiv = Taster gedrueckt (LOW)
extern Eingang inStop;       // aktiv = gedrueckt ODER Kabelbruch (HIGH, Oeffner)
extern Eingang inJogMinus;   // aktiv = gedrueckt (LOW)
extern Eingang inJogPlus;    // aktiv = gedrueckt (LOW)
extern Eingang inEncTaster;  // aktiv = gedrueckt (LOW)
extern Eingang inNotaus;     // aktiv = NOT-AUS gedrueckt (HIGH)
extern Eingang inEndHome;    // aktiv = Referenzschalter ausgeloest/Kabelbruch (HIGH)
extern Eingang inEndEnde;    // aktiv = Endschalter ausgeloest/Kabelbruch (HIGH)
extern Eingang inTempOk;     // aktiv = Temperatur im Band (LOW)

void eingaengeBegin();
void eingaengeUpdate();
