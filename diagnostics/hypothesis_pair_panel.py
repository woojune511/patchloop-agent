"""Prepare the two-task paired pilot offline, or execute its exact approved packet."""
from __future__ import annotations

import argparse
import json
from decimal import Decimal
from pathlib import Path

from diagnostics import parallel_dev_batch
from diagnostics.positive_verification_panel import require, save
from patchloop import prepared_probe_dependencies as dependencies
from patchloop.artifacts import ArtifactStore
from patchloop.dev import hypothesis_pair, runner
from patchloop.dev.contracts import DevRunRequest
from patchloop.dev.evaluation_completion import load_evaluation_completion
from patchloop.dev.state import DevJournal
from patchloop.prepared_source import admission_hash, load_source
from patchloop.runtime import git_commit, repository_root, runtime_content_hash
from patchloop.task_loader import load_task_package
from patchloop.util import sha256_json

ORDER = ((16, "A"), (16, "B"), (9, "B"), (9, "A"))
JOURNAL = "run_dev_hypothesis_pair_panel"
ROW_CAP = Decimal("4.00")
CAP = Decimal("16.00")


def packet(root, sources, dependency_root):
    repo = repository_root()
    for path in (repo, sources, dependency_root):
        require(not root.is_relative_to(path) and not path.is_relative_to(root),
                "panel state must be separate from the repository and prepared inputs")
    require((repo / ".env").is_file(), "missing credential file")
    inputs, rows = {}, []
    for index, arm in ORDER:
        task = repo / "tasks/dev-train/current-dev20" / str(index) / "public.yaml"
        source = sources / str(index) / "prepared-source.json"
        deps = dependency_root / str(index) / "prepared-probe-dependencies.json"
        if index not in inputs:
            pkg = load_task_package(task.parent)
            runner._live_task_is_admitted(task.parent, pkg)
            runner._live_source_preflight(task.parent, pkg)
            digest = admission_hash(source)
            load_source(source, pkg.public.repository.url, pkg.public.repository.base_commit,
                        expected_hash=digest)
            dep_id = dependencies.admit(deps)
            dependencies.load_dependencies(deps, pkg.public, dep_id).verify()
            inputs[index] = {"task_hash": pkg.task_content_hash, "source_hash": digest,
                             "dependency_identity": dep_id.model_dump(mode="json"),
                             "evaluator_image": pkg.environment.image_digest}
        label = f"{arm}{index}"
        req = DevRunRequest(
            task=task, provider="openai", model="gpt-5.4-2026-03-05", reasoning_effort="xhigh",
            env_file=repo / ".env", repeat=1, max_cost_usd=ROW_CAP, max_output_tokens=25_000,
            state_root=root / "state" / label, prepared_source=source,
            prepared_probe_dependencies=deps, enable_probes=True, repair_recheck=True,
            verification_policy="public-checks-v1", context_policy="segmented-v1",
            planning_policy="brief-v1", evaluation_reserve_seconds=330,
            hypothesis_policy=hypothesis_pair.POLICY if arm == "B" else "none",
        )
        rows.append({"label": label, "request": req.model_dump(mode="json"), **inputs[index]})
    return {"schema": "pre-edit-hypotheses-panel-v1", "official": False, "claim_eligible": False,
            "commit": git_commit(), "runtime_hash": runtime_content_hash(), "sources": str(sources),
            "dependencies": str(dependency_root), "cap_usd": str(CAP), "rows": rows}


def prepare(root, sources, deps):
    require(not root.exists(), "fresh external panel root required")
    planned = packet(root, sources, deps)
    save(root, "manifest.json", planned)
    digest = sha256_json(planned)
    DevJournal(root, JOURNAL).append("panel_prepared", {"packet_hash": digest, "provider_calls": 0})
    return digest


def assess(_index, value, request):
    run = value["result"]["runs"][0]
    journal = DevJournal(request.state_root, run["run_id"])
    receipt = None
    if run.get("artifact_hashes", {}).get("submitted_patch"):
        receipt = load_evaluation_completion(
            journal, ArtifactStore(request.state_root / "artifacts"), journal.load_envelope())
        require(receipt is not None and not receipt.stop_remaining
                and receipt.artifact_hashes == run["artifact_hashes"], "unsettled evaluation")
    return {"ok": True, "terminal": run["terminal"],
            "evaluation": receipt.summary.model_dump(mode="json") if receipt else None,
            "comparison": hypothesis_pair.review(journal.events())
            if request.hypothesis_policy != "none" else None}


def run(root, approved_hash):
    saved = json.loads((root / "manifest.json").read_bytes())
    require(sha256_json(saved) == approved_hash, "the approved manifest hash must match")
    current = packet(root, Path(saved["sources"]), Path(saved["dependencies"]))
    require(current == saved, "comparison inputs changed")
    journal = DevJournal(root, JOURNAL)
    with journal.execution_lock():
        require(not any(e["event_type"] == "panel_started" for e in journal.events()),
                "this invocation already started")
        requests = [DevRunRequest.model_validate(r["request"]) for r in saved["rows"]]
        require(sum(r.max_cost_usd for r in requests) == CAP, "fixed caps do not sum to USD16")
        require(all(not r.state_root.exists() for r in requests), "fresh rows required")
        # Check all required local images before spending on either task.
        for index in (16, 9):
            req = DevRunRequest.model_validate(next(row["request"] for row in saved["rows"]
                                                if row["label"] == f"A{index}"))
            pkg = load_task_package(req.task.parent)
            runner._live_sandbox_preflight(pkg)
            deps = req.prepared_probe_dependencies
            runner.DockerProbeSandbox(dependencies=dependencies.load_dependencies(
                deps, pkg.public, dependencies.admit(deps))).preflight()
        journal.append("panel_started", {"packet_hash": approved_hash, "total_cap_usd": str(CAP)})
        for row in saved["rows"]:
            wave = parallel_dev_batch.run_parallel_rows(
                [row], workers=1, total_cap=ROW_CAP, journal=journal, after_row=assess)
            journal.append("paired_row_closed", {"label": row["label"], "outcome": wave})
            if wave["stopped"] or len(wave["rows"]) != 1 or not wave["rows"][0]["ok"]:
                break
        journal.append("panel_closed", {"packet_hash": approved_hash})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    freeze = subs.add_parser("prepare")
    freeze.add_argument("root", type=Path)
    freeze.add_argument("--sources", type=Path, required=True)
    freeze.add_argument("--dependencies", type=Path, required=True)
    execute = subs.add_parser("run")
    execute.add_argument("root", type=Path)
    execute.add_argument("--approved-manifest", required=True)
    args = parser.parse_args()
    if args.mode == "prepare":
        print(prepare(args.root.resolve(), args.sources.resolve(), args.dependencies.resolve()))
    else:
        run(args.root.resolve(), args.approved_manifest)
