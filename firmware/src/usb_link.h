// Bridge per USB-Kabel: sammelt JSON-Zeilen aus dem seriellen Strom.
// Auf derselben Leitung kommt auch Improv an (WLAN im Browser einrichten). Eine Zeile gehört uns,
// wenn sie mit '{' beginnt, alles andere geht weiter an Improv.
// Ohne Arduino-Abhängigkeit, damit es sich auf dem PC testen lässt (test/test_improv.cpp).
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace usb {

class LineReader {
  char buf[512];
  size_t pos = 0;
  bool active = false, start = true;

 public:
  enum Result { NOT_MINE, MORE, LINE };

  const char* line() const { return buf; }
  size_t length() const { return pos; }

  Result feed(uint8_t b) {
    bool eol = b == '\n' || b == '\r';
    if (!active) {
      if (start && b == '{') { active = true; pos = 0; buf[pos++] = '{'; return MORE; }
      start = eol;
      return NOT_MINE;
    }
    if (eol) { active = false; start = true; buf[pos] = 0; return LINE; }
    if (pos >= sizeof(buf) - 1) { active = false; start = false; return MORE; }   // zu lang: verwerfen
    buf[pos++] = (char)b;
    return MORE;
  }
};

}  // namespace usb
