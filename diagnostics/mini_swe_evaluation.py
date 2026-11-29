"""Public task projection and operator-only native evaluation for mini-SWE."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from patchloop.artifacts import ArtifactStore
from patchloop.contracts import PublicTask
from patchloop.errors import ContractError
from patchloop.repository import WorkspaceManager
from patchloop.runtime import repository_root
from patchloop.task_loader import load_public_task
from patchloop.util import canonical_json, sha256_bytes, sha256_json
from patchloop.verifier.policy import verify_dependencies, verify_scope, verify_test_tampering

NATIVE_PYTHON = Path(
    "C:/pt/analyses/swebench-lite-dev-preparation-20261002-v1/harness-venv/Scripts/python.exe"
)
HARNESS_REVISION = "02e7a74ffd0b707aab73d203fe87bdc7c76afc8e"


def native_env() -> dict[str, str]:
    # Neither the credential file nor arbitrary host secrets enter evaluation.
    allowed = {"PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "TEMP", "TMP", "PATHEXT"}
    env = {k: v for k, v in os.environ.items() if k.upper() in allowed}
    return {**env, "PYTHON_DOTENV_DISABLED": "1", "PYTHONUTF8": "1"}


def native_identity(native_python=None):
    script = (
        "import hashlib,json,pathlib,swebench,importlib.metadata as m; "
        "r=pathlib.Path(swebench.__file__).parent; "
        "print(json.dumps({'origin':json.loads(m.distribution('swebench')"
        ".read_text('direct_url.json')), 'files':{p.relative_to(r).as_posix():"
        "hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(r.rglob('*.py'))}}))"
    )
    result = subprocess.run([str(native_python or NATIVE_PYTHON), "-c", script], check=True,
                            capture_output=True, timeout=30, env=native_env())
    identity = json.loads(result.stdout)
    if identity["origin"]["vcs_info"]["commit_id"] != HARNESS_REVISION:
        raise ContractError("historical native harness revision changed")
    return {
        "python_hash": sha256_bytes(NATIVE_PYTHON.read_bytes()),
        "harness_revision": HARNESS_REVISION,
        "harness_files_hash": sha256_json(identity["files"]),
    }


def task_text(public: PublicTask, *, check_on_submit: bool = False) -> str:
    """Only the public contract is accepted by this projection function."""
    constraints = public.constraints.model_dump(mode="json")
    if check_on_submit:
        constraints.pop("additive_test_roots", None)
    return (
        public.issue.title
        + "\n\n"
        + public.issue.description
        + "\n\nPublic task contract (not additional bug hints):\n"
        + canonical_json(
            {
                "constraints": constraints,
                "visible_checks": [c.model_dump(mode="json") for c in public.visible_checks],
            }
        )
        + "\nThe repository is in /testbed. Dependencies are preinstalled. "
        "Network access is disabled. Temporary reproduction files may be kept in /tmp. "
        "Only your submitted source patch is evaluated.\n"
    )


def assess_patch(root, row, patch, *, native_python=None):
    """Fresh host checkout for static policy, then unchanged isolated native grader."""
    source = Path(row["prepared_source"])
    public = load_public_task(row["task"])
    manager = WorkspaceManager(
        repository_root() / "fixtures",
        root / "policy-workspaces",
        prepared_source=source,
        prepared_source_hash=row["source_hash"],
    )
    workspace = manager.create("submitted", public.repository.url, public.repository.base_commit)
    try:
        manager.apply_patch(workspace, patch)
        summary = manager.diff_summary(workspace)
        policy = [
            verify_scope(summary, public.constraints),
            verify_dependencies(summary, public.constraints),
            verify_test_tampering(summary),
        ]  # upstream requires source-only patches
        passed = all(result.passed for result in policy)
    except Exception as exc:
        return {"native": "NOT_RUN", "scope": "FAIL", "error_type": type(exc).__name__}
    if not passed:
        return {
            "native": "NOT_RUN",
            "scope": "FAIL",
            "violations": [v for result in policy for v in result.violations],
        }
    prediction = {
        "instance_id": row["instance_id"],
        "model_name_or_path": "mini-swe-agent",
        "model_patch": patch.read_text(encoding="utf-8"),
    }
    ArtifactStore(root).write_text_immutable(
        root / "predictions.jsonl", canonical_json(prediction) + "\n",
    )
    with (root / "native.log").open("xb") as log:
        code = subprocess.run(
            [
                str(native_python or NATIVE_PYTHON),
                "-X",
                "utf8",
                "-m",
                "diagnostics.swebench_lite_native",
                "--rows",
                row["native_row"],
                "--predictions",
                str(root / "predictions.jsonl"),
                "--output",
                str(root / "native"),
            ],
            cwd=repository_root(),
            env=native_env(),
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=330,
            check=False,
        ).returncode
    cleanup = json.loads((root / "native/cleanup.json").read_bytes())
    if cleanup["remaining"]:
        raise ContractError("native cleanup unconfirmed")
    result = json.loads((root / "native/control-1.json").read_bytes())
    if code != 0 or not result["complete"]:
        raise ContractError("native evaluation failed/incomplete")
    return {
        "native": "PASS" if result["resolved"] else "FAIL",
        "scope": "PASS",
        "native_cleanup": "CONFIRMED",
        "registered": "NOT_RUN",
    }
