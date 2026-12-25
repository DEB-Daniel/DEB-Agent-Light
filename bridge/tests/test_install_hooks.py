import json
from pathlib import Path

from agent_light import install_hooks as ih

EXAMPLE = Path(__file__).resolve().parents[2] / "examples" / "claude-settings.json"


def test_example_file_matches_generator():
    assert json.loads(EXAMPLE.read_text(encoding="utf-8")) == ih.example()


def test_install_keeps_foreign_settings_and_is_idempotent():
    mine = {"theme": "dark", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "notify-send fertig"}]}]}}
    s, n = ih.install(mine)
    assert n == len(ih.EVENTS) and s["theme"] == "dark"
    assert {"type": "command", "command": "notify-send fertig"} in [h for g in s["hooks"]["Stop"] for h in g["hooks"]]
    s2, n2 = ih.install(s)
    assert n2 == 0 and s2 == s


def test_remove_leaves_only_foreign_hooks():
    mine = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "x"}]}]}}
    s, _ = ih.install(mine)
    back, n = ih.remove(s)
    assert n == len(ih.EVENTS) and back == mine


def test_cli_writes_backup(tmp_path, capsys):
    target = tmp_path / ".claude" / "settings.local.json"
    target.parent.mkdir()
    target.write_text('{"model": "opus"}', encoding="utf-8")
    ih.main(["--project", str(tmp_path)])
    assert json.loads(target.read_text(encoding="utf-8"))["model"] == "opus"
    assert (tmp_path / ".claude" / "settings.local.json.bak").exists()
    ih.main(["--project", str(tmp_path)])
    assert "Nichts zu tun" in capsys.readouterr().out


def test_gemini_install_uses_relay_and_keeps_foreign(tmp_path):
    mine = {"hooks": {"AfterAgent": [{"hooks": [{"type": "command", "command": "say fertig"}]}]}}
    s, n = ih.install(mine, gemini=True)
    assert n == 7 and "gemini_relay.py" in s["hooks"]["BeforeTool"][0]["hooks"][0]["command"]
    assert ih.install(s, gemini=True)[1] == 0
    back, removed = ih.remove(s, gemini=True)
    assert removed == 7 and back == mine
    ih.main(["--gemini", "--project", str(tmp_path)])
    assert (tmp_path / ".gemini" / "settings.json").exists()


def test_requirements_txt_matches_pyproject():
    """Ohne uv installiert man aus requirements.txt: beide Listen müssen gleich bleiben."""
    import re
    import tomllib
    root = Path(__file__).resolve().parents[2]
    proj = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]["dependencies"]
    req = [ln.strip() for ln in (root / "bridge" / "requirements.txt").read_text(encoding="utf-8").splitlines()
           if ln.strip() and not ln.startswith("#")]
    name = lambda d: re.split(r"[<>=\[ ]", d)[0].lower()  # noqa: E731
    assert {name(d) for d in proj} <= {name(r) for r in req}
