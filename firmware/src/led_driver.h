// LED-Abstraktion: main.cpp kennt nur LedDriver. Welche Hardware, entscheidet ein Build-Flag.
#pragma once
#include <Arduino.h>
#include "settings.h"

class LedDriver {
 public:
  virtual void begin() = 0;
  virtual int count() const = 0;
  virtual void set(int i, uint8_t r, uint8_t g, uint8_t b) = 0;  // Werte 0–255, linear (keine Gamma-Korrektur)
  virtual void show() = 0;
  virtual ~LedDriver() {}
};

// Eine RGB-LED an drei PWM-Pins (je 220 Ω Vorwiderstand)
class RgbPwmDriver : public LedDriver {
  uint8_t c[3] = {0, 0, 0};
 public:
  void begin() override {
    pinMode(PIN_R, OUTPUT); pinMode(PIN_G, OUTPUT); pinMode(PIN_B, OUTPUT);
#if defined(ESP8266)
    analogWriteRange(255);
    analogWriteFreq(1000);
#endif
  }
  int count() const override { return 1; }
  void set(int, uint8_t r, uint8_t g, uint8_t b) override { c[0] = r; c[1] = g; c[2] = b; }
  void show() override {
    const uint8_t pins[3] = {PIN_R, PIN_G, PIN_B};
    for (int k = 0; k < 3; k++) analogWrite(pins[k], RGB_COMMON_ANODE ? 255 - c[k] : c[k]);
  }
};

#ifndef LED_RGB
#include <Adafruit_NeoPixel.h>
#ifndef LED_COUNT
#define LED_COUNT 8
#endif
#ifndef STRIP_MAX_BRIGHTNESS
#define STRIP_MAX_BRIGHTNESS 128   // Obergrenze 0–255: WS2812 sind sehr hell
#endif
#ifndef LED_MAX_MA
#define LED_MAX_MA 700             // Strombudget der LEDs über USB, Rest bleibt für den ESP
#endif
#ifndef LED_MA_PER_CHANNEL
#define LED_MA_PER_CHANNEL 16      // WS2812/WS2813 Mini: 16 mA je Farbkanal bei 255
#endif
// WS2812/NeoPixel-Ring oder -Streifen (Standard).
// Strombremse: Wäre ein Bild teurer als LED_MAX_MA, wird es als Ganzes gedimmt.
// Farben bleiben so bei voller Helligkeit, nur viel Weiß auf vielen LEDs wird gebremst.
class StripDriver : public LedDriver {
  Adafruit_NeoPixel px{LED_COUNT, PIN_STRIP, NEO_GRB + NEO_KHZ800};
  uint8_t buf[LED_COUNT][3] = {};
 public:
  void begin() override { px.begin(); px.setBrightness(STRIP_MAX_BRIGHTNESS); px.clear(); px.show(); }
  int count() const override { return LED_COUNT; }
  void set(int i, uint8_t r, uint8_t g, uint8_t b) override {
    if (i < 0 || i >= LED_COUNT) return;
    buf[i][0] = r; buf[i][1] = g; buf[i][2] = b;
  }
  void show() override {
    uint32_t sum = 0;
    for (int i = 0; i < LED_COUNT; i++) sum += buf[i][0] + buf[i][1] + buf[i][2];
    // geschätzter Strom in mA = Summe/255 * mA je Kanal * Helligkeitsgrenze/255
    float ma = sum / 255.f * LED_MA_PER_CHANNEL * STRIP_MAX_BRIGHTNESS / 255.f;
    float f = ma > LED_MAX_MA ? LED_MAX_MA / ma : 1.f;
    for (int i = 0; i < LED_COUNT; i++)
      px.setPixelColor(i, (uint8_t)(buf[i][0] * f), (uint8_t)(buf[i][1] * f), (uint8_t)(buf[i][2] * f));
    px.show();
  }
};
#endif
