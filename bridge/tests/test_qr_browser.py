"""Der QR-Code auf /einstellen muss im echten Browser lesbar sein, in schmalen und breiten Fenstern.

Läuft nur, wenn Playwright (mit Chromium) und zxing-cpp installiert sind, sonst übersprungen:
    uv run --with playwright --with zxing-cpp --with pillow pytest bridge/tests/test_qr_browser.py
Passt Playwrights Chromium nicht zur Version, mit CHROMIUM_PATH=/pfad/zu/chrome einen anderen nehmen.
"""
import io
import os
import socket
import threading
import time

import pytest

sync_api = pytest.importorskip("playwright.sync_api")
zxingcpp = pytest.importorskip("zxingcpp")
Image = pytest.importorskip("PIL.Image")

import uvicorn  # noqa: E402

from agent_light.engine import Engine  # noqa: E402
from agent_light.server import create_app  # noqa: E402
from agent_light.settings import Settings  # noqa: E402
from agent_light.settings_page import phone_key  # noqa: E402

TOKEN = "browsertest"


@pytest.fixture(scope="module")
def bridge(monkeypatch_module):
    monkeypatch_module.setenv("AGENT_LIGHT_HOST", "0.0.0.0")
    monkeypatch_module.setattr("agent_light.settings_page.local_ip", lambda: "192.168.1.10")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    app = create_app(Engine(), token=TOKEN, tick_s=0, provider=None, repos=[], settings=Settings())
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(50):
        if server.started:
            break
        time.sleep(0.1)
    yield port
    server.should_exit = True
    thread.join(10)   # sonst beendet sich Python, während uvloop noch läuft: Absturz (Code 139)
    assert not thread.is_alive()


@pytest.fixture(scope="module")
def monkeypatch_module():
    mp = pytest.MonkeyPatch()
    yield mp
    mp.undo()


@pytest.mark.parametrize("breite,hoehe", [(360, 780), (412, 915), (900, 1000), (1600, 1000)])
def test_qr_im_browser_lesbar(bridge, breite, hoehe):
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH") or None)
            page = browser.new_page(viewport={"width": breite, "height": hoehe})
            page.goto(f"http://localhost:{bridge}/einstellen")
            page.wait_for_selector("#qr svg", timeout=5000)
            bild = page.locator("#qr").screenshot()
            browser.close()
    except sync_api.Error as e:  # kein Chromium installiert
        pytest.skip(f"Chromium fehlt: {e}")
    funde = zxingcpp.read_barcodes(Image.open(io.BytesIO(bild)))
    assert [f.text for f in funde] == [f"http://192.168.1.10:{bridge}/einstellen#k={phone_key(TOKEN)}"]
    assert Image.open(io.BytesIO(bild)).width >= 120  # groß genug für die Handykamera
