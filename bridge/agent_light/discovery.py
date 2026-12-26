"""Die Bridge im WLAN ankündigen (mDNS / Bonjour), damit der ESP keine IP braucht.

Der ESP fragt nach dem Dienst "_agentlight._tcp" und findet so Adresse und Port.
Funktioniert in normalen Heimnetzen. In Uni- oder Firmennetzen ist mDNS oft
gesperrt, dann hilft weiter die feste IP in config.h.
"""
from __future__ import annotations

import asyncio
import logging
import socket

log = logging.getLogger("agent_light")
SERVICE = "_agentlight._tcp.local."


def local_ip() -> str:
    """IP-Adresse dieses PCs im Heimnetz (ohne dass Pakete rausgehen)."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


async def wait_for_network(pause_s: float = 3) -> None:
    """Beim Autostart läuft die Bridge oft schon, bevor das WLAN verbunden ist."""
    while local_ip().startswith("127."):
        await asyncio.sleep(pause_s)


async def announce(port: int):
    """Startet die Ankündigung. Gibt ein Objekt zum Beenden zurück (oder None)."""
    try:
        from zeroconf import ServiceInfo
        from zeroconf.asyncio import AsyncZeroconf
    except ImportError:
        log.info("zeroconf nicht installiert: Gerät braucht die feste IP in config.h")
        return None
    ip = local_ip()
    if ip.startswith("127."):
        return None
    name = socket.gethostname().split(".")[0][:30] or "bridge"
    info = ServiceInfo(SERVICE, f"Agent Light {name}.{SERVICE}", port=port,
                       addresses=[socket.inet_aton(ip)], properties={"v": "1"})
    zc = AsyncZeroconf()
    try:
        await zc.async_register_service(info)
    except Exception as e:  # z. B. kein Multicast erlaubt
        log.warning("mDNS-Ankündigung fehlgeschlagen: %s", e)
        await zc.async_close()
        return None
    log.info("Bridge im WLAN angekündigt: %s:%d (%s)", ip, port, SERVICE)

    async def stop():
        await zc.async_unregister_service(info)
        await zc.async_close()
    return stop
