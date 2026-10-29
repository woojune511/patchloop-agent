# mini-SWE-agent GPT-5.4 dev20 measurement

Date: 2026-10-30 KST. Status: CLOSED; official=false and claim-ineligible.

## Result

All twenty authorized fresh attempts ran once. **12/20 accepted (60%), 7 evaluated
failures, 1 unsubmitted/NOT_RUN**; 19 agent submissions received native evaluation.
Provider usage cost was **USD8.915652 / USD30**, with **448 model calls, 448 input
counts and 448 settlements**. Four-worker batch wall time was **1,513.468 seconds
(25 min 13 s)**. The allocation is closed; no retries, resumed solve, replacement,
extra evaluation or additional paid follow-up occurred.

The original mini-model comparator accepted 10/20; this run accepted those same
ten plus pvlib1707 (5) and SQLFluff1733 (18). This is a two-task difference on an
exposed development roster, not isolated evidence of a model or harness effect.
The same-model historical PatchLoop panel also accepted 10/20 under different
limits; the present run additionally accepted tasks 5 and 9. Its task-16 horizon
failure makes investigation-to-submission timing a concrete remaining question.

## Question and authorization

The prior mini-SWE-agent panel used GPT-5.4 mini/xhigh. Recent PatchLoop runs use
full GPT-5.4/xhigh, so their difference cannot be interpreted as a same-model
agent comparison. The user explicitly requested mini-SWE-agent on all dev20 tasks,
fresh once each, GPT-5.4/xhigh, four workers, at most 40 calls per task and a new
USD30 total cap. This record assesses correctness, completion, cost and time under
those bounds, not a general success rate or isolated harness-feature effect.

The [original mini panel](2026-10-16-mini-swe-dev20-results.md) is the historical
model comparator: 10 PASS / 5 FAIL / 5 NOT_RUN, USD3.2146974, one worker and 40 calls.
Its [five-task extension](2026-10-16-mini-swe-completion-results.md) used different
limits and is not pooled into a uniform original score. The
[recent full-model PatchLoop dev20](2026-10-29-repair-dev20-results.md) supplies a
descriptive agent comparison; tool, context, resource, environment and runtime
differences remain material. None of these past allocations authorize this run;
the current user's explicit instruction does.

## Frozen execution scope

- Exact dev-train roster 1..20 from the prior mini preparation, each fresh once.
- mini-SWE-agent v2.4.6, upstream `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
  DefaultAgent, SWE-bench prompts, Responses parser and observation templates stay
  upstream; no PatchLoop guidance, previous patches, diagnoses or verdicts are seeded.
- `gpt-5.4-2026-03-05`, xhigh, standard/default service tier, global endpoint.
  Exact credential file: `C:/Users/geonj/Documents/PatchLoop/.env`.
- Four parallel row workers, including evaluation and cleanup within each slot.
  At most 40 model calls, 100 bash actions, 25,000 output tokens per call, 250,000
  counted input tokens. Full history stays linear; no cross-run memory or compaction.
- New USD30 invocation cap, implemented as twenty fixed USD1.50 allocations;
  no transfer, retry, replacement, resumed solve or automatic extension. This
  per-task allocation is the operator's implementation of the requested total cap.
- Solver preparation/counting/generation/actions share 1,470 seconds. Each native
  evaluation has a separate 330-second process allowance and 300-second test timeout.
  There is no edit-count limit in this comparator; only agent-submitted source
  patches are graded. A call-limit exit remains unsubmitted/NOT_RUN.
- The current request for the upstream comparator covers its isolated-container
  bash interface. This is a benchmark-only exception, not a change to PatchLoop's
  registered-tool interface. No host shell or credentials are exposed to the solver.

Read-only lookup confirmed the existing source archives, public text, dependencies,
upstream revision and local images. Native grader identity stays pinned; no image
pull/build is allowed. Legacy public metadata is regenerated with `setup.py egg_info`
when that file exists; pyproject-only sources use the preinstalled environment,
with no dependency install or invented build backend. This restores
SQLFluff entrypoints/default config removed by masking the image checkout.
This fixes the previously diagnosed solver-environment defect; original mini
SQLFluff outcomes retain that limitation. The model and this environment correction,
concurrency, input bound and row caps differ from the original mini panel.
The old task paths referenced a removed worktree. New rows bind the current checkout's
task packages and regenerate public-only task text, checking unchanged issue/scope
and base commit. Public check wrappers use current code, including the repaired pvlib
projection; this input difference is retained in the comparison. The first provider-free
smoke exposed the stale path before grading; its zero-provider failure is preserved.
Byte comparison confirmed nineteen task texts unchanged; only row 3's visible-check
wrapper differs. Issue text, constraints and base commits remain unchanged for all.

OpenAI Docs reverified the [exact snapshot and xhigh support](https://developers.openai.com/api/docs/models/gpt-5.4)
and [standard pricing](https://developers.openai.com/api/docs/pricing): USD2.50 input,
USD0.25 cached input, USD15 output per million tokens. The 250K input bound avoids
the documented >272K premium. Reasoning tokens are already included in output.

## Implementation and stop semantics

`diagnostics/mini_swe_full_dev20.py` prepares and validates this fresh scope.
`mini_swe_runtime.CountedModel` now selects the explicit model for request, pricing
and response identity; the old mini default remains unchanged. Configuration alone
previously could not change that hard-coded model. `mini_swe_parallel.py` reserves
all row caps before starting four spawned workers with independent state roots.

One shared stop signal blocks new provider admissions and new rows on count,
transport, usage, source continuation or cleanup uncertainty. Exact counting and
durable dispatch admission use a short shared critical section; response waits
and settlement remain concurrent. Already admitted requests may settle after a
peer failure. No unknown usage is treated as zero and there are zero SDK retries.

Each solver has an offline, read-only-root container, no host mounts, no provider
credentials, a public-only source archive and synthetic one-commit Git history.
CPU/memory limits are 2 CPU/2GiB per solver; four row slots include native grading
so separate solver and grader pools do not double container concurrency. Solver
cleanup precedes native grading. Registered PatchLoop acceptance/safety are NOT_RUN
for this external comparator; native correctness and isolation receipts are separate.
Private specs/tests/reference patches and evaluator internals never enter the solver
or operator analysis. Evaluation verdict summaries are read only after submission.

## Validation and evidence

Implementation validation passed: focused 91 PASS in 25.99 seconds, Ruff PASS;
quick 1,289 PASS / 1 skipped in 310.93 seconds with four file-grouped workers.
The final focused run includes the test-only correction to distinguish a crashed
worker's unknown cost from a peer's already settled cost. Earlier test failures
and the Windows abrupt-exit fixture diagnosis remain in the external validation root.
A provider-free real-upstream/mock-SDK smoke reached ordinary submission and isolated native grading:
scope PASS, expected native FAIL for a meaningless comment patch, both containers
cleaned up. It used two simulated responses, zero provider calls and USD0 actual cost;
the simulated ledger is not billing evidence. Receipt:
`C:/pt/mini54-validation-20261030-v1/native-smoke-v2/smoke.json` (38.675 seconds).
Runtime/source/dependency hashes and the authorization receipt are bound to a fresh
external manifest; all generated journals/CAS remain outside the repository.

The initial v1 preflight passed rows 1..13, then row 14 failed before any model
call because its public checkout has no `setup.py`. The former unconditional
metadata command was inappropriate for this pyproject-only Astroid repository.
The helper now checks whether setup.py exists; setup-based packages still restore
entrypoints even when a plain import would succeed. Astroid canaries also parse
ordinary source. The first preflight and zero-provider diagnostic are preserved.

After that correction, focused validation passed 76 tests in 3.19 seconds; Ruff
passed; the repeated quick suite passed 1,289 tests with 1 skipped in 385.31 seconds.
All twenty public environment canaries passed with zero provider calls. The runtime
was frozen at `f5995b5a` before the fresh preparation and authorized live dispatch.

Preparation: `C:/pt/mini54prep-20261030-v2`.
Execution: `C:/pt/mini54live-20261030-v2`.
Manifest: `sha256:45486ec01167456ade173fa2e57c9c71a9e682a1a162398720f6074d49acf07f`.
`authorization.json` binds the current explicit user instruction, exact scope,
preflight and validation hashes. The v1 failed preflight is not a model attempt.
The live measurement and post-close audit are complete. The source/dependency
audit checked all 392 bindings with no drift. Both observed row concurrency and
simultaneous admitted provider calls peaked at four. Every count, dispatch,
response identity, usage settlement and public action start/finish reconciled;
all twenty solver cleanups and nineteen native cleanups were confirmed. Cost was
known on every row, every row stayed below USD1.50, and no call limit exceeded 40.
The host also showed no remaining running containers after completion.

Final receipts: `C:/pt/mini54live-20261030-v2/summary.json` and `audit.json` (PASS).
The latter is linked from the hash-chained `run_dev_minifullpanel` journal. It used
zero provider or evaluator calls and projected only model/config/usage metadata.
Closeout documentation checks: 6 PASS; Ruff and `git diff --check` PASS. The HTML
update preserved existing content, scripts and styles; static parsing and the new
evidence link passed. No new live model or evaluator run followed closure.

## Per-task results

Calls are model calls; actions are bash commands, not edits. Seconds include each
row's solver preparation, solve, cleanup and native grading where submitted.

| # | Task | Native | Calls | Actions | USD | Seconds |
|---:|---|---|---:|---:|---:|---:|
| 1 | marshmallow1343 | PASS | 24 | 42 | 0.3681850 | 205.602 |
| 2 | pvlib1072 | PASS | 14 | 19 | 0.2045535 | 150.939 |
| 3 | pvlib1154 | PASS | 14 | 27 | 0.3319915 | 220.640 |
| 4 | pvlib1606 | PASS | 15 | 26 | 0.3128085 | 217.988 |
| 5 | pvlib1707 | PASS | 29 | 40 | 0.4529710 | 259.859 |
| 6 | pvlib1854 | PASS | 14 | 22 | 0.2122380 | 157.551 |
| 7 | pydicom1139 | FAIL | 16 | 28 | 0.2742535 | 150.734 |
| 8 | pydicom1413 | FAIL | 36 | 48 | 0.8587335 | 414.034 |
| 9 | pydicom1694 | PASS | 10 | 22 | 0.1250410 | 98.796 |
| 10 | pydicom901 | FAIL | 34 | 54 | 0.7075840 | 377.294 |
| 11 | astroid1196 | PASS | 24 | 43 | 0.3729035 | 233.605 |
| 12 | astroid1268 | FAIL | 16 | 28 | 0.2196890 | 161.030 |
| 13 | astroid1333 | FAIL | 33 | 56 | 0.7901095 | 361.730 |
| 14 | astroid1866 | PASS | 17 | 23 | 0.2360075 | 181.866 |
| 15 | pyvista4315 | PASS | 17 | 28 | 0.3441970 | 218.745 |
| 16 | SQLFluff1517 | NOT_RUN | 40 | 49 | 0.9869875 | 445.876 |
| 17 | SQLFluff1625 | FAIL | 20 | 26 | 0.3777120 | 286.961 |
| 18 | SQLFluff1733 | PASS | 28 | 49 | 0.6307620 | 369.256 |
| 19 | SQLFluff1763 | FAIL | 35 | 48 | 0.9769985 | 524.259 |
| 20 | SQLFluff2419 | PASS | 12 | 21 | 0.1319260 | 142.412 |

All nineteen submitted patches passed source scope checks. These checks are not
PatchLoop's registered safety evaluation, which remains NOT_RUN for this comparator.
Totals: 448 calls, 699 bash actions; summed row elapsed time 5,179.179 seconds.
No budget, transport, billing or cleanup uncertainty caused early panel closure.

## Descriptive comparison and decision

| Configuration | PASS / FAIL / NOT_RUN | Submissions | Calls | USD | Batch wall |
|---|---|---:|---:|---:|---|
| mini-SWE, GPT-5.4-mini/xhigh, Oct 16 | 10 / 5 / 5 | 15 | 524 | 3.2146974 | 57 min 33 s |
| mini-SWE, GPT-5.4/xhigh, this run | 12 / 7 / 1 | 19 | 448 | 8.9156520 | 25 min 13 s |
| PatchLoop, GPT-5.4/xhigh, Oct 29 | 10 / 9 / 1 | 19 | 223 | 11.7967235 | 119 min 18 s |

Relative to the original mini panel, tasks 5 and 18 changed to PASS; tasks 8, 13
and 17 changed from unsubmitted to evaluated FAIL; task 16 remained unsubmitted.
No previously accepted task lost acceptance. Calls fell by 76 while cost rose
2.77 times. The original mini panel used one worker, USD1.19987985/task, a 400K
input bound and the old SQLFluff metadata environment; both mini runs used 40
calls/100 actions and 1,470 solver seconds plus 330 evaluation seconds. The new
four-worker scheduling and metadata repair prevent a clean model-only attribution.

The Oct 29 PatchLoop panel used one worker, 20 calls/40 actions, 3 accepted edits,
USD4.50/task, segmented context and 2,400 active seconds with evaluation reserved
inside that allowance. The present mini result costs 24.4% less and accepts two
more tasks, but tool, context, horizon and submission semantics differ. Historical
PatchLoop wall also included intermediate preflight time; the new batch wall
excludes its initial zero-provider preparation. Thus wall-time ratios do not
measure an isolated agent-speed or four-worker speedup effect.

This establishes a measured full-model mini-SWE development baseline and preserves
integrated development as the next-work policy. It does not justify importing bash,
forcing submission, increasing caps or claiming general superiority. The clearest
remaining public observation is task 16's investigation-to-submission transition,
described below. Further paid work needs its own concrete scope; unused allocation
is not permission for an extension.

## Assessment criteria

Report all twenty attempts, preserving PASS/FAIL/NOT_RUN, submitted versus unsubmitted,
cap/call/time exits, usage, response identities, wall time and cleanup. Compare
same-task outcomes descriptively and retain all changed conditions above. A lower
cost or higher completion count alone is not repair improvement. Neither a win
nor a loss automatically adopts a PatchLoop design or triggers another allocation.

## Public observation: task 16 did not reach submission

SQLFluff1517 ended `LimitsExceeded` at 40 model calls, 49 returned bash actions,
USD0.9869875 and 445.876 seconds. Cost, action and time ceilings were not exhausted.
There was no agent submission and no independent evaluation. No candidate was
captured or graded by the operator after the limit.

The public action journal classifies 28 commands primarily as reads/search/API
signature lookup, 17 as diagnostics without source writes, and 4 as source writes.
One write also ran a diagnostic. The first write was action 34; all four writes
modified `delimited.py`. There was no pytest/regression-suite command and no patch
generation, diff-review or submission command. Two nonzero commands were diagnostic
API errors; this was not a repeated failing pytest loop.

The agent examined both `;;` and `; ;`, observed a RuntimeError and later an
unmatched-return path, traced the matcher, and changed another return branch at
action 48. The final action printed five parser cases; it did not submit. This
shows broader public case inspection than the recent PatchLoop task-16 execution,
but not repair correctness: the terminal candidate was never independently graded.
The next question is whether investigation transitions to regression checking and
submission soon enough within the call horizon. This observation does not establish
that a higher budget or forced submission would improve correctness.

Evidence: `C:/pt/mini54live-20261030-v2/16/result.json` and its public
`runs/run_dev_minienvironment.jsonl` action/output references. Raw model reasoning
and private evaluator contents were not used in this analysis.
