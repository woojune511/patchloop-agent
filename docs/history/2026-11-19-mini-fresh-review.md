# Fresh-solve review comparison

Status: CLOSED, 2026-11-19. The user authorized one full-solve pair on the same
task for USD3 total. Both arms submitted and received native FAIL. B's patch
introduced two additional failures in the frozen public diagnostics.
The allocation is closed after USD1.3422995; no further calls are authorized.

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
- Approved allocation: one fresh solve each, serial A then B, USD1.50 per arm and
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
are closed. The user separately approved this exact USD3 pair before dispatch.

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

## Live execution and results

Runtime commit: `2343843237067577b89bdda8de48537bdab565ed`.
Scope: `sha256:61e0a529b422c2b314f7e434c765e6dee502a4c7fb87f01fd82c2252bcfe4b7b`.
The exact request hashes, configuration identities and public protocol are bound
in `execution-scope.json`; `authorization.json` records the user's approval.
The runtime stayed frozen through both solves. No extra attempt was made.

| Outcome | A: existing review | B: assumption falsification |
| --- | --- | --- |
| Explicit submission / patch scope | Yes / PASS | Yes / PASS |
| Independent native outcome | FAIL | FAIL |
| Original SQL: no RuntimeError | PASS | PASS |
| Existing public tests | 166 passed, 1 deselected | 166 passed, 1 deselected |
| Four minimum-delimiter diagnostics | 4 passed | 3 passed, 1 failed |
| Three condition-interaction diagnostics | 2 passed, 1 failed | 1 passed, 2 failed |
| Exact prior two-segment probe | PASS | PASS |
| Total known public diagnostics | 7/8 passed | 5/8 passed |
| Model calls / bash actions | 26 / 43 | 29 / 44 |
| API cost, USD | 0.686829 | 0.6554705 |
| Invocation elapsed seconds | 330.14 | 308.61 |

Both solver and native cleanup were CONFIRMED, accounting was known, and neither
arm stopped for resource exhaustion or uncertainty. Total cost was USD1.3422995,
55 model calls and 87 bash actions. The unused USD1.6577005 is closed, not available
for another experiment. Time and cost differences are descriptive observations.

Submitted patch hashes:

- A: `sha256:701a7449671b4cad4a4d0ed928a73d641fcd46cb15290eb1d4837def5a7818b0`.
- B: `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.

## Public mechanism and observable review behavior

A adds a helper that returns the accumulated prefix and remaining buffer together
as unmatched input on selected failure paths. It leaves the minimum-delimiter
failure exits unchanged. Its first version returned a partial match; an existing
public trailing-delimiter test failed at bash action 33. A revised the helper at
action 35 and reran the focused and larger public suites successfully. This is an
observable check, revision and recheck sequence under the existing instruction.

B adds early partial-match returns for empty content before a delimiter. It fixes
the reported crash, but returns before enforcing the minimum-delimiter condition.
For `bar..bar` with minimum 3, it matches `bar.` when the grammar should not match;
the two frozen cases exercise this with trailing delimiters allowed and disallowed.
These failures are introduced by B. Both patches also leave a pre-existing failure
where `bar.bar END` with minimum 2 returns only `bar END`, losing part of the input.

A post-run original-source control, using the same eight public diagnostics, passed
7/8 and reproduced that shared input-loss failure. It distinguishes the retained
defect from B's two new minimum-condition regressions. This control is labeled
post-run; it does not change the frozen outcomes or claim a new independent sample.

B did inspect existing minimum/trailing tests and tried a direct `bar..bar` probe.
After two helper/import mistakes, action 29 ran it without `min_delimiters` and
printed the dropped prefix on the original source. After the patch, action 39
asserted that `select 1; -- gap\n;` retained a parsed statement terminator and
reported the extra chunk as unparsable. That assertion passed, but did not exercise
the minimum condition bypassed by the new success path. No subsequent source edit
or check covered the two failing minimum cases before submission.

The exact assigned instruction was present in every model dispatch in both arms.
These observations come from public commands, outputs and diffs, not private
reasoning. They support a concrete coverage gap in B's chosen check. They do not
establish that the wording caused that gap or that B never considered other cases.
Passing the prior two-segment duplication probe is also limited: these new patches
do not apply the old defective helper on that branch.

## Decision, limits and next question

The favorable fixed-patch review signal did not transfer to this one fresh-solve
pair. Neither instruction produced an accepted repair, and B had more observed
public defects. The adoption criterion was not met. Keep `review=none` as the
solving baseline; neither experimental review option is adopted.

One pair on a repeatedly inspected development task cannot estimate relative
accuracy, establish a cost advantage, or reject the instruction universally.
The native FAIL reasons remain unknown: only aggregate outcomes were inspected.
The public mechanism is independently reproducible without private tests.

The user also requested a frozen-instruction comparison on new dev-train tasks.
Tasks 4 (pvlib-1606) and 9 (pydicom-1694) were preselected from public scope in two
other repositories before these outputs were available; no prior native outcomes
were used for selection. Preparing that comparison answers whether this pattern
persists outside SQLFluff without further wording changes. Its API scope remains
separate and requires a new explicit allocation; unused funds do not carry forward.

Evidence: `comparison-summary.json`, `analysis.json`, `audit-{A,B}.json`,
`public-actions-{A,B}.json`, `public-{A,B}/` and `original-control/` under the
external evidence root. The final audit validates only `run_dev_*.jsonl` journals;
an initial broad file enumeration rejected a differently named native journal
before reading it. The corrected public audit completed without changing any run.
All runs remain official=false and claim-ineligible; registered-tool safety is
NOT_RUN. No private test bodies or reference patch were inspected.
