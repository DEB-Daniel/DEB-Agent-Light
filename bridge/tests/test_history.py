from agent_light.ai.history import History


def test_history_survives_restart(tmp_path):
    db = str(tmp_path / "h.sqlite")
    History(db).add("linus/proj", "test_failure", "test_add", "rechnet falsch")
    h = History(db)                      # "Neustart"
    assert h.recent("linus/proj")[0]["failing_test"] == "test_add"
    assert "test_add" in h.as_text("linus/proj")
    assert h.recent("andere/repo") == []


def test_history_keeps_order_and_limit(tmp_path):
    h = History(str(tmp_path / "h.sqlite"))
    for i in range(15):
        h.add("r", "flaky", f"t{i}", "")
    rows = h.recent("r")
    assert len(rows) == 10 and rows[-1]["failing_test"] == "t14"
