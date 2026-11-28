"""Single-task mini-SWE development entry point; upstream owns the solving loop."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
from contextlib import nullcontext
from decimal import Decimal
from pathlib import Path
from typing import Literal

import yaml
from pydantic import Field, model_validator

from diagnostics import mini_swe_dev20 as baseline
from diagnostics import portfolio_dev20
from diagnostics.mini_swe_runtime import (
    FULL_MODEL,
    MODEL,
    UPSTREAM_REVISION,
    CountedModel,
    OperationalStop,
    PublicContainer,
    command,
    load_upstream,
)
from patchloop.artifacts import ArtifactStore
from patchloop.contracts import StrictModel
from patchloop.deadline import ExecutionDeadline, ExecutionDeadlineExceeded
from patchloop.dev.state import DevJournal
from patchloop.environment import load_exact_openai_api_key
from patchloop.prepared_source import admission_hash, load_source
from patchloop.runtime import git_commit, repository_root, runtime_content_hash
from patchloop.sandbox.capture import capture_process
from patchloop.task_loader import load_public_task, load_task_package
from patchloop.util import canonical_json, sha256_bytes, sha256_json

RUNTIME_FILES = (
    "diagnostics/mini_swe.py",
    "diagnostics/mini_swe_runtime.py",
    "diagnostics/mini_swe_dev20.py",
    "diagnostics/portfolio_dev20.py",
    "diagnostics/swebench_lite_native.py",
)

BRANCH_CONTRACT_REVIEW = (
    "Before submitting, review the changed code against nearby public source and existing tests. "
    "Identify an existing condition or invariant your patch could bypass, and run one small "
    "counterexample that distinguishes a correct fix from merely removing the reported symptom. "
    "If the check reveals a defect, revise the patch and rerun the affected checks. "
    "Keep the review focused on the actual changes."
)
ASSUMPTION_REVIEW = (
    "Before submitting, select one changed operation or branch most likely to be wrong. "
    "State one assumption that must hold for that change to be correct. Trace the paths "
    "and state changes leading to that point, and construct an input that could falsify "
    "the assumption. Establish the expected result from public requirements, source and "
    "existing tests before executing the check, and express it as an assertion. "
    "If the check reveals a defect, revise the patch and rerun the affected checks. "
    "Keep the review focused on the actual changes."
)


class MiniRequest(StrictModel):
    """Explicit inputs for one fresh solve; no inherited allocation or resume."""

    provider: Literal["mock", "openai"]
    task: Path
    upstream: Path
    prepared_source: Path
    native_row: Path
    native_python: Path
    public_module: str = Field(pattern=r"^[a-zA-Z_]\w*(\.[a-zA-Z_]\w*)*$")
    state_root: Path
    model: Literal["gpt-5.4-2026-03-05", "gpt-5.4-mini-2026-03-17"]
    env_file: Path | None = None
    max_cost_usd: Decimal | None = Field(default=None, gt=0, allow_inf_nan=False)
    repeat: Literal[1] = 1
    max_model_calls: int = Field(default=40, ge=1)
    max_actions: int = Field(default=100, ge=1)
    solver_seconds: int = Field(default=1470, ge=1, le=3600)
    review: Literal["none", "branch-contract", "assumption-falsification"] = "none"
    mock_commands: list[str] | None = None

    @model_validator(mode="after")
    def provider_inputs(self):
        if self.provider == "openai":
            if self.env_file is None or self.max_cost_usd is None:
                raise ValueError("live runs require an exact credential file and positive cap")
            if self.mock_commands is not None:
                raise ValueError("live solves cannot contain scripted commands")
        elif not self.mock_commands or self.env_file is not None or self.max_cost_usd is not None:
            raise ValueError("mock runs require commands and cannot use credentials or a paid cap")
        return self


def _write_once(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(canonical_json(value) + "\n")


class BashEnvironment(PublicContainer):
    """The existing isolated container, with bounded host-side output capture."""

    def operator_command(self, script, *, timeout=60):
        seconds = max(1, int(self.deadline.bounded_timeout(timeout)))
        args = ["docker", "exec", "-w", "/testbed"]
        if user := getattr(self, "execution_user", None):
            args.extend(["--user", user])
        for key, value in self.env.items():
            args.extend(["-e", f"{key}={value}"])
        args.extend([self.name, "timeout", "-k", "2", str(seconds), "bash", "-c", script])

        try:
            outcome = capture_process(
                args, timeout=seconds + 8, output_limit_bytes=1_000_000,
                env=portfolio_dev20.native_env(),
            )
        except BaseException:
            self.cleanup()
            raise
        if outcome.timed_out or outcome.cleanup_failed or outcome.truncated:
            self.cleanup()
            raise OperationalStop("shell timeout, output limit, or cleanup uncertainty")
        output = (outcome.stdout + outcome.stderr).encode("utf-8")
        if outcome.exit_code:
            raise subprocess.CalledProcessError(outcome.exit_code, args, output=output)
        return subprocess.CompletedProcess(args, 0, stdout=output)


class ScriptedModel:
    """Provider-free plumbing check. Its commands are not a model-generated repair."""

    def __init__(self, config, commands):
        self.config, self.commands = config, iter(commands)
        self.calls = 0
        self.uncertain = False

    def query(self, messages):
        from minisweagent.exceptions import LimitsExceeded

        script = next(self.commands, None)
        if script is None:
            raise LimitsExceeded({"role": "exit", "extra": {"exit_status": "ScriptExhausted"}})
        self.calls += 1
        return {
            "role": "assistant", "content": "",
            "extra": {"actions": [{"command": script, "tool_call_id": f"mock_{self.calls}"}]},
        }

    def get_template_vars(self, **kwargs):
        return self.config

    def serialize(self):
        return {"info": {"provider": "mock", "scripted_calls": self.calls}}

    def format_message(self, **kwargs):
        return kwargs

    def format_observation_messages(self, message, outputs, template_vars=None):
        return CountedModel.format_observation_messages(self, message, outputs, template_vars)


def prepare(request, *, instance_template=None, runtime_files=RUNTIME_FILES, extra_inputs=()):
    """Bind public inputs and operator-only evaluation before starting a solver."""
    repo = repository_root().resolve()
    task_path = request.task.resolve()
    public = load_public_task(task_path)
    if public.split != "dev-train" or not task_path.is_relative_to(repo / "tasks/dev-train"):
        raise ValueError("mini development accepts checked-in dev-train tasks only")
    if request.model not in (MODEL, FULL_MODEL):
        raise ValueError("unsupported exact model snapshot")
    if request.provider == "openai":
        # A fresh exact request supplies scope; old authorization files are never consulted.
        load_exact_openai_api_key(request.env_file)
        tracked = command(["git", "-C", repo, "ls-files", "--error-unmatch",
                           task_path.relative_to(repo).as_posix(), *runtime_files])
        dirty = command(["git", "-C", repo, "status", "--porcelain", "--",
                         "patchloop", "pyproject.toml", "uv.lock",
                         task_path.parent.relative_to(repo).as_posix(), *runtime_files])
        if not tracked.stdout or dirty.stdout:
            raise ValueError("live runtime and task inputs must be committed and clean")
    root = request.state_root.resolve()
    inputs = [task_path, request.upstream.resolve(), request.prepared_source.resolve(),
              request.native_row.resolve(), request.native_python.resolve()]
    inputs.extend(Path(path).resolve() for path in extra_inputs)
    if request.env_file is not None:
        inputs.append(request.env_file.resolve())
    if root.is_relative_to(repo) or any(path.is_relative_to(root) for path in inputs):
        raise ValueError("run state must be external and separate from every input")
    if root.exists():
        raise ValueError("fresh state root required; uncertain actions are never replayed")

    Agent = load_upstream(request.upstream.resolve())
    config = yaml.safe_load(
        (request.upstream / "upstream/src/minisweagent/config/benchmarks/swebench.yaml")
        .read_text(encoding="utf-8")
    )
    config["agent"].update(step_limit=request.max_model_calls, cost_limit=0,
                           wall_time_limit_seconds=request.solver_seconds, output_path=None)
    config["model"].update(model_name=request.model, model_kwargs={"reasoning_effort": "xhigh"})
    if instance_template is not None:
        config["agent"]["instance_template"] = instance_template
    elif request.review != "none":
        instruction = (BRANCH_CONTRACT_REVIEW if request.review == "branch-contract"
                       else ASSUMPTION_REVIEW)
        config["agent"]["instance_template"] += "\n\n" + instruction
    package = load_task_package(task_path.parent)  # Host only; never a model/environment input.
    source_hash = admission_hash(request.prepared_source)
    source, checkout = load_source(request.prepared_source, public.repository.url,
                                   public.repository.base_commit, expected_hash=source_hash)
    # Read only identity fields from operator metadata into the run manifest.
    native_bytes = request.native_row.read_bytes()
    native_rows = json.loads(native_bytes)
    if len(native_rows) != 1:
        raise ValueError("one native evaluator row is required")
    native = native_rows[0]
    if (native["base_commit"] != public.repository.base_commit
            or public.repository.url.removesuffix(".git")
            != f"https://github.com/{native['repo']}"
            or native["problem_statement"].replace("\r\n", "\n")
            != public.issue.description.replace("\r\n", "\n")):
        raise ValueError("evaluator and public task repository/base/issue differ")
    image = native["image"]
    if re.fullmatch(r"[^\s@]+@sha256:[0-9a-f]{64}", image) is None:
        raise ValueError("an existing digest-pinned image is required")
    inspection = json.loads(command(["docker", "image", "inspect", image]).stdout)[0]
    if inspection["Config"].get("Volumes"):
        raise ValueError("image-declared volumes are unsupported")
    grader = portfolio_dev20.native_identity(request.native_python)

    root.mkdir(parents=True, exist_ok=False)
    evaluation = root / "evaluation"
    evaluation.mkdir()
    native_input = evaluation / "native-row.json"
    native_input.write_bytes(native_bytes)
    archive = root / "source.tar"
    command(["git", "-C", checkout, "archive", "--format=tar", "--output", archive,
             source.git_commit])
    row = {
        "instance_id": native["instance_id"], "task": str(task_path),
        "prepared_source": str(request.prepared_source.resolve()), "source_hash": source_hash,
        "source_archive": str(archive), "image": inspection["Id"],
        "public_module": request.public_module, "native_row": str(native_input),
    }
    text = baseline.task_text(public)
    (root / "task.txt").write_bytes(text.encode("utf-8"))
    _write_once(root / "config.json", config)
    manifest = {
        "schema_version": "mini-swe-single-v1", "official": False, "claim_eligible": False,
        "request": request.model_dump(mode="json"), "upstream_revision": UPSTREAM_REVISION,
        "git_commit": git_commit(), "runtime_hash": runtime_content_hash(),
        "adapter_hashes": {
            name: sha256_bytes((repo / name).read_bytes()) for name in runtime_files
        },
        "task_content_hash": package.task_content_hash, "source_hash": source_hash,
        "archive_hash": sha256_bytes(archive.read_bytes()),
        "public_input_hash": sha256_bytes(text.encode("utf-8")),
        "native_row_hash": sha256_bytes(native_bytes),
        "native_identity": grader, "image_id": inspection["Id"], "config_hash": sha256_json(config),
    }
    _write_once(root / "manifest.json", manifest)
    DevJournal(root, "run_dev_mini").append(
        "mini_prepared", {"manifest_hash": sha256_json(manifest)}
    )
    return Agent, config, row, text


def check_environment(env, root):
    """Verify the boundary before the first model call, outside the agent history."""
    inspection = json.loads(command(["docker", "inspect", env.name]).stdout)[0]
    host = inspection["HostConfig"]
    if (inspection["Mounts"] or host["NetworkMode"] != "none" or not host["ReadonlyRootfs"]
            or host["Privileged"] or host.get("PidMode") == "host"
            or inspection["Image"] != env.row["image"]
            or host["Memory"] != 2 * 1024**3 or host["NanoCpus"] != 2_000_000_000
            or host["PidsLimit"] != 128
            or "ALL" not in host["CapDrop"]
            or not any("no-new-privileges" in item for item in host["SecurityOpt"])):
        raise OperationalStop("public container isolation differs from the requested configuration")
    env.operator_command(
        "test ! -e /root/eval.sh && test ! -e /eval.sh && test ! -e /patch.diff && "
        "test ! -e /.patchloop-hidden && test ! -e /testbed/.patchloop-hidden && "
        "test ! -e /var/run/docker.sock && "
        'test "$(git rev-list --count HEAD)" = 1 && test -z "$(git remote)"'
    )
    artifact = ArtifactStore(root / "artifacts").put_json(inspection)
    DevJournal(root, "run_dev_mini").append("mini_isolation_checked",
                                           {"inspection_hash": artifact.content_hash})


def solve(request, Agent, config, row, text, client=None):
    root = request.state_root.resolve()
    journal = DevJournal(root, "run_dev_mini")
    started = time.monotonic()
    deadline = ExecutionDeadline.from_remaining(request.solver_seconds)
    model = (ScriptedModel(config["model"], request.mock_commands)
             if request.provider == "mock" else
             CountedModel(client, config["model"], root, deadline, model=request.model,
                          cap_usd=request.max_cost_usd, max_calls=request.max_model_calls))
    env = agent = None
    result = {
        "official": False, "claim_eligible": False, "provider": request.provider,
        "instance_id": row["instance_id"], "submitted": False,
        "native": "NOT_RUN", "scope": "NOT_RUN", "registered_safety": "NOT_RUN",
        "candidate_origin": "NONE", "stop": False,
    }
    with journal.execution_lock():
        try:
            env = BashEnvironment(row, root, deadline, max_actions=request.max_actions,
                                  lifetime_seconds=request.solver_seconds + 30)
            check_environment(env, root)
            agent = Agent(model, env, **config["agent"])
            answer = agent.run(text)
            result["terminal"] = answer.get("exit_status")
            if model.uncertain:
                raise OperationalStop("provider accounting uncertain")
            if result["terminal"] == "Submitted" and answer.get("submission", "").strip():
                patch = root / "submitted.patch"
                with patch.open("xb") as stream:
                    stream.write(answer["submission"].encode("utf-8"))
                result.update(submitted=True, patch_hash=sha256_bytes(patch.read_bytes()),
                              candidate_origin=("scripted_mock" if request.provider == "mock"
                                                else "agent_submission"))
            env.cleanup()  # The solver is gone before any private evaluation starts.
            if result["submitted"]:
                journal.append("mini_evaluation_started", {"patch_hash": result["patch_hash"]})
                result.update(baseline.assess_patch(root, row, patch,
                                                   native_python=request.native_python))
        except ExecutionDeadlineExceeded:
            result["terminal"] = "SolverDeadline"
        except Exception as exc:
            result.update(terminal="OperationalStop", stop=True, error_type=type(exc).__name__)
        finally:
            try:
                if env is not None:
                    env.cleanup()
                    result["environment_cleanup"] = "CONFIRMED"
            except Exception as exc:
                result.update(stop=True, cleanup_error=type(exc).__name__)
            if agent is not None:
                _write_once(root / "trajectory.json", agent.serialize())
            result.update(
                model_calls=model.calls if request.provider == "openai" else 0,
                scripted_calls=model.calls if request.provider == "mock" else 0,
                cost_nanos=model.ledger.spent_nanos if request.provider == "openai" else 0,
                billing_known=not model.uncertain, shell_actions=env.actions if env else 0,
                elapsed_seconds=time.monotonic() - started,
            )
            result["stop"] |= model.uncertain
            _write_once(root / "result.json", result)
            journal.append("mini_finished", result)
    return result


def run(request):
    Agent, config, row, text = prepare(request)
    if request.provider == "openai":
        from openai import OpenAI

        client = OpenAI(api_key=load_exact_openai_api_key(request.env_file), max_retries=0,
                        base_url="https://api.openai.com/v1", timeout=180)
    else:
        client = None
    with client if client is not None else nullcontext():
        return solve(request, Agent, config, row, text, client)


def run_request(path: Path):
    return run(MiniRequest.model_validate_json(path.read_bytes()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    result = run_request(args.request)
    print(json.dumps(result, indent=2))
    return 1 if result["stop"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
