"""Retired pair policy stays readable without a fresh execution entry point."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError
from typer.testing import CliRunner

from patchloop.cli import app
from patchloop.dev import hypothesis_pair as pair
from patchloop.dev.contracts import DevRunRequest, RequestedTool, dev_tool_surface_hash
from patchloop.dev.tools import dev_tool_schemas, validate_tool_batch
from patchloop.errors import ContractError


def test_fresh_dev_rejects_retired_hypothesis_option():
    result = CliRunner().invoke(app, ["dev", "--hypothesis-policy", pair.POLICY])
    assert result.exit_code == 2
    assert "No such option: --hypothesis-policy" in result.output

    with pytest.raises(ValidationError, match="hypothesis_policy"):
        DevRunRequest.model_validate({
            "provider": "mock", "model": "mock-dev", "task": Path("public.yaml"),
            "context_policy": "segmented-v1", "enable_probes": True,
            "verification_policy": "public-checks-v1", "hypothesis_policy": pair.POLICY,
        })


def test_fresh_dev_keeps_ordinary_probes_and_rejects_retired_tool():
    schemas = dev_tool_schemas(finish_enabled=True, allowed_tools=("run_probe", "finish_task"))
    assert {schema["name"] for schema in schemas} == {"run_probe", "finish_task"}
    with pytest.raises(ContractError, match="unknown dev-head tool"):
        validate_tool_batch([RequestedTool(name=pair.TOOL, action_id="stale-diagnosis")])


def test_recorded_pair_tool_surface_and_journal_remain_readable():
    assert dev_tool_surface_hash() == (
        "sha256:ceb15fb71bee17e415b01351db1ebbd2dc76399af079ac69c85469d3efb98056"
    )
    assert dev_tool_surface_hash(planning_policy="brief-v1", hypothesis_policy=pair.POLICY) == (
        "sha256:46b1718b17b734ff6827ce8b133ba917337af025022d8030683220fb3f7126c6"
    )

    diagnosis = {"cause": "one cause", "input": "one case", "prediction": "one result"}
    events = [{
        "event_type": "action_finished",
        "payload": {"result": {
            "action_id": action_id,
            "tool": pair.TOOL,
            "status": "succeeded",
            "workspace_diff_hash": "original",
            "output": output,
        }},
    } for action_id, output in (
        ("open", {"phase": "offer"}),
        ("first", {"phase": "sample", "diagnosis": diagnosis}),
        ("second", {"phase": "sample", "diagnosis": diagnosis}),
        ("close", {"phase": "compare", "reason": "Both predictions coincide"}),
    )]
    assert pair.review(events) == {
        "phase": "review", "request_id": "open", "base_diff_hash": "original",
        "diagnoses": [diagnosis, diagnosis], "reason": "Both predictions coincide",
    }
