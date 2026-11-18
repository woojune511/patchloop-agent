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

The [first two-task baseline](history/2026-11-19-mini-small.md) submitted both
pydicom-1139 and SQLFluff-1517; both received native FAIL, for USD0.867279 total.
Both reproduced the issue and passed selected public tests. A separate public
probe found that the SQLFluff patch bypassed an existing minimum-delimiter condition;
the pydicom failure remains unexplained. These selected failures do not estimate
overall accuracy. No extra planner, memory, context policy or submission gate is selected.

The user requested a [small review comparison](history/2026-11-19-mini-review.md).
An opt-in 61-word instruction asks for one counterexample against an existing
condition in changed code. Default `review=none` preserves the baseline prompt.
The proposed experiment is one fresh SQLFluff-1517 solve per arm, with identical
model and limits. Implementation/preflight exists; paid execution awaits a new
explicit USD3 cap. This is an experiment option, not an adopted default policy.

## Execution boundaries

All paid allocations, including the two-task USD3 scope, are closed. Unspent budget
does not authorize further calls. Live work needs an exact task/model/credential/repeat/cap scope.
Count immediately before dispatch, use zero retries and stop on count, transport,
billing or cleanup uncertainty. Never pull/build evaluator images automatically.

Keep historical reports and run artifacts immutable. Private tests/reference patches
stay outside the solver. A submitted patch or passing public check is not acceptance;
a scripted mock is not an autonomous solve. Registered-tool safety is NOT_RUN for
mini; container isolation evidence is reported separately.
