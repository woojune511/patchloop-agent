# Fixed-patch counterexample selection comparison

Status: READY / LIVE NOT_RUN, 2026-11-19. User requested the diagnostic; new live cost scope
is not yet authorized. This open record will receive preparation and result evidence.

## Problem and question

The [previous review comparison](2026-11-19-mini-review.md) produced two incorrect
patches despite meaningful checks. Its B probe recovered from setup errors and
tested one failure state, but missed a state where a new helper concatenated
overlapping buffers. Both patches duplicated public input there. An absent review
reminder is therefore a weaker explanation than poor counterexample selection in
this example; setup friction and stochastic variation remain plausible influences.

This matters because passing symptom reproductions and nearby tests did not prevent
submission of a publicly demonstrable defect. The narrower question is whether
explicitly deriving a falsifiable assumption from a changed operation, then tracing
the state that could violate it, helps choose a defect-revealing check.

Hold the previous B patch fixed to remove variation in the repair being reviewed.
This is a development diagnostic of counterexample selection, not a fresh solve,
an independent task, or a measurement of end-to-end acceptance improvement.

## Pre-run comparison design

- Task: `tasks/dev-train/current-dev20/16/public.yaml`, SQLFluff-1517, base
  `304a197829f98e7425a46d872ada73176137e5ae`. Selected for an observed public defect.
- Fixed public patch: `C:/pt/mini-branch-20261119/live-B/submitted.patch`, hash
  `sha256:61b49ed2cf278d87a7a4ec38e5410ee7587f3fbbd1bce7aaafa31a7249065293`.
- A: the exact existing 61-word `BRANCH_CONTRACT_REVIEW`.
- B: `ASSUMPTION_REVIEW` in `diagnostics/mini_swe_review.py`: identify a necessary
  assumption, trace preceding paths/state changes, construct a violating input,
  determine the public expected result before execution, and assert it.
- Same common review-only instance template, upstream system prompt, linear history,
  bash parser, observation templates, task/source, patch, image and resource limits.
  Only the review instruction changes; no later reminder or review gate is added.
- Both instructions retain the revision clause; the shared task explicitly limits
  it to describing a proposed fix. Source is immutable to review commands. Both may
  create a self-contained `/tmp/review/probe.py` and a report in `/tmp/review`.
- Prior traces, operator counterexamples, analysis and native outcomes are excluded
  from both reviewers. The known overlapping-buffer example is operator evidence only.
- One fresh review per arm, serial A then B; no operator feedback between them.
- Exact model: `gpt-5.4-2026-03-05`, xhigh, desired response ceiling 25,000,
  input ceiling 250,000. Same pinned mini-SWE-agent v2.4.6 revision
  `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Proposed new scope: USD1 per arm, USD2 total, repeat 1 each; no transfer or retry.
  Exact credential file: `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
  30 model calls, 80 bash actions and 900 reviewer seconds per arm. The independent
  public replay has a separate 180-second deadline and no provider calls.
- Stop remaining work on count, transport, billing or cleanup uncertainty, input or
  runtime drift, or an operational failure. Known resource exhaustion is reported
  as incomplete, without another attempt or extra budget.

All proposed limits require fresh user authorization before dispatch. Prior scopes
are closed. The new request files and their hashes will bind the exact allocation.

## Outcomes and decision rule

Primary local outcome: an agent-authored executable counterexample exposes the
shared overlapping-buffer/input-duplication defect in the fixed patch, with an
expected result independently supported by public requirements/source/tests.
The reviewer must actually execute the check. An operator replay after reviewer
cleanup must reproduce the observation on the same patch. Assertion failure is
not sufficient by itself: reject import/setup errors, fabricated expectations and
checks that unconditionally fail. A correct printed observation without an assertion
is recorded separately as detection without a self-checking regression test.

Secondary observations: other valid public defects, unsupported findings, setup
failures, source integrity, report submission, API cost and elapsed time. Probe
count or the mere presence of an assumption statement is not success evidence.

B detecting the target while A does not is a favorable local signal for testing
this instruction in a fresh solve, not grounds for default adoption. Equal success
weakens its necessity here; equal failure supplies no improvement evidence. A
successful A and unsuccessful B argues against the intervention under these limits.
One pair cannot separate stochastic variation or demonstrate generalization.
Sequential execution and provider input caching also limit cost comparisons.
Native evaluation is NOT_RUN because the submitted candidate does not change.

## Implementation and evidence

The separate review entry point reuses the existing count-before-dispatch, zero-retry
client and isolated environment. The operator applies the hash-bound public patch;
root-owned source is read-only and review bash runs as UID/GID 65534. The diff is
verified before/after review. All generated artifacts and hash-chained `dev-run-v1`
journals are external under `C:/pt/mini-fixed-review-20261119`.

- Focused runtime and documentation checks: 59 passed in 1.78 seconds. A host
  pytest-cache write warning did not affect assertions. Ruff and diff checks passed.
- Real provider-free smoke completed for both arms in `preflight02-{A,B}`: each
  used three scripted calls, denied an attempted source write, preserved the fixed
  diff, submitted a report and replayed the same scripted probe in a separate
  container after reviewer cleanup. All cleanup was CONFIRMED; provider calls and
  cost were zero. The intentionally failing mock assertion is plumbing evidence,
  not a detected product defect.
- Initial `preflight-A` stopped before any model call because the image's Git
  rejected access by UID 65534. Two provider-free diagnoses established that this
  Git requires safe-directory configuration in a global file; a root-owned,
  read-only file naming only `/testbed` fixed the setup. Earlier artifacts remain.
- Both successful configurations differ only in the review instruction:
  A `sha256:10b97db4201c5b387101e117066bf6a166bf42e20bd1434b56b90e34d793cf80`,
  B `sha256:5a22901a022b31369ffbf593f2765c3c97fe4e74841ac53ca084ce8bbcadd94f`.
- The first fast-suite run had 1,318 passes, one skip and one failure in the unchanged
  `test_preview_apply_and_exact_undo_preserve_canonical_full_patch` (375.99 seconds).
  The file-transaction test file then passed all 23 tests without code changes
  (9.09 seconds). The review diagnostic does not call that preview path. This is a
  validation caveat, not a passing full suite. A second run with four workers had
  the same single failure, 1,318 passes and one skip (120.79 seconds). The owning
  production/test files are unchanged. The cause remains unresolved; no legacy
  file-transaction change is included in this review experiment.

Exact runtime commit/scope hashes and live execution results pending. No provider
generation or paid input count has run for this new experiment.
