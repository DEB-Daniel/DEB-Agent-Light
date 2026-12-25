#!/usr/bin/env bash
# Baut die Firmware für die Flash-Seite im Browser: alle Varianten + Manifeste nach $1.
#   bash firmware/web/build.sh _site/flash
set -euo pipefail
OUT=$(realpath -m "${1:-_site/flash}")
cd "$(dirname "$0")/.."
BUILD=${PLATFORMIO_BUILD_DIR:-.pio/build}
VER=$(sed -n 's/^#define FW_VERSION "\(.*\)"/\1/p' src/main.cpp)
mkdir -p "$OUT"
for led in ring rgb; do
  flags=""; [ "$led" = rgb ] && flags="-DLED_RGB"
  envs="esp32c3 esp8266"; [ "$led" = ring ] && envs="$envs esp32"  # klassischer ESP32 nur mit 20er-Ring
  for env in $envs; do
    pio run -e "$env" -t clean > /dev/null
    PLATFORMIO_BUILD_FLAGS="$flags" pio run -e "$env"
    d="$OUT/$led/$env"; mkdir -p "$d"
    cp "$BUILD/$env/firmware.bin" "$d/"
    if [ "$env" != esp8266 ]; then
      cp "$BUILD/$env/bootloader.bin" "$BUILD/$env/partitions.bin" "$d/"
      cp "$(find ~/.platformio/packages/framework-arduinoespressif32 -name boot_app0.bin | head -1)" "$d/"
    fi
  done
  PYTHONUTF8=1 python3 web/manifest.py "$led" "$VER" > "$OUT/manifest-$led.json"
done
cp web/index.html "$OUT/index.html"
echo "Flash-Seite fertig: $OUT"
