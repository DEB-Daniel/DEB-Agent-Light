// Gerätename und geheimer Schlüssel fürs Koppeln mit der Bridge, bleibt nach dem Neustart erhalten.
#pragma once
#include <Arduino.h>
#if defined(ESP32)
  #include <Preferences.h>
  #include <WiFi.h>
  #include <esp_mac.h>
#else
  #include <EEPROM.h>
  #include <ESP8266WiFi.h>
#endif

namespace store {

inline String deviceId() {
  uint8_t mac[6];
#if defined(ESP32)
  esp_read_mac(mac, ESP_MAC_WIFI_STA);   // WiFi.macAddress() liefert vor dem WLAN-Start nur Nullen
#else
  WiFi.macAddress(mac);
#endif
  char id[24];
  snprintf(id, sizeof(id), "agent-light-%02x%02x", mac[4], mac[5]);
  return String(id);
}

inline String newKey() {
  String k;
  for (int i = 0; i < 32; i++) {
#if defined(ESP32)
    uint32_t r = esp_random();   // echter Zufall aus der Hardware
#else
    uint32_t r = RANDOM_REG32;
#endif
    k += "0123456789abcdef"[r & 15];
  }
  return k;
}

// Beim ersten Start einmal würfeln, danach immer denselben Schlüssel benutzen
inline String key() {
#if defined(ESP32)
  Preferences p;
  p.begin("agentlight", false);
  String k = p.getString("key", "");
  if (k.length() != 32) { k = newKey(); p.putString("key", k); }
  p.end();
  return k;
#else
  EEPROM.begin(64);
  char buf[33];
  bool ok = EEPROM.read(0) == 0xA7;
  for (int i = 0; i < 32; i++) buf[i] = EEPROM.read(1 + i);
  buf[32] = 0;
  String k(buf);
  if (!ok || k.length() != 32) {
    k = newKey();
    EEPROM.write(0, 0xA7);
    for (int i = 0; i < 32; i++) EEPROM.write(1 + i, k[i]);
    EEPROM.commit();
  }
  EEPROM.end();
  return k;
#endif
}

}  // namespace store
