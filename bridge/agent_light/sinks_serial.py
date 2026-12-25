"""Lampe per USB-Kabel: schickt den Zustand als JSON-Zeile über die serielle Schnittstelle.

Damit braucht das Gerät am Schreibtisch kein WLAN und keine Kopplung. Ablauf:
  Bridge -> Gerät   {"type":"hello?"}                      "bist du eine Agent-Light-Lampe?"
  Gerät  -> Bridge  {"type":"hello","device":"esp32",...}
  Bridge -> Gerät   {"type":"frame","light":{...}}         bei jeder Änderung, sonst alle 5 s

AGENT_LIGHT_SERIAL: auto (Standard) sucht die Lampe, COM6 oder /dev/ttyUSB0 legt sie fest, off schaltet ab.
Solange die Bridge läuft, ist der Anschluss belegt: zum Flashen die Bridge kurz beenden.
"""
from __future__ import annotations

import asyncio
import json
import logging
import time

log = logging.getLogger("agent_light")
BAUD = 115200
# USB-Chips der unterstützten Boards: CH340, CP210x, ESP32-C3 direkt
VIDS = {0x1A86, 0x10C4, 0x303A}
HELLO_S = 5       # so lange darf das Gerät für die Antwort brauchen (es startet evtl. gerade neu)
ASK_AGAIN_S = 60  # so lange einen Anschluss ohne Lampe in Ruhe lassen (vielleicht wird sie erst geflasht)
KEEPALIVE_S = 5   # das Gerät geht nach 30 s ohne Nachricht auf "offline"


def message(frame: dict) -> bytes:
    """Nur was die Lampe braucht. Projektnamen und Quellen bleiben auf dem PC."""
    slim = {"v": frame["v"], "type": "frame", "light": frame["light"], "sound": frame["sound"]}
    return json.dumps(slim, separators=(",", ":")).encode() + b"\n"


def parse_hello(line: bytes) -> dict | None:
    """Antwort des Geräts erkennen. Alles andere (Log-Zeilen, Bootmeldungen) ist None."""
    try:
        d = json.loads(line)
    except ValueError:
        return None
    if not isinstance(d, dict) or d.get("type") != "hello":
        return None
    return {k: d.get(k) for k in ("device", "id", "fw", "leds", "mode")}


def candidates(setting: str) -> list[str]:
    from serial.tools import list_ports
    if setting != "auto":
        return [setting]
    return sorted(p.device for p in list_ports.comports() if p.vid in VIDS)


def open_port(name: str):
    import serial
    s = serial.Serial()
    s.port, s.baudrate, s.timeout, s.write_timeout = name, BAUD, 0.2, 2
    s.dtr = s.rts = False   # sonst startet das Öffnen den ESP neu
    s.open()
    return s


class SerialLamp:
    def __init__(self, hub, setting: str = "auto", opener=open_port, finder=candidates):
        self.hub, self.setting = hub, setting
        self.opener, self.finder = opener, finder
        self.strangers: dict[str, float] = {}   # Anschluss ohne Lampe -> ab wann wieder fragen
        self.warned: set[str] = set()           # Anschlüsse, deren Fehler schon im Log steht

    def _handshake(self, port) -> dict | None:
        end = time.monotonic() + HELLO_S
        while time.monotonic() < end:
            port.write(b'\n{"type":"hello?"}\n')
            asked = time.monotonic()
            while time.monotonic() - asked < 1:
                hello = parse_hello(port.readline())
                if hello:
                    return hello
        return None

    async def _serve(self, port) -> None:
        last, sent = b"", 0.0
        while True:
            msg = message(self.hub.engine.frame(bump=False))
            if msg != last or time.monotonic() - sent > KEEPALIVE_S:
                await asyncio.to_thread(port.write, msg)
                last, sent = msg, time.monotonic()
            if port.in_waiting:            # Log-Zeilen des Geräts wegräumen
                port.read(port.in_waiting)
            await asyncio.sleep(0.1)

    async def try_once(self, name: str) -> None:
        """Einen Anschluss öffnen und bedienen, bis das Kabel gezogen wird."""
        port = await asyncio.to_thread(self.opener, name)
        try:
            hello = await asyncio.to_thread(self._handshake, port)
            if not hello:
                self.strangers[name] = time.monotonic() + ASK_AGAIN_S
                return
            log.warning("Lampe per USB verbunden: %s an %s", hello.get("id"), name)
            self.warned.discard(name)
            self.hub.devices[self] = {**hello, "port": name}
            await self._serve(port)
        finally:
            self.hub.devices.pop(self, None)
            port.close()

    async def run_forever(self) -> None:
        while True:
            await self.round()
            await asyncio.sleep(2)

    async def round(self) -> None:
        """Alle Anschlüsse einmal durchgehen. Ein belegter Anschluss hält die anderen nicht auf."""
        names = await asyncio.to_thread(self.finder, self.setting)
        self.strangers = {n: t for n, t in self.strangers.items()   # neu eingesteckt: wieder fragen
                          if n in names and t > time.monotonic()}
        for name in names:
            if name in self.strangers and self.setting == "auto":
                continue
            try:
                await self.try_once(name)
            except OSError as e:               # SerialException: Kabel gezogen oder Anschluss belegt
                if name not in self.warned:    # nur einmal melden, versucht wird es weiter
                    self.warned.add(name)
                    log.warning("USB-Lampe an %s nicht erreichbar (Kabel gezogen oder Anschluss belegt?): %s",
                                name, e)
