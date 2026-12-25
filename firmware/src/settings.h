// Lädt deine config.h. Fehlt sie, nimmt der Build die Vorlage (damit ein frischer Klon baut).
#pragma once
#if __has_include("config.h")
#include "config.h"
#endif
#ifndef WIFI_SSID   // keine eigene config.h (oder eine fremde aus einer Bibliothek)
#pragma message "Ohne config.h: WLAN im Browser einrichten, Bridge wird automatisch gesucht"
#include "config.example.h"
#endif
