// ============================================================================
//  eingaenge.cpp
// ============================================================================
#include "eingaenge.h"
#include "config.h"

Eingang inStart, inStop, inJogMinus, inJogPlus, inEncTaster, inNotaus, inEndHome, inEndEnde, inTempOk;

void Eingang::begin(uint8_t pin, uint8_t modus, bool aktivPegel, uint16_t entprellMs) {
  _pin = pin;
  _aktivPegel = aktivPegel;
  _entprellMs = entprellMs;
  pinMode(pin, modus);
  delayMicroseconds(50);
  _roh = _stabil = (digitalRead(pin) == (aktivPegel ? HIGH : LOW));
  _flanke = false;
  _tWechsel = millis();
}

void Eingang::update() {
  bool jetzt = (digitalRead(_pin) == (_aktivPegel ? HIGH : LOW));
  uint32_t t = millis();
  if (jetzt != _roh) {            // Pegel hat gewechselt -> Entprellzeit neu starten
    _roh = jetzt;
    _tWechsel = t;
  } else if (_roh != _stabil && (t - _tWechsel) >= _entprellMs) {
    _stabil = _roh;               // lange genug stabil -> uebernehmen
    if (_stabil) _flanke = true;
  }
}

bool Eingang::flanke() {
  bool f = _flanke;
  _flanke = false;
  return f;
}

void eingaengeBegin() {
  // Eingaenge ohne internen Pull-up (GPIO 34..39) haben einen externen Pull-up.
  inStart.begin(PIN_START,       INPUT_PULLUP, false, 20);
  inStop.begin(PIN_STOP,         INPUT_PULLUP, true,  10);
  inJogMinus.begin(PIN_JOG_MINUS, INPUT_PULLUP, false, 20);
  inJogPlus.begin(PIN_JOG_PLUS,   INPUT_PULLUP, false, 20);
  inEncTaster.begin(PIN_ENC_BTN,  INPUT,        false, 20);
  inNotaus.begin(PIN_ESTOP_OK,    INPUT,        true,  5);
  inEndHome.begin(PIN_LIMIT_HOME, INPUT_PULLUP, true,  5);
  inEndEnde.begin(PIN_LIMIT_END,  INPUT_PULLUP, true,  5);
  inTempOk.begin(PIN_TEMP_OK,     INPUT,        false, 100);
}

void eingaengeUpdate() {
  inStart.update();
  inStop.update();
  inJogMinus.update();
  inJogPlus.update();
  inEncTaster.update();
  inNotaus.update();
  inEndHome.update();
  inEndEnde.update();
  inTempOk.update();
}
