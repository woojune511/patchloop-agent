from __future__ import annotations

import json

import httpx
import pytest
from pydantic import ValidationError
from test_dev_planning import request as mock_request
from test_dev_segments import assert_submitted, configured, records
from test_dev_tools import file_edit_arguments
from typer.testing import CliRunner

from patchloop.cli import app
from patchloop.dev import runner, segments
from patchloop.dev.contracts import DevModelTurn, DevRunEnvelope, DevRunRequest, RequestedTool
from patchloop.dev.conversation import reconstruct_state
from patchloop.dev.model import MockDevAdapter
from patchloop.errors import RecoveryError, ResumeContractMismatch


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("boundary policy tests must not call a real provider")
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", forbidden)
    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", forbidden)


class RepairAdapter(MockDevAdapter):
    """Wrong edit, public failure, one inspection, repair, recheck, finish."""

    inspected_failure = False

    def _next_action(self, context, tools):
        state = json.loads(context)
        wrong = self.mutation.old_text.replace("return rows", "return []")
        if state["current_public_failure"]:
            if not self.inspected_failure:
                self.inspected_failure = True
                call = RequestedTool(
                    name="read_file", action_id="boundary-failure-read",
                    arguments={"path": self.mutation.path, "start_line": 1, "end_line": 80},
                    turn_decision={"mode": "inspect", "basis": "Inspect the failed candidate.",
                                   "evidence_goal": "Locate the incorrect return value."},
                )
            else:
                call = RequestedTool(
                    name="edit_files", action_id="boundary-repair",
                    arguments=file_edit_arguments({"path": self.mutation.path, "old_text": wrong,
                               "new_text": self.mutation.new_text, "occurrence": 1,
                               "hypothesis": "Parse the complete CSV input.",
                               "expected_behavior": "Return the public CSV rows."}),
                    turn_decision={"mode": "mutate", "basis": "Repair the observed return path."},
                )
            return DevModelTurn(tool_calls=[call])
        turn = super()._next_action(context, tools)
        if turn.tool_calls[0].name == "edit_files":
            turn.tool_calls[0].arguments["edits"][0]["new_text"] = wrong
        return turn


def test_cli_default_policy_and_model_identity(tmp_path, monkeypatch):
    base = mock_request(tmp_path).model_copy(update={"context_policy": segments.POLICY})
    captured = []
    monkeypatch.setattr(runner, "run_dev", lambda request: captured.append(request) or {})
    result = CliRunner().invoke(app, [
        "dev", "--provider", "mock", "--task", str(base.task), "--model", "mock-dev",
        "--planning-policy", "brief-v1", "--context-policy", "segmented-v1",
        "--segment-boundary-policy", segments.DEFAULT_BOUNDARY_POLICY,
    ])
    assert result.exit_code == 0, result.output
    assert captured[0].segment_boundary_policy == segments.DEFAULT_BOUNDARY_POLICY
    assert runner._model_hash(captured[0], None) == runner._model_hash(base, None)
    default = segments.contract()
    assert default["boundary"] == "major-result-next-valid-decision-completed-batch-or-size-v1"
    treatment = segments.contract(segments.SIZE_ONLY_BOUNDARY_POLICY)
    assert {k: v for k, v in treatment.items() if k != "boundary"} == {
        k: v for k, v in default.items() if k != "boundary"
    }


@pytest.mark.parametrize("context,policy", [
    ("append-v1", "size-only-v1"), ("native-window-v1", "size-only-v1"),
    ("segmented-v1", "size-only-v1"), ("segmented-v1", "unknown"),
])
def test_invalid_policy_rejects_before_run(tmp_path, monkeypatch, context, policy):
    def forbidden(*args, **kwargs):
        pytest.fail("invalid configuration must not reach run_dev")
    monkeypatch.setattr(runner, "run_dev", forbidden)
    with pytest.raises(ValidationError, match="segment.boundary.policy"):
        DevRunRequest.model_validate({**mock_request(tmp_path).model_dump(),
                                      "context_policy": context, "segment_boundary_policy": policy})
    result = CliRunner().invoke(app, [
        "dev", "--provider", "mock", "--task", str(mock_request(tmp_path).task),
        "--model", "mock-dev", "--context-policy", context, "--segment-boundary-policy", policy,
    ])
    assert result.exit_code != 0


def test_failure_read_repair_preserves_native_history_and_current_public_state(
    tmp_path, monkeypatch,
):
    request, inputs, counted, views = configured(
        monkeypatch, tmp_path, planning="brief-v1",
        script=RepairAdapter("csv-quoted-newline"),
    )
    request = request.model_copy(update={"repair_recheck": True})
    result = runner.run_dev(request)["runs"][0]
    assert_submitted(result)
    assert result["accepted_mutations"] == 2
    assert inputs == counted
    failed = [i for i, view in enumerate(views) if view["current_public_failure"]]
    assert len(failed) == 2
    before, after = failed
    assert after == before + 1
    assert views[before]["current_diff"] == views[after]["current_diff"]
    assert views[before]["current_public_failure"] == views[after]["current_public_failure"]
    execution = views[before]["public_execution_summary"]
    assert "Other threads/subprocesses are unmeasured." in execution["interpretation"]
    assert views[after]["public_execution_summary"] == execution
    assert "edit_files" in views[after]["available_tool_names"]
    assert views[after]["remaining_budget"]["model_calls"] == (
        views[before]["remaining_budget"]["model_calls"] - 1
    )
    assert views[after]["remaining_budget"]["cost"]["remaining"] < (
        views[before]["remaining_budget"]["cost"]["remaining"]
    )
    assert views[-1]["visible_check_status"][0]["status"] == "PASS"
    assert views[after]["segment_handoff"]["review_requested"]
    assert not any(item.get("type") == "reasoning" for item in inputs[after])
    journal, store = records(request)
    for event in journal.events():
        if event["event_type"] == "turn_started":
            runner._load_active_model_input(event["payload"], store, context_policy=segments.POLICY)
    envelope = journal.load_envelope()
    serialized = json.loads(journal.envelope_path.read_text(encoding="utf-8"))
    assert envelope.segment_boundary_policy == segments.DEFAULT_BOUNDARY_POLICY
    assert "segment_boundary_policy" not in serialized
    assert DevRunEnvelope.model_validate(serialized).model_dump(mode="json") == serialized
    before_resume = journal.path.read_bytes()
    calls = len(inputs)
    resumed = request.model_copy(update={"resume_run_id": journal.run_id})
    assert runner.run_dev(resumed)["runs"][0] == result
    assert journal.path.read_bytes() == before_resume and len(inputs) == calls
    size_only = segments.SIZE_ONLY_BOUNDARY_POLICY
    with pytest.raises(RecoveryError, match="boundary policy changed"):
        segments.active(journal, store, boundary_policy=size_only)
    legacy = serialized | {"segment_boundary_policy": size_only}
    with pytest.raises(ValidationError, match="boundary policy and contract differ"):
        DevRunEnvelope.model_validate(legacy)
    legacy["segment_contract"] = segments.contract(size_only)
    historical = DevRunEnvelope.model_validate(legacy)
    assert historical.model_dump(mode="json") == legacy
    with pytest.raises(ResumeContractMismatch):
        runner._validate_resume_envelope(historical, envelope)


def test_real_mock_failure_read_repair_reaches_isolated_acceptance(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "MockDevAdapter", RepairAdapter)
    request = mock_request(tmp_path).model_copy(update={
        "context_policy": segments.POLICY,
        "repair_recheck": True,
    })
    inputs = []
    build = runner._build_model_input

    def capture(**kwargs):
        native = build(**kwargs)
        inputs.append(reconstruct_state(native, context_policy=segments.POLICY))
        return native
    monkeypatch.setattr(runner, "_build_model_input", capture)
    result = runner.run_dev(request)["runs"][0]
    assert result["terminal"] == "EVALUATOR_PASS", result
    assert result["evaluator"]["safety_state"] == "NOT_RUN"
    assert result["accepted_mutations"] == 2
    assert result["cost_nanos"] == result["call_counts"]["input_count"] == 0
    assert any(view["current_public_failure"] for view in inputs)
    assert inputs[-1]["visible_check_status"][0]["status"] == "PASS"
    assert all(view["public_task"]["task_id"] == "csv-quoted-newline" for view in inputs)
