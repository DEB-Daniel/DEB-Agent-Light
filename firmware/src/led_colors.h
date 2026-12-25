// LED-Farben je Zustand. Die Bridge schickt Bildschirmfarben (states.py, Simulator).
// Auf einer LED wird jeder Kanal direkt zu Licht, Mischfarben wirken dort blass
// (Rot mit etwas Grün/Blau wird rosa, Mint statt Grün). Darum hier reine Kanäle.
// Unbekannte Zustände: Farbe der Bridge mit Gamma-Korrektur (Bildschirm -> LED).
#pragma once
#include <Arduino.h>
#include <string.h>

struct LedColor { const char* state; uint32_t rgb; };
static const LedColor LED_COLORS[] = {
  {"agent_waiting", 0x9600FF},   // Lila: KI-Farbe, gehört nur dem Agenten
  {"agent_working", 0x9600FF},   // Lila
  {"agent_error",   0xFF0000},   // Rot: Störung (IEC 60073), Muster anders als ci_failed
  {"agent_done",    0x30FF00},   // Grün: normal; etwas Rot, sonst wirkt die LED türkis
  {"ci_failed",     0xFF0000},   // Rot
  {"ci_flaky",      0xFF2800},   // Orange: zwischen Gelb und Rot
  {"ci_running",    0xFF8C00},   // Gelb: in Arbeit, wie die Ampel "gleich wechselt es"
  {"ci_passed",     0x30FF00},   // Grün
  {"idle",          0x0028FF},   // Blau: Ruhe, nur 5 %
  {"offline",       0xFFFFFF},   // Weiß: neutrale Information
};

// Gamma 2.2: Bildschirmwert -> lineare LED-Helligkeit
inline uint8_t ledGamma(uint8_t v) { return (uint8_t)(powf(v / 255.f, 2.2f) * 255.f + 0.5f); }

// true, wenn der Zustand eine eigene LED-Farbe hat
inline bool ledColorFor(const char* state, uint8_t& r, uint8_t& g, uint8_t& b) {
  for (const LedColor& c : LED_COLORS)
    if (!strcmp(c.state, state)) { r = c.rgb >> 16; g = (c.rgb >> 8) & 255; b = c.rgb & 255; return true; }
  return false;
}
