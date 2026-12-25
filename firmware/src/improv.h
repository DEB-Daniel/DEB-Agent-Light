// WLAN über den Browser einrichten: verbindet improv_core.h mit Serial und WiFi.
#pragma once
#include <Arduino.h>
#include "improv_core.h"
#include "usb_link.h"

namespace improv {

class SerialSetup {
  Parser parser;
  usb::LineReader lines;
  Stream* io = nullptr;
  const char* info[4];
  State state = AUTHORIZED;

  void send(uint8_t type, const uint8_t* d, uint8_t len) {
    uint8_t out[160];
    io->write(out, packet(out, type, d, len));
    io->write('\n');
  }
  void sendState(State s) { state = s; uint8_t b = s; send(CURRENT_STATE, &b, 1); }
  void sendError(Error e) { uint8_t b = e; send(ERROR_STATE, &b, 1); }
  void sendResult(uint8_t cmd, const char* const* strs, int n) {
    uint8_t d[140];
    send(RPC_RESULT, d, rpcResult(d, cmd, strs, n));
  }

 public:
  // connect(ssid, pass) baut die Verbindung auf und gibt true bei Erfolg zurück
  bool (*connect)(const char*, const char*) = nullptr;
  // onLine bekommt JSON-Zeilen der Bridge (Betrieb per USB-Kabel)
  void (*onLine)(const char*, size_t) = nullptr;

  void begin(Stream& s, const char* fw, const char* version, const char* chip, const char* name) {
    io = &s;
    info[0] = fw; info[1] = version; info[2] = chip; info[3] = name;
  }

  void poll(bool online) {
    while (io && io->available()) {
      uint8_t b = io->read();
      usb::LineReader::Result r = lines.feed(b);
      if (r == usb::LineReader::LINE && onLine) onLine(lines.line(), lines.length());
      if (r != usb::LineReader::NOT_MINE) continue;
      if (!parser.feed(b)) {
        if (parser.bad) sendError(INVALID_RPC);
        continue;
      }
      sendError(NONE);
      const Command& c = parser.last;
      if (c.cmd == GET_STATE) {
        sendState(online ? PROVISIONED : AUTHORIZED);
        if (online) sendResult(GET_STATE, nullptr, 0);
      } else if (c.cmd == GET_INFO) {
        sendResult(GET_INFO, info, 4);
      } else if (c.cmd == WIFI_SETTINGS) {
        sendState(PROVISIONING);
        if (connect && connect(c.ssid, c.pass)) {
          sendState(PROVISIONED);
          sendResult(WIFI_SETTINGS, nullptr, 0);
        } else {
          sendError(UNABLE_TO_CONNECT);
          sendState(AUTHORIZED);
        }
      } else if (c.cmd == GET_NETWORKS) {
        sendResult(GET_NETWORKS, nullptr, 0);   // keine Liste: Name von Hand eintippen
      } else {
        sendError(UNKNOWN_RPC);
      }
    }
  }
};

}  // namespace improv
