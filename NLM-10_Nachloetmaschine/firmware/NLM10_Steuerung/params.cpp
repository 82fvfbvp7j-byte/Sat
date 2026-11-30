// ============================================================================
//  params.cpp  -  Parameter im NVS ablegen und laden
// ============================================================================
#include <Preferences.h>
#include "params.h"

Params P;
bool paramGeaendert = false;

static const ParamDef TABELLE[P_ANZAHL] = {
#define X(n, t, d, mi, ma, st, dec, txt) { #n, &P.n, (float)(d), mi, ma, st, t, dec, txt },
  PARAM_LISTE(X)
#undef X
};

static Preferences prefs;

const ParamDef& paramDef(int idx) { return TABELLE[idx]; }

int paramFinde(const char* name) {
  for (int i = 0; i < P_ANZAHL; i++) {
    if (strcmp(TABELLE[i].name, name) == 0) return i;
  }
  return -1;
}

// NVS-Schluessel sind auf 15 Zeichen begrenzt -> Parametername wird gekuerzt
static void nvsKey(int idx, char* key) {
  strncpy(key, TABELLE[idx].name, 15);
  key[15] = 0;
}

bool paramSetze(int idx, float wert) {
  const ParamDef& d = TABELLE[idx];
  if (isnan(wert) || wert < d.minWert || wert > d.maxWert) return false;
  if (d.typ == PT_INT || d.typ == PT_BOOL) wert = roundf(wert);
  if (*d.ptr != wert) {
    *d.ptr = wert;
    paramGeaendert = true;
  }
  return true;
}

void paramFormat(int idx, char* buf, size_t n) {
  const ParamDef& d = TABELLE[idx];
  float w = *d.ptr;
  if (d.typ == PT_BOOL)      snprintf(buf, n, "%s", w > 0.5f ? "ja" : "nein");
  else if (d.typ == PT_INT)  snprintf(buf, n, "%d", (int)lroundf(w));
  else                       snprintf(buf, n, "%.*f", d.dezimal, w);
}

void paramWerkseinstellung() {
  for (int i = 0; i < P_ANZAHL; i++) *TABELLE[i].ptr = TABELLE[i].def;
  paramGeaendert = true;
}

void paramLade() {
  paramWerkseinstellung();
  prefs.begin("nlm10", true);   // nur lesen
  char key[16];
  for (int i = 0; i < P_ANZAHL; i++) {
    nvsKey(i, key);
    if (prefs.isKey(key)) {
      float w = prefs.getFloat(key, TABELLE[i].def);
      // ungueltige Werte im NVS verwerfen -> Default bleibt
      if (!isnan(w) && w >= TABELLE[i].minWert && w <= TABELLE[i].maxWert) *TABELLE[i].ptr = w;
    }
  }
  prefs.end();
  paramGeaendert = false;
}

void paramSpeichere() {
  prefs.begin("nlm10", false);  // lesen/schreiben
  char key[16];
  for (int i = 0; i < P_ANZAHL; i++) {
    nvsKey(i, key);
    prefs.putFloat(key, *TABELLE[i].ptr);
  }
  prefs.end();
  paramGeaendert = false;
}
