"""Regeln vor der KI: bekannte Fehlermuster finden, bevor das Modell rät.

Der Laptop-Test hat gezeigt: ein kleines lokales Modell (qwen2.5:7b) erkennt
Test- und Build-Fehler gut, sagt aber nie 'dependency', 'flaky' oder 'infra'.
Für diese Fälle gibt es eindeutige Signalwörter. Die Regeln entscheiden nicht
allein, sie geben dem Modell einen Hinweis. So bleibt die KI für unbekannte
Fehler zuständig, und die bekannten werden zuverlässig.
"""
from __future__ import annotations

import re

from .logprep import clean

# (Kategorie, Muster, Begründung für das Modell)
RULES: list[tuple[str, re.Pattern, str]] = [
    ("dependency", re.compile(
        r"ModuleNotFoundError|No module named|Could not find a version that satisfies|"
        r"No matching distribution|ResolutionImpossible|npm ERR! (code )?E(RESOLVE|404|TARGET)|"
        r"Cannot find module '[^./]|Unknown package|failed to select a version|"
        r"UnknownPackageException|Could not resolve dependencies", re.I),
     "ein Paket fehlt oder lässt sich nicht installieren"),
    ("infra", re.compile(
        r"No space left on device|runner has received a shutdown signal|"
        r"Error response from daemon|toomanyrequests|rate limit exceeded|"
        r"The operation was canceled|lost communication with the server|"
        r"Killed\s*$|exit code 137|out of memory|ENOSPC", re.I | re.M),
     "Problem der CI-Umgebung (Speicher, Runner, Registry), nicht des Codes"),
    ("flaky", re.compile(
        r"passed in previous run|passed on retry|rerun|ConnectTimeout|ReadTimeout|"
        r"timed out|ETIMEDOUT|ECONNRESET|Connection reset|Temporary failure in name resolution", re.I),
     "typisch für wackelige Tests (Timing, Netzwerk), Code ist oft nicht schuld"),
]

# Name des fehlgeschlagenen Tests (pytest, jest, cargo, go)
TEST_NAME = [
    re.compile(r"^FAILED\s+\S+::(\S+)", re.M),
    re.compile(r"^\S+::(\S+)\s+FAILED", re.M),
    re.compile(r"^\s*●\s+(.+?)\s*$", re.M),
    re.compile(r"^test (\S+) \.\.\. FAILED", re.M),
    re.compile(r"^--- FAIL: (\S+)", re.M),
]


def find(log: str) -> list[tuple[str, str]]:
    """Alle Regel-Treffer als (Kategorie, Begründung), in Reihenfolge der Regeln."""
    return [(cat, why) for cat, pat, why in RULES if pat.search(log)]


def describe(hits: list[tuple[str, str]]) -> str:
    return "\n".join(f"- Muster für '{cat}': {why}" for cat, why in hits)


def failing_test(log: str) -> str | None:
    log = "\n".join(clean(log))  # ohne Zeitstempel und Farbcodes
    for pat in TEST_NAME:
        m = pat.search(log)
        if m:
            return m.group(1).strip()
    return None
