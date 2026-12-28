"""Baut aus einer Quelle pro Notebook die Aufgaben (3 Stufen) und die Lösung.

Quelle: quelle/NN_name.py. Zellen beginnen mit einer Zeile "# %% md" oder "# %% code".

Code-Zellen:
    zeile  # LÖSUNG     nur in der Lösung
    #? zeile            nur in den Aufgaben (alle Stufen), "#? " fällt weg
    #12? zeile          nur in Stufe 1 und 2 (Gerüst), #3? nur Stufe 3, allgemein #<Ziffern>?
Markdown-Zellen:
    TIPP: text          Stufe 1 und Lösung offen, Stufe 2 und 3 aufklappbar
    ANTWORT: text       Lösung: die Antwort. Aufgaben: "Deine Antwort: ???"
    [1] text            nur Stufe 1, ebenso [2], [3], [12], [23], [L] (nur Lösung)

Aufruf: python werkzeug/bauen.py ZIEL   (schreibt ZIEL/notebooks/... und ZIEL/loesungen/...)
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

import nbformat

HIER = Path(__file__).resolve().parents[1]
STUFEN = {1: "1-einfach", 2: "2-normal", 3: "3-schwer"}
CODE_NUR = re.compile(r"^(\s*)#([123]*|L)\?\s?(.*)$")
MD_NUR = re.compile(r"^\[([123]+|L)\]\s?(.*)$")


def zellen(text: str) -> list[tuple[str, list[str]]]:
    out: list[tuple[str, list[str]]] = []
    for zeile in text.splitlines():
        if zeile.startswith("# %% "):
            out.append((zeile[5:].strip(), []))
        elif out:
            out[-1][1].append(zeile)
    return [(art, _trim(z)) for art, z in out]


def _trim(z: list[str]) -> list[str]:
    while z and not z[0].strip():
        z.pop(0)
    while z and not z[-1].strip():
        z.pop()
    return z


def gilt(auswahl: str, stufe: int | str) -> bool:
    """auswahl "" = alle Aufgaben-Stufen, "L" = nur Lösung, sonst Ziffern der Stufen."""
    if auswahl == "":
        return stufe != "L"
    if auswahl == "L":
        return stufe == "L"
    return str(stufe) in auswahl


def code(z: list[str], stufe: int | str) -> list[str]:
    out = []
    for zeile in z:
        if zeile.rstrip().endswith("# LÖSUNG"):
            if stufe == "L":
                out.append(zeile.rstrip()[: -len("# LÖSUNG")].rstrip())
            continue
        m = CODE_NUR.match(zeile)
        if m:
            if gilt(m.group(2), stufe):
                out.append(m.group(1) + m.group(3))
            continue
        out.append(zeile)
    return out


def md(z: list[str], stufe: int | str) -> list[str]:
    out = []
    for zeile in z:
        m = MD_NUR.match(zeile)
        if m:
            if gilt(m.group(1), stufe):
                out.append(m.group(2))
            continue
        if zeile.startswith("TIPP:"):
            tipp = zeile[5:].strip()
            if stufe in (1, "L"):
                out.append(f"> **Tipp:** {tipp}")
            else:
                out += ["<details><summary>Tipp</summary>", "", tipp, "", "</details>"]
            continue
        if zeile.startswith("ANTWORT:"):
            out.append(f"> **Antwort:** {zeile[8:].strip()}" if stufe == "L" else "> **Deine Antwort:** ???")
            continue
        out.append(zeile)
    return out


def notebook(quelle: Path, stufe: int | str) -> nbformat.NotebookNode:
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
    nb.metadata["language_info"] = {"name": "python"}
    for art, z in zellen(quelle.read_text(encoding="utf-8")):
        if art == "md":
            text = "\n".join(md(z, stufe)).strip()
            if stufe == "L":   # Lösungen liegen eine Ebene höher und heißen *_loesung.ipynb
                text = re.sub(r"\]\((\d\d_\w+)\.ipynb\)", r"](\1_loesung.ipynb)", text).replace("](../../", "](../")
            if text:
                nb.cells.append(nbformat.v4.new_markdown_cell(text))
        else:
            text = "\n".join(code(z, stufe)).strip()
            if text:
                nb.cells.append(nbformat.v4.new_code_cell(text))
    for i, c in enumerate(nb.cells):
        c["id"] = f"z{i:02d}"
    return nb


def bauen(ziel: Path) -> list[Path]:
    geschrieben = []
    quellen = sorted((HIER / "quelle").glob("[0-9][0-9]_*.py"))
    for stufe, ordner in [*STUFEN.items(), ("L", "loesungen")]:
        basis = ziel / ("loesungen" if stufe == "L" else f"notebooks/{ordner}")
        basis.mkdir(parents=True, exist_ok=True)
        shutil.copy(HIER / "quelle" / "helfer.py", basis / "helfer.py")
        shutil.copytree(HIER / "quelle" / "daten", basis / "daten", dirs_exist_ok=True)
        for q in quellen:
            name = q.stem + ("_loesung" if stufe == "L" else "") + ".ipynb"
            nbformat.write(notebook(q, stufe), basis / name)
            geschrieben.append(basis / name)
    return geschrieben


if __name__ == "__main__":
    ziel = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
    for p in bauen(ziel):
        print(p)
