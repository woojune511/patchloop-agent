# Current status

Updated: 2026-11-19. Source owns behavior; historical reports are evidence, not a queue.

## Active decision

Start new agent development from mini-SWE-agent, as requested on 2026-11-19.
Use the pinned upstream DefaultAgent, SWE-bench prompts, linear history and bash
interface. Keep isolation, resource/accounting limits, external logs and independent
evaluation around that loop. Add solving policies only in response to observed
failures; previous PatchLoop policies are not automatically carried over.

The active entry point is `python -m diagnostics.mini_swe --request <request.json>`.
See [execution contract](../.agent/mini-swe.md), [operations](operations.md) and the
[transition record](history/2026-11-19-mini-swe-start.md).

## Working baseline

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- One fresh checked-in dev-train task per invocation; no resume or automatic replay.
- Explicit model, source, upstream checkout, existing image/evaluator inputs and state root.
- Selected model for the first baseline: gpt-5.4-2026-03-05, xhigh, desired output 25,000.
- Default limits: 40 model calls, 100 bash actions, 1,470 solver seconds; no edit cap.
- General bash is allowed only in the isolated public-task container. No host mounts,
  provider credentials, private evaluator inputs, Docker socket or network access.
- Submission is agent-controlled. Independent grading starts after solver cleanup.
- Runs remain official=false and claim-ineligible. Cross-run memory, held-out tuning
  and claim execution remain disabled.

The registered-tool `dev`/`repair` commands remain available for compatibility and
existing examples. Their gates, context policies and recovery contracts apply only
to those commands. They are not the new improvement baseline.

## Evidence and unresolved question

The [October mini measurement](history/2026-10-30-mini-swe-gpt54-dev20.md) accepted
12/20 for USD8.915652. The [October PatchLoop panel](history/2026-10-29-repair-dev20-results.md)
accepted 10/20 for USD11.7967235. Resource/interface conditions differed; these are
historical descriptive results, not measurements of the new entry point or causal
proof that one architecture is better.

The [first small baseline](history/2026-11-19-mini-small.md) and
[generic review comparison](history/2026-11-19-mini-review.md) produced no accepted
repairs and exposed public condition/input-preservation failures. The
[fixed-patch diagnostic](history/2026-11-19-mini-fixed-review.md) then found one
selected duplication defect with the assumption instruction (B), while the existing
instruction (A) missed it. That favorable local review signal did not establish
fresh repair improvement.

The [fresh-solve pair](history/2026-11-19-mini-fresh-review.md) is now complete:
both submitted and received native FAIL for USD1.3422995 total. Both passed 166
public tests; A passed 7/8 known diagnostics and B passed 5/8. B's assertion checked
SQL parsing behavior but missed a minimum-delimiter condition bypass introduced by
its new partial-match return. The shared input-loss failure also exists on the
original base. No fresh-solve advantage was demonstrated; keep `review=none`.

The [new-task comparison](history/2026-11-19-mini-review-transfer.md) is also closed.
Pydicom-1694 passed native grading, 26 existing tests and two frozen public contract
checks in both arms, for USD0.3204075 total. Both made the same central repair;
B added explicit assertions but found no further defect. B used 16 model calls
versus A's 11 in this pair; this is not a general efficiency estimate. There is no
observed correctness advantage for B, and no no-review arm in this comparison.
The other prospectively selected task, pvlib-1606, was not run: its existing image
cannot import the original base due to NumPy 2 incompatibility.

The fixed-patch success remains local; full-solve evidence does not support adopting
the instruction. Retain the minimal baseline. Selecting checks that exercise the
conditions altered by a patch remains unresolved.

The [candidate-selection diagnostic](history/2026-11-19-mini-candidates.md) is closed.
On the same read-only SQLFluff patch, both the one-candidate and three-entry reviews
found an introduced trailing-condition defect with one new case. Exact probes
failed on the candidate and passed on base. B also listed a valid minimum-condition
candidate but selected the same failure property as A. Its three entries covered
two distinct properties, so requested diversity was only partially achieved.
Both printed positive drafts but reached 30 calls before explicit submission.
Total cost: USD0.9888975. No incremental discovery advantage or policy adoption.

The unresolved questions are reliable semantic diversity, useful selection when
one candidate misses, and completion within the review budget. The selected checks
here were both valid, so their selection is not itself a failure. No further paid
run or larger budget is selected. The full-solving baseline remains minimal.

Current validation: 51 focused checks, 1,322 fast checks (one skip), Ruff and isolated
scripted review replay passed. Original-source controls and public action audits
completed. Scripted checks are integration evidence, not autonomous review quality.
The earlier intermittent legacy transaction failure remains unfixed; current fast
checks passed.

## Execution boundaries

All paid allocations, including both fresh-solve USD3 and both fixed-review USD2 scopes,
are closed. Unspent budget does not authorize further calls. Live work needs an exact
task/model/credential/repeat/cap scope.
Count immediately before dispatch, use zero retries and stop on count, transport,
billing or cleanup uncertainty. Never pull/build evaluator images automatically.

Keep historical reports and run artifacts immutable. Private tests/reference patches
stay outside the solver. A submitted patch or passing public check is not acceptance;
a scripted mock is not an autonomous solve. Registered-tool safety is NOT_RUN for
mini; container isolation evidence is reported separately.
