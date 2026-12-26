"""Einstellseite: Helligkeit, Nachtmodus, Schutz im Heimnetz."""
import json
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from agent_light.engine import Engine
from agent_light.server import create_app
from agent_light.settings import Settings, Werte, ist_nacht
from agent_light.settings_page import im_heimnetz, phone_key

TOKEN = "geheim123"
PC = ("127.0.0.1", 50000)
HANDY = ("192.168.1.42", 50000)


def app(settings=None, token=TOKEN):
    return create_app(Engine(), token=token, tick_s=0, provider=None, repos=[], settings=settings or Settings())


def am_pc(a):
    return TestClient(a, client=PC, base_url="http://localhost:8787")


def am_handy(a, key=None):
    c = TestClient(a, client=HANDY, base_url="http://192.168.1.10:8787")
    if key:
        c.headers["Authorization"] = f"Bearer {key}"
    return c


def brightness(c):
    return c.get("/state", headers={"Authorization": f"Bearer {TOKEN}"}).json()["frame"]["light"]["brightness"]


# ---------- Rechnen ----------

@pytest.mark.parametrize("von,bis,uhr,nacht", [
    ("22:00", "07:00", "23:30", True), ("22:00", "07:00", "03:00", True),
    ("22:00", "07:00", "07:00", False), ("22:00", "07:00", "12:00", False),
    ("13:00", "15:00", "14:00", True), ("13:00", "15:00", "15:30", False),
    ("08:00", "08:00", "08:00", False),
])
def test_nacht_auch_ueber_mitternacht(von, bis, uhr, nacht):
    w = Werte(night=True, night_from=von, night_to=bis)
    assert ist_nacht(w, datetime.strptime(uhr, "%H:%M").time()) is nacht


def test_faktor_tags_und_nachts():
    t = [datetime(2026, 12, 25, 12, 0)]
    s = Settings(now=lambda: t[0])
    s.update(Werte(brightness=0.5, night=True, night_brightness=0.3))
    assert s.factor() == 0.5
    t[0] = datetime(2026, 12, 25, 23, 0)
    assert s.factor() == 0.3 and s.as_dict()["night_now"]


def test_engine_dimmt_alle_zustaende_gleich():
    e = Engine(dim=lambda: 0.5)
    e.set("agent:x", "agent_waiting")
    assert e.frame()["light"]["brightness"] == 0.5
    e.set("agent:x", "agent_working")
    assert e.frame()["light"]["brightness"] == 0.125


def test_speichern_und_laden(tmp_path):
    p = str(tmp_path / "settings.json")
    Settings(p).update(Werte(brightness=0.4))
    assert Settings(p).werte.brightness == 0.4
    assert json.loads(open(p, encoding="utf-8").read())["brightness"] == 0.4


def test_kaputte_datei_gibt_standard(tmp_path):
    p = tmp_path / "settings.json"
    p.write_text("{kaputt", encoding="utf-8")
    assert Settings(str(p)).werte == Werte()
    p.write_text('{"brightness": 7}', encoding="utf-8")
    assert Settings(str(p)).werte == Werte()


def test_fehler_beim_speichern_aendert_nichts(tmp_path):
    s = Settings(str(tmp_path / "fehlt" / "settings.json"))
    with pytest.raises(OSError):
        s.update(Werte(brightness=0.5))
    assert s.werte.brightness == 1.0


def test_heimnetz():
    for ok in ("127.0.0.1", "::1", "192.168.0.5", "10.1.2.3", "172.16.0.9", "fe80::1", "::ffff:192.168.1.2"):
        assert im_heimnetz(ok), ok
    for nein in ("8.8.8.8", "2001:4860::1", "testclient", ""):
        assert not im_heimnetz(nein), nein


# ---------- Server ----------

def test_pc_stellt_ohne_schluessel_ein_und_lampe_wird_dunkler():
    a = app()
    c = am_pc(a)
    assert c.get("/settings").json()["brightness"] == 1.0
    c.post("/events", json={"source": "agent:x", "state": "agent_waiting"})
    assert brightness(c) == 1.0
    r = c.put("/settings", json={**Werte().model_dump(), "brightness": 0.3})
    assert r.status_code == 200 and r.json()["factor"] == 0.3
    assert brightness(c) == 0.3


def test_handy_braucht_schluessel_aus_dem_qr():
    a = app()
    assert am_handy(a).get("/settings").status_code == 401
    assert am_handy(a, "falsch").get("/settings").status_code == 401
    h = am_handy(a, phone_key(TOKEN))
    assert h.get("/settings").status_code == 200
    assert h.put("/settings", json={**Werte().model_dump(), "brightness": 0.5}).status_code == 200


def test_handy_schluessel_darf_nur_einstellen():
    h = am_handy(app(), phone_key(TOKEN))
    assert h.post("/events", json={"source": "x", "state": "ci_failed"}).status_code == 401
    assert h.post("/reset").status_code == 401
    assert h.get("/devices").status_code == 401


def test_aus_dem_internet_gesperrt():
    a = app()
    c = TestClient(a, client=("8.8.8.8", 1), base_url="http://192.168.1.10:8787")
    c.headers["Authorization"] = f"Bearer {TOKEN}"   # selbst mit dem richtigen Token
    assert c.get("/settings").status_code == 403
    assert c.get("/einstellen").status_code == 403


def test_qr_nur_am_pc(monkeypatch):
    monkeypatch.delenv("AGENT_LIGHT_HOST", raising=False)
    monkeypatch.setattr("agent_light.settings_page.local_ip", lambda: "192.168.1.10")
    a = app()
    q = am_pc(a).get("/settings/qr").json()
    assert q["lan"] and q["url"] == f"http://192.168.1.10:8787/einstellen#k={phone_key(TOKEN)}"
    assert q["svg"].startswith("<svg")
    assert am_handy(a, TOKEN).get("/settings/qr").status_code == 403
    # fremde Webseite im Browser am PC bekommt den QR (und damit den Schlüssel) nicht
    fremd = am_pc(a)
    assert fremd.get("/settings/qr", headers={"Origin": "https://boese.example"}).status_code == 403
    assert TestClient(a, client=PC, base_url="http://rebind.example:8787").get("/settings/qr").status_code == 403


def test_kein_qr_wenn_bridge_nur_lokal_lauscht(monkeypatch):
    monkeypatch.setattr("agent_light.settings_page.local_ip", lambda: "192.168.1.10")
    monkeypatch.setenv("AGENT_LIGHT_HOST", "127.0.0.1")
    q = am_pc(app()).get("/settings/qr").json()
    assert q["lan"] is False and q["svg"] == ""


def test_ungueltige_werte_abgelehnt():
    c = am_pc(app())
    for falsch in ({"brightness": 0}, {"brightness": 0.1}, {"brightness": 2},
                   {"night_from": "25:00"}, {"night_to": "7 Uhr"}):
        assert c.put("/settings", json={**Werte().model_dump(), **falsch}).status_code == 422, falsch


def test_seite_wird_ausgeliefert():
    r = am_handy(app()).get("/einstellen")
    assert r.status_code == 200 and "Helligkeit" in r.text
    assert r.headers["cache-control"] == "no-store"


def test_neues_token_macht_alten_qr_ungueltig():
    assert phone_key("a") != phone_key("b") and len(phone_key("a")) == 24


def test_qr_skaliert_mit_der_seite():
    """Feste width/height im SVG schnitten den Code im Browser ab (nur Eckmuster sichtbar)."""
    from agent_light.settings_page import qr_svg
    kopf = qr_svg("http://192.168.1.10:8787/einstellen#k=abc").split(">", 1)[0]
    assert "viewBox=" in kopf and "width=" not in kopf and "height=" not in kopf
