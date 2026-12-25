"""Strukturierte Fehleranalyse: das Modell muss in ein festes JSON-Schema antworten.

Ablauf: Log vorfiltern -> Prompt mit Verlauf (Flaky-Gedächtnis) -> Modell ->
JSON gegen Schema prüfen -> bei Fehler einmal mit Fehlermeldung nachfragen.
"""
from __future__ import annotations

import json
from typing import Literal

import httpx
from pydantic import BaseModel, Field, ValidationError

from . import hints
from .logprep import extract
from .providers import Provider

Category = Literal["test_failure", "build_error", "lint", "flaky", "infra", "dependency", "unknown"]


class Analysis(BaseModel):
    category: Category
    confidence: float = Field(ge=0, le=1)
    summary: str = Field(description="Ein Satz auf Deutsch: was ist kaputt?")
    root_cause: str = Field(description="Wahrscheinliche Ursache, max. 2 Sätze")
    failing_test: str | None = None
    suspected_files: list[str] = []
    fix_suggestion: str = Field(description="Konkreter nächster Schritt")
    is_flaky: bool = False


SCHEMA = Analysis.model_json_schema()

SYSTEM = (
    "Du bist ein erfahrener CI-Ingenieur. Analysiere den fehlgeschlagenen Build. "
    "Antworte NUR mit JSON nach dem vorgegebenen Schema, Texte auf Deutsch, knapp.\n"
    "Kategorien:\n"
    "- test_failure: ein Test prüft etwas und das Ergebnis stimmt nicht\n"
    "- build_error: Code kompiliert nicht (Syntax, Typen, unbekannte Namen)\n"
    "- lint: Stil- oder Lint-Regel verletzt\n"
    "- dependency: Paket fehlt, Version nicht installierbar, Import eines nicht installierten Pakets\n"
    "- flaky: Test wackelt (Timing, Netzwerk-Timeout, bestand vorher ohne Codeänderung)\n"
    "- infra: Problem der CI-Umgebung (Speicher voll, Runner abgebrochen, Registry nicht erreichbar)\n"
    "- unknown: passt nicht\n"
    "Wenn 'Hinweise aus Regeln' angegeben sind, folge ihnen, außer das Log widerspricht klar. "
    "Erfinde keine Dateinamen, die nicht im Log stehen. Der Fix betrifft meist den Code, "
    "nicht den Test, außer der Test selbst ist offensichtlich falsch."
)


def build_prompt(log_excerpt: str, meta: str, history: str, rule_hints: str = "") -> str:
    return (f"Build: {meta}\n\nVerlauf dieses Repos:\n{history or 'keiner'}\n\n"
            + (f"Hinweise aus Regeln:\n{rule_hints}\n\n" if rule_hints else "")
            + f"Log-Auszug (vorgefiltert):\n```\n{log_excerpt}\n```\n\n"
            f"JSON-Schema:\n{json.dumps(SCHEMA, ensure_ascii=False)}")


def parse(text: str) -> Analysis:
    t = text.strip()
    if t.startswith("```"):
        t = t.strip("`").split("\n", 1)[1] if "\n" in t else t
        t = t.rsplit("```", 1)[0]
    start, end = t.find("{"), t.rfind("}")
    if start < 0 or end < 0:
        raise ValueError("keine JSON-Antwort")
    return Analysis.model_validate_json(t[start:end + 1])


async def analyze(provider: Provider, raw_log: str, meta: str = "", history: str = "",
                  retries: int = 1) -> Analysis:
    hits = hints.find(raw_log)
    prompt = build_prompt(extract(raw_log), meta, history, hints.describe(hits))
    last_err = ""
    for _ in range(retries + 1):
        p = prompt if not last_err else (
            prompt + f"\n\nDeine letzte Antwort war ungültig ({last_err}). Nur gültiges JSON!")
        try:
            text = await provider.complete(SYSTEM, p, SCHEMA)
        except httpx.HTTPError as e:  # z. B. Ollama läuft nicht
            last_err = f"KI nicht erreichbar: {type(e).__name__}"
            break
        try:
            a = parse(text)
            if a.category == "flaky":
                a.is_flaky = True
            if not a.failing_test:
                a.failing_test = hints.failing_test(raw_log)
            return a
        except (ValidationError, ValueError) as e:
            last_err = str(e)[:300]
    # KI unbrauchbar: wenigstens die Regel nutzen
    return Analysis(category=hits[0][0] if hits else "unknown", confidence=0.3 if hits else 0,
                    summary="KI nicht erreichbar oder Antwort nicht auswertbar.", root_cause=last_err,
                    failing_test=hints.failing_test(raw_log), is_flaky=bool(hits) and hits[0][0] == "flaky",
                    fix_suggestion="Log selbst ansehen.")
