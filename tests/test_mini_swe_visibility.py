"""Patch disclosure, frozen test artifacts, and post-designer evaluation boundaries."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from diagnostics import mini_swe_review as review
from patchloop.dev.state import DevJournal
from patchloop.util import sha256_bytes


@pytest.mark.parametrize("overrides", [
    {"patch_visibility": "shown"},
    {"review": "none"},
    {"patch_visibility": "hidden", "review": "none", "counterexample_candidates": 1},
    {"test_design_strategy": "standard"},
    {"test_design_strategy": "contract-transfer", "review": "none"},
    {"test_design_strategy": "contract-transfer-novelty", "review": "none"},
    {"test_design_strategy": "behavior-preservation", "review": "none"},
    {"test_design_strategy": "behavior-preservation", "review": "none",
     "patch_visibility": "hidden"},
])
def test_test_design_cannot_mix_changed_branch_or_candidate_count_instructions(overrides):
    data = {
        "provider": "mock", "task": "public.yaml", "upstream": "upstream",
        "prepared_source": "source.json", "native_row": "native.json", "native_python": "python",
        "public_module": "example", "state_root": "state", "model": review.mini.FULL_MODEL,
        "mock_commands": ["true"], "frozen_patch": "candidate.patch",
        "frozen_patch_hash": sha256_bytes(b"patch"),
    }
    with pytest.raises(ValidationError):
        review.ReviewRequest.model_validate(data | overrides)


@pytest.mark.parametrize("visibility", ["shown", "hidden"])
@pytest.mark.parametrize("outcome", [
    "submitted", "call_limit", "source_changed", "billing_unknown", "cleanup_unknown",
    "original_replay_failed",
])
def test_design_artifacts_freeze_before_both_replays_and_uncertainty_stops(
    tmp_path, monkeypatch, visibility, outcome,
):
    patch = b"PUBLIC CANDIDATE"
    probe = b"assert contract(public_input), 'public requirement'\n"
    report = b"Public expectation and original observation; no candidate outcome.\n"
    root = tmp_path / "design"
    root.mkdir()
    (root / "frozen.patch").write_bytes(patch)
    req = SimpleNamespace(
        state_root=root, solver_seconds=120, provider="mock", mock_commands=["true"],
        max_actions=5, frozen_patch_hash=sha256_bytes(patch), patch_visibility=visibility,
    )
    events = []

    class Environment:
        actions = 1

        def __init__(self, *args, **kwargs):
            self.closed = False

        def freeze(self, patch):
            raise AssertionError("Designer must never execute the candidate")

        def freeze_base(self, disclosed):
            assert disclosed == (patch if visibility == "shown" else None)
            events.append("original_source")

        def verify_frozen(self):
            if outcome == "source_changed":
                raise review.mini.OperationalStop("original source changed")

        def capture_probe(self):
            return probe

        def capture_file(self, path):
            assert path == "/tmp/review/report.txt"
            return report

        def cleanup(self):
            if outcome == "cleanup_unknown":
                raise review.mini.OperationalStop("designer cleanup unconfirmed")
            if not self.closed:
                events.append("cleanup")
                self.closed = True

    class Agent:
        def __init__(self, model, env, **config):
            self.model = model

        def run(self, text):
            events.append("design")
            self.model.calls += 1
            self.model.uncertain = outcome == "billing_unknown"
            return {"exit_status": "LimitsExceeded" if outcome == "call_limit" else "Submitted",
                    "submission": "report"}

        def serialize(self):
            return {"messages": []}

    def replay(request, row, captured, *, original=False):
        assert "cleanup" in events
        assert captured == probe == (root / "probe.py").read_bytes()
        assert (root / "design-report.txt").read_bytes() == report
        frozen = [e for e in DevJournal(root, "run_dev_review").events()
                  if e["event_type"] == "test_design_artifacts_frozen"]
        assert len(frozen) == 1 and frozen[0]["payload"]["probe_hash"] == sha256_bytes(probe)
        assert frozen[0]["payload"]["report_hash"] == sha256_bytes(report)
        if original:
            assert events == ["original_source", "design", "cleanup"]
            events.append("original_replay")
            if outcome == "original_replay_failed":
                raise review.mini.OperationalStop("uncertain replay cleanup")
        else:
            assert events[-1] == "original_replay"
            events.append("candidate_replay")
        return {"exit_code": 0 if original else 1, "cleanup": "CONFIRMED"}

    native = Mock(side_effect=AssertionError("no native grading in a fixed-patch diagnostic"))
    monkeypatch.setattr(review, "FrozenEnvironment", Environment)
    monkeypatch.setattr(review, "assess_probe", replay)
    monkeypatch.setattr(review.mini, "check_environment", lambda *args: None)
    monkeypatch.setattr(review.mini.evaluation, "assess_patch", native)
    result = review.solve(req, Agent, {"model": {}, "agent": {}},
                          {"instance_id": "public-task"}, "PUBLIC TASK")
    success = outcome in ("submitted", "call_limit")
    assert result["stop"] != success
    assert ("candidate_replay" in events) == success
    assert result["scripted_calls"] == 1
    assert result["native"] == "NOT_RUN"
    if success:
        assert result["submitted"] == (outcome == "submitted")
        assert result["original_replay"]["exit_code"] == 0
        assert result["public_replay"]["exit_code"] == 1
        assert result["report_hash"] == sha256_bytes(report)
    native.assert_not_called()
