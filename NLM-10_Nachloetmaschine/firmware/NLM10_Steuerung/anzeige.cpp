// ============================================================================
//  anzeige.cpp  -  OLED SSD1306 128x64 (U8g2) und Encoder-Menue
//
//  Nicht blockierend: Der Bildpuffer wird im RAM gezeichnet (schnell) und dann
//  pro loop()-Durchlauf nur EINE Kachelzeile (128 Byte, ca. 3 ms bei 400 kHz)
//  per I2C gesendet. So bleibt die Hauptschleife immer reaktionsfaehig.
//
//  Anzeige: Zeile 1 Zustand, Zeile 2 x + Geschwindigkeit,
//           Zeile 3 Werkzeuge + Temperatur, Zeile 4 Hinweis / Menue / Meldung.
//  Nur ASCII (ae, oe, ue statt Umlaute).
// ============================================================================
#include <Wire.h>
#include <U8g2lib.h>
#include "anzeige.h"
#include "config.h"
#include "params.h"
#include "eingaenge.h"
#include "encoder.h"
#include "werkzeuge.h"
#include "zaehler.h"
#include "maschine.h"

static U8G2_SSD1306_128X64_NONAME_F_HW_I2C u8g2(U8G2_R0, U8X8_PIN_NONE);
static bool     s_anzeigeDa = false;
static uint8_t  s_zeile = 8;            // 8 = nichts zu senden
static uint32_t s_tZeichnen = 0;

// ---- Meldung (Zeile 4) -----------------------------------------------------
static char     s_meldung[24] = "";
static uint32_t s_tMeldung = 0;

void anzeigeMeldung(const char* text) {
  strncpy(s_meldung, text, sizeof(s_meldung) - 1);
  s_meldung[sizeof(s_meldung) - 1] = 0;
  s_tMeldung = millis();
}

// ---- Menuedefinition ---------------------------------------------------------
enum MenuTyp : uint8_t { MT_ZURUECK, MT_UNTER, MT_PARAM, MT_TOGGLE, MT_AKTION, MT_WERKZEUG, MT_ZAEHLER };
enum AktionId : uint8_t { AK_ALLE_AUF, AK_TEACH_START, AK_TEACH_PARK, AK_MOTOR_FREI,
                          AK_WERKSEINST, AK_SPEICHERN, AK_REINIGEN };
enum MenuId : uint8_t { M_ROOT = 0, M_OFFSETS, M_SERVO, M_REINIG, M_ANZAHL };

struct MenuEintrag {
  const char* text;
  uint8_t     typ;
  int16_t     arg;          // Parameter-Index, Werkzeug-Nr., Aktions-Id oder Untermenue-Id
  bool        bestaetigen;  // Aktion braucht zweiten Tastendruck
};

static const MenuEintrag MENU_ROOT[] = {
  { "<< Menue Ende",      MT_ZURUECK, 0, false },
  { "Fluss auf/ab",       MT_WERKZEUG, W_FLUSS, false },
  { "Loeten auf/ab",      MT_WERKZEUG, W_LOETEN, false },
  { "Niederh. auf/ab",    MT_WERKZEUG, W_NIEDER, false },
  { "Alle auf",           MT_AKTION, AK_ALLE_AUF, false },
  { "Geschw. [mm/s]",     MT_PARAM,  P_v_process, false },
  { "Stringlaenge",       MT_PARAM,  P_string_length, false },
  { "Teach Stringanfang", MT_AKTION, AK_TEACH_START, false },
  { "Teach Park",         MT_AKTION, AK_TEACH_PARK, false },
  { "Offsets",            MT_UNTER,  M_OFFSETS, false },
  { "Servo-Winkel",       MT_UNTER,  M_SERVO, false },
  { "Reinigung",          MT_UNTER,  M_REINIG, false },
  { "Zaehler",            MT_ZAEHLER, 0, false },
  { "Niederh. aktiv",     MT_TOGGLE, P_hd_enabled, false },
  { "Temp-Freigabe",      MT_TOGGLE, P_temp_ok_required, false },
  { "Motor frei",         MT_AKTION, AK_MOTOR_FREI, true },
  { "Werkseinstellung",   MT_AKTION, AK_WERKSEINST, true },
  { "Speichern",          MT_AKTION, AK_SPEICHERN, false },
};
static const MenuEintrag MENU_OFFSETS[] = {
  { "<< Zurueck",         MT_ZURUECK, 0, false },
  { "Off. Fluss",         MT_PARAM, P_off_flux, false },
  { "Off. Loeten",        MT_PARAM, P_off_solder, false },
  { "Off. Niederh.",      MT_PARAM, P_off_hd, false },
};
static const MenuEintrag MENU_SERVO[] = {
  { "<< Zurueck",         MT_ZURUECK, 0, false },
  { "Wi. Fluss auf",      MT_PARAM, P_ang_flux_up, false },
  { "Wi. Fluss ab",       MT_PARAM, P_ang_flux_down, false },
  { "Wi. Fluss park",     MT_PARAM, P_ang_flux_park, false },
  { "Wi. Loeten auf",     MT_PARAM, P_ang_solder_up, false },
  { "Wi. Loeten ab",      MT_PARAM, P_ang_solder_down, false },
  { "Wi. Loeten park",    MT_PARAM, P_ang_solder_park, false },
  { "Wi. Niederh. auf",   MT_PARAM, P_ang_hd_up, false },
  { "Wi. Niederh. ab",    MT_PARAM, P_ang_hd_down, false },
  { "Wi. Niederh. park",  MT_PARAM, P_ang_hd_park, false },
};
static const MenuEintrag MENU_REINIG[] = {
  { "<< Zurueck",         MT_ZURUECK, 0, false },
  { "Reinigung",          MT_TOGGLE, P_clean_enabled, false },
  { "Zyklen",             MT_PARAM,  P_clean_cycles, false },
  { "Hub [mm]",           MT_PARAM,  P_clean_stroke, false },
  { "Jetzt reinigen",     MT_AKTION, AK_REINIGEN, false },
};
struct MenuDef { const MenuEintrag* e; uint8_t n; };
static const MenuDef MENUS[M_ANZAHL] = {
  { MENU_ROOT,    sizeof(MENU_ROOT) / sizeof(MenuEintrag) },
  { MENU_OFFSETS, sizeof(MENU_OFFSETS) / sizeof(MenuEintrag) },
  { MENU_SERVO,   sizeof(MENU_SERVO) / sizeof(MenuEintrag) },
  { MENU_REINIG,  sizeof(MENU_REINIG) / sizeof(MenuEintrag) },
};

// ---- Menuezustand ------------------------------------------------------------
static bool     s_offen = false;
static uint8_t  s_menu = M_ROOT;
static uint8_t  s_idx = 0;
static uint8_t  s_elternIdx = 0;        // Position im Hauptmenue beim Betreten eines Untermenues
static bool     s_edit = false;         // Wert wird gerade veraendert
static float    s_altWert = 0;          // Wert vor dem Editieren (fuer Abbruch)
static bool     s_bestaetigen = false;  // wartet auf zweiten Tastendruck
static uint32_t s_tBestaetigen = 0;
static uint32_t s_tAktiv = 0;
static uint32_t s_tDrehen = 0;

static bool istWinkelParam(int idx) { return idx >= P_ang_flux_up && idx <= P_ang_hd_park; }
static uint8_t winkelWerkzeug(int idx) { return (uint8_t)((idx - P_ang_flux_up) / 3); }

static const MenuEintrag& aktuellerEintrag() { return MENUS[s_menu].e[s_idx]; }

static void editEnde(bool verwerfen) {
  if (!s_edit) return;
  int idx = aktuellerEintrag().arg;
  if (verwerfen) {
    paramSetze(idx, s_altWert);
    maschineParameterGeaendert(idx);
  }
  if (istWinkelParam(idx)) werkzeuge.neuSynchronisieren(winkelWerkzeug(idx));  // Vorschau beenden
  s_edit = false;
}

void anzeigeMenueAbbrechen() {
  editEnde(true);
  s_bestaetigen = false;
  s_offen = false;
}

bool anzeigeMenueOffen() { return s_offen; }

static void wertAendern(int idx, int32_t rastungen) {
  const ParamDef& d = paramDef(idx);
  float neu;
  if (d.typ == PT_BOOL) {
    neu = rastungen > 0 ? 1.0f : 0.0f;
  } else {
    uint32_t jetzt = millis();
    float faktor = ((jetzt - s_tDrehen) < 80) ? 5.0f : 1.0f;   // schnelles Drehen = groessere Schritte
    s_tDrehen = jetzt;
    neu = constrain(*d.ptr + rastungen * d.schritt * faktor, d.minWert, d.maxWert);
  }
  if (paramSetze(idx, neu)) {
    maschineParameterGeaendert(idx);
    if (istWinkelParam(idx)) werkzeuge.vorschau(winkelWerkzeug(idx), *d.ptr);   // Live-Vorschau
  }
}

static void aktionAusfuehren(int aktion) {
  switch (aktion) {
    case AK_ALLE_AUF:     werkzeuge.alleHeben(); break;
    case AK_TEACH_START:  maschineTeachStringAnfang(); break;
    case AK_TEACH_PARK:   maschineTeachPark(); break;
    case AK_MOTOR_FREI:   maschineMotorFrei(); s_offen = false; break;
    case AK_WERKSEINST:
      paramWerkseinstellung();
      paramSpeichere();
      maschineParameterGeaendert(P_steps_per_mm);
      maschineParameterGeaendert(P_dir_invert);
      for (uint8_t i = 0; i < W_ANZAHL; i++) werkzeuge.neuSynchronisieren(i);
      maschineMeldung("Werkseinst. geladen");
      break;
    case AK_SPEICHERN:    paramSpeichere(); maschineMeldung("Gespeichert"); break;
    case AK_REINIGEN:     maschineReinigenJetzt(); s_offen = false; break;
  }
}

static void tasteBetaetigt() {
  const MenuEintrag& e = aktuellerEintrag();
  switch (e.typ) {
    case MT_ZURUECK:
      if (s_menu == M_ROOT) s_offen = false;
      else { s_menu = M_ROOT; s_idx = s_elternIdx; }
      break;
    case MT_UNTER:
      s_elternIdx = s_idx;
      s_menu = (uint8_t)e.arg;
      s_idx = 0;
      break;
    case MT_PARAM:
      if (s_edit) editEnde(false);                       // Wert uebernehmen
      else {
        s_edit = true;
        s_altWert = *paramDef(e.arg).ptr;
        if (istWinkelParam(e.arg)) werkzeuge.vorschau(winkelWerkzeug(e.arg), s_altWert);
      }
      break;
    case MT_TOGGLE: {
      int idx = e.arg;
      paramSetze(idx, *paramDef(idx).ptr > 0.5f ? 0.0f : 1.0f);
      maschineParameterGeaendert(idx);
      break;
    }
    case MT_WERKZEUG:
      if (werkzeuge.istUnten(e.arg)) werkzeuge.heben(e.arg);
      else if (e.arg == W_NIEDER && P.hd_enabled < 0.5f) maschineMeldung("Niederh. abgeschaltet");
      else werkzeuge.senken(e.arg);
      break;
    case MT_ZAEHLER:                                     // nur Anzeige
      break;
    case MT_AKTION:
      if (e.bestaetigen && !s_bestaetigen) { s_bestaetigen = true; s_tBestaetigen = millis(); }
      else { s_bestaetigen = false; aktionAusfuehren(e.arg); }
      break;
  }
}

static void menueBedienen() {
  int32_t r = encoderRastungen();
  bool taste = inEncTaster.flanke();

  if (!maschineMenueErlaubt()) {           // waehrend Fahrt gesperrt
    if (s_offen) anzeigeMenueAbbrechen();
    return;
  }
  uint32_t jetzt = millis();
  if (r == 0 && !taste) {
    if (s_bestaetigen && (jetzt - s_tBestaetigen) > 5000) s_bestaetigen = false;
    if (s_offen && !s_edit && (jetzt - s_tAktiv) > MENUE_TIMEOUT_MS) anzeigeMenueAbbrechen();
    return;
  }
  s_tAktiv = jetzt;
  if (!s_offen) {                          // erste Bedienung oeffnet nur das Menue
    s_offen = true; s_menu = M_ROOT; s_idx = 0; s_edit = false; s_bestaetigen = false;
    return;
  }
  if (r != 0) {
    s_bestaetigen = false;
    if (s_edit) wertAendern(aktuellerEintrag().arg, r);
    else {
      int n = MENUS[s_menu].n;
      s_idx = (uint8_t)(((int)s_idx + r % n + n) % n);
    }
  }
  if (taste) tasteBetaetigt();
}

// ---- Zeichnen ----------------------------------------------------------------
static void zeile4Text(char* buf, size_t n) {
  if (s_bestaetigen) { snprintf(buf, n, "Sicher? Taste=Ja"); return; }
  const MenuEintrag& e = aktuellerEintrag();
  char w[16];
  switch (e.typ) {
    case MT_PARAM:
    case MT_TOGGLE:
      paramFormat(e.arg, w, sizeof(w));
      snprintf(buf, n, "%s: %s", e.text, w);
      break;
    case MT_WERKZEUG:
      snprintf(buf, n, "%s [%s]", e.text, werkzeuge.zustandText(e.arg));
      break;
    case MT_ZAEHLER:
      snprintf(buf, n, "Zaehler: %lu Laeufe", (unsigned long)zaehlerLaeufe());
      break;
    case MT_UNTER:
      snprintf(buf, n, "%s >", e.text);
      break;
    default:
      snprintf(buf, n, "%s", e.text);
  }
}

static void zeichne() {
  char buf[40];
  u8g2.clearBuffer();
  u8g2.setFont(u8g2_font_6x12_tr);

  // Zeile 1: Zustand (Stern = ungespeicherte Parameteraenderung)
  snprintf(buf, sizeof(buf), "%s%s", maschineZustandText(), paramGeaendert ? "*" : "");
  u8g2.drawStr(0, 11, buf);

  // Zeile 2: Position und Geschwindigkeit
  if (maschineReferenziert()) snprintf(buf, sizeof(buf), "X:%7.1f v:%5.1f", maschineX(), maschineGeschwindigkeit());
  else                        snprintf(buf, sizeof(buf), "X:   --- v:%5.1f", maschineGeschwindigkeit());
  u8g2.drawStr(0, 27, buf);

  // Zeile 3: Werkzeuge + Temperatur (kleinere Schrift, damit alles passt)
  u8g2.setFont(u8g2_font_5x8_tr);
  snprintf(buf, sizeof(buf), "F:%s L:%s N:%s T:%s",
           werkzeuge.zustandText(W_FLUSS),
           werkzeuge.zustandText(W_LOETEN),
           werkzeuge.zustandText(W_NIEDER),
           maschineTempOk() ? "OK" : "--");
  u8g2.drawStr(0, 43, buf);

  // Zeile 4: Meldung > Menue > Hinweis
  u8g2.setFont(u8g2_font_6x12_tr);
  bool meldung = s_meldung[0] && (millis() - s_tMeldung) < MELDUNG_MS;
  if (meldung) {
    u8g2.drawStr(0, 60, s_meldung);
  } else if (s_offen) {
    zeile4Text(buf, sizeof(buf));
    if (s_edit) {                       // Editieren: Rahmen
      u8g2.drawStr(2, 60, buf);
      u8g2.drawFrame(0, 48, 128, 16);
    } else {                            // Auswahl: invertierter Balken
      u8g2.drawBox(0, 48, 128, 16);
      u8g2.setDrawColor(0);
      u8g2.drawStr(2, 60, buf);
      u8g2.setDrawColor(1);
    }
  } else {
    u8g2.drawStr(0, 60, maschineHinweis());
  }
}

void anzeigeBegin() {
  Wire.begin(PIN_SDA, PIN_SCL);
  Wire.setClock(400000);
  // Pruefen, ob ein Display antwortet (ohne Display laeuft die Steuerung trotzdem)
  Wire.beginTransmission(0x3C);
  s_anzeigeDa = (Wire.endTransmission() == 0);
  if (!s_anzeigeDa) {
    Serial.println("[WARNUNG] Kein OLED-Display auf I2C 0x3C gefunden - laeuft ohne Anzeige.");
    return;
  }
  u8g2.begin();
  u8g2.setBusClock(400000);
  u8g2.setContrast(180);
}

void anzeigeUpdate() {
  menueBedienen();                          // auch ohne Display bedienbar
  if (!s_anzeigeDa) return;
  if (s_zeile < 8) {                        // naechste Kachelzeile senden (ca. 3 ms)
    u8g2.updateDisplayArea(0, s_zeile, 16, 1);
    s_zeile++;
    return;
  }
  uint32_t jetzt = millis();
  if (jetzt - s_tZeichnen >= DISPLAY_INTERVALL_MS) {
    s_tZeichnen = jetzt;
    zeichne();
    s_zeile = 0;
  }
}
