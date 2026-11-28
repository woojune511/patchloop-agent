# Product and architecture

This document describes the current product and its stable design principles.
Read [current status](current-status.md) for the active problem and working baseline,
and the relevant section of the [implementation guide](../.agent/guide.md) for exact
contracts. Dated experiments and superseded descriptions belong in
[history](history/README.md); they are not current instructions.

## Product and development objective

PatchLoop is a single coding agent that understands a public software task, inspects
source, makes a correct repair, verifies changed and preserved behavior, and submits
reliably within bounded resources. The workspace manager, state journal, sandbox,
model adapter, and isolated evaluator support that agent.

Development uses short, mutable `dev-head` loops with `official=false`. Start from
an observed failure and public task/source/action/check evidence. Separate what
happened from the suspected mechanism and competing explanations; choose the
smallest useful diagnostic, correction, or simplification.

The objective is not to demonstrate memory, planning, review, or another preselected
method. These are possible responses to a diagnosed problem. Missing information,
available information that was misinterpreted, weak verification, and resource
exhaustion require different remedies. An ineffective mechanism can be removed.

Use local reproduction and regression checks for deterministic defects. Use a
bounded comparison when a causal question about model behavior needs one. Assess
correct repairs, regressions, completion, cost, and time. Notes, probes, tool counts,
and successful submission are diagnostic observations, not evidence of better task
solving by themselves. Record negative results and unresolved alternatives.

Research questions and methods can emerge during diagnosis. A reusable method claim
needs evidence that both the failure mechanism and remedy extend beyond one task.
A useful local fix does not need to become a general method claim.

## Runtime architecture

The main command, `patchloop run`, uses the pinned mini-SWE-agent DefaultAgent and
its bash interface. `diagnostics/mini_swe.py` runs one explicit development task with
upstream prompts, linear history and agent-controlled submission. Isolation,
accounting, journals and independent evaluation sit outside the solving loop.
See the [mini execution contract](../.agent/mini-swe.md).

The agent can compose general commands inside a disposable public-source container.
No host mount, Docker socket, provider credential or private evaluator input is
available there. Network access is disabled and execution resources are bounded.
Only an explicit submitted patch is graded, after destroying the solver container;
call/time limits do not trigger host-side patch capture.

This starting point has no PatchLoop planning, managed memory, edit-count limit,
observed-anchor admission or mandatory public-check submission gate. A simple loop
does not itself establish better repair accuracy. Improvements must follow observed
failures and be assessed against this baseline.

## Retained registered-tool runtime

The following architecture and contracts describe the existing `dev`/`repair`
commands. They remain usable for earlier examples and recovery; they are not
requirements to import into the mini loop.

```text
public task + source
        |
        v
single dev-head model/tool loop ---> external run journal
        |
        v
submitted patch + content-bound manifest
        |                       |
        v (repair)              v (dev)
public delivery             separate private evaluator
acceptance NOT_RUN          acceptance + safety state
```

The same core prompt and registered tools apply across tasks. Public issue text,
source, dependencies, and checks are task inputs; the agent chooses its inspection,
repair, and verification actions. The model has no unrestricted shell access.

The runtime derives `needs_mutation`, `needs_visible_checks`, or `ready_to_submit`
from the current workspace and durable public check evidence. It does not require
a separate planning phase. Submission requires a non-empty diff, no non-ignored
untracked files, all required checks passing against that exact diff, and the agent's
explicit submission assessment. After PASS, the agent reviews the public requirements,
patch, evidence and remaining uncertainties before returning the candidate.
Further edits require fresh checks and reassessment; no extra review call is required.

Mutation performs exact observed-text replacement, or a file transaction that
can create allowed files and change multiple files together. Receipt-based undo
restores exact saved images when the targets are unchanged. The gateway validates
existing anchors and enforces the complete diff's scope. Each accepted batch or
undo consumes one edit; arbitrary shell/delete/rename is not exposed.
Read, search, mutation, check, finish, and unsuccessful-stop
operations are constrained by the tool contract and remaining resources. Optional
public probes provide observations and do not replace required checks.
An optional bounded acquisition stage preserves an unmet public-task obligation
before edits. Returned patches explicitly distinguish `unverified_delivery` from
verified selected cases; independent acceptance remains separate.
Tasks can also register a pytest suite for bounded selection of existing public
test files or node IDs. This lets the agent reuse repository regression tests;
these optional results do not replace required checks or establish full coverage.

| Component | Responsibility |
| --- | --- |
| `patchloop/dev/runner.py` | Compose the loop, current state, and resource admission. |
| `patchloop/dev/completion_budget.py` | Forecast completion and bounded failure call counts from an immutable snapshot, without I/O. |
| `patchloop/dev/tools.py` | Enforce registered actions and current-diff evidence. |
| `patchloop/dev/file_edits.py`, `file_transaction.py` | Admit file batches and reconcile saved before/after bytes after interruption. |
| `patchloop/dev/model_state.py` | Present compact public state to the model. |
| `patchloop/dev/state.py` | Journal events and recover action/provider state. |
| `patchloop/dev/cost.py` | Admit provider cost immediately before dispatch. |
| `patchloop/agent/model.py` | Build model requests with zero SDK retries. |
| `patchloop/repository.py` | Manage isolated workspaces and complete diffs. |
| `patchloop/sandbox/` | Execute public checks and optional probes within their limits. |
| `patchloop/verifier/core.py` | Evaluate the submitted artifact separately. |

## Design choices and costs

| Choice | Prevents or makes observable | Tradeoff and executable evidence |
| --- | --- | --- |
| Exact observed edits and receipt-based file transactions | Edits against stale anchors or unknown recovery bytes | Per-text, task-scope and original-test constraints remain; [file tests](../tests/test_file_edits.py) |
| Checks bound to the complete diff | Reusing an earlier candidate's PASS | Rechecking consumes actions/time; [completion tests](../tests/test_dev_completion_v27.py) |
| Conservative pre-dispatch cost admission | Sending calls without admitted budget | May shorten output before completion; [cost tests](../tests/test_dev_completion_cost.py) |
| Durable action identity and strict recovery | Reapplying a completed mutation/check | Uncertain external state stops progress; [journal tests](../tests/test_dev_state.py) |
| Separate public delivery and acceptance | Treating public checks as a correctness certificate | Review/evaluation remains necessary; [repair implementation](../patchloop/repair.py) |
| Compare unchanged model tests before/after | Counting merely present test code as useful coverage | Limited to safe additive pytest edits; [verifier](../patchloop/repair_verification.py) |

These are implemented contracts, not evidence of better general repair accuracy.
`repair-verify` is a separate user command and supplies no solver submission credit.
See the [saved public repair](../examples/saved-repair/README.md) for observed behavior
and the [evidence map](evidence.md) for the limits of each result.

## Context, evidence, and recovery

The registered-tool working state includes the public task, candidate/check identities, remaining
resources, observed source, and bounded run-local notes. Model-authored findings,
plans, and concerns remain interpretations; their presence does not establish
correctness or semantic coverage. After a change, previous observations and check
results must be distinguished from evidence about the current candidate.

Cross-run memory retrieval is disabled. Run-local notes remain supported. The
append-only, hash-chained `dev-run-v1` journal and content-addressed artifacts live
outside the repository and preserve audit/recovery evidence; they are not a
cross-run learning system. Mutation/check recovery preserves `action_id + input_hash`
idempotency rather than executing the same action again.

The immutable run envelope binds the inputs needed for interruption recovery. A
submission manifest binds evaluator inputs after submission. Both carry hashes
without exposing private task paths or contents to the model.

Default context uses `append-v1`; optional context policies alter how much native
history is retained or transferred. Planning and probes are off by default. Exact
policy contracts and supported combinations live in the implementation guide;
[current status](current-status.md) names the selected working baseline, which may
use explicit options. These capabilities do not establish a quality or cost benefit.

## Public/private boundary and scope

Public checks exercise observable behavior promised by the public task. Their
success establishes only those observations, not full task acceptance. Private
specifications, hidden tests, reference patches, and evaluator details stay outside
the agent's context and tool surface. Isolated evaluation occurs after submission;
its acceptance result and safety state remain separate evidence.

The registered-tool scope includes source inspection, constrained repair, registered checks,
optional public diagnostics, resource enforcement, exact-envelope resume, action
recovery, and isolated evaluation. Cross-run memory, validation/held-out tuning,
and claim execution are disabled. Historical Rapid executables and their
candidate/qualification workflows are absent from the active runtime.

Live work requires an exact `dev-train` task, model, credential file, repeat count,
and positive invocation-wide cap. Count immediately before dispatch, use zero SDK
retries, and stop repetitions on count, transport, or billing uncertainty. Docker
image pull/build are never automatic. See [operations](operations.md)
for execution procedures and [evidence](evidence.md) for interpreting results.

Keep implemented, locally tested, live-executed, and claim-producing evidence
separate. Documentation changes do not authorize a run or prove an improvement.
