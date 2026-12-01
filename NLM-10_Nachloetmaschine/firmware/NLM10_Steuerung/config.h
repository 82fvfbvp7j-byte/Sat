// ============================================================================
//  config.h  -  NLM-10 Nachloetmaschine
//  Pinbelegung, feste Konstanten und Standardwerte (Defaults) der Parameter.
//  Die Parameter selbst stehen im Betrieb im NVS (siehe params.cpp) und sind
//  per Encoder-Menue oder seriell aenderbar. Hier stehen nur die Startwerte.
//  Alle Texte ASCII (ae/oe/ue), damit das OLED sie darstellen kann.
// ============================================================================
#pragma once

// ---------------------------------------------------------------------------
//  Maschinenvariante: 0 = NLM-10 Rev B (Cu-Stegwalze, Standard)
//                     1 = NLM-10 Lite (Heizpatrone, Hubhebel mit Rolle, siehe lite/)
//  Umschalten hier oder beim Kompilieren: --build-property "build.extra_flags=-DNLM_VARIANTE_LITE=1"
//  Es aendern sich nur Standardwerte (Geometrie-Offsets, Servowinkel). Gespeicherte Parameter (NVS)
//  bleiben erhalten -> nach Variantenwechsel im Menue "Werkseinstellung" laden.
// ---------------------------------------------------------------------------
#ifndef NLM_VARIANTE_LITE
#define NLM_VARIANTE_LITE 0
#endif

#if NLM_VARIANTE_LITE
#define FW_VERSION "NLM10L v1.1"
#else
#define FW_VERSION "NLM10 v1.1"
#endif

// ---------------------------------------------------------------------------
//  Pinbelegung ESP32-DevKitC (WROOM-32E)
// ---------------------------------------------------------------------------
// Schrittmotor (TMC2209 Standalone, MS1/MS2 fest auf 1/8 Mikroschritt)
#define PIN_STEP        25
#define PIN_DIR         26
#define PIN_EN          27      // aktiv LOW

// Servos (50 Hz, 500..2500 us)
#define PIN_SERVO_FLUX      18
#define PIN_SERVO_SOLDER    19
#define PIN_SERVO_HD        23

// Endschalter: Oeffner (NC) nach GND, INPUT_PULLUP. HIGH = ausgeloest/Kabelbruch
#define PIN_LIMIT_HOME  32
#define PIN_LIMIT_END   33

// Taster
#define PIN_START       13      // Schliesser nach GND, LOW = gedrueckt
#define PIN_STOP        14      // Oeffner nach GND, HIGH = gedrueckt/Kabelbruch
#define PIN_JOG_MINUS   16      // Schliesser nach GND
#define PIN_JOG_PLUS    17      // Schliesser nach GND

// Drehgeber (Encoder)
#define PIN_ENC_A       4       // interner Pull-up
#define PIN_ENC_B       34      // nur Eingang, externer Pull-up 10k
#define PIN_ENC_BTN     35      // nur Eingang, externer Pull-up, LOW = gedrueckt

// OLED SSD1306 128x64, I2C, 3,3 V
#define PIN_SDA         21
#define PIN_SCL         22

// Hartverdrahtete Signale (nur Eingang, externer Pull-up)
#define PIN_ESTOP_OK    36      // LOW = OK, HIGH = NOT-AUS gedrueckt
#define PIN_TEMP_OK     39      // LOW = Loetbalken-Temperatur im Band

// ---------------------------------------------------------------------------
//  Feste Konstanten (nicht im Menue aenderbar)
// ---------------------------------------------------------------------------
#define SERIAL_BAUD             115200
#define SOFT_MIN_MM             0.5f    // untere Softgrenze (Referenzschalter schaltet bei x = 0!)
#define ACCEL_STOP_MM_S2        1000.0f // Bremsrampe bei STOP-Taster
#define HOME_BACKOFF_MM         5.0f    // Freifahren vom Referenzschalter
#define HOME_FINE_MM_S          2.0f    // langsame Zweitanfahrt
#define HOME_FINE_MAX_MM        15.0f   // max. Weg der Feinanfahrt, sonst Fehler
#define HOME_EXTRA_MM           50.0f   // Referenzfahrt-Weg = x_max + dieser Wert
#define CLEAN_SPEED_MM_S        20.0f   // Reinigungshub-Geschwindigkeit
#define READY_VORLAUF_MM        10.0f   // x_bereit = x_string_start - off_flux - 10
#define PROCESS_UEBERLAUF_MM    10.0f   // Prozessende: Kontaktpunkt (Loetbalken, bzw. Niederhalter wenn aktiv) 10 mm hinter String
#define SERVO_AUF_ZEIT_MS       300     // Wartezeit nach "alle auf", bevor gefahren wird
#define SERVO_MIN_US            500
#define SERVO_MAX_US            2500
#define ENC_COUNTS_PRO_RASTUNG  4       // Quadratur-Flanken pro Rastung (meist 4)
#define ENC_RICHTUNG            1       // -1 = Drehrichtung umkehren
#define MELDUNG_MS              3000    // Anzeigedauer einer Meldung
#define MENUE_TIMEOUT_MS        20000   // Menue schliesst sich nach Inaktivitaet
#define DISPLAY_INTERVALL_MS    150     // Neuzeichnen der Anzeige
#define MOTOR_LAUF_MIN_MS       120     // Mindestzeit nach Fahrtstart bis "Fahrt fertig" gilt

// ---------------------------------------------------------------------------
//  Standardwerte der Parameter (Werkseinstellung)
// ---------------------------------------------------------------------------
#define DEF_STEPS_PER_MM        40.0f   // 200 Schritte * 8 / 40 mm
#define DEF_DIR_INVERT          0
#if NLM_VARIANTE_LITE
#define DEF_V_PROCESS           5.0f    // Lite: Start 5 mm/s (Waermeabfuhr an der Kontaktstelle, Review RL-01)
#else
#define DEF_V_PROCESS           10.0f   // mm/s
#endif
#define DEF_V_RAPID             60.0f
#define DEF_V_JOG               20.0f
#define DEF_V_HOME              15.0f
#define DEF_ACCEL_PROCESS       200.0f  // mm/s^2
#define DEF_ACCEL_RAPID         400.0f
#if NLM_VARIANTE_LITE
#define DEF_X_MAX               1680.0f // Lite: Portal XG 1878 (Umlenkrollenhalter ab X 1960)
#define DEF_X_PARK              10.0f   // Lite: Portal XG 208 (Patrone ueber Messingwolle), Referenz XG ~198
#define DEF_X_STRING_START      147.0f  // Lite: erste Zellkante X 345 - per Teach pruefen
#else
#define DEF_X_MAX               1720.0f // Softgrenze oben (CAD: Portal XG 1850)
#define DEF_X_PARK              10.0f   // CAD: Portal XG 140 (Referenzschalter bei XG ~130)
#define DEF_X_STRING_START      160.0f  // Maschinen-x der ersten Zellkante (CAD: X 290) - per Teach pruefen
#endif
#define DEF_STRING_LENGTH       1312.0f  // 14 Halbzellen Suniva M10R (91.875) + 13 x 2 mm
#if NLM_VARIANTE_LITE
#define DEF_OFF_FLUX            85.0f   // Lite: Dochtlinie 85 mm vor Portalmitte
#define DEF_OFF_SOLDER          -83.0f  // Lite: Heizpatrone 83 mm hinter Portalmitte
#else
#define DEF_OFF_FLUX            115.0f  // Kontaktpunkt-Offset relativ zu x (CAD, ueberarbeitete Mechanik)
#define DEF_OFF_SOLDER          -10.0f
#endif
#define DEF_OFF_HD              -60.0f  // nur wirksam mit hd_enabled = 1
#if NLM_VARIANTE_LITE
#define DEF_MARGIN_IN           5.0f    // Lite: Patrone 5 mm hinter der Zellkante absenken (Abstand Klemmleiste)
#else
#define DEF_MARGIN_IN           3.0f    // mm innerhalb des Strings absenken
#endif
#define DEF_MARGIN_OUT          3.0f    // mm vor dem Stringende anheben
#define DEF_T_SERVO_MS          400     // Servo-Absenkzeit (Vorhalt = v * t)
#if NLM_VARIANTE_LITE
// Lite Loetwerkzeug: Servo 90 Grad = Hebel waagrecht; Hebel 25 mm, +/-30.7 Grad = 25 mm Hub
// (Drehsinn per Teach-in pruefen, ggf. 180 - Wert)
#define DEF_ANG_UP              121     // Hebel +31 Grad: Patrone 25 mm angehoben
#define DEF_ANG_DOWN            59      // Hebel -31 Grad: Rolle 0.5 mm unter dem Hubstift (= Tiefenanschlag)
#define DEF_ANG_SOLDER_PARK     78      // Patrone liegt in der Messingwolle (7 mm Hub)
// Lite Flussmittel: Tank am Schwenkarm, Servo 90 Grad = Dochte setzen auf; Teach-in +1..2 Grad Andruck
#define DEF_ANG_FLUX_UP         114     // Arm +23.6 Grad = Dochte 25 mm hoch
#define DEF_ANG_FLUX_DOWN       90      // Dochte auf den Ribbons (0.5-1 mm angedrueckt per Teach-in)
#define DEF_ANG_FLUX_PARK       98      // Dochte 2 mm im Schwamm
#else
#define DEF_ANG_UP              30      // Servowinkel oben (Hebel senkrecht, Totpunkt) - Teach-in
#define DEF_ANG_DOWN            150     // Servowinkel unten (Hebel -30 Grad, frei) - Teach-in
#define DEF_ANG_FLUX_PARK       150     // Parkwinkel Fluss: Dochte in der Kappe (= unten)
#define DEF_ANG_FLUX_UP         DEF_ANG_UP
#define DEF_ANG_FLUX_DOWN       DEF_ANG_DOWN
#define DEF_ANG_SOLDER_PARK     120     // Parkwinkel Loeten: schwebt knapp ueber der Messingwolle
#endif
#define DEF_ANG_HD_PARK         30      // Parkwinkel Niederhalter: oben
#define DEF_LOWER_RAMP_MS       500     // langsames Absenken
#define DEF_TEMP_OK_REQUIRED    1
#if NLM_VARIANTE_LITE
#define DEF_CLEAN_ENABLED       0       // Lite: Baender nicht bei jedem Takt blank wischen (Review RL-02)
#else
#define DEF_CLEAN_ENABLED       1
#endif
#define DEF_CLEAN_CYCLES        3
#if NLM_VARIANTE_LITE
#define DEF_CLEAN_STROKE        5.0f    // Lite: Wanne innen 26 mm, Patrone Ø10 (RL-22)
#else
#define DEF_CLEAN_STROKE        8.0f    // mm
#endif
#define DEF_PARK_TOOLS_DOWN     1       // im Park auf Parkwinkel (nicht "unten")
#define DEF_HD_ENABLED          0       // Niederhaltermodul im ersten Prototyp nicht verbaut
#if NLM_VARIANTE_LITE
#define DEF_TEMP_LOST_ABORT_MS  8000    // Lite: leichte Patrone bricht beim Aufsetzen kurz ein (RL-33)
#else
#define DEF_TEMP_LOST_ABORT_MS  3000    // TEMP_OK so lange weg -> Abbruch (0 = nur Warnung)
#endif
