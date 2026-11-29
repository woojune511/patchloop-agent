"""Fixed-input integrity, public probe isolation and uncertain-review handling."""

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from diagnostics import mini_swe_review as review
from patchloop.util import sha256_bytes


def test_changed_patch_is_rejected_before_preparing_or_dispatching(tmp_path, monkeypatch):
    patch = tmp_path / "candidate.patch"
    patch.write_bytes(b"changed patch")
    prepare = Mock()
    monkeypatch.setattr(review.mini, "prepare", prepare)
    with pytest.raises(ValueError, match="hash mismatch"):
        review.prepare(SimpleNamespace(frozen_patch=patch, frozen_patch_hash=sha256_bytes(b"old")))
    prepare.assert_not_called()


def test_review_commands_use_unprivileged_container_user(tmp_path, monkeypatch):
    env = object.__new__(review.FrozenEnvironment)
    env.name, env.env, env.execution_user = "owned", {}, "65534:65534"
    env.deadline = review.ExecutionDeadline.from_remaining(60)
    capture = Mock(return_value=SimpleNamespace(
        timed_out=False, cleanup_failed=False, truncated=False,
        exit_code=0, stdout="public", stderr="",
    ))
    monkeypatch.setattr(review.mini, "capture_process", capture)
    env.operator_command("git diff")
    args = capture.call_args.args[0]
    assert args[args.index("--user") + 1] == "65534:65534"
    assert args[:3] == ["docker", "exec", "-i"] and "git diff" not in args


@pytest.mark.parametrize("failure", [None, "patch_changed", "billing_unknown", "no_probe"])
def test_review_cleans_solver_before_public_replay_and_never_grades_native(
    tmp_path, monkeypatch, failure,
):
    root = tmp_path / "review"
    root.mkdir()
    (root / "frozen.patch").write_bytes(b"PUBLIC PATCH")
    req = SimpleNamespace(state_root=root, solver_seconds=120, provider="mock",
                          mock_commands=["true"], max_actions=5,
                          frozen_patch_hash=sha256_bytes(b"PUBLIC PATCH"), patch_visibility=None)
    events = []

    class Environment:
        actions = 2

        def __init__(self, *args, **kwargs):
            self.closed = False

        def freeze(self, patch):
            assert patch == b"PUBLIC PATCH"
            events.append("freeze")

        def verify_frozen(self):
            if failure == "patch_changed":
                raise review.mini.OperationalStop("changed")

        def capture_probe(self):
            return None if failure == "no_probe" else b"assert False, 'public invariant'\n"

        def cleanup(self):
            if not self.closed:
                events.append("cleanup")
                self.closed = True

    class Agent:
        def __init__(self, model, env, **config):
            self.model = model

        def run(self, text):
            events.append("review")
            self.model.calls += 1
            self.model.uncertain = failure == "billing_unknown"
            return {"exit_status": "Submitted", "submission": "PUBLIC REPORT"}

        def serialize(self):
            return {"messages": []}

    def assess(request, row, probe):
        assert events[-1] == "cleanup"
        assert probe == (root / "probe.py").read_bytes()
        events.append("isolated_public_replay")
        return {"exit_code": 1, "defect_assessment": "PENDING_PUBLIC_EVIDENCE_REVIEW"}

    native = Mock(side_effect=AssertionError("native evaluation is out of scope"))
    monkeypatch.setattr(review, "FrozenEnvironment", Environment)
    monkeypatch.setattr(review, "assess_probe", assess)
    monkeypatch.setattr(review.mini, "check_environment", lambda *args: None)
    monkeypatch.setattr(review.mini.evaluation, "assess_patch", native)
    result = review.solve(req, Agent, {"model": {}, "agent": {}},
                          {"instance_id": "public-task"}, "PUBLIC TASK")
    assert result["native"] == "NOT_RUN"
    assert result["model_calls"] == result["cost_nanos"] == 0
    assert events[:3] == ["freeze", "review", "cleanup"]
    assert result["stop"] == (failure in ("patch_changed", "billing_unknown"))
    assert ("isolated_public_replay" in events) == (failure is None)
    if failure is None:
        assert result["public_replay"]["defect_assessment"] == "PENDING_PUBLIC_EVIDENCE_REVIEW"
    native.assert_not_called()
    assert Path(root / "result.json").exists()
