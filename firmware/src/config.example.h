// Kopieren nach config.h und anpassen. config.h wird nicht committet.
// Alles leer lassen geht auch: WLAN dann im Browser einrichten, Bridge wird automatisch
// gesucht (mDNS) und das Gerät per Klick im Simulator gekoppelt.
#pragma once
#define WIFI_SSID      ""               // leer = im Browser einrichten (Improv)
#define WIFI_PASSWORD  ""
#define BRIDGE_HOST    ""               // leer = automatisch suchen, sonst IP des PCs
#define BRIDGE_PORT    8787
#define BRIDGE_TOKEN   ""               // leer = per Klick koppeln, sonst Token aus der Bridge

// Pins (Standard: ESP32-C3 DevKit / klassischer ESP32 DevKit / ESP8266 D1 mini)
// PIN_STRIP lässt sich auch per Build-Flag setzen, z. B. -DPIN_STRIP=4
#if defined(ESP32) && !defined(CONFIG_IDF_TARGET_ESP32C3)
  #define PIN_R 25
  #define PIN_G 26
  #define PIN_B 27
  #ifndef PIN_STRIP
  #define PIN_STRIP 4     // Datenleitung LED-Ring (GPIO 6–11 sind der Flash: nie benutzen)
  #endif
  #define PIN_BUTTON 0    // BOOT-Taste
  #define PIN_BUZZER 23
#elif defined(ESP32)
  #define PIN_R 3
  #define PIN_G 4
  #define PIN_B 5
  #ifndef PIN_STRIP
  #define PIN_STRIP 7     // Datenleitung WS2812 (GPIO 8 meiden: Boot-Pin und Onboard-LED)
  #endif
  #define PIN_BUTTON 9    // BOOT-Taste, kann direkt als Taster dienen
  #define PIN_BUZZER 10
#else
  #define PIN_R 12        // D6
  #define PIN_G 13        // D7
  #define PIN_B 14        // D5
  #ifndef PIN_STRIP
  #define PIN_STRIP 4     // D2
  #endif
  #define PIN_BUTTON 0    // D3 / FLASH-Taste
  #define PIN_BUZZER 5    // D1
#endif
#define RGB_COMMON_ANODE 0  // 1 bei gemeinsamer Anode (+), 0 bei gemeinsamer Kathode (GND)
#define USE_BUZZER 0
