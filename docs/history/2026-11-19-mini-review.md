# Small comparison of a branch-contract review instruction

Date: 2026-11-19 KST. Open investigation; implementation/preflight complete,
paid execution NOT_RUN. All proposed runs are official=false and claim-ineligible.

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
- Proposed cap: USD1.50 per arm, USD3 total, with no transfer or additional attempts.
  Each arm retains 40 model calls, 100 bash actions and 1,470 solver seconds;
  evaluator allowance is 330 seconds. This proposed cap still needs user confirmation.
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

## Local evidence and execution status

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
- Paid A/B execution and effectiveness evidence: NOT_RUN. Earlier allocations are
  closed and their unused budget does not authorize this new comparison.

External evidence root: `C:/pt/mini-branch-20261119/`. `proposal.json` freezes the
question, criteria, prompt and request hashes; `requests/{A,B}.json` bind exact
proposed inputs; `preflight.json` and `preflight-{A,B}/` retain boundary/config
evidence; `mock-smoke/` retains the integration run. `runs/run_dev_minibranch.jsonl`
and individual run journals use hash-chained `dev-run-v1`. No evaluator image was
pulled/built. Live authorization and the committed runtime identity must be bound
before dispatch; no outcomes may be inferred from preparation.
