// ============================================================================
//  NLM-10 Nachloetmaschine - Steuerungsfirmware (Prototyp)
//  Ziel: ESP32-DevKitC (WROOM-32E), Arduino-Framework
//
//  WICHTIG: Diese Firmware ist KEINE Sicherheitsfunktion. Der NOT-AUS ist
//  hartverdrahtet und trennt die Motorversorgung unabhaengig von diesem Programm.
//
//  Dateien:
//    config.h          Pins, feste Konstanten, Standardwerte
//    params.h/.cpp     Parameterliste, NVS-Speicherung
//    eingaenge.h/.cpp  entprellte Taster/Endschalter/Meldekontakte
//    encoder.h/.cpp    Drehgeber (Interrupt)
//    werkzeuge.h/.cpp  3 Servos (Fluss, Loeten, Niederhalter), Winkel oben/unten/Park, Absenkrampe
//    zaehler.h/.cpp   persistente Zaehler (Laeufe, Loetkontakt-Weg)
//    anzeige.h/.cpp    OLED + Encoder-Menue
//    maschine.h        Schnittstelle Ablauf <-> Anzeige
//    NLM10_Steuerung.ino (diese Datei): Zustandsautomat, Fahrbefehle, serielle Befehle
//
//  Koordinaten: x in mm, x = 0 am Referenzschalter, Bearbeitungsrichtung +x.
//  Kontaktpunkt eines Werkzeugs = x + Offset (off_flux / off_solder / off_hd).
//  Das Niederhaltermodul ist optional (hd_enabled, Standard 0 = nicht verbaut).
// ============================================================================
#include <Arduino.h>
#include <FastAccelStepper.h>
#include "config.h"
#include "params.h"
#include "eingaenge.h"
#include "encoder.h"
#include "werkzeuge.h"
#include "zaehler.h"
#include "anzeige.h"
#include "maschine.h"

// ---------------------------------------------------------------------------
//  Globale Zustandsvariablen
// ---------------------------------------------------------------------------
static FastAccelStepperEngine engine;
static FastAccelStepper* stepper = nullptr;

static Zustand  zustand = Z_BOOT;
static uint8_t  sub = 0;                 // Teilschritt innerhalb eines Zustands
static uint32_t tZustand = 0;            // Zeitpunkt des letzten Zustandswechsels / Teilschritts
static bool     referenziert = false;    // Position x gueltig?
static bool     motorAn = false;
static int8_t   fahrtRichtung = 0;       // Richtung der laufenden Fahrt (-1/0/+1), fuer Endschalter-Pruefung
static uint32_t tFahrtStart = 0;
static const char* fehlerText = "";
static bool     reinigungErzwingen = false;
static uint8_t  homingVersuche = 0;

// Lauf (ein Prozessdurchgang)
static uint32_t laufNr = 0;
static bool     laufAktiv = false;       // Log-Zeile steht noch aus
static bool     prozessLief = false;
static uint32_t prozessStartMs = 0;
static float    laufV = 0, laufLaenge = 0;
static float    xBereit = 0, xEnde = 0;
static uint8_t  werkzeugPhase[W_ANZAHL]; // 0 = wartet, 1 = unten, 2 = fertig
static bool     tempWarnung = false;
static bool     tempVerloren = false;    // TEMP_OK ist gerade weg
static uint32_t tTempVerloren = 0;       // seit wann
static float    laufKontaktMm = 0;       // Weg mit abgesenktem Loetbalken in diesem Lauf
static float    kontaktLetztX = 0;
static uint8_t  reinigungIdx = 0;

// Tippbetrieb / manuelle Fahrten
static int8_t   jogRichtung = 0;
static float    jogV = 0;
static bool     jogSperre = false;       // nach STOP/Fehler: Tasten erst loslassen
static bool     manuellOffen = false;    // Fahrt angefordert, wartet auf "Werkzeuge oben"
static bool     manuellLaeuft = false;
static int32_t  manuellZiel = 0;
static float    manuellV = 0;
static float    letzteSpm = 0;
static float    letzteInv = 0;

static const float* const OFFSET[W_ANZAHL] = { &P.off_flux, &P.off_solder, &P.off_hd };

// ---------------------------------------------------------------------------
//  Hilfsfunktionen
// ---------------------------------------------------------------------------
static float posMm() { return stepper->getCurrentPosition() / P.steps_per_mm; }

Zustand maschineZustand() { return zustand; }
bool    maschineReferenziert() { return referenziert; }
float   maschineX() { return posMm(); }
bool    maschineTempOk() { return inTempOk.aktiv(); }

float maschineGeschwindigkeit() {
  return fabsf(stepper->getCurrentSpeedInMilliHz(false)) / (P.steps_per_mm * 1000.0f);
}

void maschineMeldung(const char* text) {
  Serial.printf("[MELDUNG] %s\n", text);
  anzeigeMeldung(text);
}

static const char* zustandName(Zustand z) {
  switch (z) {
    case Z_BOOT:       return "BOOT";
    case Z_NOTAUS:     return "NOTAUS";
    case Z_NEED_HOME:  return "NEED_HOME";
    case Z_HOMING:     return "HOMING";
    case Z_ZUM_PARK:   return "ZUM_PARK";
    case Z_PARKED:     return "PARKED";
    case Z_REINIGUNG:  return "REINIGUNG";
    case Z_START_VORB: return "START_VORB";
    case Z_PROZESS:    return "PROZESS";
    case Z_RUECKFAHRT: return "RUECKFAHRT";
    case Z_STOPPED:    return "STOPPED";
    case Z_FEHLER:     return "FEHLER";
  }
  return "?";
}

static void setzeZustand(Zustand z, uint8_t s = 0) {
  if (z != zustand) Serial.printf("[ZUSTAND] %s -> %s\n", zustandName(zustand), zustandName(z));
  zustand = z;
  sub = s;
  tZustand = millis();
}

const char* maschineZustandText() {
  static char buf[32];
  switch (zustand) {
    case Z_BOOT:       return inNotaus.aktiv() ? "Warte: NOT-AUS frei" : "Start ...";
    case Z_NOTAUS:     return "NOT-AUS aktiv";
    case Z_NEED_HOME:  return "Nicht referenziert";
    case Z_HOMING:     return "Referenzfahrt";
    case Z_ZUM_PARK:   return "Fahre zu Park";
    case Z_PARKED:     return "Bereit (Park)";
    case Z_REINIGUNG:  return "Reinigung";
    case Z_START_VORB: return "Fahre zu Startpos.";
    case Z_PROZESS:    return "PROZESS laeuft";
    case Z_RUECKFAHRT: return "Rueckfahrt Park";
    case Z_STOPPED:    return "GESTOPPT";
    case Z_FEHLER:     snprintf(buf, sizeof(buf), "FEHLER %s", fehlerText); return buf;
  }
  return "?";
}

const char* maschineHinweis() {
  bool ruhe = (zustand == Z_NEED_HOME || zustand == Z_PARKED || zustand == Z_STOPPED || zustand == Z_FEHLER);
  if (ruhe && inStop.aktiv()) return "STOP-Taster aktiv!";
  switch (zustand) {
    case Z_BOOT:      return "NOT-AUS entriegeln";
    case Z_NOTAUS:    return "NOT-AUS loesen";
    case Z_NEED_HOME: return "START = Referenzfahrt";
    case Z_PARKED:    return "START=Prozess Dreh=Menue";
    case Z_STOPPED:   return "START = zum Park";
    case Z_FEHLER:    return "START = quittieren";
    default:          return "STOP = Abbruch";
  }
}

// Fahrt laeuft nicht mehr (nach Mindestzeit, weil die Rampe erst nach einigen ms anlaeuft)
static bool fahrtFertig() {
  return (uint32_t)(millis() - tFahrtStart) > MOTOR_LAUF_MIN_MS && !stepper->isRunning();
}

static void motorEnable(bool an) {
  if (an == motorAn) return;
  if (an) { stepper->enableOutputs(); delay(2); }   // Treiber braucht kurz bis zur Bereitschaft
  else    { stepper->disableOutputs(); }
  motorAn = an;
}

// Fahrt zu absoluter Schrittposition (ohne Softlimit-Pruefung, z.B. Referenzfahrt)
static void fahreNachSteps(int32_t ziel, float v, float a) {
  motorEnable(true);
  int32_t aktuell = stepper->getCurrentPosition();
  fahrtRichtung = (ziel > aktuell) ? 1 : (ziel < aktuell) ? -1 : 0;
  stepper->setSpeedInMilliHz((uint32_t)(v * P.steps_per_mm * 1000.0f));
  stepper->setAcceleration((int32_t)(a * P.steps_per_mm));
  stepper->moveTo(ziel);
  tFahrtStart = millis();
}

// Fahrt zu x in mm. Softlimits 0..x_max werden erzwungen, sobald referenziert.
static void fahreNach(float x, float v, float a) {
  if (referenziert) x = constrain(x, SOFT_MIN_MM, P.x_max);
  fahreNachSteps(lroundf(x * P.steps_per_mm), v, a);
}

// Bremsen mit eigener Rampe (mm/s^2), danach Stillstand
static void bremsen(float a) {
  stepper->setAcceleration((int32_t)(a * P.steps_per_mm));
  stepper->applySpeedAcceleration();
  stepper->stopMove();
}

// ---------------------------------------------------------------------------
//  Lauf-Protokoll (CSV auf Serial)
// ---------------------------------------------------------------------------
static void logLaufEnde(const char* grund, bool fertig = false) {
  if (!laufAktiv) return;
  laufAktiv = false;
  zaehlerLaufEnde(fertig, laufKontaktMm);   // Speichern erst im Motorstillstand (zaehlerTick)
  laufKontaktMm = 0;
  float ende = millis() / 1000.0f;
  float start = prozessLief ? prozessStartMs / 1000.0f : ende;
  Serial.printf("CSV;%lu;%.1f;%.0f;%.1f;%.1f;%.1f;%s\n", (unsigned long)laufNr, laufV, laufLaenge,
                start, ende, ende - start, grund);
}

// ---------------------------------------------------------------------------
//  Stopp-, Notaus- und Fehlerbehandlung
// ---------------------------------------------------------------------------
static void bewegungVerwerfen() {
  jogRichtung = 0;
  jogSperre = true;           // Tippen erst nach Loslassen der Tasten wieder moeglich
  manuellOffen = false;
  manuellLaeuft = false;
  reinigungErzwingen = false;
}

// NOT-AUS (ESTOP_OK weg): Werkzeuge hoch, Motor hart stoppen, danach neu referenzieren.
// Nur bei NOT-AUS behalten die Servos ihre Versorgung (Entwurfsentscheidung), sie koennen also noch heben.
// Bei Netzausfall sind auch die Servos stromlos: die Werkzeuge fallen auf das Produkt, die Firmware
// kann dann nichts mehr tun (Hebel/Mechanik muss das ertragen).
static void notaus() {
  werkzeuge.alleHeben();
  stepper->forceStop();
  fahrtRichtung = 0;
  motorEnable(false);
  referenziert = false;
  bewegungVerwerfen();
  logLaufEnde("NOTAUS");
  setzeZustand(Z_NOTAUS);
}

// Endschalter unerwartet: Werkzeuge hoch, Motor hart stoppen, Fehlerzustand
static void fehler(const char* text) {
  werkzeuge.alleHeben();
  stepper->forceStop();
  fahrtRichtung = 0;
  referenziert = false;
  bewegungVerwerfen();
  fehlerText = text;
  logLaufEnde(text);
  anzeigeMenueAbbrechen();
  setzeZustand(Z_FEHLER);
  Serial.printf("[FEHLER] %s\n", text);
}

static bool sequenzZustand() {
  return zustand == Z_HOMING || zustand == Z_ZUM_PARK || zustand == Z_REINIGUNG ||
         zustand == Z_START_VORB || zustand == Z_PROZESS || zustand == Z_RUECKFAHRT;
}

// STOP-Taster / "stop": ERST alle Werkzeuge heben, DANN den Motor schnell bremsen.
static void stoppEreignis(const char* grund) {
  if (zustand == Z_BOOT || zustand == Z_NOTAUS || zustand == Z_STOPPED) return;
  bool fahrt = stepper->isRunning();
  if (!sequenzZustand() && !fahrt) return;          // nichts in Bewegung -> nichts zu tun
  werkzeuge.alleHeben();                            // 1. Heissen Balken sofort weg von der Zelle
  bremsen(ACCEL_STOP_MM_S2);                        // 2. Motor schnell abbremsen
  bewegungVerwerfen();
  anzeigeMenueAbbrechen();
  logLaufEnde(grund);
  if (zustand == Z_NEED_HOME || zustand == Z_FEHLER) {
    // Position unbekannt bzw. Fehler steht an: Zustand beibehalten, nur anhalten
    Serial.println("[STOP] Fahrt angehalten");
  } else {
    setzeZustand(Z_STOPPED);
  }
}

// ---------------------------------------------------------------------------
//  Park / Reinigung
// ---------------------------------------------------------------------------
static void parkAbschluss() {
  setzeZustand(Z_PARKED);
  reinigungErzwingen = false;
  if (P.park_tools_down > 0.5f) werkzeuge.alleParken();   // Dochte in Kappe, Balken schwebt ueber Messingwolle
  else werkzeuge.alleHeben();
}

static void parkAnkunft() {
  if ((P.clean_enabled > 0.5f || reinigungErzwingen) && P.clean_cycles > 0.5f) {
    reinigungIdx = 0;
    setzeZustand(Z_REINIGUNG, 0);
  } else {
    parkAbschluss();
  }
}

static void beginZumPark() {
  if (inStop.aktiv()) { maschineMeldung("STOP-Taster aktiv"); return; }
  anzeigeMenueAbbrechen();
  setzeZustand(Z_ZUM_PARK, 0);
}

void maschineReinigenJetzt() {
  if ((zustand != Z_PARKED && zustand != Z_STOPPED) || !referenziert || stepper->isRunning()) {
    maschineMeldung("Jetzt nicht moeglich");
    return;
  }
  if (P.clean_cycles < 0.5f) { maschineMeldung("Zyklen = 0"); return; }
  reinigungErzwingen = true;
  beginZumPark();
}

// ---------------------------------------------------------------------------
//  Referenzfahrt
// ---------------------------------------------------------------------------
static void beginHoming() {
  if (inStop.aktiv()) { maschineMeldung("STOP-Taster aktiv"); return; }
  if (stepper->isRunning()) { maschineMeldung("Warte auf Stillstand"); return; }
  anzeigeMenueAbbrechen();
  referenziert = false;
  reinigungErzwingen = false;
  homingVersuche = 0;
  motorEnable(true);
  setzeZustand(Z_HOMING, 0);
}

static void homingTick() {
  float aRapid = P.accel_rapid;
  switch (sub) {
    case 0:   // Werkzeuge hoch, dann Anfahrt
      werkzeuge.alleHeben();
      if (!werkzeuge.alleObenBereit()) break;
      sub = inEndHome.aktiv() ? 3 : 1;       // steht schon auf dem Schalter -> erst freifahren
      break;
    case 1:   // schnell Richtung Home (maximal x_max + 50 mm)
      fahreNachSteps(stepper->getCurrentPosition() - lroundf((P.x_max + HOME_EXTRA_MM) * P.steps_per_mm),
                     P.v_home, aRapid);
      sub = 2;
      break;
    case 2:
      if (inEndHome.aktiv()) { bremsen(aRapid); sub = 21; }
      else if (fahrtFertig()) fehler("Home-Schalter fehlt");
      break;
    case 21:  // Auslaufen abwarten
      if (!stepper->isRunning()) { homingVersuche = 0; sub = 3; }
      break;
    case 3:   // 5 mm freifahren
      fahreNachSteps(stepper->getCurrentPosition() + lroundf(HOME_BACKOFF_MM * P.steps_per_mm), P.v_home, aRapid);
      sub = 4;
      break;
    case 4:
      if (fahrtFertig()) {
        if (!inEndHome.aktiv()) sub = 5;
        else if (++homingVersuche >= 4) fehler("Home-Schalter klemmt");
        else sub = 3;                         // Schalter noch aktiv -> weitere 5 mm
      }
      break;
    case 5:   // langsame Zweitanfahrt
      fahreNachSteps(stepper->getCurrentPosition() - lroundf(HOME_FINE_MAX_MM * P.steps_per_mm),
                     HOME_FINE_MM_S, aRapid);
      sub = 6;
      break;
    case 6:
      if (inEndHome.aktiv()) {
        stepper->forceStopAndNewPosition(0);  // Schaltpunkt = x 0
        fahrtRichtung = 0;
        tZustand = millis();
        sub = 7;
      } else if (fahrtFertig()) fehler("Home-Schalter (fein)");
      break;
    case 7:   // Stillstand abwarten, Position sicher auf 0 setzen
      if ((uint32_t)(millis() - tZustand) > 60 && !stepper->isRunning()) {
        stepper->setCurrentPosition(0);
        referenziert = true;
        Serial.println("[INFO] Referenzfahrt fertig, x = 0");
        setzeZustand(Z_ZUM_PARK, 1);          // Werkzeuge sind schon oben
      }
      break;
  }
}

// ---------------------------------------------------------------------------
//  Prozess
// ---------------------------------------------------------------------------
static void prozessAnfordern() {
  if (inStop.aktiv()) { maschineMeldung("STOP-Taster aktiv"); return; }
  if (stepper->isRunning()) { maschineMeldung("Warte auf Stillstand"); return; }
  if (!referenziert) { maschineMeldung("Nicht referenziert"); return; }
  if (P.temp_ok_required > 0.5f && !inTempOk.aktiv()) { maschineMeldung("Temp nicht OK"); return; }
  float bereit = P.x_string_start - P.off_flux - READY_VORLAUF_MM;
  // Prozessende: Kontaktpunkt 10 mm hinter dem Stringende (Niederhalter wenn aktiv, sonst Loetbalken)
  float offEnde = (P.hd_enabled > 0.5f) ? P.off_hd : P.off_solder;
  float ende   = P.x_string_start + P.string_length + PROCESS_UEBERLAUF_MM - offEnde;
  if (bereit < SOFT_MIN_MM || ende > P.x_max) { maschineMeldung("Bereich ungueltig"); return; }
  xBereit = bereit;
  xEnde = ende;
  anzeigeMenueAbbrechen();
  laufNr++;
  laufAktiv = true;
  prozessLief = false;
  laufV = P.v_process;
  laufLaenge = P.string_length;
  Serial.printf("[LAUF] Nr. %lu: x_bereit %.1f, x_ende %.1f, v %.1f mm/s\n", (unsigned long)laufNr, xBereit, xEnde, laufV);
  setzeZustand(Z_START_VORB, 0);
}

static void prozessBeginnen() {
  for (uint8_t i = 0; i < W_ANZAHL; i++) werkzeugPhase[i] = 0;
  tempWarnung = false;
  tempVerloren = false;
  laufKontaktMm = 0;
  kontaktLetztX = posMm();
  prozessLief = true;
  prozessStartMs = millis();
  fahreNach(xEnde, P.v_process, P.accel_process);
  setzeZustand(Z_PROZESS);
}

// Jedes Werkzeug unabhaengig: Absenken kurz VOR dem Stringanfang (um v * t_servo vorgezogen),
// Anheben kurz VOR dem Stringende.
// Rueckgabe true: Prozess wurde abgebrochen (TEMP_OK zu lange weg)
static bool prozessTick() {
  float x = posMm();
  // Kontaktweg des Loetbalkens aufsummieren (Zaehler)
  float dx = fabsf(x - kontaktLetztX);
  kontaktLetztX = x;
  if (werkzeuge.istKontakt(W_LOETEN)) laufKontaktMm += dx;
  float vorhalt = P.v_process * P.t_servo_ms / 1000.0f;
  float anfang = P.x_string_start;
  float ende = P.x_string_start + P.string_length;
  for (uint8_t i = 0; i < W_ANZAHL; i++) {
    if (i == W_NIEDER && P.hd_enabled < 0.5f) { werkzeugPhase[i] = 2; continue; }   // Niederhalter nicht verbaut
    float kontakt = x + *OFFSET[i];
    if (werkzeugPhase[i] == 0) {
      if (kontakt >= ende - P.margin_out) werkzeugPhase[i] = 2;                 // nie mehr absenken
      else if (kontakt >= anfang + P.margin_in - vorhalt) { werkzeuge.senken(i); werkzeugPhase[i] = 1; }
    }
    if (werkzeugPhase[i] == 1 && kontakt >= ende - P.margin_out) {
      werkzeuge.heben(i);
      werkzeugPhase[i] = 2;
    }
  }
  if (P.temp_ok_required > 0.5f && !inTempOk.aktiv()) {
    if (!tempVerloren) { tempVerloren = true; tTempVerloren = millis(); }
    if (!tempWarnung) {
      tempWarnung = true;
      maschineMeldung("WARNUNG Temp nicht OK");
    }
    if (P.temp_lost_abort_ms > 0.5f && (uint32_t)(millis() - tTempVerloren) > (uint32_t)P.temp_lost_abort_ms) {
      stoppEreignis("TEMP_VERLOREN");           // wie STOP: erst alle Werkzeuge heben, dann bremsen
      maschineMeldung("Abbruch: Temp verloren");
      return true;
    }
  } else {
    tempVerloren = false;                       // TEMP_OK wieder da: Zeit neu starten
  }
  return false;
}

// ---------------------------------------------------------------------------
//  Zustandsautomat
// ---------------------------------------------------------------------------
static void reinigungTick() {
  float strokes = P.clean_cycles;
  switch (sub) {
    case 0:   // nur Loetbalken auf Winkel "unten" (Fluss/Niederhalter oben), Rampe abwarten;
              // am Ende (parkAbschluss) geht der Balken wieder auf seinen Parkwinkel
      werkzeuge.heben(W_FLUSS);
      werkzeuge.heben(W_NIEDER);
      werkzeuge.senken(W_LOETEN);
      if (!werkzeuge.beschaeftigt()) { reinigungIdx = 0; sub = 1; }
      break;
    case 1: { // naechster Hub: +Hub, -Hub, +Hub, ... zuletzt zurueck auf Park
      float ziel = P.x_park;
      if (reinigungIdx < 2 * (int)strokes) ziel += (reinigungIdx % 2 == 0) ? P.clean_stroke : -P.clean_stroke;
      fahreNach(ziel, CLEAN_SPEED_MM_S, P.accel_rapid);
      sub = 2;
      break;
    }
    case 2:
      if (fahrtFertig()) {
        reinigungIdx++;
        if (reinigungIdx > 2 * (int)strokes) parkAbschluss();
        else sub = 1;
      }
      break;
  }
}

static void zustandsautomat() {
  switch (zustand) {
    case Z_BOOT:
      if ((uint32_t)(millis() - tZustand) > 1000 && !inNotaus.aktiv()) {
        referenziert = false;
        setzeZustand(Z_NEED_HOME);
      }
      break;

    case Z_NOTAUS:
      if (!inNotaus.aktiv()) {                    // NOT-AUS entriegelt: neu referenzieren
        Serial.println("[INFO] NOT-AUS frei - Referenzfahrt noetig");
        setzeZustand(Z_NEED_HOME);
      }
      break;

    case Z_HOMING:
      homingTick();
      break;

    case Z_ZUM_PARK:
      if (sub == 0) {
        werkzeuge.alleHeben();
        if (werkzeuge.alleObenBereit()) sub = 1;
      }
      if (sub == 1) {
        fahreNach(P.x_park, P.v_rapid, P.accel_rapid);
        sub = 2;
      } else if (sub == 2 && fahrtFertig()) {
        parkAnkunft();
      }
      break;

    case Z_REINIGUNG:
      reinigungTick();
      break;

    case Z_START_VORB:
      if (sub == 0) {
        werkzeuge.alleHeben();
        if (werkzeuge.alleObenBereit()) sub = 1;
      }
      if (sub == 1) {
        fahreNach(xBereit, P.v_rapid, P.accel_rapid);
        sub = 2;
      } else if (sub == 2 && fahrtFertig()) {
        prozessBeginnen();
      }
      break;

    case Z_PROZESS:
      if (prozessTick()) break;                   // abgebrochen -> Zustand ist jetzt STOPPED
      if (fahrtFertig()) {                        // Kontaktpunkt (Loeten bzw. Niederh.) 10 mm hinter dem Stringende
        werkzeuge.alleHeben();
        logLaufEnde("keiner", true);
        setzeZustand(Z_RUECKFAHRT, 0);
      }
      break;

    case Z_RUECKFAHRT:
      if (sub == 0) {
        werkzeuge.alleHeben();
        if (werkzeuge.alleObenBereit()) sub = 1;
      }
      if (sub == 1) {
        fahreNach(P.x_park, P.v_rapid, P.accel_rapid);
        sub = 2;
      } else if (sub == 2 && fahrtFertig()) {
        parkAnkunft();
      }
      break;

    default: break;   // NEED_HOME, PARKED, STOPPED, FEHLER: warten auf Bedienung
  }
}

// ---------------------------------------------------------------------------
//  Sicherheitspruefungen (jeder loop-Durchlauf)
// ---------------------------------------------------------------------------
static void sicherheit() {
  if (zustand == Z_BOOT) return;
  if (inNotaus.aktiv()) {
    if (zustand != Z_NOTAUS) notaus();
    return;
  }
  if (zustand == Z_NOTAUS) return;

  // Endschalter nur beachten, wenn der Schlitten sich auf den Schalter zu bewegt
  if (stepper->isRunning() && fahrtRichtung != 0) {
    if (fahrtRichtung > 0 && inEndEnde.aktiv()) { fehler("Endschalter"); return; }
    if (fahrtRichtung < 0 && inEndHome.aktiv() && zustand != Z_HOMING) { fehler("Home-Schalter"); return; }
  }
  // Softlimit oben als zusaetzliche Absicherung (nur wenn Position gueltig)
  if (referenziert && stepper->isRunning() && fahrtRichtung > 0 && posMm() > P.x_max + 1.0f) {
    fehler("Softlimit x_max");
  }
}

// ---------------------------------------------------------------------------
//  Tippbetrieb und manuelle Fahrten
// ---------------------------------------------------------------------------
static bool manuellZustand() {
  return zustand == Z_NEED_HOME || zustand == Z_PARKED || zustand == Z_STOPPED || zustand == Z_FEHLER;
}

bool maschineMenueErlaubt() {
  bool ruhe = manuellZustand() || zustand == Z_NOTAUS;
  return ruhe && !stepper->isRunning() && jogRichtung == 0 && !manuellOffen && !manuellLaeuft;
}

static void jogTick() {
  bool minus = inJogMinus.aktiv(), plus = inJogPlus.aktiv();
  if (!minus && !plus) jogSperre = false;
  int8_t wunsch = (minus && !plus) ? -1 : (plus && !minus) ? 1 : 0;
  bool erlaubt = manuellZustand() && !inStop.aktiv() && !jogSperre && !manuellOffen && !manuellLaeuft;

  if (wunsch == 0 || !erlaubt) {
    if (jogRichtung != 0) {                       // Taste losgelassen -> sanft bremsen
      jogRichtung = 0;
      bremsen(P.accel_process);
    }
    return;
  }
  anzeigeMenueAbbrechen();
  if (!werkzeuge.alleObenBereit()) {              // vor jeder Fahrt Werkzeuge heben
    werkzeuge.alleHeben();
    return;
  }
  float v = P.v_jog * (inEncTaster.aktiv() ? 3.0f : 1.0f);   // Encodertaste gehalten = 3-fache Geschwindigkeit
  v = min(v, 100.0f);
  if (wunsch != jogRichtung) {
    jogRichtung = wunsch;
    jogV = v;
    if (referenziert) {                            // Softlimits: Ziel ist die jeweilige Grenze
      fahreNach(wunsch > 0 ? P.x_max : SOFT_MIN_MM, v, P.accel_process);
    } else {                                       // ohne Referenz: frei laufen bis Taste los
      motorEnable(true);
      stepper->setSpeedInMilliHz((uint32_t)(v * P.steps_per_mm * 1000.0f));
      stepper->setAcceleration((int32_t)(P.accel_process * P.steps_per_mm));
      fahrtRichtung = wunsch;
      tFahrtStart = millis();
      if (wunsch > 0) stepper->runForward(); else stepper->runBackward();
    }
  } else if (fabsf(v - jogV) > 0.01f) {            // Geschwindigkeit waehrend der Fahrt aendern
    jogV = v;
    stepper->setSpeedInMilliHz((uint32_t)(v * P.steps_per_mm * 1000.0f));
    stepper->applySpeedAcceleration();
  }
}

// seriell angeforderte Fahrt (jog <mm>, goto <x>): erst Werkzeuge heben, dann fahren
static void manuellTick() {
  if (manuellOffen) {
    if (!manuellZustand() || inStop.aktiv()) { manuellOffen = false; return; }
    if (!werkzeuge.alleObenBereit()) { werkzeuge.alleHeben(); return; }
    fahreNachSteps(manuellZiel, manuellV, P.accel_process);
    manuellOffen = false;
    manuellLaeuft = true;
  } else if (manuellLaeuft && fahrtFertig()) {
    manuellLaeuft = false;
  }
}

static void manuelleFahrt(float zielMm, float v) {
  if (!manuellZustand() || stepper->isRunning() || manuellOffen || manuellLaeuft || jogRichtung != 0) {
    maschineMeldung("Fahrt jetzt nicht moeglich"); return;
  }
  if (inStop.aktiv()) { maschineMeldung("STOP-Taster aktiv"); return; }
  if (referenziert) zielMm = constrain(zielMm, SOFT_MIN_MM, P.x_max);
  anzeigeMenueAbbrechen();
  manuellZiel = lroundf(zielMm * P.steps_per_mm);
  manuellV = v;
  manuellOffen = true;
  Serial.printf("[INFO] Fahre nach x = %.2f mm\n", zielMm);
}

// ---------------------------------------------------------------------------
//  Bedienaktionen (Taster, Menue, seriell)
// ---------------------------------------------------------------------------
static void startTaste() {
  if (inStop.aktiv()) { maschineMeldung("STOP-Taster aktiv"); return; }
  if (stepper->isRunning() && !sequenzZustand()) { maschineMeldung("Warte auf Stillstand"); return; }
  switch (zustand) {
    case Z_NEED_HOME: beginHoming(); break;
    case Z_PARKED:    prozessAnfordern(); break;
    case Z_STOPPED:
      if (referenziert) beginZumPark(); else beginHoming();
      break;
    case Z_FEHLER:
      Serial.println("[INFO] Fehler quittiert - Referenzfahrt noetig");
      setzeZustand(Z_NEED_HOME);
      break;
    default: break;
  }
}

// Position ungueltig machen (z.B. nach Aenderung von steps_per_mm oder Motor frei)
static void positionUngueltig() {
  referenziert = false;
  if (zustand == Z_PARKED || zustand == Z_STOPPED) setzeZustand(Z_NEED_HOME);
}

void maschineMotorFrei() {
  if (!maschineMenueErlaubt()) { maschineMeldung("Jetzt nicht moeglich"); return; }
  werkzeuge.alleHeben();            // sonst schleifen die Werkzeuge beim Verschieben von Hand
  motorEnable(false);
  referenziert = false;
  if (zustand != Z_NOTAUS) setzeZustand(Z_NEED_HOME);
  maschineMeldung("Motor frei: Ref. noetig");
}

void maschineTeachStringAnfang() {
  if (!referenziert) { maschineMeldung("Erst referenzieren"); return; }
  float neu = posMm() + P.off_solder;     // Loetbalken-Kontaktlinie steht auf der ersten Zellkante
  char b[24];
  if (paramSetze(P_x_string_start, neu)) {
    snprintf(b, sizeof(b), "Strstart=%.1f", P.x_string_start);
    maschineMeldung(b);
  } else maschineMeldung("Wert ausser Bereich");
}

void maschineTeachPark() {
  if (!referenziert) { maschineMeldung("Erst referenzieren"); return; }
  char b[24];
  if (paramSetze(P_x_park, posMm())) {
    snprintf(b, sizeof(b), "Park=%.1f", P.x_park);
    maschineMeldung(b);
  } else maschineMeldung("Wert ausser Bereich");
}

// Wird nach jeder Parameteraenderung aufgerufen (Menue, seriell, Werkseinstellung)
void maschineParameterGeaendert(int idx) {
  if (idx == P_dir_invert || idx == P_steps_per_mm) {
    stepper->setDirectionPin(PIN_DIR, !(P.dir_invert > 0.5f));
    if (P.steps_per_mm != letzteSpm || P.dir_invert != letzteInv) {
      letzteSpm = P.steps_per_mm;
      letzteInv = P.dir_invert;
      if (referenziert) {
        positionUngueltig();
        maschineMeldung("Neu referenzieren!");
      }
    }
  }
  if (idx == P_hd_enabled && P.hd_enabled < 0.5f) werkzeuge.heben(W_NIEDER);   // abgeschaltet -> oben
  if (idx >= P_ang_flux_up && idx <= P_ang_hd_park) {
    werkzeuge.neuSynchronisieren((uint8_t)((idx - P_ang_flux_up) / 3));
  }
}

// ---------------------------------------------------------------------------
//  Serielle Befehle
// ---------------------------------------------------------------------------
static void zeigeHilfe() {
  Serial.println(F(
    "Befehle:\n"
    "  help                      diese Hilfe\n"
    "  status                    Zustand, Position, Eingaenge\n"
    "  get                       alle Parameter anzeigen\n"
    "  set <name> <wert>         Parameter setzen (mit 'save' dauerhaft speichern)\n"
    "  save                      Parameter im NVS speichern\n"
    "  home                      Referenzfahrt\n"
    "  start                     wie START-Taste\n"
    "  stop                      wie STOP-Taste\n"
    "  park                      zur Parkposition fahren\n"
    "  jog <mm>                  relativ fahren (Vorzeichen = Richtung)\n"
    "  goto <x>                  absolut fahren (nur referenziert)\n"
    "  servo <flux|solder|hd> <up|down|park|winkel>\n"
    "  counters                  Zaehler anzeigen (Laeufe, Loetkontakt-Weg)\n"
    "  counters reset ja         Zaehler auf 0 (Bestaetigung 'ja' noetig, GROSS/klein egal)\n"
    "  motor off                 Treiber abschalten (Wagen frei, danach Referenz noetig)"));
}

static void zeigeStatus() {
  Serial.printf("[STATUS] Zustand=%s%s%s referenziert=%s x=%.2f mm v=%.2f mm/s Lauf=%lu\n",
                zustandName(zustand), zustand == Z_FEHLER ? " (" : "", zustand == Z_FEHLER ? fehlerText : "",
                referenziert ? "ja" : "nein", posMm(), maschineGeschwindigkeit(), (unsigned long)laufNr);
  Serial.printf("         Werkzeuge F:%s L:%s N:%s | NOTAUS:%s TEMP_OK:%s STOP:%s HOME:%s ENDE:%s Motor:%s\n",
                werkzeuge.zustandText(W_FLUSS), werkzeuge.zustandText(W_LOETEN),
                werkzeuge.zustandText(W_NIEDER),
                inNotaus.aktiv() ? "AKTIV" : "ok", inTempOk.aktiv() ? "ja" : "nein",
                inStop.aktiv() ? "AKTIV" : "ok", inEndHome.aktiv() ? "AKTIV" : "frei",
                inEndEnde.aktiv() ? "AKTIV" : "frei", motorAn ? "an" : "frei");
  Serial.printf("         Niederhalter %s\n", P.hd_enabled > 0.5f ? "aktiv" : "abgeschaltet (hd_enabled=0)");
  if (paramGeaendert) Serial.println("         (Parameter geaendert, nicht gespeichert)");
}

static void zeigeParameter() {
  char w[16];
  for (int i = 0; i < P_ANZAHL; i++) {
    paramFormat(i, w, sizeof(w));
    Serial.printf("  %-18s = %-8s ; %s\n", paramDef(i).name, w, paramDef(i).text);
  }
}

static void zeigeZaehler() {
  Serial.printf("[ZAEHLER] Laeufe gesamt: %lu, Loetkontakt-Weg: %.2f m (Heizstunden: nicht verfuegbar)\n",
                (unsigned long)zaehlerLaeufe(), zaehlerKontaktM());
}

static bool zahl(const char* s, float* out) {
  if (!s) return false;
  char tmp[24];
  strncpy(tmp, s, sizeof(tmp) - 1); tmp[sizeof(tmp) - 1] = 0;
  for (char* c = tmp; *c; c++) if (*c == ',') *c = '.';   // Dezimalkomma erlauben
  char* end = nullptr;
  float v = strtof(tmp, &end);
  if (end == tmp || *end != 0) return false;
  *out = v;
  return true;
}

static void kommando(char* zeile) {
  char* rest = nullptr;
  char* t0 = strtok_r(zeile, " \t", &rest);
  char* t1 = strtok_r(nullptr, " \t", &rest);
  char* t2 = strtok_r(nullptr, " \t", &rest);
  if (!t0) return;
  float v;

  if (!strcmp(t0, "help") || !strcmp(t0, "?")) zeigeHilfe();
  else if (!strcmp(t0, "status")) zeigeStatus();
  else if (!strcmp(t0, "get")) zeigeParameter();
  else if (!strcmp(t0, "save")) { paramSpeichere(); Serial.println("[INFO] Parameter gespeichert"); }
  else if (!strcmp(t0, "set")) {
    int idx = t1 ? paramFinde(t1) : -1;
    if (idx < 0) { Serial.println("[FEHLER] Unbekannter Parametername (siehe 'get')"); return; }
    if (!zahl(t2, &v)) { Serial.println("[FEHLER] Zahl erwartet: set <name> <wert>"); return; }
    if (!(maschineMenueErlaubt() || zustand == Z_BOOT)) { Serial.println("[FEHLER] Nicht waehrend einer Fahrt aenderbar"); return; }
    if (!paramSetze(idx, v)) {
      Serial.printf("[FEHLER] Wert ausserhalb %.1f .. %.1f\n", paramDef(idx).minWert, paramDef(idx).maxWert);
      return;
    }
    maschineParameterGeaendert(idx);
    char w[16];
    paramFormat(idx, w, sizeof(w));
    Serial.printf("[INFO] %s = %s (ungespeichert, 'save' zum Sichern)\n", paramDef(idx).name, w);
  }
  else if (!strcmp(t0, "home")) {
    if (zustand == Z_NEED_HOME || zustand == Z_STOPPED || zustand == Z_PARKED || zustand == Z_FEHLER) {
      if (zustand == Z_FEHLER) setzeZustand(Z_NEED_HOME);
      beginHoming();
    } else Serial.println("[FEHLER] Referenzfahrt jetzt nicht moeglich");
  }
  else if (!strcmp(t0, "start")) startTaste();
  else if (!strcmp(t0, "stop")) stoppEreignis("STOP");
  else if (!strcmp(t0, "park")) {
    if ((zustand == Z_PARKED || zustand == Z_STOPPED) && referenziert && !stepper->isRunning()) beginZumPark();
    else Serial.println("[FEHLER] Park nur referenziert und im Stillstand (PARKED/STOPPED)");
  }
  else if (!strcmp(t0, "jog")) {
    if (!zahl(t1, &v)) { Serial.println("[FEHLER] jog <mm>"); return; }
    manuelleFahrt(posMm() + v, P.v_jog);
  }
  else if (!strcmp(t0, "goto")) {
    if (!zahl(t1, &v)) { Serial.println("[FEHLER] goto <x>"); return; }
    if (!referenziert) { Serial.println("[FEHLER] Nicht referenziert"); return; }
    manuelleFahrt(v, P.v_rapid);
  }
  else if (!strcmp(t0, "counters")) {
    if (!t1) zeigeZaehler();
    else if (!strcmp(t1, "reset")) {
      if (!t2 || strcmp(t2, "ja")) { Serial.println("[FEHLER] Zum Loeschen: 'counters reset JA'"); return; }
      if (stepper->isRunning()) { Serial.println("[FEHLER] Nicht waehrend einer Fahrt"); return; }
      zaehlerReset();
      Serial.println("[INFO] Zaehler zurueckgesetzt");
      zeigeZaehler();
    } else Serial.println("[FEHLER] counters | counters reset JA");
  }
  else if (!strcmp(t0, "servo")) {
    int w = -1;
    if (t1 && !strcmp(t1, "flux")) w = W_FLUSS;
    else if (t1 && !strcmp(t1, "solder")) w = W_LOETEN;
    else if (t1 && !strcmp(t1, "hd")) w = W_NIEDER;
    if (w < 0 || !t2) { Serial.println("[FEHLER] servo <flux|solder|hd> <up|down|park|winkel>"); return; }
    if (!maschineMenueErlaubt()) { Serial.println("[FEHLER] Nicht waehrend einer Fahrt"); return; }
    bool hdAus = (w == W_NIEDER && P.hd_enabled < 0.5f);
    if (!strcmp(t2, "up")) werkzeuge.heben(w);
    else if (!strcmp(t2, "down") || !strcmp(t2, "park")) {
      if (hdAus) { Serial.println("[FEHLER] Niederhalter abgeschaltet (hd_enabled = 0), nur 'up' oder Winkel"); return; }
      if (!strcmp(t2, "down")) werkzeuge.senken(w); else werkzeuge.parken(w);
    }
    else if (zahl(t2, &v) && v >= 0 && v <= 180) werkzeuge.vorschau(w, v);
    else { Serial.println("[FEHLER] up, down, park oder Winkel 0..180"); return; }
    Serial.printf("[INFO] Servo %s -> %s\n", t1, t2);
  }
  else if (!strcmp(t0, "motor")) {
    if (t1 && !strcmp(t1, "off")) maschineMotorFrei();
    else Serial.println("[FEHLER] motor off");
  }
  else Serial.println("[FEHLER] Unbekannter Befehl, 'help' zeigt alle Befehle");
}

static void serialTick() {
  static char puffer[96];
  static uint8_t len = 0;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c == '\n') {
      puffer[len] = 0;
      len = 0;
      kommando(puffer);
    } else if (len < sizeof(puffer) - 1) {
      puffer[len++] = (char)tolower((unsigned char)c);
    }
  }
}

// ---------------------------------------------------------------------------
//  setup / loop
// ---------------------------------------------------------------------------
void setup() {
  // Treiber sofort gesperrt halten (EN aktiv LOW), bis alles initialisiert ist
  pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, HIGH);

  Serial.begin(SERIAL_BAUD);
  delay(50);
  Serial.println();
  Serial.println("=== NLM-10 Nachloetmaschine, " FW_VERSION " ===");
  Serial.println("Hinweis: keine Sicherheitsfunktion - NOT-AUS ist hartverdrahtet.");

  paramLade();
  zaehlerLade();
  eingaengeBegin();
  encoderBegin();
  werkzeuge.begin();               // alle Werkzeuge oben
  anzeigeBegin();

  engine.init();
  stepper = engine.stepperConnectToPin(PIN_STEP);
  if (!stepper) {
    Serial.println("[FEHLER] Schrittmotor-Ausgang nicht verfuegbar - Stopp.");
    while (true) { delay(1000); }
  }
  stepper->setDirectionPin(PIN_DIR, !(P.dir_invert > 0.5f));
  stepper->setEnablePin(PIN_EN, true);   // EN aktiv LOW
  stepper->setAutoEnable(false);         // Freigabe nur ueber motorEnable()
  stepper->disableOutputs();
  motorAn = false;
  letzteSpm = P.steps_per_mm;
  letzteInv = P.dir_invert;

  Serial.println("# CSV;lauf;v_process_mm_s;string_laenge_mm;start_s;ende_s;dauer_s;abbruch");
  Serial.println("Eingabe 'help' fuer die Befehlsliste.");
  setzeZustand(Z_BOOT);
}

void loop() {
  eingaengeUpdate();
  sicherheit();
  if (inStop.flanke()) stoppEreignis("STOP");
  if (inStart.flanke()) startTaste();
  zustandsautomat();
  jogTick();
  manuellTick();
  serialTick();
  zaehlerTick(!stepper->isRunning());
  werkzeuge.update();
  anzeigeUpdate();
  delay(1);
}
