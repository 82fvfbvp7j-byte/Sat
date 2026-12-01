// ============================================================================
//  params.h  -  Parameterliste (NVS-gespeichert, per Menue und seriell editierbar)
//  Alle Parameter sind intern als float abgelegt (Ganzzahlen/Schalter ebenso).
//  Die Liste PARAM_LISTE ist die einzige Stelle, an der ein Parameter definiert
//  wird: Name, Typ, Standardwert, Min, Max, Menue-Schrittweite, Nachkommastellen,
//  Beschreibung.
// ============================================================================
#pragma once
#include <Arduino.h>
#include "config.h"

enum ParamTyp : uint8_t { PT_FLOAT = 0, PT_INT = 1, PT_BOOL = 2 };

//        Name              Typ       Default                 Min      Max      Step  Dez  Beschreibung
#define PARAM_LISTE(X) \
  X(steps_per_mm,      PT_FLOAT, DEF_STEPS_PER_MM,       5.0f,   400.0f,  0.5f, 2, "Schritte pro mm Gantryweg") \
  X(dir_invert,        PT_BOOL,  DEF_DIR_INVERT,         0.0f,     1.0f,  1.0f, 0, "Drehrichtung invertieren (0/1)") \
  X(v_process,         PT_FLOAT, DEF_V_PROCESS,          0.5f,    40.0f,  0.5f, 1, "Prozessgeschwindigkeit mm/s") \
  X(v_rapid,           PT_FLOAT, DEF_V_RAPID,            1.0f,   100.0f,  5.0f, 0, "Eilgang mm/s") \
  X(v_jog,             PT_FLOAT, DEF_V_JOG,              1.0f,    60.0f,  1.0f, 0, "Tippbetrieb mm/s") \
  X(v_home,            PT_FLOAT, DEF_V_HOME,             1.0f,    40.0f,  1.0f, 0, "Referenzfahrt mm/s") \
  X(accel_process,     PT_FLOAT, DEF_ACCEL_PROCESS,     10.0f,  2000.0f, 10.0f, 0, "Beschleunigung Prozess mm/s^2") \
  X(accel_rapid,       PT_FLOAT, DEF_ACCEL_RAPID,       10.0f,  2000.0f, 10.0f, 0, "Beschleunigung Eilgang mm/s^2") \
  X(x_max,             PT_FLOAT, DEF_X_MAX,            100.0f,  3000.0f, 10.0f, 0, "Softlimit oben (x max) mm") \
  X(x_park,            PT_FLOAT, DEF_X_PARK,             0.0f,  3000.0f,  1.0f, 1, "Parkposition mm") \
  X(x_string_start,    PT_FLOAT, DEF_X_STRING_START,     0.0f,  3000.0f,  1.0f, 1, "Maschinen-x des Stringanfangs mm") \
  X(string_length,     PT_FLOAT, DEF_STRING_LENGTH,     10.0f,  3000.0f,  1.0f, 0, "Stringlaenge mm") \
  X(off_flux,          PT_FLOAT, DEF_OFF_FLUX,        -500.0f,   500.0f,  0.5f, 1, "Offset Kontaktpunkt Flussmittel mm") \
  X(off_solder,        PT_FLOAT, DEF_OFF_SOLDER,      -500.0f,   500.0f,  0.5f, 1, "Offset Kontaktpunkt Loetbalken mm") \
  X(off_hd,            PT_FLOAT, DEF_OFF_HD,          -500.0f,   500.0f,  0.5f, 1, "Offset Kontaktpunkt Niederhalter mm") \
  X(margin_in,         PT_FLOAT, DEF_MARGIN_IN,        -20.0f,    50.0f,  0.5f, 1, "Absenken so weit im String mm") \
  X(margin_out,        PT_FLOAT, DEF_MARGIN_OUT,       -20.0f,    50.0f,  0.5f, 1, "Anheben so weit vor Stringende mm") \
  X(t_servo_ms,        PT_INT,   DEF_T_SERVO_MS,         0.0f,  3000.0f, 10.0f, 0, "Servo-Absenkzeit ms (Vorhalt v*t)") \
  X(ang_flux_up,       PT_INT,   DEF_ANG_FLUX_UP,             0.0f,   180.0f,  1.0f, 0, "Servo Fluss oben Grad") \
  X(ang_flux_down,     PT_INT,   DEF_ANG_FLUX_DOWN,           0.0f,   180.0f,  1.0f, 0, "Servo Fluss unten Grad") \
  X(ang_flux_park,     PT_INT,   DEF_ANG_FLUX_PARK,      0.0f,   180.0f,  1.0f, 0, "Servo Fluss Park Grad") \
  X(ang_solder_up,     PT_INT,   DEF_ANG_UP,             0.0f,   180.0f,  1.0f, 0, "Servo Loeten oben Grad") \
  X(ang_solder_down,   PT_INT,   DEF_ANG_DOWN,           0.0f,   180.0f,  1.0f, 0, "Servo Loeten unten Grad") \
  X(ang_solder_park,   PT_INT,   DEF_ANG_SOLDER_PARK,    0.0f,   180.0f,  1.0f, 0, "Servo Loeten Park Grad") \
  X(ang_hd_up,         PT_INT,   DEF_ANG_UP,             0.0f,   180.0f,  1.0f, 0, "Servo Niederhalter oben Grad") \
  X(ang_hd_down,       PT_INT,   DEF_ANG_DOWN,           0.0f,   180.0f,  1.0f, 0, "Servo Niederhalter unten Grad") \
  X(ang_hd_park,       PT_INT,   DEF_ANG_HD_PARK,        0.0f,   180.0f,  1.0f, 0, "Servo Niederhalter Park Grad") \
  X(lower_ramp_ms,     PT_INT,   DEF_LOWER_RAMP_MS,      0.0f,  5000.0f, 50.0f, 0, "Absenkrampe ms (0 = sofort)") \
  X(temp_ok_required,  PT_BOOL,  DEF_TEMP_OK_REQUIRED,   0.0f,     1.0f,  1.0f, 0, "Start nur mit TEMP_OK (0/1)") \
  X(clean_enabled,     PT_BOOL,  DEF_CLEAN_ENABLED,      0.0f,     1.0f,  1.0f, 0, "Reinigungszyklus im Park (0/1)") \
  X(clean_cycles,      PT_INT,   DEF_CLEAN_CYCLES,       0.0f,    20.0f,  1.0f, 0, "Anzahl Reinigungshuebe") \
  X(clean_stroke,      PT_FLOAT, DEF_CLEAN_STROKE,       1.0f,    50.0f,  1.0f, 0, "Reinigungshub +/- mm") \
  X(park_tools_down,   PT_BOOL,  DEF_PARK_TOOLS_DOWN,    0.0f,     1.0f,  1.0f, 0, "Werkzeuge im Park auf Parkwinkel (0/1)") \
  X(hd_enabled,        PT_BOOL,  DEF_HD_ENABLED,         0.0f,     1.0f,  1.0f, 0, "Niederhaltermodul vorhanden (0/1)") \
  X(temp_lost_abort_ms, PT_INT,  DEF_TEMP_LOST_ABORT_MS, 0.0f,   60000.0f, 500.0f, 0, "TEMP_OK weg > ms = Abbruch (0 = Warnung)")

// Struktur mit allen Parametern: P.v_process, P.x_park, ...
struct Params {
#define X(n, t, d, mi, ma, st, dec, txt) float n;
  PARAM_LISTE(X)
#undef X
};

// Parameter-Indizes: P_v_process, P_x_park, ...
enum ParamId : int {
#define X(n, t, d, mi, ma, st, dec, txt) P_##n,
  PARAM_LISTE(X)
#undef X
  P_ANZAHL
};

struct ParamDef {
  const char* name;
  float*      ptr;
  float       def, minWert, maxWert, schritt;
  uint8_t     typ;
  uint8_t     dezimal;
  const char* text;
};

extern Params P;                       // aktuelle Werte
extern bool   paramGeaendert;          // ungespeicherte Aenderungen vorhanden

const ParamDef& paramDef(int idx);
int   paramFinde(const char* name);                      // -1 = unbekannt
bool  paramSetze(int idx, float wert);                   // false = ausserhalb Bereich
void  paramFormat(int idx, char* buf, size_t n);         // Wert als Text
void  paramLade();                                       // aus NVS (fehlend -> Default)
void  paramSpeichere();                                  // in NVS
void  paramWerkseinstellung();                           // alle Defaults (RAM, ohne Speichern)
