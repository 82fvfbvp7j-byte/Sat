// ============================================================================
//  encoder.h  -  Quadratur-Decodierung des Drehgebers (Interrupt, ohne Bibliothek)
// ============================================================================
#pragma once
#include <Arduino.h>

void    encoderBegin();
int32_t encoderRastungen();   // seit letztem Aufruf gedrehte Rastungen (+ = rechts)
