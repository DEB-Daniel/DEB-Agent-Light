"""Führt Notebooks aus und zählt grüne Haken (✓) und offene Punkte (✗).

    python werkzeug/fortschritt.py ORDNER [--streng]

--streng: jeder Fehler und jedes ✗ ist ein Fehlschlag (für die Lösungen).
Ohne --streng: nur eine Übersicht, z. B. für den Fortschritt in deinem Fork.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import nbformat
from nbclient import NotebookClient


def ausfuehren(pfad: Path) -> tuple[int, int, list[str]]:
    nb = nbformat.read(pfad, as_version=4)
    NotebookClient(nb, timeout=180, kernel_name="python3", allow_errors=True,
                   resources={"metadata": {"path": str(pfad.parent)}}).execute()
    haken, offen, fehler = 0, 0, []
    for zelle in nb.cells:
        for out in zelle.get("outputs", []):
            text = out.get("text", "") if out.get("output_type") == "stream" else ""
            haken += text.count("✓ ")
            offen += text.count("✗ ")
            if out.get("output_type") == "error":
                offen += 1
                fehler.append(f"{out.get('ename')}: {out.get('evalue', '')[:160]}")
    return haken, offen, fehler


def main() -> int:
    ordner = Path(sys.argv[1])
    streng = "--streng" in sys.argv
    gesamt_h = gesamt_o = 0
    schlecht = False
    zeilen = ["| Notebook | ✓ | offen |", "|---|---|---|"]
    for pfad in sorted(ordner.glob("[0-9][0-9]_*.ipynb")):
        h, o, f = ausfuehren(pfad)
        gesamt_h += h
        gesamt_o += o
        zeilen.append(f"| {pfad.stem} | {h} | {o} |")
        print(f"{pfad.name:32} ✓ {h:3}  offen {o:3}")
        for x in f:
            print("    ", x)
        if streng and (o or f):
            schlecht = True
    zeilen.append(f"| **Summe** | **{gesamt_h}** | **{gesamt_o}** |")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as s:
            s.write(f"## Fortschritt {ordner.name}\n\n" + "\n".join(zeilen) + "\n")
    print(f"\nSumme: ✓ {gesamt_h}, offen {gesamt_o}")
    return 1 if schlecht else 0


if __name__ == "__main__":
    sys.exit(main())
