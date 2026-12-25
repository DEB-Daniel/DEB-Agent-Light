// Bridge im WLAN finden (mDNS): sie meldet sich als Dienst "_agentlight._tcp".
// So braucht das Gerät keine feste IP. Klappt in Heimnetzen, nicht immer in Uni-WLANs.
#pragma once
#include <Arduino.h>
#if defined(ESP32)
  #include <ESPmDNS.h>
#else
  #include <ESP8266mDNS.h>
#endif

namespace discover {

inline void begin(const String& name) { MDNS.begin(name.c_str()); }

inline void update() {
#if !defined(ESP32)
  MDNS.update();
#endif
}

inline bool bridge(String& host, uint16_t& port) {
  int n = MDNS.queryService("agentlight", "tcp");
  if (n <= 0) return false;
#if defined(ESP32) && defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  host = MDNS.address(0).toString();   // Arduino-ESP32 3.x
#else
  host = MDNS.IP(0).toString();
#endif
  port = MDNS.port(0);
  return true;
}

}  // namespace discover
