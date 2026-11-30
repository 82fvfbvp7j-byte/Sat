// ============================================================================
//  werkzeuge.cpp  -  Servoansteuerung mit Absenkrampe (nicht blockierend)
// ============================================================================
#include <ESP32Servo.h>
#include "werkzeuge.h"
#include "config.h"
#include "params.h"

Werkzeuge werkzeuge;

static Servo s_servo[W_ANZAHL];
static const uint8_t PINS[W_ANZAHL] = { PIN_SERVO_FLUX, PIN_SERVO_SOLDER, PIN_SERVO_HD };

const char* werkzeugName(uint8_t i) {
  static const char* N[W_ANZAHL] = { "Fluss", "Loeten", "Niederh." };
  return N[i];
}

static float winkelOben(uint8_t i) {
  static float* p[W_ANZAHL] = { &P.ang_flux_up, &P.ang_solder_up, &P.ang_hd_up };
  return *p[i];
}
static float winkelUnten(uint8_t i) {
  static float* p[W_ANZAHL] = { &P.ang_flux_down, &P.ang_solder_down, &P.ang_hd_down };
  return *p[i];
}
static float winkelPark(uint8_t i) {
  static float* p[W_ANZAHL] = { &P.ang_flux_park, &P.ang_solder_park, &P.ang_hd_park };
  return *p[i];
}
// Rampengeschwindigkeit in Grad/ms (bezogen auf den Hub oben-unten), 0 = sofort
static float rampenRate(uint8_t i) {
  float weg = fabsf(winkelUnten(i) - winkelOben(i));
  return (P.lower_ramp_ms > 0 && weg > 0.01f) ? weg / P.lower_ramp_ms : 0;
}

void Werkzeuge::schreibe(uint8_t i) {
  int us = SERVO_MIN_US + (int)lroundf(constrain(_ist[i], 0.0f, 180.0f) / 180.0f * (SERVO_MAX_US - SERVO_MIN_US));
  if (us != _lastUs[i]) {
    s_servo[i].writeMicroseconds(us);
    _lastUs[i] = us;
  }
}

void Werkzeuge::begin() {
  ESP32PWM::allocateTimer(0);
  for (uint8_t i = 0; i < W_ANZAHL; i++) {
    s_servo[i].setPeriodHertz(50);
    s_servo[i].attach(PINS[i], SERVO_MIN_US, SERVO_MAX_US);
    _modus[i] = MODUS_OBEN;
    _ist[i] = _ziel[i] = winkelOben(i);   // beim Start alles oben
    _rate[i] = 0;
    _lastUs[i] = 0;
    schreibe(i);
  }
  _tLetzt = micros();
  _tAuf = 0;
}

// Sollwert setzen: Absenken/Parken mit Rampe, Anheben sofort
void Werkzeuge::setzeZiel(uint8_t i, uint8_t modus) {
  _modus[i] = modus;
  if (modus == MODUS_UNTEN) {
    _ziel[i] = winkelUnten(i);
    _rate[i] = rampenRate(i);
  } else if (modus == MODUS_PARK) {
    _ziel[i] = winkelPark(i);
    _rate[i] = rampenRate(i);
  } else {
    _ziel[i] = winkelOben(i);
    _rate[i] = 0;                         // schnell: Servo faehrt mit eigener Maximalgeschwindigkeit
    _tAuf = millis();
  }
  if (_rate[i] <= 0) {                    // sofort
    _ist[i] = _ziel[i];
    schreibe(i);
  }
}

void Werkzeuge::senken(uint8_t i) {
  if (i == W_NIEDER && P.hd_enabled < 0.5f) { heben(i); return; }   // Niederhalter nie runter
  if (_modus[i] != MODUS_UNTEN) setzeZiel(i, MODUS_UNTEN);
}
void Werkzeuge::parken(uint8_t i) {
  if (i == W_NIEDER && P.hd_enabled < 0.5f) { heben(i); return; }
  if (_modus[i] != MODUS_PARK) setzeZiel(i, MODUS_PARK);
}
void Werkzeuge::heben(uint8_t i) {
  if (_modus[i] != MODUS_OBEN || _ziel[i] != winkelOben(i)) setzeZiel(i, MODUS_OBEN);
}
void Werkzeuge::alleHeben()  { for (uint8_t i = 0; i < W_ANZAHL; i++) heben(i); }
void Werkzeuge::alleParken() { for (uint8_t i = 0; i < W_ANZAHL; i++) parken(i); }

const char* Werkzeuge::zustandText(uint8_t i) const {
  return _modus[i] == MODUS_UNTEN ? "ab" : (_modus[i] == MODUS_PARK ? "pk" : "auf");
}

bool Werkzeuge::einerUnten() const {
  for (uint8_t i = 0; i < W_ANZAHL; i++) if (_modus[i] != MODUS_OBEN) return true;
  return false;
}

bool Werkzeuge::beschaeftigt() const {
  for (uint8_t i = 0; i < W_ANZAHL; i++) if (fabsf(_ist[i] - _ziel[i]) > 0.05f) return true;
  return false;
}

bool Werkzeuge::alleObenBereit() const {
  if (einerUnten() || beschaeftigt()) return false;
  return (uint32_t)(millis() - _tAuf) >= SERVO_AUF_ZEIT_MS;
}

void Werkzeuge::vorschau(uint8_t i, float w) {
  w = constrain(w, 0.0f, 180.0f);
  _ziel[i] = w;
  _rate[i] = rampenRate(i);
  if (_rate[i] <= 0) { _ist[i] = w; schreibe(i); }
}

void Werkzeuge::neuSynchronisieren(uint8_t i) {
  setzeZiel(i, _modus[i]);
}

void Werkzeuge::update() {
  uint32_t jetzt = micros();
  float dtMs = (jetzt - _tLetzt) / 1000.0f;
  _tLetzt = jetzt;
  for (uint8_t i = 0; i < W_ANZAHL; i++) {
    if (_ist[i] == _ziel[i]) continue;
    if (_rate[i] <= 0) { _ist[i] = _ziel[i]; }
    else {
      float schritt = _rate[i] * dtMs;
      float d = _ziel[i] - _ist[i];
      if (fabsf(d) <= schritt) _ist[i] = _ziel[i];
      else _ist[i] += (d > 0 ? schritt : -schritt);
    }
    schreibe(i);
  }
}
