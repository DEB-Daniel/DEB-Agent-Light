// Animationen: gleiche Mathematik wie simulator/index.html (Funktion level()).
#pragma once
#include <Arduino.h>
#include <math.h>

enum Anim { SOLID, BREATHE, BLINK, DOUBLE_FLASH, CHASE, FLASH_THEN_DIM, FLASH_ONCE };

inline Anim parseAnim(const char* s) {
  if (!strcmp(s, "breathe")) return BREATHE;
  if (!strcmp(s, "blink")) return BLINK;
  if (!strcmp(s, "double_flash")) return DOUBLE_FLASH;
  if (!strcmp(s, "chase")) return CHASE;
  if (!strcmp(s, "flash_then_dim")) return FLASH_THEN_DIM;
  if (!strcmp(s, "flash_once")) return FLASH_ONCE;
  return SOLID;
}

struct Light {
  uint8_t r = 47, g = 111, b = 214;   // idle-Blau
  Anim anim = SOLID;
  uint16_t period = 1000;
  float brightness = 0.05f;
  uint32_t since = 0;                 // millis() beim Zustandswechsel
  char state[24] = "idle";
};

// Helligkeitsfaktor 0..1 für Pixel i von n zum Zeitpunkt t (ms)
inline float level(const Light& L, uint32_t t, int i = 0, int n = 1) {
  float p = (float)(t % L.period) / L.period;
  switch (L.anim) {
    case BREATHE: return 0.15f + 0.85f * (0.5f - 0.5f * cosf(2 * PI * p));
    case BLINK: return p < 0.5f ? 1.f : 0.15f;
    case DOUBLE_FLASH: return (p < 0.1f || (p >= 0.2f && p < 0.3f)) ? 1.f : 0.03f;
    case CHASE: {
      if (n == 1) return 0.6f + 0.4f * sinf(2 * PI * p);
      float pos = p * n, d = fabsf(i - pos);
      d = fminf(d, n - d);
      return fmaxf(0.15f, 1.f - d / 2.f);
    }
    case FLASH_THEN_DIM: return (t - L.since) < L.period ? 1.f : 0.3f;
    case FLASH_ONCE: return (t - L.since) < L.period ? 1.f : 0.f;
    default: return 1.f;
  }
}

