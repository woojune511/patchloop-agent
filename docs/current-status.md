# Current status

Updated: 2026-11-20. Source owns behavior; historical reports are evidence, not a queue.

## Active decision

Keep full-solving `review=none`. The completed
[public-rule test construction comparison](history/2026-11-20-mini-contract-transfer.md)
found no added regression discovery. The subsequent
[input-novelty audit](history/2026-11-20-mini-contract-transfer-compliance.md) found
that B reused the issue SQL: the intended new-input transformation was not realized.
This tests the delivered prompt's observed behavior, not the effectiveness of
successfully constructed new input forms. The USD2 allocation is closed at
USD1.3451255. The user has now authorized one
[revised-B new-input diagnostic](history/2026-11-20-mini-new-input.md) on the same
patch, under a new USD1 cap. The explicit novelty instruction is prepared and
validated. Run B once; assess compliance separately from regression discovery. No policy
adoption or additional attempt is selected.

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

The [visibility pair](history/2026-11-19-mini-patch-visibility.md) found no benefit
from hiding the diff. In the subsequent rule comparison, B connected a public API
error rule to an assertion but labeled the unchanged issue SQL as a new case.
The new-input instruction remained in all 34 B model calls, including the call
after the selection was printed. Input delivery was confirmed; intended input
novelty was not achieved. The prompt prohibited copying existing test input but
did not clearly define novelty relative to the issue reproduction or exclude an
interface-only change. The harness checked artifact integrity, not semantic novelty.
Rule selection and instruction compliance remain unresolved; effectiveness of the
intended new-input procedure and end-to-end repair gain were not established.

Rule-comparison validation: 61 focused/documentation checks, Ruff and 1,345 fast
checks (one skip) passed. Scripted and live runs confirmed original-only design,
same diff disclosure, frozen probes and isolated replay. Both live arms retained
their two selected cases and submitted within limits; billing and cleanup are known.
The follow-up audit made no provider calls or task-probe executions and preserves
the closed original records. Two retained cases do not establish input novelty.
The earlier intermittent legacy transaction failure remains unfixed.

## Execution boundaries

All prior paid allocations, including the rule-comparison USD2 scope, are closed.
The new authorization is B only, once, USD1 on SQLFluff-1517 with the same fixed
patch, GPT-5.4-2026-03-05/xhigh, project `.env`, 40 model calls, 80 bash actions and
900 designer seconds. Bind its prepared protocol/runtime before dispatch. Unspent
budget does not authorize another attempt.
Count immediately before dispatch, use zero retries and stop on count, transport,
billing or cleanup uncertainty. Never pull/build evaluator images automatically.

Keep historical reports and run artifacts immutable. Private tests/reference patches
stay outside the solver. A submitted patch or passing public check is not acceptance;
a scripted mock is not an autonomous solve. Registered-tool safety is NOT_RUN for
mini; container isolation evidence is reported separately.
