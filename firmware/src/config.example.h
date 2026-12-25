// Nur für WLAN. Board, Pins und LEDs stehen in ../lampe.ini.
// Kopieren nach config.h und anpassen. config.h wird nicht committet.
// Alles leer lassen geht auch: WLAN dann im Browser einrichten, Bridge wird automatisch
// gesucht (mDNS) und das Gerät per Klick im Simulator gekoppelt.
#pragma once
#define WIFI_SSID      ""               // leer = im Browser einrichten (Improv)
#define WIFI_PASSWORD  ""
#define BRIDGE_HOST    ""               // leer = automatisch suchen, sonst IP des PCs
#define BRIDGE_PORT    8787
#define BRIDGE_TOKEN   ""               // leer = per Klick koppeln, sonst Token aus der Bridge
