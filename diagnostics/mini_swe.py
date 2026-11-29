"""Single-task mini-SWE development entry point; upstream owns the solving loop."""

from __future__ import annotations

import argparse
import base64
import json
import re
import shlex
import subprocess
import time
from contextlib import nullcontext
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryFile
from typing import Literal

import yaml
from pydantic import Field, model_validator

from diagnostics import mini_swe_evaluation as evaluation
from diagnostics.mini_swe_callers import archive_dependencies
from diagnostics.mini_swe_runtime import (
    DEFAULT_RESPONSE_TIMEOUT_SECONDS,
    FULL_MODEL,
    MODEL,
    UPSTREAM_REVISION,
    CountedModel,
    OperationalStop,
    PublicContainer,
    command,
    load_upstream,
    parse_actions,
)
from patchloop.artifacts import ArtifactStore
from patchloop.contracts import RegisteredCheck, StrictModel
from patchloop.deadline import ExecutionDeadline, ExecutionDeadlineExceeded
from patchloop.dev.state import DevJournal
from patchloop.environment import load_exact_openai_api_key
from patchloop.prepared_probe_dependencies import load_dependencies, read_descriptor
from patchloop.prepared_source import admission_hash, load_source
from patchloop.repository import DiffSummary, _parse_numstat
from patchloop.runtime import git_commit, repository_root, runtime_content_hash
from patchloop.sandbox.capture import capture_process
from patchloop.task_loader import load_public_task, load_task_package
from patchloop.util import canonical_json, sha256_bytes, sha256_json
from patchloop.verifier.policy import verify_dependencies, verify_scope, verify_test_tampering

RUNTIME_FILES = (
    "diagnostics/mini_swe.py",
    "diagnostics/mini_swe_evaluation.py",
    "diagnostics/mini_swe_runtime.py",
    "diagnostics/mini_swe_callers.py",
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

CHECKED_SUBMISSION_TASK = """{{task}}

Use bash to inspect, edit, and run any checks you need. Keep temporary files in /tmp.
Submit source changes only and keep the repository's test files unchanged.
Write any new reproduction scripts or tests in /tmp and run them with bash.
Stage any intended new source file with git add -N.

If the reported example does not fail on the original code, or if you observe a
similar failure with a different input type or entry point, try one small check
before relying on that failure to justify a fix. Preserve the relevant input
conditions from the issue or check where both paths reach the same incorrect
state. If you cannot confirm the connection, continue using source evidence and
treat the original behavior as unverified.

When you judge the issue resolved, call submit() on its own. It checks your current
patch against all required public checks in a clean environment. If a check fails,
use the returned result to continue working and call submit() again when ready.
"""


class MockSubmit(StrictModel):
    name: Literal["submit"]


class MiniRequest(StrictModel):
    """Explicit inputs for one fresh solve; no inherited allocation or resume."""

    provider: Literal["mock", "openai"]
    task: Path
    upstream: Path
    prepared_source: Path
    prepared_probe_dependencies: Path | None = Field(
        default=None, exclude_if=lambda value: value is None,
    )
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
    response_timeout_seconds: int = Field(
        default=DEFAULT_RESPONSE_TIMEOUT_SECONDS, gt=0,
        exclude_if=lambda value: value == DEFAULT_RESPONSE_TIMEOUT_SECONDS,
    )
    review: Literal["none", "branch-contract", "assumption-falsification"] = "none"
    check_on_submit: bool = False
    mock_commands: list[str | MockSubmit] | None = None

    @model_validator(mode="after")
    def provider_inputs(self):
        if self.provider == "openai":
            if self.env_file is None or self.max_cost_usd is None:
                raise ValueError("live runs require an exact credential file and positive cap")
            if self.mock_commands is not None:
                raise ValueError("live solves cannot contain scripted commands")
        elif not self.mock_commands or self.env_file is not None or self.max_cost_usd is not None:
            raise ValueError("mock runs require commands and cannot use credentials or a paid cap")
        if not self.check_on_submit and any(
            isinstance(item, MockSubmit) for item in self.mock_commands or ()
        ):
            raise ValueError("scripted submit calls require check_on_submit")
        return self


def _write_once(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(canonical_json(value) + "\n")


class BashEnvironment(PublicContainer):
    """The existing isolated container, with bounded host-side output capture."""

    def operator_command(self, script, *, timeout=60):
        return self.capture_command(script, timeout=timeout)

    def capture_command(self, script, *, timeout, output_limit=1_000_000, check_output=True):
        try:
            args, payload, host_timeout = self._script_invocation(script, timeout)
            # File-backed input lets the capture drain both output pipes without a writer.
            with TemporaryFile() as stdin:
                stdin.write(payload)
                stdin.seek(0)
                outcome = capture_process(
                    args, timeout=host_timeout, output_limit_bytes=output_limit,
                    env=evaluation.native_env(), stdin=stdin,
                )
        except BaseException:
            self.cleanup()
            raise
        if outcome.timed_out or outcome.cleanup_failed or (check_output and outcome.truncated):
            self.cleanup()
            raise OperationalStop("shell timeout, output limit, or cleanup uncertainty")
        if not check_output:
            return outcome
        output = (outcome.stdout + outcome.stderr).encode("utf-8")
        if outcome.exit_code:
            raise subprocess.CalledProcessError(outcome.exit_code, args, output=output)
        return subprocess.CompletedProcess(args, 0, stdout=output)


class ScriptedModel:
    """Provider-free plumbing check. Its commands are not a model-generated repair."""

    def __init__(self, config, commands, *, check_on_submit=False):
        self.config, self.commands = config, iter(commands)
        self.check_on_submit = check_on_submit
        self.calls = 0
        self.uncertain = False

    def query(self, messages):
        from minisweagent.exceptions import LimitsExceeded

        script = next(self.commands, None)
        if script is None:
            raise LimitsExceeded({"role": "exit", "extra": {"exit_status": "ScriptExhausted"}})
        self.calls += 1
        call_id = f"mock_{self.calls}"
        if self.check_on_submit:
            name, args = ("submit", {}) if isinstance(script, MockSubmit) else (
                "bash", {"command": script},
            )
            call = {
                "type": "function_call", "call_id": call_id,
                "name": name, "arguments": json.dumps(args),
            }
            actions = parse_actions(
                [call], template=self.config["format_error_template"], check_on_submit=True,
            )
            return {"object": "response", "output": [call], "extra": {"actions": actions}}
        return {
            "role": "assistant", "content": "",
            "extra": {"actions": [{"command": script, "tool_call_id": call_id}]},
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
    if request.check_on_submit and (not public.visible_checks or instance_template is not None):
        raise ValueError("checked submission requires a solving task with registered public checks")
    dependency_path = request.prepared_probe_dependencies
    if public.caller_requirements and dependency_path is None:
        raise ValueError("task declares public callers; supply prepared_probe_dependencies")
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
    if dependency_path is not None:
        dependency_path = dependency_path.resolve()
        inputs.append(dependency_path)
        if root.is_relative_to(dependency_path.parent / "site-packages"):
            raise ValueError("run state must stay outside prepared public dependencies")
    if request.env_file is not None:
        inputs.append(request.env_file.resolve())
    if root.is_relative_to(repo) or any(path.is_relative_to(root) for path in inputs):
        raise ValueError("run state must be external and separate from every input")
    if root.exists():
        raise ValueError("fresh state root required; uncertain actions are never replayed")

    dependencies = None
    if dependency_path is not None:
        _, identity = read_descriptor(dependency_path)
        dependencies = load_dependencies(dependency_path, public, identity)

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
    elif request.check_on_submit:
        config["agent"]["instance_template"] = CHECKED_SUBMISSION_TASK
    if instance_template is None and request.review != "none":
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
    if dependencies is not None:
        platform = f"{inspection['Os']}/{inspection['Architecture']}"
        if platform != dependencies.identity.platform:
            raise ValueError("task image platform differs from prepared public dependencies")
    grader = evaluation.native_identity(request.native_python)

    root.mkdir(parents=True, exist_ok=False)
    evaluation_dir = root / "evaluation"
    evaluation_dir.mkdir()
    native_input = evaluation_dir / "native-row.json"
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
    if request.check_on_submit:
        row["public_task"] = public
    text = evaluation.task_text(public, check_on_submit=request.check_on_submit)
    if dependencies is not None:
        caller_archive = archive_dependencies(dependencies, root)
        row["public_dependencies"] = {
            "path": str(caller_archive),
            "archive_hash": sha256_bytes(caller_archive.read_bytes()),
            "python": dependencies.identity.python,
            "callers": [(*caller.requirement.split("=="), caller.source_root)
                        for caller in public.caller_requirements],
        }
        if public.caller_requirements:
            text += "\nPrepared public callers: " + ", ".join(
                caller.requirement for caller in public.caller_requirements
            ) + ".\n"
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
    if dependencies is not None:
        manifest["public_dependencies"] = {
            "identity": dependencies.identity.model_dump(mode="json"),
            "archive_hash": row["public_dependencies"]["archive_hash"],
            "callers": [caller.requirement for caller in public.caller_requirements],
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
        f"test ! -e /.patchloop-hidden && test ! -e {env.workdir}/.patchloop-hidden && "
        "test ! -e /var/run/docker.sock && "
        'test "$(git rev-list --count HEAD)" = 1 && test -z "$(git remote)"'
    )
    artifact = ArtifactStore(root / "artifacts").put_json(inspection)
    DevJournal(root, "run_dev_mini").append("mini_isolation_checked",
                                           {"inspection_hash": artifact.content_hash})


class PublicCheckEnvironment(BashEnvironment):
    """Use registered checks' /workspace contract with only the public base and patch."""

    workdir = "/workspace"
    prepare_metadata_on_start = False


class CheckedSubmissionEnvironment(BashEnvironment):
    """Make submit a regular observation until a frozen candidate passes every public check."""

    submit_from_output = False
    submit_attempts = 0

    def command_output(self, outcome):
        artifact = self.store.put_json({"exit_code": outcome.exit_code, "stdout": outcome.stdout,
                                        "stderr": outcome.stderr, "truncated": outcome.truncated})
        output = outcome.stdout + outcome.stderr
        if len(output) > 16_000:
            output = output[:8_000] + "\n[Middle of command output omitted]\n" + output[-8_000:]
        if outcome.truncated:
            output += "\n[Command output exceeded the capture limit]"
        return output, artifact.content_hash

    def observe_command(self, script):
        outcome = self.capture_command(script, timeout=60, check_output=False)
        if outcome.exit_code in (124, 137):
            raise OperationalStop("shell timeout; terminate container")
        output, output_hash = self.command_output(outcome)
        return {"returncode": outcome.exit_code, "output": output, "exception_info": "",
                "extra": {"raw_output_hash": output_hash}}

    def execute(self, action, cwd=""):
        from minisweagent.exceptions import Submitted

        if action.get("name") != "submit":
            return super().execute(action, cwd)
        identity = self.start_action(action, "submit")
        self.submit_attempts += 1
        output, patch = self.check_submission()
        self.finish_action(identity, output)
        if output["returncode"] == 0:
            raise Submitted({
                "role": "exit", "content": patch,
                "extra": {"exit_status": "Submitted", "submission": patch},
            })
        return output

    def check_submission(self):
        public = self.row["public_task"]
        try:
            base = shlex.quote(self.base_revision)
            capture = self.operator_command(
                'set -e -o pipefail; untracked=$(git ls-files --others --exclude-standard); '
                'if [ -n "$untracked" ]; then printf "Untracked files:\\n%s\\n" "$untracked" >&2; '
                'exit 1; fi; '
                f"git diff --binary --no-renames --no-ext-diff --no-textconv {base} -- | base64 -w0"
            )
        except subprocess.CalledProcessError as exc:
            if exc.returncode in (124, 137):
                raise OperationalStop("could not capture the submission patch") from exc
            return {"returncode": exc.returncode, "output": exc.stdout.decode("utf-8", "replace"),
                    "exception_info": "Could not capture the submission patch."}, ""
        patch_bytes = base64.b64decode(capture.stdout, validate=True)
        if not patch_bytes:
            return {"returncode": 1, "output": "No changes to submit.", "exception_info": ""}, ""
        patch = patch_bytes.decode("utf-8")
        artifact = self.store.put_bytes(patch_bytes, media_type="text/x-diff")
        env = PublicCheckEnvironment(
            self.row, self.root, self.deadline,
            lifetime_seconds=int(self.deadline.remaining_seconds()) + 30,
        )
        try:
            check_environment(env, self.root)
            command(
                ["docker", "exec", "-i", env.name, "bash", "-c", "cat > /tmp/submission.patch"],
                input=patch_bytes, timeout=self.deadline.bounded_timeout(30),
            )
            try:
                env.operator_command(
                    "git apply --index /tmp/submission.patch && rm /tmp/submission.patch"
                )
                stat = env.operator_command("git diff --cached --numstat --no-renames -z")
                paths, added, deleted = _parse_numstat(stat.stdout.decode())
                summary = DiffSummary(paths, added, deleted, patch, [])
                violations = [v for policy in (
                    verify_scope(summary, public.constraints),
                    verify_dependencies(summary, public.constraints),
                    verify_test_tampering(summary),
                ) for v in policy.violations]
                if violations:
                    return {"returncode": 1, "output": "\n".join(violations), "exception_info": "",
                            "extra": {"patch_hash": artifact.content_hash}}, patch
                env.prepare_metadata()
            except subprocess.CalledProcessError as exc:
                if exc.returncode in (124, 137):
                    raise OperationalStop("submission setup did not complete") from exc
                return {
                    "returncode": exc.returncode, "output": exc.stdout.decode("utf-8", "replace"),
                    "exception_info": "Patch application or project setup failed.",
                    "extra": {"patch_hash": artifact.content_hash},
                }, patch
            results = [self.run_public_check(env, check) for check in public.visible_checks]
        finally:
            env.cleanup()

        passed = all(result["passed"] for result in results)
        status_lines = [
            f"{result['check_id']}: {result['status']} (exit {result['exit_code']})"
            for result in results
        ]
        details = "\n\n".join(
            f"{result['check_id']}:\n{result['output']}"
            for result in results if not result["passed"]
        )
        return {
            "returncode": int(not passed), "output": "\n".join(status_lines) + "\n\n" + details,
            "exception_info": "",
            "extra": {"patch_hash": artifact.content_hash, "checks": results},
        }, patch

    def run_public_check(self, env, check: RegisteredCheck):
        variables = [f"{key}={value}" for key, value in check.environment.items()]
        launch = shlex.join(["env", "--", *variables, *check.command])
        script = f"cd -- {shlex.quote(check.working_directory)} && {launch}"
        outcome = env.capture_command(
            script, timeout=check.timeout_seconds,
            output_limit=min(check.output_limit_bytes, 1_000_000), check_output=False,
        )
        code = outcome.exit_code
        if code in (*check.infrastructure_exit_codes, 125, 126, 127, 137):
            raise OperationalStop(f"public check {check.id} could not be completed (exit {code})")
        if code == 124 and not (outcome.stdout.strip() or outcome.stderr.strip()):
            raise OperationalStop(f"public check {check.id} timed out without a usable observation")
        passed = code != 124 and code in check.expected_exit_codes
        output, output_hash = self.command_output(outcome)
        return {"check_id": check.id, "passed": passed, "exit_code": code,
                "status": "PASS" if passed else ("TIMEOUT" if code == 124 else "FAIL"),
                "output_hash": output_hash, "output": output}


def solve(request, Agent, config, row, text, client=None):
    root = request.state_root.resolve()
    journal = DevJournal(root, "run_dev_mini")
    started = time.monotonic()
    deadline = ExecutionDeadline.from_remaining(request.solver_seconds)
    if request.provider == "mock":
        model = ScriptedModel(config["model"], request.mock_commands,
                              check_on_submit=request.check_on_submit)
    else:
        model = CountedModel(client, config["model"], root, deadline, model=request.model,
                             cap_usd=request.max_cost_usd, max_calls=request.max_model_calls,
                             check_on_submit=request.check_on_submit,
                             response_timeout_seconds=request.response_timeout_seconds)
    env = agent = None
    result = {
        "official": False, "claim_eligible": False, "provider": request.provider,
        "instance_id": row["instance_id"], "submitted": False,
        "native": "NOT_RUN", "scope": "NOT_RUN", "registered_safety": "NOT_RUN",
        "candidate_origin": "NONE", "stop": False,
    }
    with journal.execution_lock():
        try:
            environment = (
                CheckedSubmissionEnvironment if request.check_on_submit else BashEnvironment
            )
            env = environment(row, root, deadline, max_actions=request.max_actions,
                              lifetime_seconds=request.solver_seconds + 30)
            check_environment(env, root)
            if request.check_on_submit:
                revision = env.operator_command("git rev-parse HEAD")
                env.base_revision = revision.stdout.decode().strip()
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
                result.update(evaluation.assess_patch(root, row, patch,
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
            if request.check_on_submit:
                result["submit_attempts"] = env.submit_attempts if env else 0
                result["shell_actions"] -= result["submit_attempts"]
            result["stop"] |= model.uncertain
            _write_once(root / "result.json", result)
            journal.append("mini_finished", result)
    return result


def run(request):
    Agent, config, row, text = prepare(request)
    if request.provider == "openai":
        from openai import OpenAI

        client = OpenAI(
            api_key=load_exact_openai_api_key(request.env_file), max_retries=0,
            base_url="https://api.openai.com/v1", timeout=request.response_timeout_seconds,
        )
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
