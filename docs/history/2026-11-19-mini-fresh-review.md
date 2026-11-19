# Fresh-solve review comparison

Status: READY / LIVE NOT_RUN, 2026-11-19. The user requested one full-solve comparison on the
same task, then a comparison on new dev-train tasks with the instruction fixed.
This record covers the first pair. No new paid allocation is authorized yet.

## Problem, evidence and question

The [fixed-patch diagnostic](2026-11-19-mini-fixed-review.md) found the selected
input-duplication defect only under the assumption-falsification instruction. Its
agent-authored check failed on the fixed candidate and passed on the original
public source. The existing instruction checked a different state and missed it.
Both used assertions; selecting the state where buffers overlap was the useful
observed difference. This was one selected development patch and one review per arm.

The unresolved issue is whether the same instruction helps an agent while it also
has to diagnose, edit and submit a repair. A read-only review success does not
establish that the agent will choose the same kind of check during a full solve,
repair a discovered problem correctly, or complete within the budget. Context,
competing work and stochastic variation are plausible limits to transfer.

Use the original source of the same task for one bounded pair. The known public
failure mechanism makes its traces interpretable; this is not an unseen-task test.
No extra review phase, finish gate, task-specific hint or later reminder is added.

## Pre-run design

- Task: `tasks/dev-train/current-dev20/16/public.yaml`, SQLFluff-1517, base
  `304a197829f98e7425a46d872ada73176137e5ae`. Start from the audited original public
  source for each arm; neither receives a pre-applied candidate.
- A: `review=branch-contract`, the existing 61-word instruction.
- B: `review=assumption-falsification`, the exact unchanged instruction from the
  previous fixed-patch diagnostic, now appended to the upstream solving prompt.
- The full upstream task workflow and source mutations are enabled in both arms.
  Only the appended instruction changes. It enters once at the beginning and stays
  in linear history; an explicit agent submission is still required for grading.
- No prior patch, trajectory, diagnostic code, operator analysis or native result
  enters either solver. Independent fresh histories, containers and state roots.
- Same pinned mini-SWE-agent v2.4.6 revision
  `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`, source archive, image and evaluator.
- Model: `gpt-5.4-2026-03-05`, xhigh; desired output ceiling 25,000, input bound
  250,000. Credentials: `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
- Proposed allocation: one fresh solve each, serial A then B, USD1.50 per arm and
  USD3 total. No cap transfer, resume, automatic retries or additional attempts.
- Each arm: 40 model calls, 100 bash actions and 1,470 solver seconds. The unchanged
  native evaluator has its separate 330-second allowance after solver cleanup.
- Count immediately before dispatch, zero SDK retries. Stop remaining work on
  count, transport, billing or cleanup uncertainty, input/runtime drift, or incomplete
  evaluation. Known resource exhaustion is an incomplete outcome, not another attempt.
- Native feedback is never returned to a solver. Operator public replay waits until
  both solves finish so analysis load does not change the live resource conditions.

The A comparator here is the existing review instruction, not the default
`review=none` policy. Default solving behavior stays unchanged. Previous allocations
are closed; the proposed USD3 requires fresh exact user authorization.

## Outcomes and public checks

Primary outcome: explicit submission and independent native acceptance, assessed
together with public correctness/regressions. A candidate with a known public
defect is not called a correct repair merely because native grading accepts it.

Freeze these secondary public checks before looking at either new output:

1. Original issue reproduction, `select id from tbl;;`, without RuntimeError.
2. Existing parser/linter suite (`test/core/parser`, `test/core/linter_test.py`,
   excluding the dbt marker), run before installing any operator test.
3. The four previously frozen minimum-delimiter checks from the first small run.
4. The three previously exploratory condition-interaction checks: trailing/minimum
   interaction and terminator cases at two minimum values. They are predeclared for
   this new pair; this does not change their status in the old experiment.
5. The exact two-segment assertion authored by B in the fixed-patch diagnostic.

The known checks are operator-only, applied equally after each solver is destroyed.
Passing them is selected development evidence, not an unseen-test or generalization
claim. Record failures beyond these checks only as new exploratory evidence.

A favorable local signal requires B to submit an accepted patch with no observed
public failures while A does not. Equal acceptance provides no correctness advantage;
both passing could expose cost differences but one pair cannot establish efficiency.
If both fail and B only improves a public diagnostic, report a partial mechanism
change. An incomplete A/B arm limits interpretation and must not be hidden.

Trace whether a useful check was generated, whether it exposed a defect, and whether
the agent revised and reran it. Test count, prompt repetition or successful submission
alone are not improvement evidence. No result automatically adopts the instruction.
After this connection check, preselect two or three new dev-train tasks from their
public scope and freeze the instruction before further comparisons; exact tasks and
another paid scope remain to be prepared and approved. Do not keep tuning the wording
on this task until it succeeds.

## Implementation and preparation

The only solving change is an explicit `assumption-falsification` prompt option.
The string moved to `diagnostics/mini_swe.py`; the fixed-review diagnostic references
the same constant, preserving its wording. Existing preparation, model accounting,
container boundaries, loop and independent evaluation are reused unchanged.

Generated evidence belongs under `C:/pt/mini-fresh-review-20261119`, with hash-chained
`dev-run-v1` journals. `requests/{A,B}.json`, `public-protocol.json`, `proposal.json`
and `preflight.json` contain the prepared pair and frozen checks. The exact runtime
commit, request hashes and approval scope are bound in `execution-scope.json` before
any paid dispatch. The user must approve that scope; preparation is not approval.

- Focused runtime/documentation checks: 60 passed in 3.14 seconds. Ruff passed.
- Fast suite: 1,320 passed, one skipped in 143.24 seconds using four workers. The
  previously failing legacy transaction test passed in this run without a fix;
  this does not establish that the earlier intermittent failure is resolved.
- Both real public-container preflights passed with empty initial diffs and
  confirmed cleanup. Public inputs match the original prior preparation. Only the
  appended instruction differs between complete A/B configurations.
- The assumption instruction was compared byte-for-byte as text with the preceding
  diagnostic's frozen configuration and is unchanged.
- Config A: `sha256:608879aab4816787ee90847b966c1687c0c6d2cc1c8eeac398af5309020ba21b`.
- Config B: `sha256:f2011f52a92b7562d7c11b290816a038f4d4934238465b2323a0b18dadb88f38`.
- Four scripted calls made a comment-only patch on SQLFluff, submitted it and reached
  isolated native grading: scope PASS, native FAIL as expected for an unrepaired
  task, solver/native cleanup CONFIRMED. This is integration evidence only; provider
  calls and API spend were zero.

No paid request has been dispatched for this comparison. No new-task live scope
has been selected or authorized.
