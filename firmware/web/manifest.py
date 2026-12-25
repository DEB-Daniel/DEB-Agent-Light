"""Manifest für ESP Web Tools: welche Datei an welche Adresse im Flash kommt.

ESP32-C3: Bootloader bei 0x0, Partitionstabelle bei 0x8000, boot_app0 bei 0xE000,
Programm bei 0x10000. Klassischer ESP32 (nur mit 20er-Ring): gleich, aber Bootloader bei 0x1000.
ESP8266: alles in einer Datei ab 0x0.
"""
import json
import sys

led, version = sys.argv[1], sys.argv[2]
names = {"ring": "LED-Ring", "rgb": "einzelne RGB-LED"}
manifest = {
    "name": "Agent Light",              # muss zum Namen passen, den das Gerät per Improv meldet
    "version": version,
    "summary": f"Agent Light für {names[led]}",
    "new_install_prompt_erase": True,
    "new_install_improv_wait_time": 15,
    "builds": [
        {"chipFamily": "ESP32-C3", "parts": [
            {"path": f"{led}/esp32c3/bootloader.bin", "offset": 0x0},
            {"path": f"{led}/esp32c3/partitions.bin", "offset": 0x8000},
            {"path": f"{led}/esp32c3/boot_app0.bin", "offset": 0xE000},
            {"path": f"{led}/esp32c3/firmware.bin", "offset": 0x10000},
        ]},
        {"chipFamily": "ESP8266", "parts": [
            {"path": f"{led}/esp8266/firmware.bin", "offset": 0x0},
        ]},
    ],
}
if led == "ring":
    manifest["builds"].append({"chipFamily": "ESP32", "parts": [
        {"path": "ring/esp32/bootloader.bin", "offset": 0x1000},
        {"path": "ring/esp32/partitions.bin", "offset": 0x8000},
        {"path": "ring/esp32/boot_app0.bin", "offset": 0xE000},
        {"path": "ring/esp32/firmware.bin", "offset": 0x10000},
    ]})
print(json.dumps(manifest, indent=2, ensure_ascii=False))
