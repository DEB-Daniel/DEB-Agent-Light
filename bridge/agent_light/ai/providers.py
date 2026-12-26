"""Austauschbare KI-Anbieter. Standard ist Ollama: lokal, kostenlos, kein Key.

Auswahl per Umgebungsvariable AGENT_LIGHT_LLM:
  ollama  (Standard)  OLLAMA_URL, OLLAMA_MODEL         kostenlos, lokal
  gemini              GEMINI_API_KEY, GEMINI_MODEL     Gratis-Kontingent von Google
  openai              OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
                      (auch für LM Studio, Groq o.ä. mit OpenAI-kompatibler API)
  claude              ANTHROPIC_API_KEY, CLAUDE_MODEL  kostenpflichtig, optional
  off                 keine KI-Analyse
Modellnamen ändern sich schnell: Standardwerte bei Bedarf per Variable überschreiben.
"""
from __future__ import annotations

import os
from typing import Protocol

import httpx


class Provider(Protocol):
    name: str
    async def complete(self, system: str, prompt: str, schema: dict) -> str: ...


class Ollama:
    name = "ollama"

    def __init__(self, url: str | None = None, model: str | None = None):
        self.url = (url or os.environ.get("OLLAMA_URL", "http://localhost:11434")).rstrip("/")
        self.model = model or os.environ.get("OLLAMA_MODEL", "qwen2.5:3b")

    async def complete(self, system, prompt, schema):
        async with httpx.AsyncClient(timeout=180) as c:
            r = await c.post(f"{self.url}/api/chat", json={
                "model": self.model, "stream": False, "format": schema,  # Ollama erzwingt das Schema
                "options": {"temperature": 0},
                "messages": [{"role": "system", "content": system},
                             {"role": "user", "content": prompt}]})
            r.raise_for_status()
            return r.json()["message"]["content"]


class Gemini:
    name = "gemini"

    def __init__(self):
        self.key = os.environ["GEMINI_API_KEY"]
        # Nachfolger von 2.5 Flash (abgekündigt, seit 1.12.2026 umgeleitet). Stärker und auch gratis: gemini-helium
        self.model = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

    async def complete(self, system, prompt, schema):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(url, headers={"x-goog-api-key": self.key}, json={
                "systemInstruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": prompt}]}],
                # ohne temperature: ab Gemini 3.5 veraltet, neue Modelle dürfen sie ablehnen
                "generationConfig": {"responseMimeType": "application/json"}})
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]


class OpenAICompat:
    name = "openai"

    def __init__(self):
        self.key = os.environ.get("OPENAI_API_KEY", "")
        self.base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    async def complete(self, system, prompt, schema):
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(f"{self.base}/chat/completions",
                             headers={"Authorization": f"Bearer {self.key}"} if self.key else {},
                             json={"model": self.model, "temperature": 0,
                                   "response_format": {"type": "json_object"},
                                   "messages": [{"role": "system", "content": system},
                                                {"role": "user", "content": prompt}]})
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]


class Claude:
    name = "claude"

    def __init__(self):
        self.key = os.environ["ANTHROPIC_API_KEY"]
        self.model = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")

    async def complete(self, system, prompt, schema):
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post("https://api.anthropic.com/v1/messages",
                             headers={"x-api-key": self.key, "anthropic-version": "2023-06-01"},
                             json={"model": self.model, "max_tokens": 1024, "system": system,
                                   "messages": [{"role": "user", "content": prompt}]})
            r.raise_for_status()
            return "".join(b.get("text", "") for b in r.json()["content"])


class Fake:
    """Für Tests und Demos ohne Modell: gibt vorbereitete Antworten zurück."""
    name = "fake"

    def __init__(self, answers: list[str]):
        self.answers, self.calls = list(answers), []

    async def complete(self, system, prompt, schema):
        self.calls.append(prompt)
        return self.answers.pop(0)


def from_env() -> Provider | None:
    kind = os.environ.get("AGENT_LIGHT_LLM", "ollama").lower()
    return {"ollama": Ollama, "gemini": Gemini, "openai": OpenAICompat,
            "claude": Claude}.get(kind, lambda: None)()
