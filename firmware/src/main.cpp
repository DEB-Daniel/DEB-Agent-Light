// Agent Light Firmware: zeigt den Zustand der Bridge. Verbindung per USB-Kabel oder WLAN (WebSocket).
// Die Logik (welcher Zustand gewinnt) liegt in der Bridge, das Gerät rendert nur.
#include <Arduino.h>
#include <ArduinoJson.h>
#include <WebSocketsClient.h>
#if defined(ESP32)
  #include <WiFi.h>
  #if defined(CONFIG_IDF_TARGET_ESP32C3)
    #define DEVICE_NAME "esp32c3"
    #define CHIP_NAME "ESP32-C3"
  #else
    #define DEVICE_NAME "esp32"
    #define CHIP_NAME "ESP32"
  #endif
#else
  #include <ESP8266WiFi.h>
  #define DEVICE_NAME "esp8266"
  #define CHIP_NAME "ESP8266"
#endif
#include "settings.h"
#include "hardware.h"
#include "anim.h"
#include "led_driver.h"
#include "led_colors.h"
#include "discover.h"
#include "improv.h"
#include "store.h"

#define FW_VERSION "0.2.0"

#ifdef LED_RGB
RgbPwmDriver driver;   // Minimal-Variante: eine RGB-LED
#else
StripDriver driver;    // Standard: WS2812-Ring oder -Band
#endif

WebSocketsClient ws;
Light top;                       // wichtigster Zustand, der ganze Ring zeigt ihn
bool connected = false;
uint32_t lastSeen = 0;
uint32_t lastUsb = 0;            // letzte Nachricht der Bridge über das USB-Kabel (0 = noch keine)
bool wsStarted = false;          // WebSocket erst starten, wenn WLAN da und Bridge gefunden
bool bridgeFound = false;        // Adresse kam per mDNS (dann bei Problemen neu suchen)
uint32_t wsSince = 0;
String deviceId, deviceKey;
improv::SerialSetup improvSerial;

// ---------- Frame lesen ----------
static void hexToRgb(const char* h, Light& L) {
  if (!h || h[0] != '#') return;
  uint32_t v = strtoul(h + 1, nullptr, 16);
  L.r = v >> 16; L.g = (v >> 8) & 255; L.b = v & 255;
}

static void readLight(JsonVariantConst j, Light& L) {
  if (j.isNull()) return;
  const char* st = j["state"] | "idle";
  if (strcmp(st, L.state) != 0) {          // Zustand gewechselt: Animation neu starten
    strlcpy(L.state, st, sizeof(L.state));
    L.since = millis();
  }
  if (!ledColorFor(L.state, L.r, L.g, L.b)) {   // bekannter Zustand: reine LED-Farbe
    hexToRgb(j["color"] | "#2F6FD6", L);         // sonst Bildschirmfarbe, gamma-korrigiert
    L.r = ledGamma(L.r); L.g = ledGamma(L.g); L.b = ledGamma(L.b);
  }
  L.anim = parseAnim(j["anim"] | "solid");
  int period = j["period_ms"] | 1000;
  L.period = period < 100 ? 100 : (period > 60000 ? 60000 : period);
  L.brightness = j["brightness"] | 0.05f;
}

static void beep(const char* kind) {
#if USE_BUZZER
  if (!strcmp(kind, "chirp")) tone(PIN_BUZZER, 2600, 60);
  else if (!strcmp(kind, "alarm")) tone(PIN_BUZZER, 880, 300);
#else
  (void)kind;
#endif
}

static void onFrame(JsonDocument& doc) {
  if (strcmp(doc["type"] | "", "frame") != 0) return;
  char before[24];
  strlcpy(before, top.state, sizeof(before));
  readLight(doc["light"], top);
  if (strcmp(before, top.state) != 0) {
    Serial.printf("Zustand: %s, LED %02X%02X%02X, %d %%\n", top.state, top.r, top.g, top.b, (int)(top.brightness * 100 + 0.5f));
    beep(doc["sound"] | "none");
  }
  lastSeen = millis();
}

static String helloMessage() {
  JsonDocument hello;
  hello["v"] = 1; hello["type"] = "hello"; hello["device"] = DEVICE_NAME; hello["id"] = deviceId;
  hello["fw"] = FW_VERSION; hello["leds"] = driver.count();
  hello["mode"] = "single";
  String s; serializeJson(hello, s);
  return s;
}

// Bridge am USB-Kabel: gleiche Nachrichten wie im WLAN, eine pro Zeile
static bool usbActive() { return lastUsb != 0 && millis() - lastUsb < 30000; }

static void onUsbLine(const char* line, size_t len) {
  JsonDocument doc;
  if (deserializeJson(doc, line, len)) return;
  const char* type = doc["type"] | "";
  if (!strcmp(type, "hello?")) Serial.println(helloMessage());
  else if (!strcmp(type, "frame")) { lastUsb = millis(); onFrame(doc); }
}

static void onWsEvent(WStype_t type, uint8_t* payload, size_t len) {
  switch (type) {
    case WStype_CONNECTED: {
      connected = true;
      String s = helloMessage(); ws.sendTXT(s);
      break;
    }
    case WStype_DISCONNECTED: connected = false; break;
    case WStype_TEXT: {
      JsonDocument doc;
      if (!deserializeJson(doc, payload, len)) onFrame(doc);
      break;
    }
    default: break;
  }
}

// ---------- Demo (Build-Flag LED_DEMO) ----------
// Ohne Bridge: alle Zustände der Lichtsprache nacheinander auf dem ganzen Ring,
// Helligkeit wie bridge/agent_light/states.py, Farben aus led_colors.h. Kommt die Bridge, zeigt sie wieder ihren Zustand.
#ifdef LED_DEMO
#ifndef LED_DEMO_MS
#define LED_DEMO_MS 6000
#endif
struct DemoLook { const char* name; Anim anim; uint16_t period; float brightness; };
static const DemoLook DEMO[] = {
  {"agent_waiting", DOUBLE_FLASH, 1500, 1.0f},
  {"ci_failed", BLINK, 1000, 1.0f},
  {"agent_limit", FLASH_ONCE, 2000, 1.0f},
  {"ci_running", CHASE, 1600, 0.3f},
  {"agent_working", CHASE, 2000, 0.25f},
  {"agent_done", FLASH_THEN_DIM, 2000, 1.0f},
  {"ci_passed", FLASH_THEN_DIM, 2000, 1.0f},
  {"idle", SOLID, 1000, 0.05f},
};
static void demoLight(Light& L, uint32_t t) {
  static int last = -1;
  static uint32_t since = 0;
  const int n = sizeof(DEMO) / sizeof(DEMO[0]);
  int i = (t / LED_DEMO_MS) % n;
  if (i != last) { last = i; since = t; Serial.printf("Demo: %s\n", DEMO[i].name); }
  const DemoLook& d = DEMO[i];
  ledColorFor(d.name, L.r, L.g, L.b);
  L.anim = d.anim; L.period = d.period; L.brightness = d.brightness; L.since = since;
}
#endif

// ---------- Rendern ----------
static void paint(int i, const Light& L, uint32_t t, int idx, int n) {
  // Gleiche Rechnung wie im Simulator: linear, mit 3 % Mindesthelligkeit.
  // LED_FULL_BRIGHTNESS (Test): Helligkeit der Bridge ignorieren, nur die Animation zählt.
#ifdef LED_FULL_BRIGHTNESS
  float k = fmaxf(0.03f, level(L, t, idx, n));
#else
  float k = fmaxf(0.03f, L.brightness * level(L, t, idx, n));
#endif
  driver.set(i, (uint8_t)(L.r * k), (uint8_t)(L.g * k), (uint8_t)(L.b * k));
}

static void render() {
  uint32_t t = millis();
  Light offline;
  // Offline nur, wenn die Verbindung weg ist (Heartbeat erkennt Abbrüche). Die Bridge
  // schickt zusätzlich alle ~10 s ein Lebenszeichen.
  bool isOffline = !usbActive() && (!connected || (lastSeen != 0 && t - lastSeen > 30000));
  if (isOffline) {
    // Kein WLAN: weiß blinkt. WLAN da, aber Bridge fehlt oder Freigabe steht aus: weiß atmet.
    bool wifi = WiFi.status() == WL_CONNECTED;
    offline.r = offline.g = offline.b = 255; offline.brightness = 0.3f;
    offline.anim = wifi ? BREATHE : BLINK; offline.period = wifi ? 3000 : 5000;
#ifdef LED_DEMO
    demoLight(offline, t);
#endif
  }
  int n = driver.count();
  for (int i = 0; i < n; i++) paint(i, isOffline ? offline : top, t, i, n);
  driver.show();
}

static bool wifiConnect(const char* ssid, const char* pass) {
  WiFi.persistent(true);                 // im Browser eingegeben: für den nächsten Start merken
  WiFi.begin(ssid, pass);
  for (int i = 0; i < 40 && WiFi.status() != WL_CONNECTED; i++) delay(250);
  return WiFi.status() == WL_CONNECTED;
}

static void startBridge() {
  String host = BRIDGE_HOST;
  uint16_t port = BRIDGE_PORT;
  bridgeFound = false;
  if (host.length() == 0) {              // keine feste IP: im WLAN suchen
    if (!discover::bridge(host, port)) { Serial.println("Bridge noch nicht gefunden (mDNS)"); return; }
    bridgeFound = true;
  }
  String path = "/ws";
  if (strlen(BRIDGE_TOKEN)) path += String("?token=") + BRIDGE_TOKEN;
  else path += "?device=" + deviceId + "&key=" + deviceKey;   // per Klick koppeln
  Serial.printf("Bridge: %s:%u als %s (Code %s)\n", host.c_str(), port, deviceId.c_str(),
                deviceKey.substring(0, 4).c_str());
  ws.begin(host, port, path);
  wsStarted = true;
  wsSince = millis();
}

void setup() {
#if defined(ESP32)
  Serial.setRxBufferSize(1024);          // Bridge-Nachrichten gehen sonst verloren, wenn kurz etwas blockiert
#endif
  Serial.begin(115200);
  driver.begin();
  WiFi.mode(WIFI_STA);
  deviceId = store::deviceId();
  deviceKey = store::key();
  if (strlen(WIFI_SSID)) {               // WLAN aus config.h
    WiFi.persistent(false);              // nicht bei jedem Start in den Flash schreiben
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  } else {
    WiFi.begin();                        // im Browser eingerichtet: gespeicherte Daten nehmen
  }
  Serial.printf("\nAgent Light %s (%s) %s\n", FW_VERSION, DEVICE_NAME, deviceId.c_str());
  improvSerial.begin(Serial, "Agent Light", FW_VERSION, CHIP_NAME, deviceId.c_str());
  improvSerial.connect = wifiConnect;
  improvSerial.onLine = onUsbLine;
  ws.onEvent(onWsEvent);
  ws.setReconnectInterval(3000);
  ws.enableHeartbeat(15000, 3000, 2);   // erkennt abgerissene Verbindungen
}

void loop() {
  bool online = WiFi.status() == WL_CONNECTED;
  improvSerial.poll(online);
  static bool mdnsUp = false;
  if (online && !mdnsUp) { discover::begin(deviceId); mdnsUp = true; }
  discover::update();
  static uint32_t lastTry = 0;
  if (online && !wsStarted && !usbActive() && millis() - lastTry > 5000) { lastTry = millis(); startBridge(); }
  if (wsStarted) ws.loop();
  // Verbunden, aber 30 s keine Frames (Bridge hat uns verworfen): neu verbinden
  if (connected && lastSeen != 0 && millis() - lastSeen > 30000) {
    ws.disconnect();
    lastSeen = millis();
  }
  // Per mDNS gefundene Bridge seit 60 s nicht erreichbar (neue IP?): neu suchen
  if (wsStarted && bridgeFound && !connected && millis() - wsSince > 60000) {
    ws.disconnect();
    wsStarted = false;
  }
  if (connected) wsSince = millis();
  static uint32_t lastRender = 0;
  if (millis() - lastRender >= 20) {   // 50 Bilder pro Sekunde
    lastRender = millis();
    render();
  }
}
