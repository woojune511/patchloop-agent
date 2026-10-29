# mini-SWE-agent GPT-5.4 dev20 measurement

Date: 2026-10-30 KST. Status: PREPARING; official=false and claim-ineligible.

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
No production change followed the quick run. Public canaries are next. A provider-free
real-upstream/mock-SDK smoke reached ordinary submission and isolated native grading:
scope PASS, expected native FAIL for a meaningless comment patch, both containers
cleaned up. It used two simulated responses, zero provider calls and USD0 actual cost;
the simulated ledger is not billing evidence. Receipt:
`C:/pt/mini54-validation-20261030-v1/native-smoke-v2/smoke.json` (38.675 seconds).
Runtime/source/dependency hashes and approval receipt will be bound to a fresh
external manifest; all generated journals/CAS remain outside the repository.

The initial v1 preflight passed rows 1..13, then row 14 failed before any model
call because its public checkout has no `setup.py`. The former unconditional
metadata command was inappropriate for this pyproject-only Astroid repository.
The helper now checks whether setup.py exists; setup-based packages still restore
entrypoints even when a plain import would succeed. Astroid canaries also parse
ordinary source. The first preflight and zero-provider diagnostic are preserved.

Planned preparation: `C:/pt/mini54prep-20261030-v2`.
Planned execution: `C:/pt/mini54live-20261030-v2`.
No live result or quality benefit is claimed at this stage.

## Assessment criteria

Report all twenty attempts, preserving PASS/FAIL/NOT_RUN, submitted versus unsubmitted,
cap/call/time exits, usage, response identities, wall time and cleanup. Compare
same-task outcomes descriptively and retain all changed conditions above. A lower
cost or higher completion count alone is not repair improvement. Neither a win
nor a loss automatically adopts a PatchLoop design or triggers another allocation.
