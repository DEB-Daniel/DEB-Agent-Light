"""Einstellungen, die man am Handy ändern kann: Helligkeit und Nachtmodus.

Die Lichtsprache (states.py) bleibt, wie sie ist. Die Einstellungen sind nur ein Faktor
obendrauf: 50 % Helligkeit halbiert jeden Zustand, das Verhältnis zwischen "wartet" und
"arbeitet" bleibt gleich. Gespeichert wird in bridge/settings.json.
"""
from __future__ import annotations

import json
import logging
import os
from datetime import datetime, time

from pydantic import BaseModel, Field, ValidationError

log = logging.getLogger("agent_light")

UHRZEIT = r"^([01]\d|2[0-3]):[0-5]\d$"
# Nicht dunkler als 25 %: Die Firmware hebt alles unter 3 % auf 3 % an (main.cpp). Bei weniger
# sähen "arbeitet" und "Build läuft" gleich aus wie "Ruhe".
MIN = 0.25


class Werte(BaseModel):
    brightness: float = Field(1.0, ge=MIN, le=1.0)        # Gesamthelligkeit
    night: bool = False                                   # Nachtmodus an?
    night_from: str = Field("22:00", pattern=UHRZEIT)     # ab wann gedimmt wird
    night_to: str = Field("07:00", pattern=UHRZEIT)       # bis wann
    night_brightness: float = Field(0.3, ge=MIN, le=1.0)  # Helligkeit in der Nacht


def _uhr(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


def ist_nacht(w: Werte, jetzt: time) -> bool:
    """Auch über Mitternacht (22:00 bis 07:00). Gleiche Zeiten heißen: nie."""
    von, bis = _uhr(w.night_from), _uhr(w.night_to)
    if von == bis:
        return False
    if von < bis:
        return von <= jetzt < bis
    return jetzt >= von or jetzt < bis


class Settings:
    def __init__(self, path: str | None = None, now=datetime.now):
        self.path, self.now = path, now
        self.werte = self._laden()

    def _laden(self) -> Werte:
        if not self.path or not os.path.exists(self.path):
            return Werte()
        try:
            with open(self.path, encoding="utf-8") as f:
                return Werte(**json.load(f))
        except (OSError, ValueError, TypeError, ValidationError) as e:
            # kaputte Datei: lieber Standard als gar kein Licht
            log.warning("%s nicht lesbar, nehme Standardwerte: %s", self.path, e)
            return Werte()

    def update(self, neu: Werte) -> Werte:
        if self.path:
            tmp = self.path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(neu.model_dump(), f, indent=2)
            os.replace(tmp, self.path)  # nie eine halb geschriebene Datei
        self.werte = neu  # erst nach dem Speichern, sonst gilt nach einem Fehler ein Wert, der nirgends steht
        return neu

    def nacht(self) -> bool:
        return self.werte.night and ist_nacht(self.werte, self.now().time())

    def factor(self) -> float:
        """Faktor für die Helligkeit jedes Zustands, gerade jetzt."""
        return self.werte.night_brightness if self.nacht() else self.werte.brightness

    def as_dict(self) -> dict:
        return {**self.werte.model_dump(), "night_now": self.nacht(), "factor": self.factor()}
