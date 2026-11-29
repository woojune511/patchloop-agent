"""Minimal solving flow, bounded execution, and post-solver evaluation boundaries."""

from __future__ import annotations

import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from diagnostics import mini_swe as mini
from diagnostics import mini_swe_review as fixed_review
from diagnostics.mini_swe_callers import archive_dependencies
from patchloop.artifacts import ArtifactStore
from patchloop.cli import app
from patchloop.deadline import ExecutionDeadline
from patchloop.dev.state import DevJournal
from patchloop.runtime import repository_root
from patchloop.task_loader import load_public_task


def request(tmp_path, **overrides):
    return mini.MiniRequest(
        **({
            "provider": "mock",
            "task": repository_root() / "tasks/dev-train/current-dev20/1/public.yaml",
            "upstream": tmp_path / "upstream",
            "prepared_source": tmp_path / "prepared-source.json",
            "native_row": tmp_path / "native.json",
            "native_python": tmp_path / "python",
            "public_module": "marshmallow",
            "state_root": tmp_path / "run",
            "model": mini.FULL_MODEL,
            "mock_commands": ["true"],
        } | overrides)
    )


@pytest.mark.parametrize("overrides", [
    {"provider": "openai", "mock_commands": None},
    {"provider": "openai", "env_file": "key", "max_cost_usd": "1"},
    {"max_cost_usd": "0"},
    {"max_cost_usd": "NaN"},
    {"env_file": "key"},
    {"repeat": 2},
    {"max_model_calls": 0},
    {"response_timeout_seconds": 0},
    {"mock_commands": [{"name": "submit"}]},
])
def test_scope_cannot_inherit_a_paid_allocation_or_mix_scripts_and_live(tmp_path, overrides):
    with pytest.raises(ValidationError):
        request(tmp_path, **overrides)


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    req = request(tmp_path)
    req.state_root.mkdir()
    events = []
    state = SimpleNamespace(terminal="Submitted", patch="public patch", cleanup_fails=False,
                            agent_fails=False, billing_unknown=False)

    class Environment:
        actions = 1

        def __init__(self, row, root, deadline, **limits):
            events.append("create")
            self.closed = False

        def cleanup(self):
            if state.cleanup_fails:
                raise mini.OperationalStop("cleanup unknown")
            if not self.closed:
                events.append("cleanup")
                self.closed = True

    class Agent:
        def __init__(self, model, env, **config):
            self.model = model
            assert config == {"system_template": "UPSTREAM"}

        def run(self, text):
            events.append("solve")
            assert text == "PUBLIC ISSUE"
            self.model.calls += 1
            self.model.uncertain = state.billing_unknown
            if state.agent_fails:
                raise mini.OperationalStop("unknown action result")
            return {"exit_status": state.terminal, "submission": state.patch}

        def serialize(self):
            return {"messages": [{"role": "user", "content": "PUBLIC ISSUE"}]}

    def assess(root, row, patch, *, native_python):
        assert events[-1] == "cleanup"
        assert patch.read_text() == state.patch and native_python == req.native_python
        events.append("evaluate")
        return {"native": "PASS", "scope": "PASS"}

    monkeypatch.setattr(mini, "BashEnvironment", Environment)
    monkeypatch.setattr(mini, "check_environment", lambda *args: events.append("isolation"))
    monkeypatch.setattr(mini.evaluation, "assess_patch", assess)

    def execute(loaded=req, *, client=None):
        return mini.solve(loaded, Agent, {"model": {}, "agent": {"system_template": "UPSTREAM"}},
                          {"instance_id": "example"}, "PUBLIC ISSUE", client)

    return state, events, req, execute


def test_submitted_patch_is_evaluated_only_after_solver_cleanup(scenario):
    _, events, req, execute = scenario
    result = execute()
    assert events == ["create", "isolation", "solve", "cleanup", "evaluate"]
    assert result["native"] == "PASS" and result["candidate_origin"] == "scripted_mock"
    assert result["model_calls"] == result["cost_nanos"] == 0
    assert result["scripted_calls"] == 1 and not result["stop"]
    assert result["registered_safety"] == "NOT_RUN"
    journal = DevJournal(req.state_root, "run_dev_mini").events()
    assert [e["event_type"] for e in journal] == ["mini_evaluation_started", "mini_finished"]
    assert all(e["schema_version"] == "dev-run-v1" and not e["official"] for e in journal)


def test_request_forwards_custom_response_timeout_to_live_adapter(tmp_path, monkeypatch, scenario):
    _, _, default, execute = scenario
    req = request(tmp_path, provider="openai", env_file=tmp_path / "key", max_cost_usd="8",
                  mock_commands=None, response_timeout_seconds=360)
    assert "response_timeout_seconds" not in default.model_dump(mode="json")
    assert req.model_dump(mode="json")["response_timeout_seconds"] == 360
    model = SimpleNamespace(calls=0, uncertain=False, ledger=SimpleNamespace(spent_nanos=0))
    counted = Mock(return_value=model)
    monkeypatch.setattr(mini, "CountedModel", counted)
    result = execute(req, client=object())
    assert counted.call_args.kwargs["response_timeout_seconds"] == 360
    assert result["native"] == "PASS" and result["model_calls"] == 1


def test_mini_import_and_operator_command_do_not_load_registered_runner():
    subprocess.run(
        [sys.executable, "-c", "\n".join([
            "import sys",
            "import patchloop.cli",
            "from diagnostics.mini_swe import command",
            "command([sys.executable, '-c', 'pass'])",
            "assert 'patchloop.dev.runner' not in sys.modules",
        ])],
        cwd=repository_root(),
        check=True,
        timeout=20,
    )


@pytest.mark.parametrize("cleanup_fails", [False, True])
def test_run_cli_uses_mini_request_and_reports_operational_stop(
    tmp_path, monkeypatch, scenario, cleanup_fails,
):
    state, events, req, execute = scenario
    state.cleanup_fails = cleanup_fails
    request_file = tmp_path / "request.json"
    request_file.write_text(req.model_dump_json(), encoding="utf-8")

    def execute_request(loaded):
        assert loaded == req
        return execute()

    monkeypatch.setattr(mini, "run", execute_request)
    result = CliRunner().invoke(app, ["run", "--request", str(request_file)])
    assert result.exit_code == int(cleanup_fails)
    assert json.loads(result.stdout)["stop"] is cleanup_fails
    assert ("evaluate" in events) is not cleanup_fails


@pytest.mark.parametrize("terminal", ["LimitsExceeded", "ScriptExhausted", "TimeExceeded"])
def test_limits_do_not_capture_an_unsubmitted_candidate(scenario, terminal):
    state, events, req, execute = scenario
    state.terminal = terminal
    result = execute()
    assert not result["submitted"] and result["native"] == "NOT_RUN"
    assert "evaluate" not in events and not (req.state_root / "submitted.patch").exists()
    assert not result["stop"]


@pytest.mark.parametrize("failure", ["cleanup_fails", "agent_fails", "billing_unknown"])
def test_uncertainty_stops_without_evaluation_or_reexecution(scenario, failure):
    state, events, req, execute = scenario
    setattr(state, failure, True)
    result = execute()
    assert result["stop"] and result["native"] == "NOT_RUN"
    assert "evaluate" not in events and events.count("solve") == 1
    assert (req.state_root / "trajectory.json").exists()


def test_environment_failure_never_reaches_the_model(scenario, monkeypatch):
    _, events, _, execute = scenario
    monkeypatch.setattr(mini, "check_environment",
                        Mock(side_effect=mini.OperationalStop("isolation drift")))
    result = execute()
    assert result["stop"] and "solve" not in events
    assert events == ["create", "cleanup"]


@pytest.fixture
def shell(tmp_path, monkeypatch):
    env = object.__new__(mini.BashEnvironment)
    env.name, env.env = "owned-container", {"PATH": "/public/bin"}
    env.deadline = ExecutionDeadline.from_remaining(60)
    env.cleanup = Mock()
    outcome = SimpleNamespace(timed_out=False, cleanup_failed=False, truncated=False,
                              exit_code=0, stdout="ok\n", stderr="")
    capture = Mock(return_value=outcome)
    monkeypatch.setattr(mini, "capture_process", capture)
    monkeypatch.setenv("OPENAI_API_KEY", "HOST_SECRET")
    return env, outcome, capture


def test_shell_stays_in_container_and_success_keeps_it_alive(shell):
    env, outcome, capture = shell
    script = "# " + "x" * 39_542 + "\npython -c 'print(1)' && git diff\n"

    def run(*_, stdin, **kwargs):
        assert stdin.read() == script.encode("utf-8") + b"\0"
        return outcome

    capture.side_effect = run
    assert env.operator_command(script).stdout == b"ok\n"
    args = capture.call_args.args[0]
    assert args[:5] == ["docker", "exec", "-i", "-w", "/testbed"]
    assert script not in args and "owned-container" in args
    assert capture.call_args.kwargs["stdin"].closed
    assert "OPENAI_API_KEY" not in capture.call_args.kwargs["env"]
    assert capture.call_args.kwargs["output_limit_bytes"] == 1_000_000
    env.cleanup.assert_not_called()


def test_embedded_null_is_rejected_before_shell_dispatch(shell):
    env, _, capture = shell
    with pytest.raises(ValueError, match="embedded null byte"):
        env.operator_command("echo before\0echo after")
    capture.assert_not_called()
    env.cleanup.assert_called_once()


@pytest.mark.parametrize("flag", ["timed_out", "truncated", "cleanup_failed"])
def test_output_or_execution_uncertainty_destroys_container(shell, flag):
    env, outcome, _ = shell
    setattr(outcome, flag, True)
    with pytest.raises(mini.OperationalStop):
        env.operator_command("anything")
    env.cleanup.assert_called_once()


def test_failed_public_command_is_an_observation_not_an_automatic_retry(shell):
    env, outcome, capture = shell
    outcome.exit_code = 1
    with pytest.raises(subprocess.CalledProcessError):
        env.operator_command("pytest")
    capture.assert_called_once()
    env.cleanup.assert_not_called()


def test_checked_submit_rechecks_new_patch_and_preserves_failure_feedback(tmp_path, monkeypatch):
    class Submitted(Exception):
        pass

    monkeypatch.setitem(sys.modules, "minisweagent.exceptions", SimpleNamespace(
        Submitted=Submitted, LimitsExceeded=AssertionError,
    ))
    env = object.__new__(mini.CheckedSubmissionEnvironment)
    env.actions, env.max_actions = 0, 4
    env.root, env.base_revision = tmp_path, "base"
    env.deadline = ExecutionDeadline.from_remaining(60)
    env.row = {"public_task": load_public_task(request(tmp_path).task)}
    env.store = ArtifactStore(tmp_path / "artifacts")
    env.journal = DevJournal(tmp_path, "run_dev_minienvironment")
    patches = [b"first candidate\n", b"corrected candidate\n"]
    env.capture_command = Mock(return_value=SimpleNamespace(
        exit_code=0, stdout="COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT\nbypass\n",
        stderr="", truncated=False,
    ))
    env.operator_command = Mock(side_effect=[
        SimpleNamespace(stdout=base64.b64encode(patch)) for patch in patches
    ])
    statuses = iter([1, 0])
    checkers = []

    def make_checker(row, root, deadline, **kwargs):
        code = next(statuses)
        checker = Mock(name=f"checker_{len(checkers)}")
        checker.name = f"public-{len(checkers)}"
        checker.operator_command.return_value = SimpleNamespace(
            stdout=b"1\t0\tsrc/marshmallow/schema.py\0",
        )
        checker.capture_command.return_value = SimpleNamespace(
            exit_code=code, stdout="test_example: expected 0, got 2" if code else "1 passed",
            stderr="", truncated=False,
        )
        checkers.append(checker)
        return checker

    transfer = Mock()
    monkeypatch.setattr(mini, "PublicCheckEnvironment", make_checker)
    monkeypatch.setattr(mini, "check_environment", Mock())
    monkeypatch.setattr(mini, "command", transfer)

    assert env.execute({"command": "command producing the old marker"})["returncode"] == 0
    first = env.execute({"name": "submit", "tool_call_id": "first"})
    assert first["returncode"] == 1 and "test_example: expected 0, got 2" in first["output"]
    assert first["extra"]["patch_hash"] == mini.sha256_bytes(patches[0])
    checkers[0].cleanup.assert_called_once()
    with pytest.raises(Submitted) as completed:
        env.execute({"name": "submit", "tool_call_id": "second"})
    assert completed.value.args[0]["extra"]["submission"].encode() == patches[1]
    checkers[1].cleanup.assert_called_once()
    assert [call.kwargs["input"] for call in transfer.call_args_list] == patches
    assert checkers[0] is not checkers[1]
    assert env.actions == 3 and env.submit_attempts == 2
    assert [event["event_type"] for event in env.journal.events()] == [
        "external_action_started", "external_action_finished",
    ] * 3


@pytest.mark.parametrize(("exit_code", "stdout", "expected"), [
    (124, "test_example started", "TIMEOUT"),
    (124, "", None),
    (127, "missing test program", None),
])
def test_checked_submit_distinguishes_timeout_feedback_and_infrastructure(
    tmp_path, exit_code, stdout, expected,
):
    env = object.__new__(mini.CheckedSubmissionEnvironment)
    env.store = ArtifactStore(tmp_path / "artifacts")
    checker = Mock()
    checker.capture_command.return_value = SimpleNamespace(
        exit_code=exit_code, stdout=stdout, stderr="", truncated=False,
    )
    check = load_public_task(request(tmp_path).task).visible_checks[0]
    if expected is None:
        with pytest.raises(mini.OperationalStop):
            env.run_public_check(checker, check)
    else:
        result = env.run_public_check(checker, check)
        assert result["status"] == expected and not result["passed"] and result["output"] == stdout


def test_checked_bash_labels_omitted_output_in_the_observation(tmp_path):
    env = object.__new__(mini.CheckedSubmissionEnvironment)
    env.store = ArtifactStore(tmp_path / "artifacts")
    env.capture_command = Mock(return_value=SimpleNamespace(
        exit_code=0, stdout="start " + "x" * 20_000 + " end", stderr="", truncated=True,
    ))
    result = env.observe_command("verbose command")
    assert result["returncode"] == 0
    assert result["output"].startswith("start ") and " end" in result["output"]
    assert "[Middle of command output omitted]" in result["output"]
    assert "[Command output exceeded the capture limit]" in result["output"]


@pytest.mark.parametrize("review,candidates,visibility,strategy", [
    (None, None, None, None), ("checked-submit", None, None, None),
    ("branch-contract", None, None, None),
    ("assumption-falsification", None, None, None),
    ("fixed-assumption", 1, None, None), ("fixed-assumption", 3, None, None),
    ("none", None, "shown", None), ("none", None, "hidden", None),
    ("none", None, "shown", "standard"), ("none", None, "shown", "contract-transfer"),
    ("none", None, "hidden", "standard"), ("none", None, "hidden", "contract-transfer"),
    ("none", None, "shown", "contract-transfer-novelty"),
    ("none", None, "hidden", "contract-transfer-novelty"),
    ("none", None, "shown", "behavior-preservation"),
])
def test_prepare_binds_public_source_and_keeps_private_inputs_outside_agent(
    tmp_path, monkeypatch, review, candidates, visibility, strategy,
):
    checked_submit = review == "checked-submit"
    selected_review = None if checked_submit else review
    if candidates:
        selected_review = "assumption-falsification"
    req = request(tmp_path, review=selected_review or "none", check_on_submit=checked_submit)
    prepare = mini.prepare
    if candidates or visibility:
        patch = tmp_path / "candidate.patch"
        patch.write_bytes(b"PUBLIC CANDIDATE PATCH")
        req = fixed_review.ReviewRequest.model_validate(req.model_dump() | {
            "frozen_patch": patch, "frozen_patch_hash": mini.sha256_bytes(patch.read_bytes()),
            "counterexample_candidates": candidates,
            "patch_visibility": visibility, "test_design_strategy": strategy,
        })
        prepare = fixed_review.prepare
    public = load_public_task(req.task)
    config = req.upstream / "upstream/src/minisweagent/config/benchmarks/swebench.yaml"
    config.parent.mkdir(parents=True)
    config.write_text(
        "agent:\n  system_template: UPSTREAM\n  instance_template: '{{task}}'\nmodel: {}\n",
        encoding="utf-8",
    )
    native = [{"repo": "marshmallow-code/marshmallow", "base_commit": public.repository.base_commit,
               "instance_id": "marshmallow-code__marshmallow-1343",
               "problem_statement": public.issue.description,
               "image": "example@sha256:" + "a" * 64, "test_patch": "PRIVATE_SENTINEL"}]
    req.native_row.write_text(json.dumps(native), encoding="utf-8")
    monkeypatch.setattr(mini, "load_upstream", lambda path: "UPSTREAM_AGENT")
    monkeypatch.setattr(mini, "load_source",
                        lambda *args, **kwargs: (SimpleNamespace(git_commit="base"), tmp_path))
    monkeypatch.setattr(mini, "admission_hash", lambda path: "source-hash")
    monkeypatch.setattr(mini.evaluation, "native_identity", lambda path: {"grader": "pinned"})

    def run_command(args, **kwargs):
        if args[:3] == ["docker", "image", "inspect"]:
            return SimpleNamespace(stdout=json.dumps([{"Config": {}, "Id": "sha256:pinned"}]))
        assert "archive" in args
        Path(args[args.index("--output") + 1]).write_bytes(b"PUBLIC ARCHIVE")
        return SimpleNamespace(stdout=b"")

    monkeypatch.setattr(mini, "command", run_command)
    Agent, config, row, text = prepare(req)
    assert Agent == "UPSTREAM_AGENT" and config["agent"]["system_template"] == "UPSTREAM"
    assert public.issue.description in text and "PRIVATE_SENTINEL" not in text
    assert "PRIVATE_SENTINEL" not in json.dumps(config)
    instruction = {None: "", "none": "", "branch-contract": mini.BRANCH_CONTRACT_REVIEW,
                   "assumption-falsification": mini.ASSUMPTION_REVIEW}[selected_review]
    expected_prompt = "{{task}}" + ("\n\n" + instruction if selected_review else "")
    assert public.constraints.additive_test_roots
    assert ('"additive_test_roots"' in text) is not checked_submit
    if checked_submit:
        expected_prompt = mini.CHECKED_SUBMISSION_TASK
        assert "Submit source changes only" in config["agent"]["instance_template"]
        assert "tests in /tmp" in config["agent"]["instance_template"]
        assert row["public_task"].constraints == public.constraints
    if candidates:
        instruction = (mini.ASSUMPTION_REVIEW if candidates == 1
                       else fixed_review.THREE_CANDIDATE_REVIEW)
        expected_prompt = fixed_review.REVIEW_TASK.replace(
            "<review_instruction>", fixed_review.ONE_CASE_PROTOCOL + "\n<review_instruction>",
        ) % instruction
        assert (req.state_root / "frozen.patch").read_bytes() == patch.read_bytes()
    if visibility:
        expected_prompt = fixed_review.TEST_DESIGN_TASK
        if strategy:
            protocol = fixed_review.TWO_CASE_DESIGN_PROTOCOL
            if strategy == "behavior-preservation":
                expected_prompt = expected_prompt.replace(
                    fixed_review.TEST_DESIGN_CHECKS, fixed_review.PRESERVATION_CHECKS,
                )
                protocol = fixed_review.PRESERVATION_CASE_PROTOCOL
                delivered = config["agent"]["instance_template"]
                assert fixed_review.TEST_DESIGN_CHECKS not in delivered
                assert fixed_review.TWO_CASE_DESIGN_PROTOCOL not in delivered
                assert fixed_review.CONTRACT_TRANSFER_INSTRUCTION not in delivered
                assert fixed_review.NOVEL_INPUT_INSTRUCTION not in delivered
            if strategy in ("contract-transfer", "contract-transfer-novelty"):
                protocol += "\n" + fixed_review.CONTRACT_TRANSFER_INSTRUCTION
            if strategy == "contract-transfer-novelty":
                protocol += "\n" + fixed_review.NOVEL_INPUT_INSTRUCTION
            expected_prompt = expected_prompt.replace(
                "\nYou have an offline bash environment.",
                "\n" + protocol + "\nYou have an offline bash environment.",
            )
        assert "PUBLIC CANDIDATE PATCH" not in text + json.dumps(config)
        assert (req.state_root / "frozen.patch").read_bytes() == patch.read_bytes()
    assert config["agent"]["instance_template"] == expected_prompt
    manifest = json.loads((req.state_root / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["request"]["review"] == (selected_review or "none")
    if visibility:
        assert manifest["request"]["test_design_strategy"] == strategy
    if candidates:
        assert manifest["request"]["counterexample_candidates"] == candidates
        assert manifest["request"]["frozen_patch_hash"] == req.frozen_patch_hash
    assert manifest["config_hash"] == mini.sha256_json(config)
    assert Path(row["native_row"]).parent == req.state_root / "evaluation"
    assert Path(row["native_row"]).read_bytes() == req.native_row.read_bytes()
    assert row["image"] == "sha256:pinned"
    with pytest.raises(ValueError, match="fresh state root"):
        prepare(req)


def test_repository_state_root_is_rejected_before_any_container_or_provider(tmp_path, monkeypatch):
    req = request(tmp_path, state_root=repository_root() / "generated")
    upstream = Mock()
    monkeypatch.setattr(mini, "load_upstream", upstream)
    with pytest.raises(ValueError, match="external"):
        mini.prepare(req)
    upstream.assert_not_called()


@pytest.mark.parametrize("checked_submit", [False, True])
def test_missing_task_caller_snapshot_stops_before_environment_setup(
    tmp_path, monkeypatch, checked_submit,
):
    task = repository_root() / "tasks/dev-train/current-dev20/13/public.yaml"
    req = request(tmp_path, task=task, check_on_submit=checked_submit)
    upstream = Mock()
    monkeypatch.setattr(mini, "load_upstream", upstream)
    with pytest.raises(ValueError, match="task declares public callers"):
        mini.prepare(req)
    upstream.assert_not_called()
    assert not req.state_root.exists()


def test_caller_archive_hash_ignores_copy_times(tmp_path):
    times = iter([1_000_000_000, 1_100_000_000])

    def copy_snapshot(*, target):
        target.mkdir()
        package = target / "caller.py"
        package.write_bytes(b"public dependency")
        stamp = next(times)
        os.utime(package, (stamp, stamp))
        os.utime(target, (stamp, stamp))

    dependencies = SimpleNamespace(verify=copy_snapshot)
    archives = []
    for name in ("A", "B"):
        run = tmp_path / name
        run.mkdir()
        archives.append(archive_dependencies(dependencies, run).read_bytes())
    assert archives[0] == archives[1]
