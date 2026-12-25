"""Fragt GitHub Actions regelmäßig ab und meldet Build-Zustände.

Warum Polling statt Webhook? Webhooks bräuchten eine öffentlich erreichbare
Adresse. Polling funktioniert hinter jedem Heimrouter.
Ohne Token erlaubt GitHub 60 Anfragen/Stunde (reicht für 1 Repo alle 90 s),
mit Token (fine-grained, nur "Actions: read") 5000/Stunde.
"""
from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field

import httpx

log = logging.getLogger("agent_light.github")
API = "https://api.github.com"


@dataclass
class Run:
    id: int
    repo: str
    status: str          # queued, in_progress, completed, ...
    conclusion: str | None  # success, failure, cancelled, ...
    name: str
    branch: str
    sha: str
    url: str


WORST = ["ci_failed", "ci_running", "ci_passed"]  # Reihenfolge: was am wichtigsten ist


def run_state(run: Run) -> str | None:
    if run.status != "completed":
        return "ci_running"
    if run.conclusion == "success":
        return "ci_passed"
    if run.conclusion in ("failure", "timed_out", "startup_failure"):
        return "ci_failed"
    return None  # cancelled/skipped: nichts anzeigen


@dataclass
class GitHubPoller:
    repos: list[str]
    on_state: Callable[[str, str, str], None]                 # (source, state, detail)
    on_failure: Callable[[Run], Awaitable[None]] | None = None  # z.B. KI-Analyse starten
    token: str = ""
    interval_s: float = 30
    branch: str = ""  # leer = alle Branches
    client: httpx.AsyncClient | None = None
    _seen: dict[str, tuple[int, str]] = field(default_factory=dict)
    _tasks: set = field(default_factory=set)  # Referenzen halten, sonst kann asyncio Tasks verwerfen

    def headers(self) -> dict:
        h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
             "User-Agent": "agent-light"}
        if self.token:
            h["Authorization"] = f"Bearer {self.token}"
        return h

    async def latest_run(self, repo: str) -> Run | None:
        """Neuester Commit zählt. Hat er mehrere Workflows (z.B. Lint + Tests), gewinnt der schlechteste."""
        c = self.client or httpx.AsyncClient(timeout=10)
        params = {"per_page": 10, **({"branch": self.branch} if self.branch else {})}
        try:
            r = await c.get(f"{API}/repos/{repo}/actions/runs", params=params, headers=self.headers())
            r.raise_for_status()
            runs = r.json().get("workflow_runs", [])
        finally:
            if self.client is None:
                await c.aclose()
        if not runs:
            return None
        sha = runs[0].get("head_sha", "")
        cands = [Run(w["id"], repo, w["status"], w.get("conclusion"), w.get("name", ""),
                     w.get("head_branch", ""), w.get("head_sha", "")[:7], w.get("html_url", ""))
                 for w in runs if w.get("head_sha", "") == sha]

        def rank(run: Run) -> int:
            st = run_state(run)
            return WORST.index(st) if st in WORST else len(WORST)
        return min(cands, key=rank)

    async def poll_once(self) -> None:
        for repo in self.repos:
            try:
                run = await self.latest_run(repo)
            except Exception as e:  # Netz weg, Rate-Limit, ...
                log.warning("GitHub %s: %s", repo, e)
                continue
            if run is None:
                continue
            state = run_state(run)
            key = (run.id, f"{run.status}/{run.conclusion}")
            if self._seen.get(repo) == key:
                continue
            first = repo not in self._seen
            self._seen[repo] = key
            if state is None:  # abgebrochen/übersprungen: Anzeige löschen
                self.on_state(f"ci:{repo}", "idle", "")
                continue
            if first and state == "ci_passed":
                # Beim Start alte grüne Runs nicht neu "feiern"
                continue
            self.on_state(f"ci:{repo}", state, f"{run.name} @ {run.branch} ({run.sha})")
            # Rot beim Start: anzeigen (main ist ja kaputt), aber nicht erneut analysieren
            if state == "ci_failed" and self.on_failure and not first:
                t = asyncio.create_task(self.on_failure(run))
                self._tasks.add(t)
                t.add_done_callback(self._tasks.discard)

    async def run_forever(self) -> None:
        while True:
            await self.poll_once()
            await asyncio.sleep(self.interval_s)


async def fetch_failed_log(run: Run, token: str = "", max_chars: int = 60_000) -> str:
    """Holt die Logs der fehlgeschlagenen Jobs eines Runs (Text, gekürzt)."""
    h = {"Accept": "application/vnd.github+json", "User-Agent": "agent-light"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as c:
        jr = await c.get(f"{API}/repos/{run.repo}/actions/runs/{run.id}/jobs", headers=h)
        jr.raise_for_status()
        jobs = jr.json().get("jobs", [])
        out = []
        for j in jobs:
            if j.get("conclusion") != "failure":
                continue
            # Job-Logs sind ohne Token bei öffentlichen Repos nicht abrufbar -> Fallback Step-Namen
            r = await c.get(f"{API}/repos/{run.repo}/actions/jobs/{j['id']}/logs", headers=h)
            steps = [s["name"] for s in j.get("steps", []) if s.get("conclusion") == "failure"]
            out.append(f"### Job {j['name']} (fehlgeschlagene Steps: {', '.join(steps)})\n")
            if r.status_code == 200:
                out.append(r.text[-max_chars:])
        return "\n".join(out)[-max_chars:]
