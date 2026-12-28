"""Cloud-Sitzungen: der Hook in der Cloud, die Nachricht über ntfy und der Empfang in der Bridge."""
import asyncio
import json
import re
import time
import zipfile

import httpx
import pytest

from agent_light import cloud_hook
from agent_light.engine import Engine
from agent_light.sources import cloud


def run(monkeypatch, tmp_path, *events):
    """Spielt Hook-Ereignisse durch, danach ist Ruhe. Gibt zurück, was verschickt würde."""
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    sent, runs, clock = [], [], [time.time()]
    for e in events:
        e = {"session_id": "geheime-sitzung", **e}
        cloud_hook.report(e["session_id"], lambda st, e=e: cloud_hook.step(st, e),
                          sender=lambda word, nr, at=None: sent.append((word, nr)) or True,
                          later=lambda *a: runs.append(a))

    def sleep(s):
        clock[0] += s
    for r in runs:
        cloud_hook.retry(*r, sender=lambda word, nr: sent.append((word, nr)) or True,
                         sleep=sleep, clock=lambda: clock[0])
    return sent


def ev(name, **kw):
    return {"hook_event_name": name, **kw}


def words(sent):
    return [w for w, _ in sent]


def test_normal_turn_sends_only_changes(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="geheimer Text"),
               ev("PostToolUse", tool_name="Bash"), ev("PostToolUse", tool_name="Read"),
               ev("PermissionRequest", tool_name="Bash"),
               ev("PostToolUse", tool_name="Bash"), ev("Stop"), ev("SessionEnd"))
    assert words(sent) == ["arbeitet", "wartet", "arbeitet", "fertig"]
    assert len({nr for _, nr in sent}) == 1
    assert all(cloud.FORM.fullmatch(f"{w} {nr}") for w, nr in sent)


def test_open_card_keeps_waiting_until_you_write(monkeypatch, tmp_path):
    card = ev("PreToolUse", tool_name="mcp__x__request_decision")
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="los"), card,
               ev("PostToolUse", tool_name="Bash"), ev("Stop"),
               ev("UserPromptSubmit", prompt='<wake><message trust="relay">CI grün</message></wake>'), ev("Stop"))
    assert words(sent) == ["arbeitet", "wartet"]
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt='<wake><message trust="principal">ja'), ev("Stop"))
    assert words(sent) == ["arbeitet", "fertig"]


@pytest.mark.parametrize("tool", ["ask_decision", "request_decision"])
def test_every_card_tool_waits_until_your_answer(monkeypatch, tmp_path, tool):
    card = f"mcp__x__{tool}"
    assert re.fullmatch(cloud_hook.EVENTS["PreToolUse"], card)   # sonst ruft Claude den Hook gar nicht auf
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="los"), ev("PreToolUse", tool_name=card),
               ev("PostToolUse", tool_name=card), ev("Stop"),
               ev("UserPromptSubmit", prompt="<project_claude_message><relay><note>Zwischenstand</note>"),
               ev("UserPromptSubmit", prompt="<task-notification>fertig</task-notification>"), ev("Stop"))
    assert words(sent) == ["arbeitet", "wartet"]
    answer = '<coordinator-relay><relay from="coordinator"><cited id="c1" author="user" name="D">so lassen</cited>'
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt=answer), ev("Stop"))
    assert words(sent) == ["arbeitet", "fertig"]


def test_withdrawn_card_stops_waiting(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("PreToolUse", tool_name="mcp__x__ask_decision"),
               ev("PreToolUse", tool_name="mcp__x__close_decision"))
    assert words(sent) == ["wartet", "arbeitet"]


def test_short_turns_in_a_row_send_one_done(monkeypatch, tmp_path):
    turn = ev("UserPromptSubmit", prompt="los"), ev("Stop")
    assert words(run(monkeypatch, tmp_path, *turn * 10)) == ["arbeitet", "fertig"]


def test_waiting_does_not_wait_for_calm(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="los"), ev("Stop"),
               ev("PermissionRequest", tool_name="Bash"))
    assert words(sent) == ["arbeitet", "wartet"]


def test_subagents_only_count_when_they_need_you(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("PostToolUse", tool_name="Bash", agent_id="a1"),
               ev("PermissionRequest", tool_name="Bash", agent_id="a1"))
    assert words(sent) == ["wartet"]


def test_rejected_waiting_is_caught_up_without_another_hook(monkeypatch, tmp_path):
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    clock, tries, runs = [1000.0], [], []

    def sender(word, nr):
        tries.append((clock[0], word))
        return len(tries) > 3                    # ntfy lehnt dreimal ab (429)

    def sleep(s):
        clock[0] += s
    assert cloud_hook.report("s", lambda st: "wartet", 1000, sender, lambda *a: runs.append(a)) is None
    assert len(runs) == 1
    cloud_hook.retry(*runs[0], sender=sender, sleep=sleep, clock=lambda: clock[0])
    assert tries == [(1000, "wartet"), (1003, "wartet"), (1008, "wartet"), (1018, "wartet")]
    assert cloud_hook.load("s")["word"] == "wartet" and "next" not in cloud_hook.load("s")


def test_many_hooks_do_not_flood_ntfy_and_newest_state_wins(monkeypatch, tmp_path):
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    tries, runs, clock = [], [], [1000.0]

    def no(word, nr):
        tries.append(word)
        return False
    for i in range(20):
        cloud_hook.report("s", lambda st: "arbeitet", 1000 + i, no, lambda *a: runs.append(a))
    cloud_hook.report("s", lambda st: "fertig", 1021, no, lambda *a: runs.append(a))
    assert tries == ["arbeitet"] and len(runs) == 1

    def sleep(s):
        clock[0] += s
    sent = []
    cloud_hook.retry(*runs[0], sender=lambda w, n: sent.append(w) or True, sleep=sleep, clock=lambda: clock[0])
    assert sent == ["fertig"]


def test_waiting_overtakes_a_rejected_report(monkeypatch, tmp_path):
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    for i in range(8):   # „arbeitet“ wird immer wieder abgelehnt, die Pause ist schon lang
        cloud_hook.settle(st := cloud_hook.load("s"), "arbeitet", False, 1000 + i)
        cloud_hook.save("s", {**st, "want": "arbeitet", "run": "alt"})
    sent = []
    cloud_hook.report("s", lambda st: "wartet", 1010, lambda w, n: sent.append(w) or True, lambda *a: None)
    assert sent == ["wartet"] and "fails" not in cloud_hook.load("s")


def test_retry_gives_up_and_old_runner_stops(monkeypatch, tmp_path):
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    tries, runs, clock = [], [], [1000.0]

    def no(word, nr):
        tries.append(word)
        return False

    def sleep(s):
        clock[0] += s
    cloud_hook.report("s", lambda st: "wartet", 1000, no, lambda *a: runs.append(a))
    cloud_hook.retry("s", "alter", sender=no, sleep=sleep, clock=lambda: clock[0])
    assert len(tries) == 1
    cloud_hook.retry(*runs[0], sender=no, sleep=sleep, clock=lambda: clock[0])
    assert len(tries) == 1 + len(cloud_hook.PAUSES)


def test_no_topic_no_request(monkeypatch):
    monkeypatch.delenv("AGENT_LIGHT_NTFY_TOPIC", raising=False)
    monkeypatch.setattr(cloud_hook.subprocess, "run", lambda *a, **k: 1 / 0)
    assert cloud_hook.send("wartet", "00000000") is None


def test_bridge_accepts_only_the_exact_form():
    e = Engine()
    for bad in ("wartet", "wartet 3fa9c1d2 mehr", "kaputt 3fa9c1d2", "wartet 3FA9C1D2", "wartet 3fa9c1d2\n"):
        assert not cloud.apply(e, {"event": "message", "message": bad, "time": time.time()})
    assert not e.entries
    assert cloud.apply(e, {"event": "message", "message": "wartet 3fa9c1d2", "time": time.time()})
    assert e.frame()["light"]["state"] == "agent_waiting"
    cloud.apply(e, {"event": "message", "message": "aus 3fa9c1d2", "time": time.time()})
    assert not e.entries


def test_old_messages_expire_earlier_and_flood_is_capped():
    e = Engine()
    cloud.apply(e, {"event": "message", "message": "fertig 00000001", "time": time.time() - 60})
    assert e.frame()["light"]["state"] == "idle"
    for i in range(80):
        cloud.apply(e, {"event": "message", "message": f"wartet {i:08x}", "time": time.time()})
    assert len(e.entries) == cloud.MAX_SOURCES


def test_listener_reads_stream_and_resumes(caplog):
    seen = []

    def handler(request):
        seen.append(request.url.params["since"])
        lines = [{"event": "open"},
                 {"event": "message", "id": "abc", "time": time.time(), "message": "wartet 3fa9c1d2"}]
        return httpx.Response(200, text="\n".join(map(json.dumps, lines)) + "\nkein json\n")

    async def go():
        e, pushes = Engine(), []

        async def push():
            pushes.append(1)
        client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
        c = cloud.CloudListener(e, push, "geheimer-kanal", client=client)
        with caplog.at_level("INFO"):
            await c.listen()
            await c.listen()
        assert e.frame()["light"]["state"] == "agent_waiting" and pushes
    asyncio.run(go())
    assert seen == [cloud.CATCH_UP, "abc"]
    assert "geheimer-kanal" not in caplog.text


def test_setup_keeps_env_and_topic(tmp_path):
    old = "AGENT_LIGHT_PORT=8787\nAGENT_LIGHT_NTFY_TOPIC=       # optional\n"
    (tmp_path / ".env").write_text(old, encoding="utf-8")
    first = cloud.setup(tmp_path).read_text(encoding="utf-8")
    env = (tmp_path / ".env").read_text(encoding="utf-8")
    assert env.startswith("AGENT_LIGHT_PORT=8787\n") and env.count("NTFY_TOPIC") == 1
    assert cloud.setup(tmp_path).read_text(encoding="utf-8") == first


def test_plugin_has_every_hook_and_no_topic(tmp_path):
    cloud.setup(tmp_path)
    topic = (tmp_path / ".env").read_text(encoding="utf-8").split("=")[1].strip()
    with zipfile.ZipFile(tmp_path / "agent-light-cloud.zip") as z:
        files = {n: z.read(n).decode() for n in z.namelist()}
    assert set(files) == {".claude-plugin/plugin.json", "hooks/hooks.json", "cloud_hook.py"}
    assert topic not in "".join(files.values())
    hooks = json.loads(files["hooks/hooks.json"])["hooks"]
    assert set(hooks) == set(cloud_hook.EVENTS)
    assert all(g[0]["hooks"][0]["command"].startswith('[ -z "$AGENT_LIGHT_NTFY_TOPIC" ] ||') for g in hooks.values())


LIMIT = "You've hit your 5-hour limit \u00b7 resets 4:40am (Europe/Berlin)"


@pytest.mark.parametrize(("fields", "word"), [
    ({"error": "rate_limit"}, "limit"),
    ({"last_assistant_message": LIMIT}, "limit"),                # Feld "error" fehlt
    ({"error": "server_error"}, "wartet"),
    ({"error": "billing_error"}, "wartet"),
    ({}, "wartet"),
])
def test_only_the_usage_limit_is_quiet(monkeypatch, tmp_path, fields, word):
    sent = run(monkeypatch, tmp_path, ev("UserPromptSubmit", prompt="los"), ev("StopFailure", **fields))
    assert words(sent)[:2] == ["arbeitet", word]
    assert set(words(sent)[2:]) <= {"frei"}     # bestellt, sobald das Ende bekannt ist


def test_open_card_stays_during_usage_limit(monkeypatch, tmp_path):
    sent = run(monkeypatch, tmp_path, ev("PreToolUse", tool_name="mcp__x__request_decision"),
               ev("StopFailure", error="rate_limit"))
    assert words(sent) == ["wartet"]


def test_end_of_limit_is_ordered_for_later(monkeypatch, tmp_path):
    monkeypatch.setattr(cloud_hook, "HOME", tmp_path)
    log, ends, sent = tmp_path / "x.jsonl", int(time.time()) + 7200, []
    log.write_text(f'{{"quotaLimits":{{"resetsAt":{ends}}}}}', encoding="utf-8")
    for e in (ev("StopFailure", error="rate_limit", transcript_path=str(log)), ev("SessionEnd")):
        cloud_hook.report("s", lambda st, e=e: cloud_hook.step(st, e),
                          sender=lambda *a: sent.append(a) or True, later=lambda *a: None)
    nr = sent[0][1]
    assert sent == [("limit", nr), ("frei", nr, ends + 5)]
    assert cloud.FORM.fullmatch(f"frei {nr}")


@pytest.mark.parametrize(("text", "hours"), [
    (LIMIT, 4 + 40 / 60),                                             # jetzt ist es Mitternacht in Berlin
    ("You've hit your limit \u00b7 resets 3pm (Europe/Berlin)", 15),
    ("You've hit your weekly limit \u00b7 resets Dec 30, 12am (Europe/Berlin)", 48),
    ("You've hit your weekly limit \u00b7 resets Dec 30 at 1:30pm (Europe/Berlin)", 61.5),
    ("You've hit your weekly limit \u00b7 resets Jan 2, 11pm (UTC)", 144),
    ("You've hit your limit \u00b7 resets 3pm (Mond/Krater)", None),
    ("You've hit your limit", None),
])
def test_end_of_limit_from_text(text, hours):
    now = 1798412400.0    # 28.12.2026, 0 Uhr in Berlin
    ends = cloud_hook.limit_ends({"last_assistant_message": text}, now)
    assert ends == (None if hours is None else now + hours * 3600)


def test_limit_in_the_lamp_ends_on_time():
    def msg(word, nr, t):
        return {"event": "message", "message": f"{word} {nr}", "time": t}
    e = Engine()
    cloud.apply(e, msg("limit", "aaaaaaaa", 1000), now=4000)            # auch nach einem Neustart nachgelesen
    cloud.apply(e, msg("arbeitet", "bbbbbbbb", 3990), now=4000)
    assert e.frame()["light"]["state"] == "agent_limit"
    cloud.apply(e, msg("frei", "bbbbbbbb", 4000), now=4000)             # wer kein Limit hat, bleibt wie er ist
    cloud.apply(e, msg("frei", "aaaaaaaa", 4000), now=4000)
    assert e.frame()["light"]["state"] == "agent_working"
    cloud.apply(e, msg("limit", "cccccccc", 3000), now=4000)
    cloud.apply(e, msg("fertig", "bbbbbbbb", 3100), now=4000)           # war beim Limit schon unterwegs
    assert "agent_limit" in {x["state"] for x in e.snapshot()}
    cloud.apply(e, msg("fertig", "bbbbbbbb", 3999), now=4000)           # Antworten gehen wieder
    assert "agent_limit" not in {x["state"] for x in e.snapshot()}
