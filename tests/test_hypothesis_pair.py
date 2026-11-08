"""Scripted A/B tests measure the mechanism, not a change in model quality."""
from __future__ import annotations

import json

import pytest
from pydantic import ValidationError
from test_dev_planning import request as base_request
from test_dev_probe_cases import CANDIDATE, ExecutingProbe
from test_dev_runner import _crash_journal_once, _enveloped_run_id, _SimulatedCrash
from test_dev_segments import configured

from patchloop.artifacts import ArtifactStore
from patchloop.contracts import Artifact
from patchloop.dev import hypothesis_pair as pair
from patchloop.dev import runner
from patchloop.dev.contracts import DevModelTurn, DevRunRequest, PublicTurnDecision, RequestedTool
from patchloop.dev.conversation import reconstruct_state
from patchloop.dev.model import MockDevAdapter
from patchloop.dev.state import DevJournal


def request(root, mode):
    return DevRunRequest.model_validate({
        **base_request(root).model_dump(), "context_policy": "segmented-v1", "enable_probes": True,
        "repair_recheck": True, "verification_policy": "public-checks-v1",
        "hypothesis_policy": mode,
        "limits": {"max_model_calls": 40, "max_tool_actions": 100, "max_accepted_mutations": 12},
    })


def action(name, action_id, arguments, **annotations):
    return DevModelTurn(tool_calls=[RequestedTool(name=name, action_id=action_id,
                        arguments=arguments, preserve_annotation_presence=True, **annotations)])


def scripted(monkeypatch, *, abstain=False, broken_probe=False, invalid_sample=False):
    backend = ExecutingProbe()
    monkeypatch.setattr(runner, "DockerProbeSandbox", lambda: backend)
    original = MockDevAdapter.next_turn
    samples, owner = [], []
    causes = ["Physical-line splitting resets the reader", "Only newline normalization is wrong"]
    predictions = ["one record splits across two rows", "the record stays in one row"]

    def next_turn(self, context, tools):
        state = json.loads(context)
        if state["available_tool_names"] == [pair.TOOL]:
            n = len(samples)
            samples.append((context, tools))
            return action(pair.TOOL, f"proposal-{n}", {
                "cause": "" if invalid_sample else causes[n], "input": "one quoted newline",
                "prediction": predictions[n]})
        card = state.get("hypothesis_comparison", {})
        owner.append(card)
        if card.get("phase") == "offer":
            return action(pair.TOOL, "open-pair", {})
        if card.get("phase") == "compare":
            assert [h["prediction"] for h in card["diagnoses"]] == predictions
            if abstain:
                return action(pair.TOOL, "no-test", {"reason": "No executable distinction here."})
            return action("run_probe", "distinguish", {
                "question": "Does the quoted record split into two rows or remain in one?",
                "python_source": "raise ValueError(123)" if broken_probe else CANDIDATE,
                "replay_action_id": None, "call_path": None,
                "purpose": {"kind": "helper"}}, turn_decision=PublicTurnDecision(
                    mode="verify", basis="Observe which prediction matches the public parser."))
        # The real segmented wire may inline a retained source in the current catalog.
        if not state.get("source_spans") and state.get("current_sources"):
            state["source_spans"] = [
                {"path": group["path"], "file_hash": group["file_hash"], **span}
                for group in state["current_sources"] for span in group.get("inline_spans", [])
            ]
            context = json.dumps(state)
        turn = original(self, context, tools)
        if len(turn.tool_calls) > max(1, state["action_horizon"]["max_parallel_reads_this_turn"]):
            turn.tool_calls = [c for c in turn.tool_calls if c.name == "read_file"]
        if (card.get("phase") == "review" and not abstain and not broken_probe
                and not state["current_diff"]["patch"]):
            # This scripted editor chooses the physical-splitting repair only on its prediction.
            rows = json.loads(card["observation"]["stdout"])
            assert rows == [["h", "v"], ["first"], ['second"', "x"]]
            assert turn.tool_calls[0].name == "replace_text"
        return turn

    monkeypatch.setattr(MockDevAdapter, "next_turn", next_turn)
    return backend, samples, owner


def journal_for(req):
    return DevJournal(req.state_root, _enveloped_run_id(req.state_root))


def test_same_budget_baseline_and_independent_samples_deliver_observation(tmp_path, monkeypatch):
    backend, samples, owner = scripted(monkeypatch)
    a, b = request(tmp_path / "a", "none"), request(tmp_path / "b", pair.POLICY)
    assert a.limits == b.limits and "hypothesis_policy" not in a.model_dump()
    baseline = runner.run_dev(a)["runs"][0]
    assert baseline["terminal"] == "EVALUATOR_PASS", baseline
    assert not any(owner) and not samples
    outcome = runner.run_dev(b)["runs"][0]
    assert outcome["terminal"] == "EVALUATOR_PASS", outcome
    assert len(samples) == 2 and samples[0] == samples[1]
    assert backend.sources == [CANDIDATE]
    journal = journal_for(b)
    store = ArtifactStore(journal.root / "artifacts")
    turns = [e["payload"] for e in journal.events() if e["event_type"] == "turn_started"]
    blind = [t for t in turns if t["available_tool_names"] == [pair.TOOL]]
    assert len(blind) == 2 and blind[0]["model_input_hash"] == blind[1]["model_input_hash"]
    assert all(not t["transcript_action_ids"] for t in blind)
    def input_state(t):
        items = json.loads(store.read_bytes(Artifact.model_validate(t["model_input_artifact"])))
        return reconstruct_state(items, context_policy="segmented-v1")
    frozen = input_state(blind[0])
    assert set(frozen) == {"public_task", "source_spans", "available_tool_names"}
    assert "text.splitlines()" in "".join(s["content"] for s in frozen["source_spans"])
    actual = [input_state(t).get("hypothesis_comparison", {}) for t in turns]
    observed = next(c for c in actual if c.get("phase") == "review")
    assert observed["observation"]["action_id"] == "distinguish" and not observed["historical"]
    assert "first" in observed["observation"]["stdout"]
    assert any(c.get("historical") and c["observation"] == observed["observation"] for c in actual)
    base_turns = [e for e in journal_for(a).events() if e["event_type"] == "turn_started"]
    assert len(turns) == len(base_turns) + 4


def test_resume_first_diagnosis_without_repeating_it_or_inventing_probe(tmp_path, monkeypatch):
    backend, samples, owner = scripted(monkeypatch, abstain=True)
    req = request(tmp_path, pair.POLICY)
    _crash_journal_once(monkeypatch, event_type="action_finished", when="after",
                        predicate=lambda p: p["result"]["action_id"] == "proposal-0")
    with pytest.raises(_SimulatedCrash):
        runner.run_dev(req)
    resumed = req.model_copy(update={"resume_run_id": _enveloped_run_id(tmp_path)})
    result = runner.run_dev(resumed)["runs"][0]
    assert result["terminal"] == "EVALUATOR_PASS", result
    assert len(samples) == 2 and samples[0] == samples[1] and not backend.sources
    view = next(c for c in owner if c.get("phase") == "review")
    assert view["reason"] == "No executable distinction here." and "observation" not in view
    assert runner.run_dev(resumed)["runs"][0] == result


def test_insufficient_exploration_budget_keeps_owner_and_finish(tmp_path, monkeypatch):
    _, samples, owner = scripted(monkeypatch)
    req = request(tmp_path, pair.POLICY)
    req = req.model_copy(update={"limits": req.limits.model_copy(update={"max_model_calls": 6})})
    result = runner.run_dev(req)["runs"][0]
    assert result["terminal"] == "EVALUATOR_PASS", result
    assert not samples and not any(owner)
    with pytest.raises(ValidationError, match="independent-pair-v1 requires"):
        DevRunRequest.model_validate({**req.model_dump(), "enable_probes": False})


def test_invalid_diagnosis_releases_owner_without_resampling(tmp_path, monkeypatch):
    backend, samples, owner = scripted(monkeypatch, invalid_sample=True)
    outcome = runner.run_dev(request(tmp_path, pair.POLICY))["runs"][0]
    assert outcome["terminal"] == "EVALUATOR_PASS", outcome
    assert len(samples) == 1 and not backend.sources
    released = next(c for c in owner if c.get("phase") == "released")
    assert not released["diagnoses"] and "phase" in released["reason"]


def test_failed_probe_is_delivered_as_failure_without_completion_credit(tmp_path, monkeypatch):
    backend, _, owner = scripted(monkeypatch, broken_probe=True)
    outcome = runner.run_dev(request(tmp_path, pair.POLICY))["runs"][0]
    assert outcome["terminal"] == "EVALUATOR_PASS", outcome
    assert len(backend.sources) == 1
    obs = next(c["observation"] for c in owner if c.get("phase") == "review")
    assert obs["exit_code"] == 1 and "ValueError" in obs["stderr"]
    assert not obs["counts_toward_completion"]


def test_count_and_dispatch_each_blind_request_without_peer_ciphertext(tmp_path, monkeypatch):
    backend, _, _ = scripted(monkeypatch, abstain=True)
    req, inputs, counted, _ = configured(monkeypatch, tmp_path, planning="brief-v1")
    req = req.model_copy(update={"hypothesis_policy": pair.POLICY, "enable_probes": True,
                                 "verification_policy": "public-checks-v1"})
    result = runner.run_dev(req)["runs"][0]
    # Synthetic provider and sandbox: only request/receipt behavior is under test.
    assert result["artifact_hashes"]["submitted_patch"], result
    assert not backend.sources
    assert inputs == counted
    journal = journal_for(req)
    events = journal.events()
    turns = [e["payload"] for e in events if e["event_type"] == "turn_started"]
    indexes = [i for i, t in enumerate(turns) if t["available_tool_names"] == [pair.TOOL]]
    assert len(indexes) == 2
    i, j = indexes
    assert inputs[i] == inputs[j]
    assert turns[i]["counted_request_hash"] == turns[j]["counted_request_hash"]
    assert turns[i]["selected_count_id"] != turns[j]["selected_count_id"]
    assert len([e for e in events if e["event_type"] == "provider_call_finished"]) == len(turns)
    assert not any(v.get("type") in {"reasoning", "function_call", "function_call_output"}
                   for v in inputs[j])
