"""Log-Vorverarbeitung: aus 10.000 Zeilen CI-Log die ~80 relevanten machen.

Das ist der eigentliche Trick bei kleinen lokalen Modellen: je weniger
Rauschen im Prompt, desto besser die Analyse und desto schneller/billiger.
"""
from __future__ import annotations

import re

ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z\s?")
SIGNAL = re.compile(
    r"(error|failed|failure|traceback|exception|assert|panic|fatal|"
    r"cannot find|not found|undefined|expected|E\s{2,}|✗|×|##\[error\])", re.I)


def clean(log: str) -> list[str]:
    out = []
    for line in log.splitlines():
        line = TS.sub("", ANSI.sub("", line)).rstrip()
        if line and not line.startswith("##[group]") and not line.startswith("##[endgroup]"):
            out.append(line)
    return out


def extract(log: str, context: int = 4, max_lines: int = 120) -> str:
    """Zeilen mit Fehlersignalen plus Kontext davor/danach, Lücken als '…'."""
    lines = clean(log)
    keep: set[int] = set()
    for i, line in enumerate(lines):
        if SIGNAL.search(line):
            keep.update(range(max(0, i - context), min(len(lines), i + context + 1)))
    if not keep:  # nichts gefunden: Ende des Logs ist meist am aussagekräftigsten
        keep = set(range(max(0, len(lines) - max_lines), len(lines)))
    idx = sorted(keep)
    # Wenn zu viel: die letzten Treffer bevorzugen (der finale Fehler steht am Ende)
    idx = idx[-max_lines:]
    out, prev = [], None
    for i in idx:
        if prev is not None and i != prev + 1:
            out.append("…")
        out.append(lines[i])
        prev = i
    return "\n".join(out)
