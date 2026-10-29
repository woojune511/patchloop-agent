"""Current comparator submits only agent patches and closes before grading."""

from threading import Event, Lock
from types import SimpleNamespace

import pytest

from diagnostics import mini_swe_full_dev20 as panel
from diagnostics.mini_swe_runtime import OperationalStop


@pytest.fixture
def scenario(monkeypatch, tmp_path):
    events = []
    state = SimpleNamespace(terminal="Submitted", submission="public patch", failure=None,
                            cleanup_failure=False, uncertain=False)
    task = tmp_path / "task.txt"
    task.write_text("PUBLIC TASK", encoding="utf-8")
    folder = tmp_path / "run"
    folder.mkdir()
    stop, admission = Event(), Lock()

    def make_model(client, config, root, deadline, **limits):
        assert limits["model"] == "gpt-5.4-2026-03-05"
        assert limits["cap_usd"] * 20 == panel.TOTAL_CAP
        assert limits["max_calls"] == 40 and limits["max_input_tokens"] == 250000
        assert limits["stop_event"] is stop and limits["admission_lock"] is admission
        return SimpleNamespace(ledger=SimpleNamespace(spent_nanos=1000), calls=2,
                               uncertain=state.uncertain)

    class Environment:
        actions = 2

        def __init__(self, row, root, deadline, **limits):
            assert limits == {"max_actions": 100}
            events.append("environment")

        def cleanup(self):
            events.append("cleanup")
            if state.cleanup_failure:
                raise OperationalStop("cleanup unknown")

    class Agent:
        def __init__(self, *args, **kwargs):
            pass

        def run(self, text):
            assert text == "PUBLIC TASK"
            if state.failure:
                raise state.failure
            return {"exit_status": state.terminal, "submission": state.submission}

        def serialize(self):
            return {"messages": []}

    def assess(root, row, patch):
        assert events[-1] == "cleanup"
        assert patch.read_text() == state.submission
        events.append("evaluate")
        return {"scope": "PASS", "native": "PASS", "native_cleanup": "CONFIRMED"}

    monkeypatch.setattr(panel, "CountedModel", make_model)
    monkeypatch.setattr(panel, "PublicContainer", Environment)
    monkeypatch.setattr(panel.baseline, "assess_patch", assess)
    row = {"index": 1, "instance_id": "public-instance", "task_text": str(task)}
    def execute():
        return panel.execute_row(None, {"model": {}, "agent": {}}, row, folder, Agent,
                                 stop_event=stop, admission_lock=admission)

    return state, events, stop, execute


def test_agent_submission_is_graded_only_after_solver_cleanup(scenario):
    _, events, stop, execute = scenario
    result = execute()
    assert result["native"] == "PASS" and result["submitted"]
    assert result["candidate_origin"] == "agent_submission"
    assert events == ["environment", "cleanup", "evaluate", "cleanup"]
    assert not result["stop_panel"] and not stop.is_set()


@pytest.mark.parametrize("terminal", [
    "LimitsExceeded", "TimeExceeded", "CallLimit", "CostOrContextLimit", "ActionLimit",
    "SolverDeadline", "RepeatedFormatError",
])
def test_known_limits_are_unsubmitted_without_operator_patch_capture(scenario, terminal):
    state, events, stop, execute = scenario
    state.terminal = terminal
    result = execute()
    assert not result["submitted"] and result["native"] == "NOT_RUN"
    assert "evaluate" not in events and not stop.is_set()


@pytest.mark.parametrize("failure", ["provider", "cleanup", "usage"])
def test_uncertainty_stops_peers_and_cannot_grade(scenario, failure):
    state, events, stop, execute = scenario
    if failure == "provider":
        state.failure = OperationalStop("provider uncertainty")
    elif failure == "cleanup":
        state.cleanup_failure = True
    else:
        state.uncertain = True
    result = execute()
    assert result["stop_panel"] and stop.is_set()
    assert "evaluate" not in events and result["native"] == "NOT_RUN"


def test_peer_stop_avoids_container_setup(scenario):
    _, events, stop, execute = scenario
    stop.set()
    result = execute()
    assert result["terminal"] == "BatchStopped" and events == []


def test_caps_cover_all_twenty_rows_once():
    assert panel.ROW_CAP * 20 == panel.TOTAL_CAP == 30
    assert panel.WORKERS == 4 and panel.MAX_CALLS == 40
