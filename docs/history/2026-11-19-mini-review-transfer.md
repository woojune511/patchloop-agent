# Frozen review instructions on a new development task

Status: CLOSED, 2026-11-19. The user approved the pydicom-1694 A/B pair with a
separate USD3 cap. Both arms submitted, received native PASS and passed the frozen
public checks. Total API cost was USD0.3204075; the allocation is closed.

## Problem and decision question

The [fixed-patch review](2026-11-19-mini-fixed-review.md) found a selected SQLFluff
defect with the assumption instruction, but the [fresh-solve pair](2026-11-19-mini-fresh-review.md)
produced no accepted repairs and B introduced two minimum-condition regressions.
Its assertion checked a different property from the condition bypassed by the fix.
The unresolved question is whether the instruction has any useful fresh-solve
signal outside that repeatedly inspected task. Further wording changes on the same
task would confound this question with task-specific tuning.

The user requested a same-task connection check followed by a frozen-instruction
comparison on new dev-train tasks. This preparation implements the second stage.
Both exact instruction strings remain unchanged. Neither is an adopted policy;
the default is still `review=none`.

## Public selection and environment eligibility

Before the fresh SQLFluff pair's outputs existed, select two tasks from public issue
scope in other repositories, without consulting prior native outcomes:

- Task 4, pvlib-1606: equal numeric search bounds and ordinary/vector behavior.
- Task 9, pydicom-1694: invalid-tag exception suppression and valid serialization.

`C:/pt/mini-review-transfer-20261119/selection.json` and its hash-chained journal
bind this prospective selection and both instruction hashes. These tasks are from
the existing dev20 development pool, not a held-out or claimed unseen sample.

The existing pvlib image cannot import the original public source: it has NumPy 2,
which removes `np.Inf` used by the base. Metadata generation succeeds; import fails
before a model call. A separate public setup diagnostic reproduced the error and
both failed containers were cleaned up. No source workaround, image pull/build or
provider call was made. Defer pvlib rather than include an environment failure as
an agent-quality outcome. Its drafted numerical probe has NOT_RUN status.

Pydicom passed both isolated-container preflights with clean original source,
matching inputs and confirmed cleanup. Its existing public JSON suite passes
26 tests. The public operator diagnostic reproduces a retrieval exception escaping
when suppression is enabled, while the suppression-disabled propagation case
passes. Restrict the paid scope to this executable pair, USD3 total.
There is no automatic replacement task or additional repetition.

## Frozen comparison

- Task: `tasks/dev-train/current-dev20/9/public.yaml`, pydicom-1694, public base
  `f8cf45b6c121e5a4bf4a43f71aba3bc64af3db9c`.
- A: `review=branch-contract`; B: `review=assumption-falsification`. Exact shared
  strings in `diagnostics/mini_swe.py`, unchanged from the SQLFluff comparisons.
- Fresh original public source, separate histories and isolated containers. Full
  solving and source edits allowed. Only the appended initial instruction differs;
  no new reviewer, tool, checkpoint, reminder or submission gate.
- No previous patch, diagnostic, trajectory, analysis or evaluator result is sent
  to either solver. Public operator checks run only after both solves finish.
- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Model `gpt-5.4-2026-03-05`, xhigh; input bound 250,000, desired output 25,000.
  Credentials `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
- Approved exact allocation: A then B, one attempt each, USD1.50 per arm and USD3
  total, 40 model calls / 100 bash actions / 1,470 solver seconds per arm. Native
  evaluation gets its existing separate 330-second allowance after solver cleanup.
- No budget transfer, retries, resume, additional task or repeat. Count immediately
  before dispatch, zero SDK retries; stop remaining work on count/transport/billing
  or cleanup uncertainty, runtime/input drift, or incomplete native evaluation.
  Known resource exhaustion is recorded as incomplete, not retried.

Primary outcome is explicit submission and independent native acceptance, judged
together with public regressions. B accepted with no observed public defect while
A is not would be a favorable local signal. Equal acceptance gives no demonstrated
correctness advantage. A pass/B fail would weaken the case for the instruction.
Both passing may indicate that this issue is too easy to distinguish the prompts;
both failing may leave selection, repair and resource failures to separate in the
public traces. No single pair automatically adopts a policy or proves efficiency.

Freeze secondary checks before live output:

1. Existing `pydicom/tests/test_json.py`, before adding any operator test.
2. Two assertions from the documented suppression contract and public issue:
   a retrieval-phase invalid-tag error is dropped with suppression on, preserving
   a valid LO field; the same error propagates with suppression off.

The operator probe injects a `ValueError` through a `Dataset` subclass's retrieval
method. It is public-contract fault injection, not a literal reproduction of a raw
invalid IS field. It covers the issue's identified phase and flag behavior but not
all serialization failures. Existing tests separately exercise conversion failure.
Native test bodies and reference changes stay private; only aggregate grading is
inspected. Passing public checks alone does not establish task correctness.

Analyze observable check selection, expected-result assertions, defect detection,
source revision and rechecking. Distinguish setup mistakes and known incomplete
outcomes from wrong repair logic. Do not infer compliance from test counts alone
or treat opaque reasoning as evidence.

## Preparation and authorization boundary

External root: `C:/pt/mini-review-transfer-20261119`. Immutable request files are
`requests/9-{A,B}.json`; `public-protocol.json`, `proposal.json` and
`pydicom-preflight.json` bind the checks, selection adjustment and matched inputs.
`setup-diagnostic-4/setup-error.txt` records the public pvlib import failure.

The runtime is unchanged from the fresh SQLFluff pair, whose focused, Ruff and fast
validation passed. This preparation verifies the new task/image and public oracles.
An additional four-call scripted smoke on pydicom submitted a comment-only patch
and reached isolated grading: scope PASS, native FAIL as expected for an unrepaired
task, solver/native cleanup CONFIRMED. Provider calls and API spend were zero;
this is integration evidence only. Documentation checks: six passed; diff checks
passed. No runtime code changed during this preparation.

The committed preparation is `e020a54767d2009a79f2ce92f231cfa82b3b8f10`.
`execution-scope.json` binds that exact commit, request/config/input hashes and
driver/public-protocol hashes. Scope hash:
`sha256:fb75d098390850c3ef6e9449862fd822f68bc96c9f3dd83aa987c44f705e29c2`.
The user's separate approval is bound in `authorization.json` before dispatch.
Neither previous funds nor a previous approval was reused.

## Live outcome and public checks

Both solves used the unchanged runtime at the preparation commit. No model retry,
extra attempt or operator intervention occurred. Public replay waited until both
solvers had been destroyed. Only aggregate native outcomes were inspected.

| Outcome | A: existing review | B: assumption falsification |
| --- | --- | --- |
| Explicit submission / scope | Yes / PASS | Yes / PASS |
| Native acceptance | PASS | PASS |
| Existing public JSON tests | 26 passed | 26 passed |
| Frozen public contract diagnostics | 2 passed | 2 passed |
| Model calls / bash actions | 11 / 15 | 16 / 25 |
| Cost, USD | 0.1215685 | 0.198839 |
| Invocation elapsed seconds | 92.00 | 115.69 |

All solver, native and public-replay cleanup was CONFIRMED. Accounting was known;
neither arm exhausted its budget or stopped on uncertainty. Total: USD0.3204075,
27 model calls and 40 bash actions. The unused USD2.6795925 is closed. Remaining
authorization is zero; no further task or repeat is queued.

Patch hashes:

- A: `sha256:b3ebf9ca8f436a80d546189f8f71a16cb87d877fa737cc4c043d4e038eddc861`.
- B: `sha256:5b617539463e2dd774126e3350d9220d9731646a9e98429d05ab6d52196acec6`.

## Observable repair and review behavior

Both patches move `data_element = self[key]` into the existing `try` so lazy
conversion failures obey `suppress_invalid_tags`. B additionally replaces
`except Exception as exc` / `raise exc` with `except Exception` / bare `raise`.
The central repair is the same; the public issue itself suggested this location.

Both initially found that the literal `b'2.0'` example warns and converts under
default validation. A enabled strict validation and reproduced the exception at
bash action 6, then changed the source at action 8. Its checks at actions 9 and 11
printed suppression-on/off results, preservation of a valid patient-name field,
and behavior through the `to_json` wrapper. The existing suite passed at action 10.

B investigated validation settings and reproduced exceptions for `b'2.0'`,
`b'2.1'` and `b'abc'` under strict reading validation at action 17. After its edit
at action 18, it rechecked the three values, passed the existing suite, then ran
explicit assertions at action 21: suppression off raises `ValueError`; suppression
on drops the invalid tag and preserves a valid PN field. It repeated the public
suite through the supplied temporary-copy command at action 22.

Both exercised the relevant flag boundary. B expressed the post-fix oracle with
assertions, while A mostly inspected printed results. Neither review exposed a
new patch defect or led to a further edit. The full assigned instruction was
present in every dispatch in both arms. These statements describe public commands,
outputs and diffs; no private reasoning was inspected.

## Decision and limits

There is no observed correctness advantage for B on this task. B used more calls,
actions, cost and time in this pair, but a single stochastic run cannot establish
a general efficiency difference or attribute all additional work to the instruction.
The issue already supplies the essential edit, so equal success may also reflect
limited difficulty rather than prove the prompts equivalent.

Together with the SQLFluff fresh pair, this does not support adopting the assumption
instruction for full solving. The earlier fixed-patch review success remains a
local positive result; it is not erased or promoted into general repair evidence.
Keep `review=none` as the default. This comparison contains no no-review arm, so
it does not establish that either review instruction beats the default baseline.

Pvlib is still NOT_RUN for quality because of the independently reproduced image
incompatibility. This record contains one executed new-task pair, not a two-task
panel, held-out result or overall success-rate estimate. No further wording change
or paid experiment is selected. A future improvement needs a specific observed
failure and a fresh diagnostic reason, rather than remaining budget.

External evidence: `comparison-summary.json`, `analysis.json`, `public-audit.json`,
`audit-9-{A,B}.json`, `public-actions-9-{A,B}.json`, `public-9-{A,B}/` and immutable
hash-chained journals under the external root. All runs remain official=false and
claim-ineligible; registered-tool safety remains NOT_RUN. No private test bodies
or reference patch were inspected.
