import asyncio

import httpx

from agent_light.sources.github_poll import GitHubPoller, Run, run_state


def mk_client(runs_seq):
    it = iter(runs_seq)

    def handler(req):
        return httpx.Response(200, json={"workflow_runs": [next(it)]})
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def wr(id, status, conclusion=None):
    return {"id": id, "status": status, "conclusion": conclusion, "name": "CI",
            "head_branch": "main", "head_sha": "abcdef123", "html_url": "u"}


def test_cancelled_clears_and_worst_workflow_wins():
    events = []

    def runs(*rs):
        return {"workflow_runs": list(rs)}
    seq = iter([runs(wr(5, "in_progress")),
                runs(wr(5, "completed", "cancelled")),
                runs(wr(7, "completed", "success"), wr(6, "completed", "failure"))])
    client = httpx.AsyncClient(transport=httpx.MockTransport(lambda r: httpx.Response(200, json=next(seq))))

    async def go():
        p = GitHubPoller(["a/b"], lambda *a: events.append(a[1]), client=client)
        p._seen["a/b"] = (0, "x")   # nicht der erste Durchlauf
        for _ in range(3):
            await p.poll_once()
    asyncio.run(go())
    assert events == ["ci_running", "idle", "ci_failed"]


def test_run_state():
    r = Run(1, "a/b", "in_progress", None, "", "", "", "")
    assert run_state(r) == "ci_running"
    r.status, r.conclusion = "completed", "failure"
    assert run_state(r) == "ci_failed"
    r.conclusion = "cancelled"
    assert run_state(r) is None


def test_poll_transitions_and_failure_callback():
    events, failures = [], []

    async def on_fail(run):
        failures.append(run.id)

    async def go():
        p = GitHubPoller(["a/b"], lambda *a: events.append(a), on_fail,
                         client=mk_client([wr(1, "completed", "success"),   # alt beim Start: still
                                           wr(2, "in_progress"),
                                           wr(2, "in_progress"),            # unverändert: still
                                           wr(2, "completed", "failure")]))
        for _ in range(4):
            await p.poll_once()
        await asyncio.sleep(0)
    asyncio.run(go())
    assert [e[1] for e in events] == ["ci_running", "ci_failed"]
    assert events[0][0] == "ci:a/b"
    assert failures == [2]


def test_red_on_start_is_shown_but_not_analyzed():
    events, failures = [], []

    async def on_failure(run):
        failures.append(run)

    async def go():
        p = GitHubPoller(["a/b"], lambda *a: events.append(a[1]), on_failure=on_failure,
                         client=mk_client([wr(9, "completed", "failure")]))
        await p.poll_once()
        await asyncio.sleep(0)
    asyncio.run(go())
    assert events == ["ci_failed"] and failures == []
