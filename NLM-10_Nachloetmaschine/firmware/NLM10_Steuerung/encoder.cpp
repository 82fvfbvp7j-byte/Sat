// ============================================================================
//  encoder.cpp  -  Gray-Code-Tabelle, beide Kanaele loesen bei CHANGE aus.
//  GPIO34 ist nur Eingang und hat einen externen Pull-up.
// ============================================================================
#include "encoder.h"
#include "config.h"
#include "driver/gpio.h"

static volatile int32_t s_zaehler = 0;
static volatile uint8_t s_zustand = 0;
static portMUX_TYPE s_mux = portMUX_INITIALIZER_UNLOCKED;

// Uebergangstabelle: Index = (alter Zustand << 2) | neuer Zustand
static const int8_t TABELLE[16] = { 0, -1, 1, 0,  1, 0, 0, -1,  -1, 0, 0, 1,  0, 1, -1, 0 };

static void IRAM_ATTR encoderIsr() {
  uint8_t a = gpio_get_level((gpio_num_t)PIN_ENC_A);
  uint8_t b = gpio_get_level((gpio_num_t)PIN_ENC_B);
  s_zustand = ((s_zustand << 2) | (a << 1) | b) & 0x0F;
  s_zaehler += TABELLE[s_zustand];
}

void encoderBegin() {
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT);          // externer Pull-up
  s_zustand = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), encoderIsr, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B), encoderIsr, CHANGE);
}

int32_t encoderRastungen() {
  int32_t r;
  portENTER_CRITICAL(&s_mux);
  r = s_zaehler / ENC_COUNTS_PRO_RASTUNG;
  s_zaehler -= r * ENC_COUNTS_PRO_RASTUNG;   // Rest bleibt erhalten
  portEXIT_CRITICAL(&s_mux);
  return r * ENC_RICHTUNG;
}
