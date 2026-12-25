// Improv-Serial-Protokoll (https://www.improv-wifi.com/serial/), ohne Arduino-Abhängigkeit.
// Damit kann die Flash-Seite im Browser (ESP Web Tools) das WLAN einrichten.
// Paket: "IMPROV" | Version 1 | Typ | Länge | Daten | Prüfsumme (Summe aller Bytes davor, mod 256)
// Getrennt von improv.h, damit es sich auf dem PC testen lässt (test/test_improv.cpp).
#pragma once
#include <stddef.h>
#include <stdint.h>
#include <string.h>

namespace improv {

enum Type : uint8_t { CURRENT_STATE = 0x01, ERROR_STATE = 0x02, RPC = 0x03, RPC_RESULT = 0x04 };
enum State : uint8_t { STOPPED = 0x00, AUTHORIZED = 0x02, PROVISIONING = 0x03, PROVISIONED = 0x04 };
enum Error : uint8_t { NONE = 0x00, INVALID_RPC = 0x01, UNKNOWN_RPC = 0x02, UNABLE_TO_CONNECT = 0x03 };
enum Cmd : uint8_t { WIFI_SETTINGS = 0x01, GET_STATE = 0x02, GET_INFO = 0x03, GET_NETWORKS = 0x04 };

struct Command {
  uint8_t cmd = 0;
  char ssid[33] = "";
  char pass[65] = "";
};

// Liest Byte für Byte. feed() gibt true zurück, sobald ein gültiges RPC-Paket komplett ist.
class Parser {
  uint8_t buf[140];
  size_t pos = 0;

 public:
  bool bad = false;   // letztes Paket hatte falsche Prüfsumme/Länge
  Command last;

  bool feed(uint8_t b) {
    static const char H[] = "IMPROV";
    bad = false;
    if (pos < 6) {                                   // Kopf prüfen
      if (b == (uint8_t)H[pos]) buf[pos++] = b;
      else pos = (b == 'I') ? (buf[0] = b, 1) : 0;
      return false;
    }
    if (pos == 6 && b != 1) { pos = 0; return false; } // nur Version 1
    if (pos >= sizeof(buf)) { pos = 0; return false; }
    buf[pos++] = b;
    if (pos < 9) return false;
    size_t len = buf[8];
    if (pos < 9 + len + 1) return false;             // Daten + Prüfsumme abwarten
    pos = 0;
    uint8_t sum = 0;
    for (size_t i = 0; i < 9 + len; i++) sum += buf[i];
    if (sum != buf[9 + len] || buf[7] != RPC || len < 2 || buf[10] != len - 2) { bad = true; return false; }
    last = Command();
    last.cmd = buf[9];
    if (last.cmd == WIFI_SETTINGS) {
      const uint8_t* d = buf + 11;
      size_t sl = d[0];
      if (sl > 32 || 2 + sl > len - 2) { bad = true; return false; }   // passt [pl] noch rein?
      size_t pl = d[1 + sl];
      if (2 + sl + pl > len - 2 || pl > 64) { bad = true; return false; }
      memcpy(last.ssid, d + 1, sl); last.ssid[sl] = 0;
      memcpy(last.pass, d + 2 + sl, pl); last.pass[pl] = 0;
    }
    return true;
  }
};

// Baut ein Paket in out (mind. 9 + len + 1 Bytes), gibt die Gesamtlänge zurück.
inline size_t packet(uint8_t* out, uint8_t type, const uint8_t* data, uint8_t len) {
  memcpy(out, "IMPROV", 6);
  out[6] = 1; out[7] = type; out[8] = len;
  memcpy(out + 9, data, len);
  uint8_t sum = 0;
  for (size_t i = 0; i < 9u + len; i++) sum += out[i];
  out[9 + len] = sum;
  return 10 + len;
}

// RPC-Antwort: [Befehl][Länge][len s1][s1][len s2][s2]...
inline uint8_t rpcResult(uint8_t* data, uint8_t cmd, const char* const* strs, int n) {
  uint8_t p = 2;
  for (int i = 0; i < n; i++) {
    uint8_t l = (uint8_t)strlen(strs[i]);
    data[p++] = l;
    memcpy(data + p, strs[i], l);
    p += l;
  }
  data[0] = cmd; data[1] = p - 2;
  return p;
}

}  // namespace improv
