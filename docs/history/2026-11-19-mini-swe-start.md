# Restart agent development from mini-SWE-agent

Date: 2026-11-19 KST. Implementation and local/scripted integration evidence only.
Every run is official=false and claim-ineligible; no paid generation was authorized.

## Problem and decision

The user questioned continuing to add harness mechanisms without an established
advantage over a minimal agent, and selected mini-SWE-agent as the new starting
point. The October full-model mini panel accepted 12/20 for USD8.915652; the
October PatchLoop panel accepted 10/20 for USD11.7967235. Different call/edit/context
and execution conditions prevent a causal architecture ranking. The decision is
to reduce inherited solving-policy complexity and make subsequent failures easier
to interpret, not to claim that a restart already improves quality.

Keep upstream v2.4.6, revision a83fcae82d2a08f0ee0c688f9d137b3566c097f8, already
used by the historical comparator. Keep its DefaultAgent, SWE-bench prompts,
linear history, bash parser and observation/error templates. Existing registered
tools remain usable through their commands, but their planning, edit admission,
managed context and finish gates are not imported into the new loop.

Free bash is allowed within the disposable public container. The former global
shell prohibition becomes an execution-boundary rule: no host mounts/socket,
credentials, private evaluator data or network; bounded resources. This follows the
user's explicit direction in the current conversation, not a historical exception.

## Implementation

`diagnostics/mini_swe.py` accepts one explicit request with task, upstream checkout,
prepared public source, grader inputs, model, limits and fresh external state.
It reuses the counted model, public container, source verification, external journal
and isolated native grader. The grader interpreter is now an explicit optional
argument to the shared assessment/identity functions; historical caller defaults
are unchanged.

Live requests require exact credentials/cap and committed clean runtime/task inputs.
Mock requests reject credentials and paid caps. Neither consumes a historical
allocation. Existing output roots are rejected; no uncertain action can be resumed
or replayed automatically. Actions retain action_id/input_hash journal identities.

The single-task environment bounds captured output and verifies container settings
before the model runs. The operator-only native row must match the public
repository/base/issue and is copied separately from public solver inputs.
Only an explicit nonempty submission is graded, after solver cleanup. Output,
cleanup or billing uncertainty stops execution. Call/time limits do not force
submission or capture the worktree as an operator candidate.

## Validation

- Focused model/container/runner regression: 83 PASS in 3.65 seconds.
  Receipt: `C:/pt/validation/mini1119-focused1.xml`.
- Real upstream/Docker/native-grader mock smoke:
  `C:/pt/mini-start-20261119/smoke1/result.json`.
  Four scripted commands, zero provider calls, USD0, 25.58 seconds.
  A source comment was deliberately submitted without repairing the public issue.
  Scope PASS, native acceptance FAIL as expected, solver/evaluator cleanup confirmed.
  Registered-tool safety NOT_RUN. This checks that the new flow reaches independent
  evaluation and does not turn submission into acceptance; it is not a model solve.
- Ruff passed for the changed implementation and focused tests.
- Quick selection: 1,311 PASS, 1 skipped and 1 documentation-size failure in
  118.57 seconds. No runtime test failed. Current docs were shortened without
  changing runtime code; all six documentation checks then passed in 0.23 seconds.
  Receipts: `C:/pt/validation/mini1119-quick.xml` and
  `C:/pt/validation/mini1119-docs3.xml`.

The smoke ran from parent commit `0835a5e3c1d23c18d2c8b85b9fa3319b5fd6c4fd` with
this uncommitted implementation. Its manifest records exact runtime/adapter hashes;
the entry-point hash was
`sha256:2580817af2bd8cc22daf72debe100f0e071322804671977e58a096bb22c0e86d`.
Both run journals verified after completion; no owned solver container remained.
The full regression suite and Linux execution were not run.

## Evidence limits and next question

The new execution path has been exercised locally; paid model execution and a new
performance comparison remain unexecuted. Historical results are not re-labelled
as results of this entry point. No held-out evaluation or general improvement claim
is made. The next useful live scope should examine recurring important failures
under explicit fixed resources before choosing a solving-policy intervention.
