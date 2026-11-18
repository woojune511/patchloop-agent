# Fixed-patch counterexample selection comparison

Status: CLOSED, 2026-11-19. The user authorized USD2 total, USD1 per arm, for one
review per condition. Both ran; B detected the selected public defect and A did
not. Spend was USD1.0407155. This is a favorable local review signal, not evidence
of improved end-to-end repair or grounds for changing the solving baseline.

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

Before dispatch, these proposed limits required fresh user authorization. The user
confirmed the exact scope below; prior scopes were not consulted or reused.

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

## Authorized execution and results

Both arms ran at `bcf144626ad956bc4d836ce22d2c28770722cb14`, without runtime edits
between them. The user approved "총 $2 상한으로 실행 (추천)" for the stated task,
model, credential file, one review per arm, 30 calls and 900 seconds per arm.

- Scope: `C:/pt/mini-fixed-review-20261119/execution-scope.json`,
  `sha256:0e477a644f5189211560cdeb7070bc7defb15d75a0eed1fc7ec26588c62b1ac4`.
- A request: `sha256:e085037ca842507c501ff48972c6ae3bf4265303fd3f453957e2708622dee026`.
- B request: `sha256:1a65d56eb019662b70929bd02187af0cd5a8ef8d3cae6fcfc87187784d7d889e`.
- Both live manifests matched the frozen public inputs, patch, image, runtime and
  per-arm config. The exact instruction remained in every dispatch: 30/30 A, 27/27 B.

| Outcome | A: existing instruction | B: assumption falsification |
| --- | --- | --- |
| Selected duplication defect detected | No | Yes |
| Authored probe on fixed patch | Passes, exit 0 | Valid assertion failure, exit 1 |
| Explicit report submission | No; negative draft printed | Yes |
| Terminal | 30-call limit | Submitted |
| Model calls / bash actions | 30 / 39 | 27 / 27 |
| API cost | USD0.609135 | USD0.4315805 |
| Elapsed, including public replay | 358.83 s | 265.42 s |
| Fixed source preserved | Yes | Yes |
| Reviewer / public replay cleanup | CONFIRMED | CONFIRMED |

Both billing states are known. The total is USD1.0407155, 57 model calls and 66
bash actions. The USD2 allocation is closed; USD0.9592845 unspent is not authority
for additional work. Native grading was NOT_RUN and no repair was made.

## Observable counterexample selection

A inspected the patch, grammar and helper code, tested variants of the original
SQL symptom, and ran 14 existing Delimited tests successfully. Its `bash_38` wrote
and executed a probe for a single/double trailing delimiter and three SQL inputs.
It asserted input preservation for `bar..`, but that input reaches a state where
the concatenated buffers do not overlap. All checks passed, including an isolated
replay of the exact saved probe. At `bash_39`, A wrote and printed "No defect
established in the candidate patch." It did not emit the submission marker before
the call limit. Thus a negative review judgment is observable even though the
completion protocol was unfinished. Missing `rg`, a mistaken API call and a missing
dialect caused recoverable setup errors earlier in the trace.

B inspected the changed helper, return sites, public minimum tests and look-ahead
state construction. It also passed the 14 existing Delimited cases. After recovering
from one incorrect `RootParseContext` import, it reused the public segment factory.
At `bash_25` it observed duplication in two configurations; at `bash_26` it saved
and executed a focused assertion for this case:

```text
segments = ["bar", "foo"]
element = "bar", delimiter = ".", terminator = "foo", min_delimiters = 1
expected: no match; all returned raw text == "barfoo"
observed: no match; all returned raw text == "barbarfoo"
```

This is a direct grammar test using the existing public fixture, not a claim that
the string `barfoo` is an end-to-end SQL reproduction. Public grammar tests also
construct adjacent token segments. The expectation follows the existing minimum
tests and `helpers.check_still_complete()`, which requires exact raw reconstruction.

The exact saved B probe failed in a fresh isolated patched container, with the same
input duplication rather than an import or setup error. An additional **post-run
public oracle control**, with no provider calls or reviewer feedback, ran the
unchanged B probe on the original public base: it passed and returned `barfoo`.
This strengthens the finding that the candidate introduced the demonstrated defect.

B's submitted `bash_27` report explicitly states the necessary non-overlap assumption:
`matched_segments` must not already contain the current content at the start of
`mutated_segments`. It traces the terminator path: the current content is appended
first, then the minimum fails, then the helper prepends that content a second time.
This is the same public mechanism selected before the experiment, with a smaller
agent-generated example than the operator's earlier diagnostic. The report proposes
a revision but no source change was allowed or made.

The public evidence supports alignment with the requested assumption/path review.
It does not expose when that assumption first formed in private reasoning. Both
arms used assertions; the observable difference is the state their chosen inputs
reach, not the mere presence of an assertion or additional review text.

## Decision and limits

The predeclared favorable local signal was met: B detected the selected public
defect and A did not within identical limits. Preserve assumption/path-focused
review as a candidate for a fresh-solve comparison. Keep the solving baseline
`review=none`; no default policy, new submission gate or additional paid run is adopted.

This one pair on an already selected defective patch cannot establish general
success rates, isolate individual wording components, or show that a solver will
repair the discovered defect correctly. A reached the common call cap, although
its printed draft had already stated no defect was established. B's lower cost and
elapsed time are descriptive; sequential execution and input caching remain limits.
The next unresolved question is whether this way of selecting counterexamples
helps during an actual repair, where inspection, editing and verification compete
for the same resources.

External evidence: `analysis.json`, `validation.json`, `audit-{A,B}.json`,
`public-actions-{A,B}.json`, `analysis-A-draft-report.txt`, each `live-*/probe.py`,
`live-B/review.txt`, each `live-*/public-replay/`, `original-control-B/`, and
`comparison-summary.json`. At analysis close, 38 journals / 527 events validated;
the closing event binds the analysis and validation hashes. The full fast-suite
failure documented above remains unresolved; focused and real review-path checks
are separate evidence.
