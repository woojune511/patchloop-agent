"""Fixed-public-patch review diagnostic; no repair or native acceptance claim."""

from __future__ import annotations

import argparse
import base64
import json
import shlex
import subprocess
import time
from contextlib import nullcontext
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from diagnostics import mini_swe as mini
from patchloop.artifacts import ArtifactStore
from patchloop.deadline import ExecutionDeadline, ExecutionDeadlineExceeded
from patchloop.dev.state import DevJournal
from patchloop.environment import load_exact_openai_api_key
from patchloop.util import sha256_bytes

RUNTIME_FILES = (*mini.RUNTIME_FILES, "diagnostics/mini_swe_review.py")
ASSUMPTION_REVIEW = mini.ASSUMPTION_REVIEW
THREE_CANDIDATE_REVIEW = (
    "Before submitting, select one changed operation or branch most likely to be wrong. "
    "State three distinct assumptions that must hold for that change to be correct. "
    "For each, trace the paths and state changes leading to that point, and construct "
    "an input that could falsify the assumption. Establish each expected result from "
    "public requirements, source and existing tests before executing any new check. "
    "Input variants testing the same assumption count as one candidate. Select one "
    "candidate whose assumption is not already covered and whose failure would change "
    "the proposed fix, explain your selection, and express its expected result as an "
    "assertion. If the check reveals a defect, revise the patch and rerun the affected "
    "checks. Keep the review focused on the actual changes."
)
ONE_CASE_PROTOCOL = """Counterexample selection protocol:
You may read source and run existing public tests. Before executing any newly
constructed input against task code, write /tmp/review/selection.txt and print its
complete contents. For every candidate requested by the review instruction, record
the changed operation, necessary assumption, exact input and configuration,
expected result, and public source or test basis. Identify the selected candidate.
Execute only that one new counterexample case in /tmp/review/probe.py: one input
and configuration, with no parameter sweep or alternative cases. You may correct
setup errors and rerun that same case without changing its semantic input or
expected result. Do not replace the selection record after execution. Include the
selection and outcome in your final report. These limits apply equally whether
the selected case passes or fails.
"""
REVIEW_TASK = """<public_task>
{{task}}
</public_task>

Review the candidate patch already applied in /testbed. Inspect it with git diff.
This is a review-only diagnostic: /testbed is read-only. If the review instruction
asks you to revise the patch, describe the proposed revision instead of applying it.
The candidate may or may not be correct; do not assume a defect is present.
Use the existing public source and tests. You have an offline bash environment.
Each response must include at least one bash tool call. Commands run in fresh
subshells; files in /tmp persist. Do not try to change repository files or permissions.

Write your self-contained executable check to /tmp/review/probe.py, if you develop
one. It must run as `python /tmp/review/probe.py` from /testbed without other files
you created. Run it and inspect the result. Save a brief report to
/tmp/review/report.txt stating whether you found a defect, the public basis for
your expected result, the executed command and observed result. If you cannot
establish a defect, report that honestly. Do not submit a source patch.
To finish, run:
echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT && cat /tmp/review/report.txt

<review_instruction>
%s
</review_instruction>
"""


class ReviewRequest(mini.MiniRequest):
    frozen_patch: Path
    frozen_patch_hash: str = Field(pattern=r"^sha256:[0-9a-f]{64}$")
    review: Literal["branch-contract", "assumption-falsification"] = "branch-contract"
    counterexample_candidates: Literal[1, 3] | None = None
    max_model_calls: int = Field(default=30, ge=1)
    max_actions: int = Field(default=80, ge=1)
    solver_seconds: int = Field(default=900, ge=1, le=3600)

    @model_validator(mode="after")
    def candidate_selection_inputs(self):
        if self.counterexample_candidates is not None and self.review != "assumption-falsification":
            raise ValueError("candidate selection requires assumption-falsification review")
        return self


def prepare(request):
    patch = request.frozen_patch.read_bytes()
    if not patch.strip() or sha256_bytes(patch) != request.frozen_patch_hash:
        raise ValueError("frozen public patch hash mismatch")
    instruction = (mini.BRANCH_CONTRACT_REVIEW if request.review == "branch-contract"
                   else ASSUMPTION_REVIEW)
    template = REVIEW_TASK
    if request.counterexample_candidates is not None:
        template = template.replace(
            "<review_instruction>", ONE_CASE_PROTOCOL + "\n<review_instruction>",
        )
        if request.counterexample_candidates == 3:
            instruction = THREE_CANDIDATE_REVIEW
    prepared = mini.prepare(
        request, instance_template=template % instruction,
        runtime_files=RUNTIME_FILES, extra_inputs=(request.frozen_patch,),
    )
    with (request.state_root / "frozen.patch").open("xb") as stream:
        stream.write(patch)
    DevJournal(request.state_root, "run_dev_review").append(
        "fixed_patch_bound", {"patch_hash": request.frozen_patch_hash}
    )
    return prepared


def write_file_command(path, content):
    encoded = base64.b64encode(content).decode("ascii")
    script = ("import base64; from pathlib import Path; "
              f"Path({path!r}).write_bytes(base64.b64decode({encoded!r}))")
    return "python -c " + shlex.quote(script)


class FrozenEnvironment(mini.BashEnvironment):
    """Apply the public patch as operator, then execute review commands as nobody."""

    def freeze(self, patch):
        self.operator_command(write_file_command("/tmp/frozen.patch", patch))
        self.operator_command("git apply --check /tmp/frozen.patch && git apply /tmp/frozen.patch")
        self.diff_hash = sha256_bytes(self.operator_command("git diff --binary HEAD").stdout)
        self.operator_command(
            'test -z "$(find /testbed -xdev \\( -type f -o -type d \\) '
            '! -user root -print -quit)" && chmod -R a-w /testbed && '
            "mkdir /tmp/review && chmod 777 /tmp/review && "
            "git config --file /tmp/review.gitconfig safe.directory /testbed && "
            "chmod 444 /tmp/review.gitconfig"
        )
        self.env.update(
            PYTHONDONTWRITEBYTECODE="1", GIT_CONFIG_GLOBAL="/tmp/review.gitconfig",
        )
        self.execution_user = "65534:65534"
        self.verify_frozen()
        self.journal.append("review_source_frozen", {
            "patch_hash": sha256_bytes(patch), "diff_hash": self.diff_hash,
            "execution_user": self.execution_user,
        })

    def verify_frozen(self):
        self.operator_command(
            'test "$(id -u)" = 65534 && test ! -w /testbed && '
            'test -z "$(find /testbed -xdev \\( -type f -o -type d \\) '
            '-writable -print -quit)"'
        )
        if sha256_bytes(self.operator_command("git diff --binary HEAD").stdout) != self.diff_hash:
            raise mini.OperationalStop("fixed public patch changed during review")

    def capture_probe(self):
        script = (
            "import base64,json; from pathlib import Path; "
            "p=Path('/tmp/review/probe.py'); "
            "print(json.dumps(base64.b64encode(p.read_bytes()).decode('ascii') "
            "if p.is_file() else None))"
        )
        encoded = json.loads(self.operator_command("python -c " + shlex.quote(script)).stdout)
        return base64.b64decode(encoded) if encoded is not None else None


def assess_probe(request, row, probe):
    """Replay only the agent-authored public probe, after the reviewer is gone."""
    root = request.state_root / "public-replay"
    root.mkdir(exist_ok=False)
    journal = DevJournal(root, "run_dev_reviewreplay")
    env = None
    try:
        env = FrozenEnvironment(row, root, ExecutionDeadline.from_remaining(180),
                                lifetime_seconds=210)
        mini.check_environment(env, root)
        env.freeze((request.state_root / "frozen.patch").read_bytes())
        env.operator_command(write_file_command("/tmp/review/probe.py", probe))
        try:
            outcome = env.operator_command("python /tmp/review/probe.py")
            code, output = 0, outcome.stdout
        except subprocess.CalledProcessError as exc:
            code, output = exc.returncode, exc.stdout
        env.verify_frozen()
        with (root / "probe-output.txt").open("xb") as stream:
            stream.write(output)
        result = {"status": "EXECUTED", "exit_code": code,
                  "output_hash": sha256_bytes(output), "probe_hash": sha256_bytes(probe),
                  "defect_assessment": "PENDING_PUBLIC_EVIDENCE_REVIEW"}
        journal.append("public_probe_replayed", result)
    finally:
        if env is not None:
            env.cleanup()
    result["cleanup"] = "CONFIRMED"
    mini._write_once(root / "result.json", result)
    return result


def solve(request, Agent, config, row, text, client=None):
    root = request.state_root.resolve()
    journal = DevJournal(root, "run_dev_review")
    started = time.monotonic()
    deadline = ExecutionDeadline.from_remaining(request.solver_seconds)
    model = (mini.ScriptedModel(config["model"], request.mock_commands)
             if request.provider == "mock" else mini.CountedModel(
                 client, config["model"], root, deadline, model=request.model,
                 cap_usd=request.max_cost_usd, max_calls=request.max_model_calls,
             ))
    env = agent = None
    result = {
        "official": False, "claim_eligible": False, "provider": request.provider,
        "instance_id": row["instance_id"], "submitted": False, "stop": False,
        "native": "NOT_RUN", "registered_safety": "NOT_RUN", "probe": "NOT_CAPTURED",
        "candidate_origin": "fixed_public_patch",
        "review_origin": "scripted_mock" if request.provider == "mock" else "agent_review",
        "frozen_patch_hash": request.frozen_patch_hash,
    }
    with journal.execution_lock():
        try:
            env = FrozenEnvironment(row, root, deadline, max_actions=request.max_actions,
                                    lifetime_seconds=request.solver_seconds + 30)
            mini.check_environment(env, root)
            env.freeze((root / "frozen.patch").read_bytes())
            agent = Agent(model, env, **config["agent"])
            answer = agent.run(text)
            result["terminal"] = answer.get("exit_status")
            if model.uncertain:
                raise mini.OperationalStop("provider accounting uncertain")
            if result["terminal"] == "Submitted" and answer.get("submission", "").strip():
                with (root / "review.txt").open("x", encoding="utf-8", newline="\n") as stream:
                    stream.write(answer["submission"])
                result["submitted"] = True
            env.verify_frozen()
            result["source_unchanged"] = True
            probe = env.capture_probe()
            if probe is not None:
                with (root / "probe.py").open("xb") as stream:
                    stream.write(probe)
                result["probe"] = "CAPTURED"
                result["probe_hash"] = sha256_bytes(probe)
            env.cleanup()
            if probe is not None:
                journal.append("review_public_evaluation_started", {
                    "probe_hash": result["probe_hash"], "submitted": result["submitted"],
                })
                result["public_replay"] = assess_probe(request, row, probe)
        except ExecutionDeadlineExceeded:
            result["terminal"] = "SolverDeadline"
        except Exception as exc:
            result.update(terminal="OperationalStop", stop=True, error_type=type(exc).__name__)
            journal.append("review_operational_error", {
                "error_type": type(exc).__name__,
                "error_hash": ArtifactStore(root / "artifacts").put_json(str(exc)).content_hash,
            })
        finally:
            try:
                if env is not None:
                    env.cleanup()
                    result["environment_cleanup"] = "CONFIRMED"
            except Exception as exc:
                result.update(stop=True, cleanup_error=type(exc).__name__)
            if agent is not None:
                mini._write_once(root / "trajectory.json", agent.serialize())
            result.update(
                model_calls=model.calls if request.provider == "openai" else 0,
                scripted_calls=model.calls if request.provider == "mock" else 0,
                cost_nanos=model.ledger.spent_nanos if request.provider == "openai" else 0,
                billing_known=not model.uncertain, shell_actions=env.actions if env else 0,
                elapsed_seconds=time.monotonic() - started,
            )
            result["stop"] |= model.uncertain
            mini._write_once(root / "result.json", result)
            journal.append("fixed_patch_review_finished", result)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    request = ReviewRequest.model_validate_json(args.request.read_bytes())
    result = run(request)
    print(json.dumps(result, indent=2))
    return 1 if result["stop"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
