# mini-SWE development starting point

`patchloop run` runs mini-SWE with isolated bash. The single-task path loads no
registered-tool runner. See the [entry point](../diagnostics/mini_swe.py),
[adapters](../diagnostics/mini_swe_runtime.py),
[shared evaluation](../diagnostics/mini_swe_evaluation.py), and
[contract tests](../tests/test_mini_swe_single.py). Contributor guidance stays out
of solver prompts. Read the [review section](#fixed-patch-review-diagnostic) only
for opt-in diagnostics.

## Solving behavior

Use upstream v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
DefaultAgent, Responses action parser and observation/error templates stay unchanged.
With the default `review=none`, upstream system/instance prompts also stay unchanged.
The default uses linear history and the upstream submission marker, with no
PatchLoop plan, managed memory, edit-count limit, observed-anchor gate, mandatory
public-check gate or forced submission. Upstream requests source-only patches and
recommends reproduction and testing.

The first baseline keeps the already measured upstream revision. Upgrading it is
a separate configuration change, not an implicit part of restarting development.
The command requires a PatchLoop checkout with its checked-in tasks and runtime
files. `python -m diagnostics.mini_swe` also accepts the same request.

## Explicit execution request

Run from the repository:

```powershell
uv run --locked patchloop run --request C:/pt/<fresh-request>.json
```

The JSON fields are defined by `MiniRequest`. Paths are explicit; no historical
manifest, allocation or machine-specific path is automatically selected.

- `provider`: `mock` or `openai`.
- `task`: a checked-in `tasks/dev-train/.../public.yaml`.
- `upstream`: an external preparation directory containing a clean pinned checkout
  at `upstream/` and support packages at `python-libs/`. Existing preparation can be
  reused read-only. Required support packages include Jinja2, MarkupSafe,
  python-dotenv and platformdirs; the locked PatchLoop environment supplies the rest.
- `prepared_source`: an existing audited `prepared-source.json` matching the public
  task repository/base.
- `prepared_probe_dependencies`: [required for declared callers](mini-submit.md#public-callers).
- `native_row`: an operator-only single-row SWE-bench JSON; repository, base and
  public issue must match. Its pinned image must already exist locally.
- `native_python`: the existing pinned native SWE-bench interpreter. The unchanged
  native identity check verifies its upstream revision.
- `public_module`: import name used for public environment readiness.
- `state_root`: a fresh external directory, separate from all inputs.
- `model`: exact supported GPT-5.4 or GPT-5.4-mini snapshot; reasoning remains xhigh
  and the desired response ceiling remains 25,000 tokens.
- `repeat`: 1. `max_model_calls`: 40, `max_actions`: 100, `solver_seconds`: 1470
  by default. These are resource limits, not a live allocation.
- `check_on_submit`: false by default. See [checked submission](mini-submit.md).
- `review`: `none` (default), `branch-contract`, or `assumption-falsification`.
  Both experimental alternatives append one fixed instruction to the initial instance
  prompt, retained in linear history. The first requests a counterexample for an
  existing condition; the second requests a necessary patch assumption, a path/state
  that could violate it, and an assertion with a public expected result. Both request
  revision and rechecking if a defect is found. They contain no task-specific example,
  add no tool, review phase or submission gate, and use the same resource limits.
  Request/config hashes bind the exact prompt. Neither is an adopted default policy.
  The assumption text is shared unchanged with the fixed-patch review diagnostic.

Live execution additionally requires `env_file` and a positive `max_cost_usd`.
The cap covers the one invocation/attempt. Runtime and task inputs must be committed
and clean. User authorization must establish this exact scope; a request file does
not itself constitute approval. No past approval is consulted.

Mock requests instead require `mock_commands`, a list of predetermined bash strings,
and reject credentials/paid caps. They use the real upstream loop and real isolated
Docker environment, then the native evaluator. They make no provider calls and
provide integration evidence only; the result labels the candidate `scripted_mock`.

## Boundary and results

The operator creates a fresh public source archive with synthetic one-commit Git
history and no remotes. No host directory or Docker socket is mounted. Networking
is disabled; root is read-only; `/testbed` and `/tmp` are bounded writable tmpfs.
Capabilities are dropped, privilege gain is disabled, and CPU/memory/PIDs/time are
bounded. Agent command output is drained with bounded buffers and a 1 MB result limit;
overflow or uncertain pipe cleanup stops the run rather than accepting a partial
submission. The environment is checked before the first model call.

API keys remain in the host model client. Actual input is counted before generation,
cost is reserved and settled, SDK retries are zero, and uncertainty stops execution.
Journals use external hash-chained `dev-run-v1` events. Each bash action records
`action_id + input_hash`; no resume or automatic uncertain-action replay is offered.
Existing state directories are rejected.

Only an explicit nonempty agent submission is graded. Call/time limits do not
trigger host-side patch capture. Destroy the solver container before static patch
scope checks and isolated native grading. The evaluator uses a separate immutable
copy of its input row and cannot feed results back into the solver.

`result.json` separates native acceptance, scope, submission, cleanup, billing,
model calls and scripted calls. Registered-tool safety remains `NOT_RUN`; container
inspection is separate evidence. All results are `official=false`, claim-ineligible.

## Fixed-patch review diagnostic

`python -m diagnostics.mini_swe_review --request <request.json>` is a separate
review-only experiment, not a change to the solving baseline. `ReviewRequest`
adds an explicit public `frozen_patch` and `frozen_patch_hash`, and selects either
`branch-contract` or `assumption-falsification`. Defaults are 30 model calls,
80 bash actions and 900 seconds; live authorization and accounting rules still apply.

Both arms receive the same public task and pre-applied patch through a common
review-only instance template. Only the review instruction changes. The original
instruction's revision clause is explicitly restricted to describing a proposed
fix. Commands run as UID/GID 65534 with the root-owned repository made read-only;
probes and reports go under `/tmp/review`. No known counterexample or prior action
trace is included. The instruction is inserted once and retained in linear history.

The reviewer submits a report, not a repair. Its optional self-contained `probe.py`
is captured even at a known call limit when time remains, with submission status
recorded separately. After reviewer cleanup, the exact probe is replayed in a fresh
isolated container with the same frozen patch. Nonzero exit is raw evidence, not a
defect verdict: setup errors and invalid oracles must be rejected during public
evidence review. Native grading is NOT_RUN because the candidate is unchanged.
Scripted smoke reaches this separate public replay and is not agent-quality evidence.

For the opt-in candidate-selection diagnostic, `counterexample_candidates=1` or `3`
requires `review=assumption-falsification`. Both add the same instruction to record
and print candidate assumptions, exact inputs, public expected results and the
selection before running one new counterexample case. Three candidates must test
distinct assumptions; the reviewer selects one. Existing public tests and setup
corrections for the same selected case remain allowed. This is a prompt-level
protocol audited from public actions, not a new tool or execution gate. Violations
limit interpretation and are not silently treated as matched check budgets.
Omitting the field preserves the prior review workflow. The full-solving default
and its review options are unchanged.

For original-source test design, set `patch_visibility=shown|hidden`, `review=none`
and omit `counterexample_candidates`. Both conditions use the same instruction and
read-only original source. `shown` adds the public diff at `/tmp/candidate.patch`;
`hidden` never copies candidate bytes into the designer container. Neither applies
the patch during design. Applying/emulating it in a writable copy is prohibited by
the common instruction and audited from actions, not a new general-bash filter.
The probe and report are captured and hash-bound before designer cleanup. The exact
probe then runs in separate original and candidate containers, without model feedback.
Known call limits may preserve a draft; they never synthesize report submission.
Both exit codes require public-oracle review; original failures can be the initial
bug, and setup errors are not defect discoveries. Native grading remains NOT_RUN.
The fixed-patch review behavior above remains the default when visibility is omitted.

Within original-source design, optional `test_design_strategy=standard|contract-transfer`
adds a common budget of one normal control and one new input/configuration. Both
record and print the exact cases, public expectations and evidence before running a
new input, retain that selection, and report both assertion outcomes. Source reads,
existing public tests and setup-only corrections remain allowed. This is a prompt
protocol audited from actions; no new shell filter or automatic completion gate.
`standard` keeps the existing test-design instruction with that shared budget.
`contract-transfer` additionally asks the agent to extract a public test's rule,
combine its applicable conditions with an issue-related input form, and connect the
derived expectation to an assertion. It contains no task-specific hint. Omitting
the field preserves the unrestricted focused-check design above. The field requires
explicit `patch_visibility`; visibility must be held fixed when comparing strategies.

`test_design_strategy=contract-transfer-novelty` retains that instruction and budget,
and explicitly defines novelty relative to the issue reproduction as well as the
existing test. Before execution, the agent must explain the changed input structure,
boundary value or effective behavioral condition, its public relevance and the
rule's continued applicability. Interface changes or extra assertions alone do not
qualify; unjustified cases must be reported as unmet. This remains a prompt audited
from actual inputs/actions, with no semantic gate or corrective model call. It does
not change the earlier strategies or the full-solving default. Compliance and valid
regression discovery are separate outcomes; one revised-B run is not an A/B estimate.

`test_design_strategy=behavior-preservation` requires `patch_visibility=shown`. It
replaces the issue-reproduction check instruction and the new-input protocol with
one normal control and one preservation case. The agent selects an assertion from
a public test, links its applicability conditions to a changed candidate path, and
records that chain before executing the selected pair. Existing inputs may be reused;
novelty is not required. The selected assertion must pass on original source to qualify
as a preservation check, including when it asserts expected rejection. Original
failure must be reported without changing the expected result or replacing the case.
Oracle validity, path relevance, original qualification and candidate regression
remain distinct audited outcomes. Existing freeze/replay provides execution evidence;
there is no new gate, corrective call or retry loop. Earlier strategy prompts and
full-solving defaults are unchanged.
