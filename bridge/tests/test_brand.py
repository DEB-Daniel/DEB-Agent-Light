"""Alle Seiten nutzen dieselben Farben wie docs/brand/tokens.css."""
import re
from pathlib import Path

from agent_light.states import LILA, LOOKS

ROOT = Path(__file__).resolve().parents[2]
TOKENS = (ROOT / "docs/brand/tokens.css").read_text(encoding="utf-8")
SEITEN = ["simulator/index.html", "firmware/web/index.html", "docs/site/index.html", "docs/site/nfc/index.html",
          "bridge/agent_light/web/einstellen.html"]


def werte(css: str) -> dict[str, str]:
    return {k: v.lower() for k, v in re.findall(r"--([a-z0-9-]+):\s*([^;}\s]+)", css)}


T = werte(TOKENS)


def test_seiten_haben_dieselben_farben():
    for seite in SEITEN:
        root = re.search(r":root\{([^}]*)\}", (ROOT / seite).read_text(encoding="utf-8")).group(1)
        for name, wert in werte(root).items():
            # falls eine Seite hell und dunkel kann: light-dark(hell,dunkel)
            m = re.match(r"light-dark\((#[0-9a-f]+),(#[0-9a-f]+)\)", wert)
            if m:
                assert m.group(1) == T.get(f"{name}-hell", T[name]), (seite, name)
                assert m.group(2) == T[name], (seite, name)
            elif name in T:
                assert wert == T[name], (seite, name)


def test_lichtfarben_wie_firmware():
    assert T["licht-lila"] == LILA.lower()
    licht = {v for k, v in T.items() if k.startswith("licht-")}
    for name, look in LOOKS.items():
        if name != "offline":
            assert look.color.lower() in licht, name


def test_schrift_liegt_im_repo():
    for datei in ("D-DIN.otf", "D-DIN-Bold.otf", "D-DINCondensed-Bold.otf", "OFL.txt"):
        assert (ROOT / "docs/site/fonts" / datei).exists(), datei
