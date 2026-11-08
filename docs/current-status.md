# Current status

Updated: 2026-11-09. Runtime source owns behavior. Historical reports are evidence,
not an active queue.

## Product and working baseline

Build a single coding agent that repairs public software tasks, verifies changes
and submits within bounded resources. Start improvements from observed failures.
Recovery, sandboxing and isolated evaluation support that product.

- dev-head is the sole mutable runtime; official=false and claim-ineligible.
- General baseline: gpt-5.4-2026-03-05, xhigh, 25,000 output tokens.
- Selected policies: segmented-v1, result-or-size-v1, brief-v1, probes enabled with
  policy none, repair-recheck, protected-v1 inspection, per-call-v1 cost admission.
- Limits: 40 model calls, 100 actions, 12 accepted edits, 1,800 seconds.
  Paid work also requires the exact task/model/credential/repeat scope and cap.
- Cross-run memory, held-out tuning and claim execution are disabled. Bounded
  run-local notes remain available. Historical Rapid executables are absent.
- These are selected settings, not CLI defaults or evidence of general accuracy.

See [guide](../.agent/guide.md), [operations](operations.md), [product](product.md)
and [evidence boundaries](evidence.md).

## Active decision

Prioritize integrated development, as requested on 2026-10-30. Apply coherent known
fixes together, run relevant local checks, then exercise the current configuration
on a small set of public development tasks from start to finish. Review task
acceptance, regressions, cost and elapsed time; use observed failures to choose the
next fix. This is the default development loop, not a sequence of one-factor studies.

The [mini-SWE-agent GPT-5.4/xhigh dev20 measurement](history/2026-10-30-mini-swe-gpt54-dev20.md)
is CLOSED: 12 PASS / 7 FAIL / 1 unsubmitted, 19 submissions; USD8.915652 / USD30,
448 reconciled calls, four-worker wall 25 min 13 s. All twenty tasks ran fresh once
with at most 40 calls and USD1.50 each. Task 16 exhausted 40 calls after 49 bash actions,
without regression-suite execution or submission. The original mini panel accepted
10/20; conditions differ, so this is descriptive evidence, not causal improvement.
The next question is timely transition from diagnosis to verification/submission.
This comparator does not change PatchLoop's registered tools or reopen allocations.

The [latest shared-guidance run of tasks 3, 9 and 16](history/2026-10-30-contract-guidance-3916-results.md)
is CLOSED: pvlib1154 and pydicom1694 acceptance PASS; SQLFluff1517 FAIL; safety all
PASS. USD2.66038 settled against USD12, with all 40 calls and 40 input counts linked,
no retry or pending action. Two-worker wall time: 14 min 43 s. The previous
[same-roster run](history/2026-10-30-integrated-3916-results.md) had the same verdicts,
USD1.899919, 33 calls and 10 min 32 s. Cost rose 40.0% and time 39.6%; one exposed
attempt per condition cannot establish a causal prompt effect or general accuracy.

pvlib added its test inside the existing file, and the fixed wrapper ran 99 PASS,
exercising that projection path live. Pydicom's first added test used the correct
strict validation setting and ran 27 PASS; its first two probes used WARN mode and
did not distinguish the repair. The later RAISE-mode probe checked suppression and
the preserved valid value. No edit-cap effect or comparable original-case evidence
is established; all three deliveries were unverified_delivery.

The [SQLFluff1517 public diagnosis](history/2026-10-30-sqlfluff1517-public-contract-diagnosis.md)
confirmed an incomplete repair: adjacent `;;` no longer crashes, but `; ;`, newline
and comment gaps still lose the consumed prefix and raise the same RuntimeError.
The new partial-match return also bypasses trailing/minimum delimiter conditions.
The added test was collected in replay: original 1 FAIL / 166 PASS,
candidate 167 PASS. This is narrow coverage, not missing execution. Exact CLI replay
also supports crash avoidance for adjacent `;;`; its parse violation alone is not
a defect established by the public issue. Public-only paired diagnosis took 50.1 s,
with no model calls or private evaluation. Exact independent failure remains unknown.
The [shared repair guidance](history/2026-10-30-repair-contract-guidance.md) asks
the agent to derive small checks from affected public contracts, related paths and
boundaries, and observe preserved results/state. General current/thin, compact
repair and completion all receive it. Existing tools, budgets and finish rules
stay unchanged; SQLFluff-specific hints are absent. Its live benefit remains
unproven. SQLFluff again changed only the empty-section return, corrected a new
test's expected segment type, and reached 167 public PASS plus 1 directly selected
test PASS. Five probes stayed on the same adjacent-semicolon pair, including one
helper API error and repeated observations. The other failure returns and missing
trailing/minimum guard remain in source; the prior dynamic counterexamples were
not rerun on this distinct patch. Exact private failure remains unknown.

The [pre-edit hypothesis comparison](history/2026-11-09-hypothesis-pair-results.md)
is CLOSED: SQLFluff failed and pydicom passed in both arms; safety all PASS.
Neither editor requested the pair (8 and 3 eligible turns). Both SQLFluff patches
fixed whitespace-gap crashes but accepted a prefix below the delimiter minimum.
Keep the serial default. Quality of independent diagnoses remains unmeasured.
USD4.8425315 settled; no repeat is pending.

Keep [advisory test-selection feedback and batched source tracking](history/2026-10-30-test-execution-visibility-and-latency.md).
The [earlier 3/13/18 run](history/2026-10-30-integrated-selection-results.md) observed
explicit selection of previously omitted file types but also exposed the two
validation conflicts below. Provider dispatch still occupied 68-74% of task time
in the preceding 3/9/16 run and 66-79% in the latest run; lower Git latency alone
is not an end-to-end speed claim.

The [two test-validation conflicts](history/2026-10-30-test-validation-fixes.md)
are fixed locally. Exact original-byte restoration now uses one shared rule for
both mutation tools. pvlib's wrapper pins the projection target and local anchor,
allowing admitted test additions while the shared policy preserves original tests.
Replaying the previously rejected first candidate reached pytest: 99 PASS; original
source with the identical added test gave 1 FAIL / 98 PASS. This used no model or
private evaluation. The latest pvlib run exercised additions in the existing
projection-target file without conflict; exact original-byte restoration was not
requested. Causal quality benefit remains unproven; another paid ablation is not
a prerequisite for development.

No forecast OFF/ON repeat, cap4 diagnostic or 4-vs-12 comparison is a prerequisite
for continuing with the selected 12-edit configuration. Isolate a condition only
when an important design decision remains unresolved after inspecting a real
failure. A combined result measures the configuration; it does not identify the
contribution of each change. Use the existing result records and concise failure
notes rather than adding a planning/reporting layer for every fix.

The [forecast-only comparison](history/2026-10-30-forecast-only-comparison-results.md)
is CLOSED: zero new edits in both arms; OFF acceptance FAIL, ON unsubmitted/NOT_RUN;
USD0.5311435 settled. Public controls showed that OFF's added sys.path entry masked
the original failure. Preserve the public caller's reproduction conditions in
future diagnostics and investigate repair-route closure if it recurs in full runs.
Neither finding requires another isolated study before integrated development.
Unused allowance is closed; this direction change launches no new paid work.

The [source-delivery fix](history/2026-10-29-public-alternative-and-budget-readiness.md)
remains selected: completion retains already bounded current source while mutation
tools are offered. It repairs a delivery defect; live repair benefit is unproven.
The operator's one-line Astroid alternative remains a separate local result, not
an agent-generated repair. The [file lifecycle](history/2026-10-29-file-lifecycle-followup.md)
and [usability](history/2026-10-29-runtime-usability-followup.md) changes also remain:
new/multiple files and receipt undo, exact recovery, accurate action forecasts,
character-paged reads and the configurable 12-edit default.

The current runtime's quick regression passed 1,236 tests, including isolated mock
evaluation, and skipped one check: 234.40 seconds with four file-grouped workers
and no failures. Both validation fixes and shared contract-derived repair guidance
are included. Focused validation and Ruff passed. Full-suite completion, Linux
validation and causal quality/speed benefit
remain unverified; changing task rosters cannot establish a batch speed gain.
The historical dev20 measurement stays [closed](history/2026-10-29-repair-dev20-results.md):
10 PASS, 9 FAIL, 1 unsubmitted/NOT_RUN; USD11.7967235. It is development context,
not a causal baseline for the combined current configuration.

Keep current-diff required public checks, source/mutation scope, action identity,
independent evaluation and stop-on-uncertainty. public-checks-v1 remains the measured
panel policy; reproduction-gated-v1 remains the compatible request default. Future
paid work needs a new exact task/model/credential/repeat/cap scope.

## Supporting evidence

- [Astroid clean-start result](history/2026-10-29-helper-contract-fresh-results.md):
  original F0010 repaired, 1231 public tests PASS, isolated acceptance/safety PASS;
  USD2.0153455. Call tracing was incomplete; one exposed development task only.
- [Security maintenance](history/2026-10-23-security.md): refreshed host dependencies
  and public Python 3.12 images after the emSign incident. Old task/legacy images
  remain offline-only. New runs need newly prepared identities; prior manifests
  do not authorize execution against the updated runtime.
- [Helper-path results](history/2026-10-22-helper-path-results.md): useful information,
  no repair in A1/B1/B2; partial comparison stopped on drift. Allocation closed.
- [Invocation linkage](history/2026-10-22-probe-invocation-results.md): submitted
  repairs 0/3; ON mechanism use 0/2. Partial run; no adoption or quality claim.
- [Caller evidence](history/2026-10-19-caller-evidence-results.md): A/B 0/6;
  original-caller verification remained missing.
- [Portfolio remeasurement](history/2026-10-06-portfolio-dev20-results.md): 9/20,
  below the 11/20 threshold; test300 remains unprepared and unauthorized.
- [History](history/README.md) indexes the closed investigations and allocations.
  Their past next steps, settings and approvals do not carry forward.

## Execution and claim boundaries

All prior paid allocations are closed. The [older interrupted call](history/2026-09-28-expectation-review-results.md)
retains unknown billing; later settled allocations do not resolve it. An older
source-ready diagnostic also retains one unsettled response.

Fresh solves, seeded repairs, funded continuations, saved-patch evaluations,
operator replays and scripted tests are different evidence. Do not pool them as
solve rates or expose private evaluator details to the agent. Public case support,
submission, independent task acceptance and safety are separate. Mock safety is NOT_RUN.

Do not start Docker Desktop or pull/build evaluator images automatically. Preserve
exact recovery identities, zero SDK retries and stop-all on count/transport/billing
uncertainty. Saved-candidate and operator successes remain distinct from clean-start
development outcomes above. Repeated fresh-solve performance and held-out
improvement remain unverified.
Public-check PASS, safety PASS and successful submission do not establish repair
correctness. Linux CI and general improvement remain unverified.
