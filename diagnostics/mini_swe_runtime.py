"""Operator adapter for pinned mini-SWE-agent; no PatchLoop solving policy."""

from __future__ import annotations

import os
import shlex
import subprocess
import sys
import time
import uuid
from contextlib import contextmanager, suppress
from decimal import Decimal
from pathlib import Path

from diagnostics import mini_swe_callers
from diagnostics.mini_swe_evaluation import native_env
from patchloop.agent.model import OpenAIResponsesAdapter
from patchloop.agent.usage_diagnostics import provider_usage_evidence, usage_token_value
from patchloop.artifacts import ArtifactStore
from patchloop.deadline import ExecutionDeadline, ExecutionDeadlineExceeded
from patchloop.dev.cost import DevCostLedger, pricing_for_model
from patchloop.dev.state import DevJournal
from patchloop.util import sha256_bytes, sha256_json

MODEL = "gpt-5.4-mini-2026-03-17"
FULL_MODEL = "gpt-5.4-2026-03-05"
FULL_MAX_INPUT_TOKENS = 250000
DEFAULT_RESPONSE_TIMEOUT_SECONDS = 180
UPSTREAM_REVISION = "a83fcae82d2a08f0ee0c688f9d137b3566c097f8"
# The explicitly authorized rerun shares USD 24 with the stopped first attempt.
PRIOR_COST_NANOS = 2403000
ROW_CAP = (Decimal("24") - Decimal(PRIOR_COST_NANOS) / Decimal(10**9)) / 20
SOLVER_SECONDS = 1470
SUBMIT_TOOL = {
    "type": "function",
    "name": "submit",
    "description": "Run all required public checks and submit the current patch if they pass.",
    "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
    "strict": True,
}

# Read the complete script before evaluating it. Commands retain empty stdin.
_STDIN_SCRIPT_LOADER = (
    "IFS= read -r -d '' _patchloop_script || exit 1\n"
    "exec </dev/null\n"
    'eval -- "$_patchloop_script"'
)


class OperationalStop(RuntimeError):
    """Stop the entire panel, including after missing usage or uncertain cleanup."""


def command(args, *, timeout=60, merge=False, **kwargs):
    # Never inherit provider credentials into Docker, Git, or evaluator processes.
    return subprocess.run(
        list(map(str, args)),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT if merge else subprocess.PIPE,
        timeout=timeout,
        env=native_env(),
        **kwargs,
    )


def load_upstream(preparation: Path):
    """Use the exact upstream loop/parsers, with dependencies isolated outside the repo."""
    upstream = preparation / "upstream"
    revision = command(["git", "-C", upstream, "rev-parse", "HEAD"]).stdout.decode().strip()
    dirty = command(["git", "-C", upstream, "status", "--porcelain"]).stdout
    if revision != UPSTREAM_REVISION or dirty:
        raise ValueError("mini-SWE-agent source differs from the pinned release")
    os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    os.environ["MSWEA_SILENT_STARTUP"] = "1"
    os.environ["MSWEA_GLOBAL_CONFIG_DIR"] = str(preparation / "empty-config")
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(preparation / "python-libs"), str(upstream / "src")]
    from minisweagent.agents.default import DefaultAgent

    return DefaultAgent


def flatten_messages(messages):
    """Replay upstream linear history without null SDK-only optional fields."""
    return [
        # SDK output permits null status/namespace; the corresponding input types
        # permit omission, but not null. Keep the raw response unchanged in CAS.
        {k: v for k, v in item.items() if k != "extra" and v is not None}
        for message in messages
        for item in (
            message.get("output", []) if message.get("object") == "response" else [message]
        )
    ]


def parse_actions(output, *, template, template_vars=None, check_on_submit=False):
    from minisweagent.exceptions import FormatError
    from minisweagent.models.utils.actions_toolcall_response import parse_toolcall_actions_response

    if check_on_submit:
        calls = [item for item in output if item.get("type") == "function_call"]
        if any(call.get("name") == "submit" for call in calls):
            call = calls[0]
            if (len(calls) == 1 and call.get("call_id")
                    and "".join((call.get("arguments") or "").split()) == "{}"):
                return [{"name": "submit", "tool_call_id": call["call_id"]}]
            raise FormatError({
                "role": "user",
                "content": "Call submit() alone and without arguments.", "extra": {},
            })
    return parse_toolcall_actions_response(
        output, format_error_template=template, template_kwargs=template_vars,
    )


def provider_error_metadata(exc):
    """Retain error location without copying bodies, headers or request contents."""
    result = {"error_type": type(exc).__name__}
    for name in ("status_code", "code", "param"):
        value = getattr(exc, name, None)
        if type(value) in (int, str):
            result[name] = value
    return result


def metadata_setup(public_module):
    """Restore legacy metadata where supported; never invent a build backend."""
    return (
        "import importlib, subprocess, sys\n"
        "from pathlib import Path\n"
        "if Path('setup.py').is_file():\n"
        "    subprocess.run([sys.executable, 'setup.py', 'egg_info'], check=True)\n"
        f"importlib.import_module({public_module!r})\n"
    )


class CountedModel:
    """Direct Responses transport; upstream prompt, action parser and observations."""

    def __init__(
        self, client, config, root: Path, deadline: ExecutionDeadline, *,
        cap_usd=ROW_CAP, max_calls=40, max_input_tokens=None, model=MODEL,
        stop_event=None, admission_lock=None, check_on_submit=False,
        response_timeout_seconds=DEFAULT_RESPONSE_TIMEOUT_SECONDS,
    ):
        self.check_on_submit = check_on_submit
        if client.max_retries != 0:
            raise ValueError("zero SDK retries required")
        if model not in (MODEL, FULL_MODEL):
            raise ValueError("an exact supported model snapshot is required")
        if (stop_event is None) != (admission_lock is None):
            raise ValueError("shared stop event and admission lock must be supplied together")
        if type(max_calls) is not int or max_calls <= 0:
            raise ValueError("positive model call limit required")
        if type(response_timeout_seconds) is not int or response_timeout_seconds <= 0:
            raise ValueError("positive model response timeout required")
        if max_input_tokens is None:
            max_input_tokens = FULL_MAX_INPUT_TOKENS if model == FULL_MODEL else 400000
        if type(max_input_tokens) is not int or max_input_tokens <= 0:
            raise ValueError("positive input token limit required")
        if model == FULL_MODEL and max_input_tokens > FULL_MAX_INPUT_TOKENS:
            raise ValueError("full-model input must stay within the reviewed 250000-token bound")
        self.client, self.config, self.deadline = client, config, deadline
        self.model = model
        self.response_timeout_seconds = response_timeout_seconds
        self.stop_event, self.admission_lock = stop_event, admission_lock
        self.max_calls, self.max_input_tokens = max_calls, max_input_tokens
        self.ledger = DevCostLedger(cap_usd, pricing_for_model(model))
        self.journal = DevJournal(root, "run_dev_minimodel")
        self.store = ArtifactStore(root / "artifacts")
        self.calls = 0
        self.uncertain = False

    def _stop(self):
        self.uncertain = True
        if self.stop_event is not None:
            self.stop_event.set()

    def _check_stop(self):
        if self.uncertain or (self.stop_event is not None and self.stop_event.is_set()):
            raise OperationalStop("provider accounting or peer execution is uncertain")

    @contextmanager
    def _admission_guard(self):
        if self.admission_lock is None:
            yield
            return
        while True:
            self._check_stop()
            if self.admission_lock.acquire(timeout=self.deadline.bounded_timeout(0.1)):
                break
        try:
            yield
        finally:
            self.admission_lock.release()

    def _admit_request(self, request):
        from minisweagent.exceptions import LimitsExceeded

        # Linearize count and dispatch admission across workers, not response waits.
        # A call admitted here may settle after another worker sets the stop event.
        try:
            with self._admission_guard():
                self._check_stop()
                if self.calls >= self.max_calls:
                    raise LimitsExceeded({"role": "exit", "extra": {"exit_status": "CallLimit"}})
                self.deadline.check()
                identity = self.store.put_json(request).content_hash
                self.journal.append("external_count_started", {"request_hash": identity})
                self._check_stop()
                try:
                    count = self.client.responses.input_tokens.count(
                        **OpenAIResponsesAdapter._count_payload(request),
                        timeout=self.deadline.bounded_timeout(120),
                    ).input_tokens
                    if type(count) is not int or count < 0:
                        raise ValueError("invalid input count")
                except Exception as exc:
                    self._stop()
                    with suppress(Exception):
                        self.journal.append("external_count_failed", provider_error_metadata(exc))
                    raise OperationalStop("input counting failed; no retry") from exc
                self.journal.append("external_count_finished", {"input_tokens": count})
                self._check_stop()
                admitted = self.ledger.admit(count, desired_output_ceiling=25000)
                if (
                    admitted is None or count > self.max_input_tokens
                    or count + admitted.output_ceiling > 400000
                ):
                    raise LimitsExceeded(
                        {"role": "exit", "extra": {"exit_status": "CostOrContextLimit"}}
                    )
                request["max_output_tokens"] = admitted.output_ceiling
                self.deadline.check()
                self._check_stop()
                self.calls += 1
                self.journal.append(
                    "external_dispatch_started",
                    {"request_hash": self.store.put_json(request).content_hash,
                     "reservation_nanos": admitted.reserved_cost_nanos, "call": self.calls},
                )
                self.uncertain = True
                return count, admitted
        except (LimitsExceeded, ExecutionDeadlineExceeded):
            # Known row limits admit no generation and do not stop healthy peers.
            raise
        except BaseException:
            self._stop()
            raise

    def get_template_vars(self, **kwargs):
        return self.config

    def serialize(self):
        return {
            "info": {"config": {"model": self.config, "transport": "counted-responses-zero-retry"}}
        }

    def format_message(self, **kwargs):
        return kwargs

    def format_observation_messages(self, message, outputs, template_vars=None):
        from minisweagent.models.utils.actions_toolcall_response import (
            format_toolcall_observation_messages,
        )

        return format_toolcall_observation_messages(
            actions=message.get("extra", {}).get("actions", []),
            outputs=outputs,
            observation_template=self.config["observation_template"],
            template_vars=template_vars,
        )

    def query(self, messages):
        from minisweagent.exceptions import FormatError
        from minisweagent.models.utils.actions_toolcall_response import (
            BASH_TOOL_RESPONSE_API,
            finish_reason_from_responses_api,
        )

        self._check_stop()
        tools = [BASH_TOOL_RESPONSE_API]
        if self.check_on_submit:
            tools.append(SUBMIT_TOOL)
        request = {
            "model": self.model,
            "input": flatten_messages(messages),
            "tools": tools,
            "reasoning": {"effort": "xhigh"},
            "parallel_tool_calls": True,
            "truncation": "disabled",
            "store": False,
            "include": ["reasoning.encrypted_content"],
            "service_tier": "default",
        }
        count, admitted = self._admit_request(request)
        # Any failure between dispatch and durable settlement leaves billing uncertain.
        try:
            try:
                response = self.client.responses.create(
                    **request,
                    timeout=self.deadline.bounded_timeout(self.response_timeout_seconds),
                )
            except Exception as exc:
                self._stop()
                with suppress(Exception):
                    self.journal.append("external_dispatch_uncertain", provider_error_metadata(exc))
                raise OperationalStop(
                    "provider transport failed; billing unknown; no retry"
                ) from exc
            raw = response.model_dump(mode="json")
            response_hash = self.store.put_json(raw).content_hash
            usage = provider_usage_evidence(response, count)
            self.journal.append(
                "external_response", {"response_hash": response_hash, "usage": usage}
            )
            if usage["failure_kind"] is not None:
                raise OperationalStop("provider usage is missing, invalid, or disagrees with count")
            cost = self.ledger.settle(
                input_tokens=usage_token_value(usage, "input_tokens"),
                cached_input_tokens=usage_token_value(usage, "cached_input_tokens"),
                output_tokens=usage_token_value(usage, "output_tokens"),
            )
            self.journal.append("external_usage_settled", {"cost_nanos": cost})
            if (
                cost > admitted.reserved_cost_nanos
                or response.model != self.model
                or response.service_tier not in (None, "default")
            ):
                raise OperationalStop("provider identity or reservation mismatch")
        except BaseException:
            self._stop()
            raise
        self.uncertain = False
        extra = {"cost": cost / 1e9, "timestamp": time.time()}
        try:
            actions = parse_actions(
                raw["output"] if self.check_on_submit else response.output,
                template=self.config["format_error_template"],
                template_vars={"finish_reason": finish_reason_from_responses_api(response)},
                check_on_submit=self.check_on_submit,
            )
        except FormatError as exc:
            exc.messages[0]["extra"].update(extra | {"response": raw})
            raise
        except BaseException:
            self._stop()
            raise
        return raw | {"extra": extra | {"actions": actions}}


class PublicContainer:
    """Bash only in an offline, read-only-root container with no host mounts."""

    workdir = "/testbed"
    prepare_metadata_on_start = True
    submit_from_output = True

    def __init__(
        self, row, root: Path, deadline: ExecutionDeadline, *,
        max_actions=100, lifetime_seconds=1800,
    ):
        if type(max_actions) is not int or max_actions <= 0:
            raise ValueError("positive action limit required")
        if type(lifetime_seconds) is not int or lifetime_seconds <= 0:
            raise ValueError("positive container lifetime required")
        self.row, self.root, self.deadline = row, root, deadline
        self.max_actions = max_actions
        self.name = "pl-mini-" + uuid.uuid4().hex[:12]
        self.journal = DevJournal(root, "run_dev_minienvironment")
        self.store = ArtifactStore(root / "artifacts")
        self.actions = 0
        self.closed = False
        self.env = {
            "PATH": "/opt/miniconda3/envs/testbed/bin:/usr/local/bin:/usr/bin:/bin",
            "PYTHONPATH": f"{self.workdir}/src:{self.workdir}",
            "HOME": "/tmp",
            "PAGER": "cat",
            "MANPAGER": "cat",
            "PIP_PROGRESS_BAR": "off",
            "OPENBLAS_NUM_THREADS": "1",
            "OMP_NUM_THREADS": "1",
        }
        args = [
            "docker",
            "run",
            "-d",
            "--pull=never",
            "--name",
            self.name,
            "--network=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--memory=2g",
            "--cpus=2",
            "--pids-limit=128",
            "--tmpfs",
            f"{self.workdir}:rw,exec,size=768m",
            "--tmpfs",
            "/tmp:rw,exec,size=768m",
            f"--workdir={self.workdir}",
            "--entrypoint=sleep",
            row["image"],
            str(lifetime_seconds),
        ]
        self.journal.append("external_container_requested", {"name": self.name, "args": args})
        try:
            command(args, timeout=deadline.bounded_timeout(60))
            command(
                ["docker", "exec", "-i", self.name, "tar", "-xf", "-", "-C", self.workdir],
                input=Path(row["source_archive"]).read_bytes(),
                timeout=deadline.bounded_timeout(60),
            )
            setup = (
                "git init -q . && git config user.name Benchmark && "
                "git config user.email benchmark@localhost && git add -A && "
                "git commit -qm base"
            )
            self.operator_command(setup, timeout=60)
            if row.get("public_dependencies") is not None:
                self.prepare_public_dependencies(row["public_dependencies"])
            if self.prepare_metadata_on_start:
                self.prepare_metadata()
            self.journal.append("external_container_ready", {"name": self.name})
        except BaseException:
            self.cleanup()
            raise

    def prepare_metadata(self):
        # Masking the workspace removes editable metadata used for plugin discovery.
        script = metadata_setup(self.row["public_module"])
        return self.operator_command("python -c " + shlex.quote(script))

    def prepare_public_dependencies(self, dependencies):
        archive = Path(dependencies["path"]).read_bytes()
        if sha256_bytes(archive) != dependencies["archive_hash"]:
            raise OperationalStop("prepared public dependency archive changed")
        command(
            ["docker", "exec", "-i", self.name, "tar", "-xf", "-", "-C", "/tmp"],
            input=archive, timeout=self.deadline.bounded_timeout(60),
        )
        self.env["PYTHONUSERBASE"] = mini_swe_callers.USER_BASE
        script = mini_swe_callers.setup_script(dependencies["python"], dependencies["callers"])
        try:
            self.operator_command(script)
        except subprocess.CalledProcessError as exc:
            output = (exc.stdout or b"").decode("utf-8", "replace")
            self.journal.append("external_public_dependencies_failed", {
                "name": self.name, "returncode": exc.returncode,
                "output_hash": self.store.put_text(output).content_hash,
            })
            raise
        self.env["PATH"] = f"{mini_swe_callers.COMMANDS}:{self.env['PATH']}"
        self.journal.append("external_public_dependencies_ready", {
            "name": self.name, "archive_hash": dependencies["archive_hash"],
        })

    def _script_invocation(self, script, timeout):
        payload = script.encode("utf-8")
        if b"\0" in payload:
            raise ValueError("embedded null byte")
        args = ["docker", "exec", "-i", "-w", self.workdir]
        if user := getattr(self, "execution_user", None):
            args.extend(["--user", user])
        for key, value in self.env.items():
            args.extend(["-e", f"{key}={value}"])
        # timeout runs inside the container: killing docker.exe alone leaves bash alive.
        seconds = max(1, int(self.deadline.bounded_timeout(timeout)))
        args.extend([
            self.name, "timeout", "-k", "2", str(seconds), "bash", "-c", _STDIN_SCRIPT_LOADER,
        ])
        return args, payload + b"\0", seconds + 8

    def operator_command(self, script, *, timeout=60):
        args, payload, host_timeout = self._script_invocation(script, timeout)
        return command(args, input=payload, timeout=host_timeout, merge=True)

    def start_action(self, action, tool):
        from minisweagent.exceptions import LimitsExceeded

        if self.actions >= self.max_actions:
            raise LimitsExceeded({"role": "exit", "extra": {"exit_status": "ActionLimit"}})
        self.deadline.check()
        self.actions += 1
        identity = {"action_id": f"{tool}_{self.actions}", "input_hash": sha256_json(action)}
        self.journal.append("external_action_started", identity | {"action": action})
        return identity

    def finish_action(self, identity, output):
        self.journal.append("external_action_finished", identity | {
            "output_hash": self.store.put_json(output).content_hash,
        })

    def observe_command(self, script):
        try:
            result = self.operator_command(script)
            return {
                "returncode": 0,
                "output": result.stdout.decode("utf-8", "replace"),
                "exception_info": "",
            }
        except subprocess.CalledProcessError as exc:
            if exc.returncode in (124, 137):
                raise OperationalStop("shell timeout; terminate container") from exc
            return {
                "returncode": exc.returncode,
                "output": exc.stdout.decode("utf-8", "replace"),
                "exception_info": "",
            }
    def execute(self, action, cwd=""):
        from minisweagent.exceptions import Submitted

        identity = self.start_action(action, "bash")
        output = self.observe_command(action["command"])
        self.finish_action(identity, output)
        lines = output["output"].lstrip().splitlines(keepends=True)
        if (
            self.submit_from_output and lines
            and lines[0].strip() == "COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT"
            and output["returncode"] == 0
        ):
            raise Submitted(
                {
                    "role": "exit",
                    "content": "".join(lines[1:]),
                    "extra": {"exit_status": "Submitted", "submission": "".join(lines[1:])},
                }
            )
        return output

    def get_template_vars(self, **kwargs):
        return {"cwd": self.workdir, "timeout": 60, "env": self.env}

    def serialize(self):
        return {"info": {"config": {"environment": self.get_template_vars()}}}

    def cleanup(self):
        if self.closed:
            return
        # Remove only this invocation's randomly named container, never images/volumes.
        with suppress(subprocess.CalledProcessError):
            command(["docker", "rm", "-f", self.name], timeout=30)
        remaining = command(["docker", "ps", "-aq", "--filter", f"name=^/{self.name}$"])
        if remaining.stdout.strip():
            raise OperationalStop("container cleanup unconfirmed")
        self.closed = True
        self.journal.append("external_cleanup_confirmed", {"name": self.name})
