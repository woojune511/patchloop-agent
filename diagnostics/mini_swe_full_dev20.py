"""Fresh GPT-5.4 mini-SWE dev20 panel with bounded parallel admissions."""

from __future__ import annotations

import argparse
import json
import shlex
import time
from dataclasses import asdict
from decimal import Decimal
from pathlib import Path

import yaml

from diagnostics import mini_swe_dev20 as baseline
from diagnostics import mini_swe_parallel as parallel
from diagnostics import portfolio_dev20
from diagnostics.mini_swe_runtime import (
    UPSTREAM_REVISION,
    CountedModel,
    PublicContainer,
    command,
    load_upstream,
)
from diagnostics.positive_verification_panel import require, save
from patchloop.artifacts import ArtifactStore
from patchloop.deadline import ExecutionDeadline, ExecutionDeadlineExceeded
from patchloop.dev.cost import pricing_for_model
from patchloop.dev.state import DevJournal
from patchloop.environment import load_exact_openai_api_key
from patchloop.runtime import git_commit, repository_root, runtime_content_hash
from patchloop.task_loader import load_public_task, load_task_package
from patchloop.util import canonical_json, sha256_json

MODEL = "gpt-5.4-2026-03-05"
UPSTREAM = Path("C:/pt/mini20prep05")
ROW_CAP = Decimal("1.50")
TOTAL_CAP = Decimal("30")
WORKERS = 4
MAX_CALLS = 40
MAX_ACTIONS = 100
SOLVER_SECONDS = 1470
JOURNAL = "run_dev_minifullpanel"
LIMITS = {"LimitsExceeded", "TimeExceeded", "CallLimit", "CostOrContextLimit", "ActionLimit",
          "SolverDeadline", "RepeatedFormatError"}


def configuration():
    config = yaml.safe_load(
        (UPSTREAM / "upstream/src/minisweagent/config/benchmarks/swebench.yaml")
        .read_text(encoding="utf-8")
    )
    config["agent"].update(step_limit=MAX_CALLS, cost_limit=float(ROW_CAP),
                           wall_time_limit_seconds=SOLVER_SECONDS, output_path=None)
    config["model"].update(model_name=MODEL, model_kwargs={"reasoning_effort": "xhigh"})
    return config


def price():
    return {key: str(value) for key, value in asdict(pricing_for_model(MODEL)).items()}


def prepare(root, live, credential_file):
    repo = repository_root().resolve()
    require(not root.exists() and not live.exists(), "fresh roots required")
    require(not root.is_relative_to(repo) and not live.is_relative_to(repo)
            and not root.is_relative_to(live) and not live.is_relative_to(root),
            "separate external roots required")
    load_exact_openai_api_key(credential_file)
    load_upstream(UPSTREAM)
    old = json.loads((UPSTREAM / "manifest.json").read_bytes())
    require([row["index"] for row in old["rows"]] == list(range(1, 21)), "exact dev20 roster")
    rows = []
    marker = "\n\nPublic task contract (not additional bug hints):\n"
    for previous in old["rows"]:
        public_path = (repo / "tasks/dev-train/current-dev20"
                       / str(previous["index"]) / "public.yaml")
        public = load_public_task(public_path)
        require(public.split == "dev-train" and public.repository.base_commit
                == previous["base_commit"], "public base/split changed")
        text = baseline.task_text(public)
        previous_text = Path(previous["task_text"]).read_text(encoding="utf-8")
        old_issue, old_contract = previous_text.split(marker, 1)
        require(old_issue == text.split(marker, 1)[0].replace("\r\n", "\n"),
                "public issue changed")
        require(json.loads(old_contract.splitlines()[0])["constraints"]
                == public.constraints.model_dump(mode="json"), "public scope changed")
        path = root / "public" / str(previous["index"]) / "task.txt"
        path.parent.mkdir(parents=True, exist_ok=False)
        path.write_bytes(text.encode("utf-8"))
        rows.append(previous | {"task": str(public_path),
            "task_content_hash": load_task_package(public_path.parent).task_content_hash,
            "task_text": str(path), "task_text_hash": baseline.file_hash(path)})
    config = configuration()
    save(root, "config.json", config)
    packet = {
        "schema_version": "mini-swe-full-dev20-v1", "official": False,
        "claim_eligible": False, "agent": "mini-SWE-agent", "version": "2.4.6",
        "revision": UPSTREAM_REVISION, "upstream_root": str(UPSTREAM),
        "model": MODEL, "reasoning_effort": "xhigh", "max_output_tokens": 25000,
        "max_input_tokens": 250000, "credential_file": str(credential_file),
        "repeat": 1, "workers": WORKERS, "max_model_calls": MAX_CALLS,
        "max_shell_actions": MAX_ACTIONS, "solver_seconds": SOLVER_SECONDS,
        "native_evaluation_seconds": 330, "row_cap_usd": str(ROW_CAP),
        "total_cap_usd": str(TOTAL_CAP), "transfer": False, "retry": False,
        "resume": False, "accepted_edit_limit": None, "rows": rows,
        "live_root": str(live), "harness_git_commit": git_commit(),
        "runtime_hash": runtime_content_hash(), "bindings": baseline.bindings(UPSTREAM),
        "config_hash": baseline.file_hash(root / "config.json"),
        "native_identity": portfolio_dev20.native_identity(), "pricing": price(),
        "pricing_source": "https://developers.openai.com/api/docs/pricing",
        "pricing_verified_date_kst": "2026-10-30",
        "baseline_manifest_hash": baseline.file_hash(UPSTREAM / "manifest.json"),
        "comparison": "descriptive development baseline; no automatic policy adoption",
        "differences_from_original_mini": ["full GPT-5.4 snapshot", "four workers",
            "USD1.50 per row", "250K counted-input bound", "public metadata restored",
            "current task packages and public check wrappers"],
    }
    save(root, "manifest.json", packet)
    digest = sha256_json(packet)
    DevJournal(root, JOURNAL).append("external_panel_prepared",
                                    {"packet_hash": digest, "provider_calls": 0})
    return {"packet_hash": digest, "rows": len(rows), "provider_calls": 0}


def validate(root, digest):
    packet = json.loads((root / "manifest.json").read_bytes())
    require(sha256_json(packet) == digest, "packet hash mismatch")
    require(packet["model"] == MODEL and packet["workers"] == WORKERS
            and packet["max_model_calls"] == MAX_CALLS and packet["repeat"] == 1
            and packet["row_cap_usd"] == str(ROW_CAP)
            and packet["total_cap_usd"] == str(TOTAL_CAP), "execution scope drift")
    require(packet["bindings"] == baseline.bindings(UPSTREAM), "source/dependency drift")
    require(packet["runtime_hash"] == runtime_content_hash(), "runtime drift")
    require(packet["native_identity"] == portfolio_dev20.native_identity(), "grader drift")
    require(packet["pricing"] == price(), "pricing drift")
    require(packet["config_hash"] == baseline.file_hash(root / "config.json")
            and json.loads((root / "config.json").read_bytes()) == configuration(),
            "config or upstream prompt drift")
    require(packet["baseline_manifest_hash"] == baseline.file_hash(UPSTREAM / "manifest.json"),
            "baseline input manifest drift")
    old = json.loads((UPSTREAM / "manifest.json").read_bytes())
    require(len(packet["rows"]) == 20, "exact twenty rows required")
    rebound = {"task", "task_content_hash", "task_text", "task_text_hash"}
    require(all({k: v for k, v in row.items() if k not in rebound}
                == {k: v for k, v in previous.items() if k not in rebound}
                for row, previous in zip(packet["rows"], old["rows"], strict=True)),
            "task/source/native roster drift")
    load_exact_openai_api_key(packet["credential_file"])
    for row in packet["rows"]:
        public = load_public_task(row["task"])
        require(public.split == "dev-train", "dev-train only")
        require(load_task_package(Path(row["task"]).parent).task_content_hash
                == row["task_content_hash"], "task package drift")
        require(Path(row["task_text"]).read_bytes() == baseline.task_text(public).encode("utf-8"),
                "public-only task projection drift")
        for path, digest_key in (
            ("source_archive", "source_archive_hash"), ("task_text", "task_text_hash"),
            ("native_row", "native_row_hash"),
        ):
            require(baseline.file_hash(row[path]) == row[digest_key], f"{path} drift")
        image = json.loads(command(["docker", "image", "inspect", row["image"]]).stdout)[0]
        require(image["Id"] == row["image_id"] and not image["Config"].get("Volumes"),
                "local image drift")
    return packet


def preflight(root, digest):
    packet = validate(root, digest)
    require(not (root / "preflight.json").exists(), "immutable preflight receipt")
    results = []
    for row in packet["rows"]:
        env = PublicContainer(row, root / "canaries" / str(row["index"]),
                              ExecutionDeadline.from_remaining(120))
        try:
            program = f"import {row['public_module']}; import pytest\n"
            if row["public_module"] == "astroid":
                program += "assert astroid.parse('value = 1').body\n"
            if row["public_module"] == "sqlfluff":
                program += ("from sqlfluff.core import FluffConfig, Linter\n"
                            "from sqlfluff.core.plugin.host import get_plugin_manager\n"
                            "assert len(get_plugin_manager().get_plugins()) == 1\n"
                            "config = FluffConfig.from_kwargs()\n"
                            "assert config.get('dialect') == 'ansi'\n"
                            "linted = Linter(config=config).lint_string('select 1\\n')\n"
                            "assert linted.tree is not None\n")
            program += "print('PUBLIC_ENVIRONMENT_READY')\n"
            script = ("test ! -e /root/eval.sh && test ! -e /eval.sh && "
                      "test ! -e /patch.diff && test ! -e /.patchloop-hidden && "
                      "test ! -e /testbed/.patchloop-hidden && "
                      'test $(git rev-list --count HEAD) = 1 && test -z "$(git remote)" && '
                      "git diff --exit-code && python -c " + shlex.quote(program))
            require(b"PUBLIC_ENVIRONMENT_READY" in env.operator_command(script).stdout,
                    "public environment canary failed")
            inspection = json.loads(command(["docker", "inspect", env.name]).stdout)[0]
            host = inspection["HostConfig"]
            require(not inspection["Mounts"] and host["NetworkMode"] == "none"
                    and host["ReadonlyRootfs"] and inspection["Image"] == row["image_id"],
                    "sandbox drift")
            results.append({"index": row["index"], "public_environment": "PASS",
                            "inspection_hash": ArtifactStore(root / "artifacts")
                            .put_json(inspection).content_hash})
        finally:
            env.cleanup()
        print(canonical_json({"preflight_task": row["index"], "status": "PASS"}), flush=True)
    receipt = {"packet_hash": digest, "rows": results, "provider_calls": 0, "cost_usd": "0"}
    save(root, "preflight.json", receipt)
    DevJournal(root, JOURNAL).append("external_preflight_passed", {"receipt": sha256_json(receipt)})
    return receipt


def execute_row(client, config, row, folder, Agent, *, stop_event, admission_lock):
    start = time.monotonic()
    deadline = ExecutionDeadline.from_remaining(SOLVER_SECONDS)
    model = CountedModel(client, config["model"], folder, deadline, model=MODEL,
                         cap_usd=ROW_CAP, max_calls=MAX_CALLS, max_input_tokens=250000,
                         stop_event=stop_event, admission_lock=admission_lock)
    result = {"index": row["index"], "instance_id": row["instance_id"],
              "native": "NOT_RUN", "scope": "NOT_RUN", "registered": "NOT_RUN",
              "submitted": False, "candidate_origin": "NONE", "stop_panel": False}
    env = None
    try:
        if stop_event.is_set():
            result["terminal"] = "BatchStopped"
            return result
        env = PublicContainer(row, folder, deadline, max_actions=MAX_ACTIONS)
        agent = Agent(model, env, **config["agent"])
        answer = {}
        try:
            answer = agent.run(Path(row["task_text"]).read_text(encoding="utf-8"))
            result["terminal"] = answer.get("exit_status")
        except ExecutionDeadlineExceeded:
            result["terminal"] = "SolverDeadline"
        finally:
            save(folder, "trajectory.json", agent.serialize())
        require(not model.uncertain, "provider accounting uncertain")
        if result["terminal"] == "Submitted" and answer.get("submission", "").strip():
            patch = folder / "submitted.patch"
            with patch.open("xb") as stream:
                stream.write(answer["submission"].encode("utf-8"))
            result.update(submitted=True, candidate_origin="agent_submission",
                          patch_hash=baseline.file_hash(patch))
        elif result["terminal"] not in LIMITS | {"Submitted"}:
            result["stop_panel"] = True
            stop_event.set()
        env.cleanup()
        if result["submitted"]:
            result.update(baseline.assess_patch(folder, row, patch))
    except Exception as exc:
        stop_event.set()
        result.setdefault("terminal", "OperationalStop")
        result.update(error_type=type(exc).__name__, stop_panel=True)
    finally:
        try:
            if env is not None:
                env.cleanup()
                result["environment_cleanup"] = "CONFIRMED"
        except Exception as exc:
            stop_event.set()
            result.update(cleanup_error=type(exc).__name__, stop_panel=True)
        result.update(cost_nanos=model.ledger.spent_nanos, billing_known=not model.uncertain,
                      model_calls=model.calls, shell_actions=env.actions if env else 0,
                      elapsed_seconds=time.monotonic() - start)
        result["stop_panel"] |= model.uncertain
        if result["stop_panel"]:
            stop_event.set()
        save(folder, "result.json", result)
    return result


def execute_job(job):
    from openai import OpenAI

    stop_event, admission_lock = parallel.coordination()
    Agent = load_upstream(UPSTREAM)
    config = json.loads(Path(job["config_path"]).read_bytes())
    folder = Path(job["state_root"])
    folder.mkdir(parents=True, exist_ok=False)
    with OpenAI(api_key=load_exact_openai_api_key(job["credential_file"]), max_retries=0,
                base_url="https://api.openai.com/v1", timeout=180) as client:
        return execute_row(client, config, job, folder, Agent,
                           stop_event=stop_event, admission_lock=admission_lock)


def run(root, digest):
    packet = validate(root, digest)
    approval = json.loads((root / "authorization.json").read_bytes())
    require(approval["packet_hash"] == digest and approval["live_authorized"] is True
            and approval["isolated_bash_exception"] is True, "exact human scope required")
    receipt = json.loads((root / "preflight.json").read_bytes())
    require(receipt["packet_hash"] == digest
            and [r["index"] for r in receipt["rows"]] == list(range(1, 21)),
            "complete preflight required")
    live = Path(packet["live_root"])
    live.mkdir(parents=True, exist_ok=False)
    journal = DevJournal(live, JOURNAL)
    jobs = [row | {"state_root": str(live / str(row["index"])),
                    "row_cap_usd": str(ROW_CAP), "config_path": str(root / "config.json"),
                    "credential_file": packet["credential_file"]} for row in packet["rows"]]
    start = time.monotonic()
    with journal.execution_lock():
        journal.append("external_panel_started", {"packet_hash": digest, "head": git_commit()})
        batch = parallel.run_parallel_rows(jobs, workers=WORKERS, total_cap=TOTAL_CAP,
                                          journal=journal, execute=execute_job,
                                          after_row=lambda row, result: print(
                                              canonical_json(result), flush=True))
        completed = {r["index"] for r in batch["rows"]}
        instances = {row["index"]: row["instance_id"] for row in packet["rows"]}
        rows = [{"native": "NOT_RUN", "scope": "NOT_RUN", "submitted": False,
                 "instance_id": instances[r["index"]]} | r for r in batch["rows"]]
        rows += [{"index": r["index"], "instance_id": r["instance_id"],
                                 "native": "NOT_RUN", "terminal": "NOT_STARTED",
                                 "submitted": False, "cost_nanos": None}
                                for r in packet["rows"] if r["index"] not in completed]
        rows.sort(key=lambda row: row["index"])
        report = batch | {"rows": rows, "packet_hash": digest, "official": False,
                          "claim_eligible": False, "wall_seconds": time.monotonic() - start,
                          "recorded_cost_nanos": sum(r.get("cost_nanos") or 0 for r in rows),
                          "billing_known": all(r.get("billing_known", True) for r in rows),
                          "resolved": sum(r["native"] == "PASS" for r in rows),
                          "submissions": sum(r["submitted"] for r in rows),
                          "automatic_followup": False}
        save(live, "summary.json", report)
        journal.append("external_panel_finished", {"summary_hash": sha256_json(report)})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "preflight", "run"))
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--live-root", type=Path)
    parser.add_argument("--credential-file", type=Path)
    parser.add_argument("--packet-hash")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.command == "prepare":
        require(args.live_root is not None and args.credential_file is not None,
                "explicit live root and credential file required")
        result = prepare(root, args.live_root.resolve(), args.credential_file.resolve())
    else:
        require(args.packet_hash is not None, "packet hash required")
        result = globals()[args.command](root, args.packet_hash)
    print(canonical_json(result), flush=True)


if __name__ == "__main__":
    main()
