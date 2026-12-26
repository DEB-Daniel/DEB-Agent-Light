"""Einstellseite fürs Handy: /einstellen.

Sicherheit, kurz:
- Nur aus dem Heimnetz (private IP-Adressen). Aus dem Internet antwortet die Seite nicht.
- Vom PC selbst geht alles ohne Schlüssel (wie bei den Hooks).
- Das Handy bekommt per QR-Code einen eigenen Schlüssel. Der darf NUR die Einstellungen
  ändern, nicht das Licht steuern oder Geräte koppeln. Er wird aus dem Token abgeleitet:
  neues Token in .env = alter QR-Code ungültig.
- Der QR-Code selbst ist nur am PC abrufbar, nie aus dem WLAN.
"""
from __future__ import annotations

import hashlib
import hmac
import io
import ipaddress
import os
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

from .discovery import local_ip
from .settings import Settings, Werte

PAGE = Path(__file__).resolve().parent / "web" / "einstellen.html"


def phone_key(token: str) -> str:
    """Schlüssel nur für die Einstellseite, aus dem Token abgeleitet."""
    return hmac.new(token.encode(), b"agent-light/einstellen", hashlib.sha256).hexdigest()[:24]


def im_heimnetz(host: str) -> bool:
    """Private IPv4 (192.168.x, 10.x, 172.16-31.x), localhost, link-local. Globale IPv6 zählt nicht."""
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        return False
    if ip.version == 6 and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_private or ip.is_loopback or ip.is_link_local


def qr_svg(text: str) -> str:
    import segno
    buf = io.BytesIO()
    # hell auf dunkel lesen viele Handys schlecht: QR klassisch dunkel auf weiß
    # omitsize: nur viewBox, keine feste Breite. Sonst schneidet CSS den Code ab, statt ihn zu skalieren.
    segno.make(text, error="m").save(buf, kind="svg", border=4, dark="#141316", light="#ffffff",
                                     xmldecl=False, svgns=True, omitsize=True)
    return buf.getvalue().decode()


def add_routes(app: FastAPI, settings: Settings, token: str, is_local_request, push) -> None:
    """is_local_request(request) -> bool: Anfrage kommt sicher von diesem PC (siehe server.check)."""
    key = phone_key(token) if token else ""

    def guard(request: Request, auth: str | None) -> None:
        host = request.client.host if request.client else ""
        if not im_heimnetz(host):
            raise HTTPException(403, "nur im Heimnetz")
        if not token or is_local_request(request):  # ohne Token (nur Tests): Heimnetz reicht
            return
        given = (auth or "").removeprefix("Bearer ").encode()
        if not (hmac.compare_digest(given, key.encode()) or hmac.compare_digest(given, token.encode())):
            raise HTTPException(401, "Schlüssel fehlt: QR-Code am PC neu scannen")

    @app.get("/einstellen")
    async def page(request: Request):
        if not im_heimnetz(request.client.host if request.client else ""):
            raise HTTPException(403, "nur im Heimnetz")
        # nie zwischenspeichern und den Schlüssel im Fragment nicht weitergeben
        return FileResponse(PAGE, headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

    @app.get("/settings")
    async def get_settings(request: Request, authorization: str | None = Header(None)):
        guard(request, authorization)
        return settings.as_dict()

    @app.put("/settings")
    async def put_settings(body: Werte, request: Request, authorization: str | None = Header(None)):
        guard(request, authorization)
        settings.update(body)
        await push()
        return settings.as_dict()

    @app.get("/settings/qr")
    async def qr(request: Request):
        # Nur am PC: wer den QR sieht, bekommt den Schlüssel
        if not is_local_request(request):
            raise HTTPException(403, "den QR-Code gibt es nur am PC")
        ip = local_ip()
        port = request.url.port or 80
        # Lauscht die Bridge nur auf diesem PC (AGENT_LIGHT_HOST=127.0.0.1), erreicht das Handy sie nicht:
        # dann kein QR-Code, sondern ein Hinweis auf der Seite.
        bind = os.environ.get("AGENT_LIGHT_HOST", "0.0.0.0")
        lan = not ip.startswith("127.") and bind not in ("127.0.0.1", "localhost", "::1")
        url = f"http://{ip}:{port}/einstellen" + (f"#k={key}" if key else "")
        return JSONResponse({"lan": lan, "url": url, "svg": qr_svg(url) if lan else ""},
                            headers={"Cache-Control": "no-store"})
