// Test fürs Improv-Protokoll, läuft auf dem PC:  g++ -std=c++17 -I../src test_improv.cpp && ./a.out
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "improv_core.h"
#include "usb_link.h"

using namespace improv;

static size_t wifiPacket(uint8_t* out, const char* ssid, const char* pass) {
  uint8_t d[120]; uint8_t sl = strlen(ssid), pl = strlen(pass);
  d[0] = WIFI_SETTINGS; d[1] = 2 + sl + pl; d[2] = sl;
  memcpy(d + 3, ssid, sl); d[3 + sl] = pl; memcpy(d + 4 + sl, pass, pl);
  return packet(out, RPC, d, 4 + sl + pl);
}

int main() {
  Parser p;
  uint8_t pk[160];

  // WLAN-Daten, davor etwas Müll (z. B. Log-Ausgaben)
  size_t n = wifiPacket(pk, "MeinWLAN", "geheim123");
  const char* noise = "xxIMPRx";
  for (const char* c = noise; *c; c++) assert(!p.feed(*c));
  bool got = false;
  for (size_t i = 0; i < n; i++) got = p.feed(pk[i]);
  assert(got && p.last.cmd == WIFI_SETTINGS);
  assert(!strcmp(p.last.ssid, "MeinWLAN") && !strcmp(p.last.pass, "geheim123"));

  // Falsche Prüfsumme wird erkannt
  n = wifiPacket(pk, "a", "b"); pk[n - 1] ^= 0xFF;
  got = false;
  for (size_t i = 0; i < n; i++) got = p.feed(pk[i]);
  assert(!got && p.bad);

  // Einfache Befehle ohne Daten
  uint8_t d[2] = {GET_INFO, 0};
  n = packet(pk, RPC, d, 2);
  got = false;
  for (size_t i = 0; i < n; i++) got = p.feed(pk[i]);
  assert(got && p.last.cmd == GET_INFO);

  // Antwort bauen: Länge und Prüfsumme stimmen
  const char* info[] = {"Agent Light", "0.2.0", "ESP32-C3", "agent-light-ab12"};
  uint8_t r[100];
  uint8_t rl = rpcResult(r, GET_INFO, info, 4);
  assert(r[0] == GET_INFO && r[1] == rl - 2 && r[2] == 11 && !memcmp(r + 3, "Agent Light", 11));
  n = packet(pk, RPC_RESULT, r, rl);
  uint8_t sum = 0; for (size_t i = 0; i < n - 1; i++) sum += pk[i];
  assert(pk[n - 1] == sum && pk[8] == rl);

  // USB-Kabel: JSON-Zeilen gehören der Bridge, Improv-Pakete bleiben Improv
  usb::LineReader lr;
  int found = 0;
  for (const char* c = "\n{\"type\":\"hello?\"}\r\nIMPROV{x}\n{\"a\":1}\n"; *c; c++)
    if (lr.feed((uint8_t)*c) == usb::LineReader::LINE) {
      found++;
      assert(!strcmp(lr.line(), found == 1 ? "{\"type\":\"hello?\"}" : "{\"a\":1}"));
    }
  assert(found == 2);
  lr.feed('{');                                    // viel zu lange Zeile: verwerfen, nicht überlaufen
  for (int i = 0; i < 2000; i++) assert(lr.feed('x') != usb::LineReader::LINE);

  puts("improv: alle Tests ok");
  return 0;
}
