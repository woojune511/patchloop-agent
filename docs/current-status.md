# Current status

Updated: 2026-11-30. Source owns behavior. Historical reports record earlier decisions.

## Active decision

Develop from the pinned mini-SWE-agent loop; keep full-solving `review=none`.
Completed diagnostics have not established a fresh-repair advantage for review.
Keep isolation, accounting, external journals and independent evaluation around
the loop. Older PatchLoop solving policies are not automatically carried over.

Main command from the checkout is `uv run --locked patchloop run --request <request.json>`.
For new work, read the [mini contract](../.agent/mini-swe.md) and linked source/tests.
An explicit `check_on_submit` mode checks each candidate on a fresh public base
and returns test failures to the same solving loop. It prompts for source-only
submission and temporary tests in `/tmp`. The default request remains
the pinned mini-SWE comparison path.
Both modes require a verified dependency snapshot for task-declared public callers.
The [registered-tool guide](../.agent/guide.md) applies to retained `dev`/`repair`
commands. New registered-tool turns offer `edit_files` for mutations, and prior
`replace_text` receipts retain their recovery path.
The pre-edit `independent-pair-v1` option has been retired from fresh `dev` runs.
See the [closed experiment](history/2026-11-09-hypothesis-pair-results.md).
Fresh segmented runs use `result-or-size-v1`. The
[size-only comparison](history/2026-11-10-sqlfluff-context-policies.md) remains
available as historical evidence.
Fresh registered `dev` uses `current`. Repair and diagnostics retain the
[thin request format](../.agent/thin-policy-reference.md).

## Working baseline

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Upstream DefaultAgent, SWE-bench prompts, linear history and bash interface.
- One fresh checked-in dev-train task per invocation; no resume or automatic replay.
- Explicit model, source, upstream checkout, existing image/evaluator inputs and state root.
- Selected baseline: gpt-5.4-2026-03-05, xhigh, desired output ceiling 25,000.
- Standard limits: 40 model calls, 100 bash actions, 1,470 solver seconds; no edit cap.
- Solver bash stays in the isolated public container: no host mounts, credentials,
  private evaluator inputs, Docker socket or network access.
- The host streams complete Bash scripts over stdin. The
  [DeepSWE mock A/B](history/2026-11-29-deepswe-mini-windows-transport.md) verified
  long UTF-8 commands, public checks and both submission paths on Windows.
- Explicit submission precedes cleanup and independent grading. Limits do not
  authorize host-side patch capture or grading an unsubmitted working tree.

## Unresolved problems and next-work criterion

The [first live DeepSWE mashumaro A/B](history/2026-11-29-deepswe-mashumaro-response-timeout.md)
stopped at the 180-second response timeout with the last request's billing
unknown. In the [360-second follow-up](history/2026-11-30-deepswe-mashumaro-live-ab.md)
both submitted and passed public checks. A passed 63/66 independent feature
cases and B passed 66/66. B's only `submit()` passed its public check on the
first attempt. This pair observed no failed-check recovery and does not isolate
the effect of checked submission on the feature score.
The [mashumaro patch diagnosis](history/2026-11-30-deepswe-mashumaro-alias-diagnosis.md)
traced all three misses to field renames on aliased children. A public-input
probe discriminated the submitted patches where the registered checks did not.

The [Astroid checked submission pilot](history/2026-11-29-mini-checked-submission-pilot.md)
ended at the model-call limit before B called `submit()`. A submitted and passed
the clean public recheck, with independent native FAIL. The
[larger-allowance B follow-up](history/2026-11-29-mini-checked-submission-b80.md)
submitted after two test-file scope rejections. Its clean public check passed and
native acceptance failed. A [public CLI replay](history/2026-11-29-astroid-submitted-patch-cli-replay.md)
reproduced the reported F0010 on both the base and that submitted patch.
The [B rerun with Pylint available](history/2026-11-29-astroid-b-prepared-pylint.md)
reproduced the CLI failure, fixed it, and passed both checked submission and
independent native evaluation. The exact submitted patch also passed the CLI
replay and the targeted symlink test. A [seeded B recovery](history/2026-11-29-astroid-seeded-submit-recovery.md)
received a real symlink test failure in its first model request and revised the
patch. The resubmission passed public regression, the F0010 CLI replay, and
native evaluation. A public test failure during a fresh solve remains unobserved.
The [Astroid feedback-detail preflight](history/2026-11-30-astroid-feedback-detail-preflight.md)
verified that the two first model inputs differ only in the public failure
details. The proposed live comparison has not run.
The [caller trace](history/2026-11-29-astroid-cli-target-selection.md) located the
missing initializer in Pylint's analysis target list after module-name fallback.
A [literal-dot check](history/2026-11-29-astroid-literal-dot-cli-check.md) resolved
only `.` on the public base and removed F0010 while restoring `file.py` analysis.
That operator-authored patch also [passed public regression, the symlink case,
and independent native evaluation](history/2026-11-29-astroid-literal-dot-acceptance.md).

The feedback follow-up with standard limits reached submission and passed all three
planned public checks in both arms. A separate replay of an existing public boundary
case passed original/A but failed B: its trailing-match helper bypasses the minimum
delimiter requirement. The remaining gap is preserving interacting preconditions on
new success returns; fixing the supplied failure did not establish full correctness.
That comparison has no established repair gain, native acceptance or transfer.

On [SQLFluff #1625](history/2026-11-29-sqlfluff-1625-public-ansi-coverage.md),
the registered rule suite passed the base and a historical patch that removes
an existing ANSI `L031` warning. An existing CLI test outside the registered
selection detected the missing warning. A [fresh A/B with that CLI test](history/2026-11-29-sqlfluff-1625-cli-ab.md)
gave both agents the same two checks. Both ran the CLI test during solving and
submitted patches that preserved the ANSI warning, fixed the reported TSQL
example, and passed both public checks. A [failure audit](history/2026-11-29-sqlfluff-1625-cli-message-audit.md)
traced both independent failures to the same CLI test's updated expected warning
text. An [operator control](history/2026-11-29-sqlfluff-1625-wording-control.md)
changed only the message in B. The independent grader passed, and the original
public CLI test failed on the new wording.

The [pydicom #1413 mini trajectory replay](history/2026-11-30-pydicom-1413-mini-submission.md)
found a numeric-list repair that left the reported byte input class broken.
The public checks passed on both base and submission. The byte-splitting
source was delivered before the edit, and a one-byte public replay exposed
the missed distinction.
Checked submission gives the solver a conditional instruction to check the link
between a different failing input and the reported behavior. Reproduction
remains optional. In the [pydicom prompt pair](history/2026-11-30-pydicom-1413-b-guidance-ab.md),
both fresh solves observed the byte split, submitted on their first attempt, and
passed the public byte replay and native grading. One pair showed no advantage
for the added instruction on this task.
The [setter-only replay](history/2026-11-30-pydicom-1413-guidance-scope.md)
passed the same checks. The guidance run expanded its patch after observing an
OV JSON failure that is separate from the reported OL save path.

In the [DeepSWE Adaptix diagnostic](history/2026-11-30-deepswe-adaptix-baseline.md),
the current B checked alias-only loading and key conflicts locally, then reached
the model-call limit before submitting. An
[operator reconstruction](history/2026-11-30-deepswe-adaptix-reconstruction.md)
matched the recorded diff and passed the public ExtraForbid and conflict
probes. Independent grading passed 43/44 feature and 2,738/2,738 preservation
cases. The live attempt remains unsubmitted.
The [Adaptix overlay diagnosis](history/2026-11-30-deepswe-adaptix-alias-overlay.md)
traced the one miss to concatenating aliases for overlapping fields. The last
solver probe explicitly expected both configurations' aliases to remain valid.
The [request audit](history/2026-11-30-deepswe-adaptix-call-cutoff.md) confirmed
that passing local results reached the model, while no request reported the
call ceiling or remaining calls.

Choose the next correction or diagnostic from current public task/source/action/check
evidence, considering recurrence and correctness or reliability impact. Before a
context change, inspect actual model inputs and subsequent actions; delivery alone
does not establish use. The intermittent registered-tool transaction failure remains
unresolved and separate from the mini baseline.

## Evidence pointers

- [Registered edit compatibility](history/2026-11-27-registered-edit-compatibility.md)
  records the checkpoint and scripted test migration after tool consolidation.
- [November index](history/2026-11/README.md): transition, baseline, review, selection
  and external-research records, including intermediate follow-ups.
- [Feedback pair](history/2026-11-21-mini-feedback.md): local revision/recheck with
  no submissions or independent final grades; no comparative repair-quality result.
- [Standard-limit follow-up](history/2026-11-21-mini-feedback-standard-limits.md):
  both submitted and passed planned checks; B failed a separate existing boundary case.
- [Preservation diagnostic](history/2026-11-20-mini-preservation.md): complete
  instruction delivery with protocol and case-selection failures.
- [High effort selection comparison](history/2026-11-20-mini-selection-pydicom-high-comparison.md):
  no observed table advantage in the fixed pool; not repair-gain evidence.

## Execution boundaries

All paid scopes are closed. The standard-limit pair settled USD1.283741; its billing
and cleanup are known. Unused funds are closed, and no solving policy was adopted.
The separate [SQLFluff selection timeout](history/2026-11-20-mini-selection-ab.md)
still has unknown billing. Unused funds and prior approvals authorize no new attempt.
Live work needs an exact task/model/credential/repeat/cap scope. Count immediately
before dispatch, use zero retries and stop on count, transport, billing or cleanup
uncertainty. Never pull/build evaluator images automatically. See [operations](operations.md).

Runs remain `official=false` and claim-ineligible. Cross-run memory, held-out tuning
and claim execution are disabled. Keep historical reports and run artifacts immutable;
private tests/reference patches stay outside the solver. Public checks, scripted
integration and native acceptance are distinct evidence. Registered-tool safety is
`NOT_RUN` for mini; container isolation evidence is reported separately.
