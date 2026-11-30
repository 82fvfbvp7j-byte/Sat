// ============================================================================
//  zaehler.cpp  -  persistente Zaehler (Laeufe, Loetkontakt-Weg)
// ============================================================================
#include <Preferences.h>
#include "zaehler.h"

static Preferences s_prefs;
static uint32_t s_laeufe = 0;
static double   s_kontaktM = 0.0;
static bool     s_offen = false;     // Aenderung noch nicht im NVS

// NVS-Schluessel max. 15 Zeichen
static void schreibe() {
  s_prefs.begin("nlm10cnt", false);
  s_prefs.putUInt("runs_total", s_laeufe);
  s_prefs.putDouble("solder_cont_m", s_kontaktM);
  s_prefs.end();
  s_offen = false;
}

void zaehlerLade() {
  s_prefs.begin("nlm10cnt", true);
  s_laeufe = s_prefs.getUInt("runs_total", 0);
  s_kontaktM = s_prefs.getDouble("solder_cont_m", 0.0);
  s_prefs.end();
  if (!(s_kontaktM >= 0.0)) s_kontaktM = 0.0;   // NaN/negativ verwerfen
  s_offen = false;
}

void zaehlerLaufEnde(bool fertig, float kontaktMm) {
  if (fertig) s_laeufe++;
  if (kontaktMm > 0.0f) s_kontaktM += kontaktMm / 1000.0;
  if (fertig || kontaktMm > 0.0f) s_offen = true;
}

void zaehlerTick(bool motorRuht) {
  if (s_offen && motorRuht) schreibe();
}

void zaehlerReset() {
  s_laeufe = 0;
  s_kontaktM = 0.0;
  schreibe();
}

uint32_t zaehlerLaeufe() { return s_laeufe; }
double   zaehlerKontaktM() { return s_kontaktM; }
