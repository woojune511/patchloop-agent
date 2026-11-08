"""The paired invocation must not launch another arm after an uncertain row."""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from diagnostics import hypothesis_pair_panel as panel
from patchloop.dev.contracts import DevRunRequest
from patchloop.errors import ContractError
from patchloop.runtime import repository_root
from patchloop.util import sha256_json


def test_confirmed_packet_stops_before_next_arm_and_cannot_restart(tmp_path, monkeypatch):
    root = tmp_path / "packet"
    seen = []
    rows = []
    for index, arm in panel.ORDER:
        req = DevRunRequest(
            provider="openai", model="gpt-5.4-2026-03-05", context_policy="segmented-v1",
            task=repository_root() / "tasks/dev-train/current-dev20" / str(index) / "public.yaml",
            env_file=tmp_path / "unused.env", max_cost_usd=panel.ROW_CAP,
            state_root=root / "state" / f"{arm}{index}",
        )
        rows.append({"request": req.model_dump(mode="json"), "label": f"{arm}{index}"})
    saved = {"sources": "src", "dependencies": "deps", "rows": rows}
    panel.save(root, "manifest.json", saved)
    monkeypatch.setattr(panel, "packet", lambda *_: saved)
    monkeypatch.setattr(panel.runner, "_live_sandbox_preflight", lambda *_: None)
    monkeypatch.setattr(panel.dependencies, "admit", lambda *_: None)
    monkeypatch.setattr(panel.dependencies, "load_dependencies", lambda *_: None)
    monkeypatch.setattr(panel.runner, "DockerProbeSandbox",
                        lambda **_: SimpleNamespace(preflight=lambda: None))

    def wave(rows, *, workers, total_cap, **_):
        assert workers == 1 and total_cap == panel.ROW_CAP
        seen.append(rows[0]["label"])
        return {"stopped": len(seen) == 2, "rows": [{"ok": len(seen) < 2}]}

    monkeypatch.setattr(panel.parallel_dev_batch, "run_parallel_rows", wave)
    digest = sha256_json(saved)
    with pytest.raises(ContractError, match="approved manifest"):
        panel.run(root, "different")
    assert not seen
    panel.run(root, digest)
    assert seen == ["A16", "B16"]
    with pytest.raises(ContractError, match="already started"):
        panel.run(root, digest)
