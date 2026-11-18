# Small comparison of a branch-contract review instruction

Date: 2026-11-19 KST. Closed investigation; both authorized live arms completed.
Neither was accepted. USD1.546364 spent from the USD3 cap; no default-policy adoption.
All runs are official=false and claim-ineligible.

## Problem and hypothesis

The [two-task baseline](2026-11-19-mini-small.md) reproduced, tested and submitted
both tasks, but neither patch was accepted. A public operator probe showed that
the SQLFluff-1517 patch preserved input while bypassing an existing grammar condition.
The user requested a small experiment to test the proposed intervention.

Hypothesis: a brief review tied to changed code can make the agent test an existing
condition that its patch might bypass, improving correctness beyond reproducing
the reported symptom and rerunning the current suite. This matters because an
apparently successful repair can introduce another acceptance-path defect.

Plausible alternatives are stochastic solve variation, a task-specific repair
difficulty unaffected by generic guidance, and extra review work that adds cost
without changing correctness. More review/probe activity alone does not support
the hypothesis. A correct baseline repair, equally rejected repairs, or a more
expensive incomplete intervention would weaken the case for adoption.

## Smallest implementation

`MiniRequest.review` defaults to `none`, preserving the upstream prompt. The
explicit experimental value `branch-contract` appends this fixed 61-word instruction
to the instance template:

> Before submitting, review the changed code against nearby public source and existing tests.
> Identify an existing condition or invariant your patch could bypass, and run one small
> counterexample that distinguishes a correct fix from merely removing the reported symptom.
> If the check reveals a defect, revise the patch and rerun the affected checks.
> Keep the review focused on the actual changes.

No task names, past patches, diagnostic examples or evaluation findings appear in
this instruction. DefaultAgent, linear history, tools, submission and resource gates
are unchanged. This is an instruction ablation, not an additional review agent or
forced checkpoint. The explicit request and full config are already hash-bound.

## Pre-run comparison design

- Task: checked-in `tasks/dev-train/current-dev20/16/public.yaml`, SQLFluff-1517.
  Selected for the demonstrated public contract regression, not as a held-out task.
- Arm A: `review=none`; arm B: `review=branch-contract`.
- One fresh solve per arm, serial A then B. The old run is context, not the control.
- Same mini-SWE-agent v2.4.6 revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`,
  task/source archive, local image, native evaluator identity and public task text.
- Same model `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input ceiling 250,000.
- Credentials: `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
- Authorized cap: USD1.50 per arm, USD3 total, with no transfer or additional attempts.
  Each arm retains 40 model calls, 100 bash actions and 1,470 solver seconds;
  evaluator allowance is 330 seconds. The user confirmed this exact cap before dispatch.
- Count before dispatch, zero SDK retries. Stop remaining work on count/transport/
  billing uncertainty, unconfirmed cleanup, runtime/input drift or evaluator failure.
- No prior traces, patches, concrete probes or evaluator results enter either solver.
  The model receives only the original public task and its selected instruction.

Primary outcome is independent native acceptance of an explicit submission.
Secondary outcomes are public regressions, the already frozen public minimum-
delimiter probe, submission, cost, elapsed time and observed public review behavior.
Replay the same diagnostic after each submitted patch; never feed it back into a run.
The existing probe hash is
`sha256:34b3bc9b080fc11065474c51d67652887c64028574cbd0cfaadfa8e6426dd4cd`.

A favorable local signal requires B accepted while A is not, B passing the frozen
diagnostic, and no new observed public regression. If the probe improves but native
acceptance does not, report a partial diagnostic change, not a successful repair.
Equal acceptance outcomes do not demonstrate improvement. Even a favorable single
pair cannot establish causality across stochastic runs or generalization beyond
this selected development task; no automatic default-policy adoption follows.

## Implementation and preflight validation

- Focused mini tests: 60 passed in 1.70 seconds. Ruff passed.
- Both real public-container preflights passed, with cleanup CONFIRMED and no
  provider calls. Full config comparison found exactly one difference: the appended
  instance instruction. Public input, source, image, evaluator and runtime hashes match.
- Arm A config hash equals the prior baseline:
  `sha256:426e6ab47456c77de822a2151e4056439f9bb0f5a07cae75ce2921646e290d09`.
- Arm B config hash:
  `sha256:608879aab4816787ee90847b966c1687c0c6d2cc1c8eeac398af5309020ba21b`.
- A real scripted mock using the review prompt reached isolated grading in 21.82
  seconds: 4 scripted calls, 0 provider calls, USD0, scope PASS/native FAIL as expected
  for a comment-only patch that leaves the bug unchanged. Both cleanups CONFIRMED.
  This tests integration, not model uptake or task quality.
- Fast suite: 1,313 passed, one skipped in 379.92 seconds, including documentation
  layout/link checks and mock coverage. New investigation index links also resolve.
  `git diff --check` passed. Full/platform suites were not rerun for this prompt option.
- Runtime frozen at `1a9eaadb42c4d81782043af1420b8634b8d8bec3` before paid execution.
  All runtime, adapter, input and config hashes matched the prepared comparison.

External evidence root: `C:/pt/mini-branch-20261119/`. `proposal.json` freezes the
question, criteria, prompt and request hashes; `requests/{A,B}.json` bind exact
proposed inputs; `preflight.json` and `preflight-{A,B}/` retain boundary/config
evidence; `mock-smoke/` retains the integration run. `runs/run_dev_minibranch.jsonl`
and individual run journals use hash-chained `dev-run-v1`. No evaluator image was
pulled/built. `execution-scope.json` and `authorization.json` bound the exact
committed runtime, requests and user approval before dispatch.

## Live results

| Arm | Submitted | Native | Model calls | Bash actions | USD | Elapsed seconds |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| A: upstream prompt | Yes | FAIL | 39 | 52 | 0.8721635 | 462.99 |
| B: branch-contract instruction | Yes | FAIL | 35 | 54 | 0.6742005 | 376.13 |

Both scope checks passed and both independent evaluations were complete, with no
missing required cases. Registered-tool safety was NOT_RUN; separate container
isolation checks passed. All solver, evaluator and operator-probe cleanups were
CONFIRMED. All 74 model dispatches have matching counts, responses and settled
usage; all 106 bash actions have matching identities and verified output hashes.
The first actual provider request contained the added instruction only in B.

B used four fewer model calls, USD0.197963 less and 86.86 fewer elapsed seconds,
but two more bash actions. These are descriptive differences in one stochastic
pair, not a demonstrated efficiency effect. Neither arm reached a resource stop.
Elapsed times include solve/cleanup/evaluation and exclude preparation/operator
replays. The final ledger is USD1.546364 spent, USD1.453636 unspent; this allocation
is closed with zero remaining authorized attempts.

## Fixed public checks and observed behavior

After each solver was destroyed, the same public source archive and exact submitted
patch were loaded into a fresh isolated container. The original reproduction no
longer raised the dropped-elements RuntimeError in either arm. A reported a parse
violation on the extra semicolon; B reported the whole query as unparsable. The
public issue leaves handling of the extra semicolon open, so no-crash alone is not
an acceptance oracle.

| Predeclared secondary check | A | B |
| --- | --- | --- |
| Existing parser/linter suite | 166 passed, 1 deselected | 166 passed, 1 deselected |
| Frozen minimum-delimiter diagnostic | 4 passed | 4 passed |

The probe was installed only after the existing suite ran, keeping the two counts
separate. Neither check was fed back to a solver. A's operator replay completed
before B started; remaining operator execution waited until B finished.

A first edited at `bash_41`, following model response 31. It tested five direct
grammar examples at `bash_44`, including trailing-delimiter and minimum conditions,
then passed the public suite at `bash_47`. Thus relevant checking already happened
without the added instruction.

B first edited at `bash_26`, following response 16, then extended the helper to
additional failure exits at `bash_35` and `bash_37`. It passed 14 existing Delimited
cases at `bash_39`. Its direct trailing-delimiter probe failed on two imports
(`bash_40`, `bash_41`) and a missing dialect (`bash_48`), then ran successfully at
`bash_49`: `bar .   ` remained wholly unmatched with trailing delimiters forbidden.
It also inspected a double-comma query and passed the full public suite at `bash_51`.
The invalid attempts are not verification evidence; the recovered probe is.

B's actions are consistent with performing the requested review, but this behavior
is not unique to B and did not yield a correct repair. The recovered probe exercised
one failure state; it did not cover the overlapping-buffer state found below.

## Exploratory public counterexamples, separate from the fixed metric

After inspecting A's patch and its passing fixed diagnostic, but before inspecting
B's patch or action/output trace, a separate protocol was recorded. A's helper
prepended accumulated matches to an unmatched tail, and a new early-success branch
handled trailing delimiters. These public code changes motivated two condition
interactions and one control. The same three assertions were then run on both
submitted patches, after both paid solves had ended.

| Public condition | Expected | A | B |
| --- | --- | --- | --- |
| `bar..bar`, minimum 3, trailing allowed | No match | FAIL: accepts `bar.` | PASS |
| `bar.bar END`, terminator END, minimum 1 | Match with input preserved | PASS | PASS |
| `bar.bar END`, terminator END, minimum 2 | No match with input preserved | FAIL | FAIL |

Both patches return `bar.bar bar END` in the last case, duplicating part of the
input. The shared mechanism is visible in public source: the terminator branch
has already appended the current `pre_content` to `matched_segments` before
checking the minimum. Both new failure helpers then concatenate that accumulated
buffer with `mutated_segments`, which still contains the same current content.
Treating every failure exit as if the two buffers were disjoint repairs dropping
in some paths but introduces duplication in this path.

A additionally bypasses the minimum when `allow_trailing=True`; the original
four-case diagnostic used `allow_trailing=False`, so it could not expose that
interaction. This exploratory selection followed A's result and is not a new
confirmatory score or proof that B is better. These are concrete public defects,
not a claim that the same examples caused the private evaluator's rejection.
No private test bodies, reference patches or raw evaluator logs were inspected.

## Decision and remaining question

The pre-run favorable-outcome criterion was not met: both native results are FAIL
and both fixed diagnostics pass. Keep `review=none` as the baseline. Retain the
explicit experimental option for reproducibility; do not make the 61-word reminder
a default policy or add a submission gate on the strength of this run.

The evidence weakens the explanation that an absent reminder to review/test was
the main bottleneck here. Both arms performed meaningful checks, and B recovered
from its probe setup errors. The important remaining gap is selecting a check
that exercises the changed helper at a state where buffer contents overlap, rather
than only a nearby option or a disjoint-buffer path. This identifies a narrower
public failure mechanism; it does not establish a general intervention for it.

Single-run variability and task-specific difficulty remain plausible explanations
for the cost/path differences. A further comparison needs a new evidence-based
question and explicit budget; unused allocation is not a reason to repeat this
test. No full benchmark, additional paid attempt, held-out tuning or quality claim
was performed.

Final evidence in the same external root: `audit-{A,B}.json`,
`public-actions-{A,B}.json`, `public-protocol.json`, `public-{A,B}/`,
`exploratory-protocol.json`, `exploratory-{A,B}/`, and `comparison-summary.json`.
The batch journal closes the allocation and binds both analysis protocols and
all result artifacts. Public replay/probe logs retain command identities and
hashes; both analyses made zero provider calls.

Evidence-only closeout validation: six documentation layout/link checks passed in
0.12 seconds and `git diff --check` passed. Runtime code stayed frozen throughout
both live arms and their analysis; the earlier focused/fast/Ruff/mock results apply.
