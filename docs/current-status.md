# Current status

Updated: 2026-11-19. Source owns behavior; historical reports are evidence, not a queue.

## Active decision

Prepare the user-selected [patch-visibility diagnostic](history/2026-11-19-mini-patch-visibility.md).
Both agents design tests on the original source; only A receives the fixed public
candidate diff. Freeze tests before isolated original/candidate replay. This follows
the [icat research](history/2026-11-19-icat-validation-research.md), but does not copy
its multi-agent scaffold. Preparation is authorized; the exact new paid scope is
awaiting approval. No solving-policy change is selected.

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

The [November investigation index](history/2026-11/README.md) preserves the closed
baseline and review results. A favorable fixed-patch diagnostic did not transfer
to a fresh-solve advantage: SQLFluff failed both arms, and pydicom passed both.
The final one-versus-three-candidate diagnostic found a valid defect in both arms,
with no incremental discovery advantage. Both reached the call cap before explicit
submission. Keep `review=none`; none of these comparisons supports policy adoption.

The external research separates matching GPT-5.4/xhigh reports from other-effort
comparisons. Codex scored higher than mini on SWE Atlas v1; icat reported a higher
SWE-bench Pro result, but its mini baseline and costs are incompletely matched.
The icat code separates role histories and normally containers; strict information
filtering and test immutability are not enforced. Additional Sonnet 4.5 results
favor separation, with archived-baseline and configuration/provenance limits.
Our fixed-patch reviews already had fresh histories; original-first test design
and feedback into repair are the remaining structural differences to understand.
Broader LoopsBench results use mixed effort settings. These findings are not local
performance reproductions or an isolated GPT-5.4 causal effect.

The active question is whether candidate-diff exposure changes valid defect discovery
when source state, prompt and limits are held fixed. The known SQLFluff patch is a
small diagnostic, not an unseen sample or a repair-gain experiment. Diff can supply
useful localization as well as bias; neither mechanism is assumed in advance.

Visibility preparation: 49 focused checks, six documentation checks, Ruff and
1,339 fast checks (one skip) passed. Scripted A/B confirmed original-only design,
the intended diff disclosure, frozen capture and isolated original/candidate replay.
This is integration evidence, not autonomous review quality. The earlier intermittent
legacy transaction failure remains unfixed.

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
