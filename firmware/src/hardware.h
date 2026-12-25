// Macht aus deinen Einstellungen in lampe.ini fertige Werte. Eingestellt wird dort, nicht hier.
// Steht dort "auto", gilt der Standardwert des Boards. Unmögliche Pins meldet schon der Build.
#pragma once

// "auto" zählt in #if als 0. Pin 0 ist auf allen Boards ein Boot-Pin, geht also nicht verloren.
#define CFG_SET(x) ((x + 0) != 0)

// ---------- Lichtart ----------
#if defined(LED_RGB) || defined(LICHT_rgb)   // LED_RGB: Build-Flag der Flash-Seite, gewinnt
  #undef LED_RGB
  #define LED_RGB 1
#elif !defined(LICHT_ring) && !defined(LICHT_band)
  #error "lampe.ini: licht muss ring, band oder rgb sein"
#endif

#if defined(LANGES_BEIN_plus)
  #define RGB_COMMON_ANODE 1
#elif defined(LANGES_BEIN_minus)
  #define RGB_COMMON_ANODE 0
#else
  #error "lampe.ini: langes_bein muss minus oder plus sein"
#endif

// ---------- Standardwerte je Board ----------
#if defined(ESP32) && defined(CONFIG_IDF_TARGET_ESP32C3)
  #define STD_DATEN 7       // GPIO 8 meiden: Boot-Pin und Onboard-LED
  #define STD_ROT 3
  #define STD_GRUEN 4
  #define STD_BLAU 5
  #define STD_STROM 350     // reicht mit dem Board zusammen für einen USB-Anschluss mit 500 mA
  #define STD_HELL 128
  #define PIN_BUZZER 10
  // 11 bis 17: Flash, 18 und 19: USB
  #define PIN_OK(p) ((p) <= 10 || (p) == 20 || (p) == 21)
#elif defined(ESP32)
  #define STD_DATEN 4
  #define STD_ROT 25
  #define STD_GRUEN 26
  #define STD_BLAU 27
  #define STD_STROM 700
  #define STD_HELL 255
  #define PIN_BUZZER 23
  // 1 und 3: USB-Verbindung, 6 bis 11: Flash, 34 bis 39: nur Eingänge
  #define PIN_OK(p) ((p) == 2 || (p) == 4 || (p) == 5 || ((p) >= 12 && (p) <= 19) || \
                     ((p) >= 21 && (p) <= 23) || ((p) >= 25 && (p) <= 27) || (p) == 32 || (p) == 33)
#else
  #define STD_DATEN 4       // D2
  #define STD_ROT 12        // D6
  #define STD_GRUEN 13      // D7
  #define STD_BLAU 14       // D5
  #define STD_STROM 350     // reicht mit dem Board zusammen für einen USB-Anschluss mit 500 mA
  #define STD_HELL 128
  #define PIN_BUZZER 5      // D1
  // 1 und 3: USB-Verbindung, 6 bis 11: Flash, 16: zu langsam für LEDs
  #define PIN_OK(p) ((p) == 2 || (p) == 4 || (p) == 5 || ((p) >= 12 && (p) <= 15))
#endif
#ifndef USE_BUZZER
#define USE_BUZZER 0
#endif

// ---------- Ring und Band ----------
#if CFG_SET(CFG_LED_ANZAHL)
  #define LED_COUNT CFG_LED_ANZAHL
#elif defined(LICHT_band)
  #define LED_COUNT 10                    // Band im Gehäuse
#else
  #define LED_COUNT 20                    // Grove-Ring
#endif

#if CFG_SET(CFG_PIN_DATEN)
  #define PIN_STRIP CFG_PIN_DATEN
#else
  #define PIN_STRIP STD_DATEN
#endif

#if CFG_SET(CFG_HELLIGKEIT)
  #define STRIP_MAX_BRIGHTNESS CFG_HELLIGKEIT
#else
  #define STRIP_MAX_BRIGHTNESS STD_HELL   // WS2812 sind sehr hell
#endif

#if CFG_SET(CFG_STROM_MA)
  #define LED_MAX_MA CFG_STROM_MA
#else
  #define LED_MAX_MA STD_STROM            // Strombudget der LEDs über USB, Rest bleibt für den ESP
#endif

// ---------- Einzelne RGB-LED ----------
#if CFG_SET(CFG_PIN_ROT)
  #define PIN_R CFG_PIN_ROT
#else
  #define PIN_R STD_ROT
#endif
#if CFG_SET(CFG_PIN_GRUEN)
  #define PIN_G CFG_PIN_GRUEN
#else
  #define PIN_G STD_GRUEN
#endif
#if CFG_SET(CFG_PIN_BLAU)
  #define PIN_B CFG_PIN_BLAU
#else
  #define PIN_B STD_BLAU
#endif

// ---------- Tippfehler früh melden ----------
#if defined(LED_RGB)
  #if !PIN_OK(PIN_R) || !PIN_OK(PIN_G) || !PIN_OK(PIN_B)
    #error "lampe.ini: pin_rot, pin_gruen oder pin_blau geht auf diesem Board nicht, bitte anderen Pin nehmen"
  #endif
  #if PIN_R == PIN_G || PIN_R == PIN_B || PIN_G == PIN_B
    #error "lampe.ini: pin_rot, pin_gruen und pin_blau brauchen drei verschiedene Pins"
  #endif
#else
  #if !PIN_OK(PIN_STRIP)
    #error "lampe.ini: pin_daten geht auf diesem Board nicht, bitte anderen Pin nehmen"
  #endif
  #if LED_COUNT < 1 || LED_COUNT > 300
    #error "lampe.ini: led_anzahl muss zwischen 1 und 300 liegen"
  #endif
  #if STRIP_MAX_BRIGHTNESS < 1 || STRIP_MAX_BRIGHTNESS > 255
    #error "lampe.ini: helligkeit muss zwischen 1 und 255 liegen"
  #endif
  #if LED_MAX_MA < 1
    #error "lampe.ini: strom_ma muss größer als 0 sein"
  #endif
#endif
