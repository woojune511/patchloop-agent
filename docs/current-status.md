# Current status

Updated: 2026-11-20. Source owns behavior; historical reports are evidence, not a queue.

## Active decision

Keep full-solving `review=none`. The completed
[revised-B new-input diagnostic](history/2026-11-20-mini-new-input.md) constructed
a meaningfully different SQL input after novelty was explicitly defined. It still
tested the original no-crash/text-preservation behavior: original failed, candidate
passed, and no candidate regression was found. Input novelty was met; checking a
distinct behavioral contract remains unestablished. One B run cannot establish a
causal prompt effect or repair gain. Its USD1 allocation closed at USD0.669307.
The [existing-behavior preservation diagnostic](history/2026-11-20-mini-preservation.md)
is prepared: B once with public-rule/path selection and original-pass qualification;
novelty is not required. Focused 67, quick 1,351 (one skip), Ruff and scripted replay
passed. Its proposed new USD1 scope needs cost confirmation; live execution is NOT_RUN.
No policy adoption or further repetitions are selected.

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
from hiding the diff. The subsequent
[rule comparison](history/2026-11-20-mini-contract-transfer.md) also found no added
discovery; its [audit](history/2026-11-20-mini-contract-transfer-compliance.md)
corrected the classification of B's unchanged issue SQL as a new input.

The revised B added a public multi-statement/comment form and a gap between trailing
semicolons. Its selection and actual code agree, and all 32 calls retained the new
instruction. The oracle reasonably leaves acceptance versus unparsable open, but
still checks no internal error and raw-text preservation. Public strict-trailing
and minimum-delimiter rows were delivered; neither constraint was asserted. The
remaining question is distinct-rule selection and assertion, beyond input variation.
No causal discovery advantage, end-to-end repair gain or generalization is established.

Revised-B validation: 64 focused/documentation checks, Ruff and 1,348 fast checks
(one skip) passed. Scripted smoke and live execution confirmed original-only design,
same diff disclosure, frozen probes and isolated replay. The live run retained two
semantic cases and submitted within limits; billing and cleanup are known. Analysis
added no provider calls or task-probe executions and preserved all closed evidence.
The earlier intermittent legacy transaction failure remains unfixed.

## Execution boundaries

All prior paid allocations, including the revised-B USD1 scope, are closed. Its unused
USD0.330693 does not authorize another attempt. The preservation diagnostic is
prepared with live execution NOT_RUN; its proposed new USD1 cap is not yet approved.
Live work needs an exact task/model/credential/repeat/cap scope.
Count immediately before dispatch, use zero retries and stop on count, transport,
billing or cleanup uncertainty. Never pull/build evaluator images automatically.

Keep historical reports and run artifacts immutable. Private tests/reference patches
stay outside the solver. A submitted patch or passing public check is not acceptance;
a scripted mock is not an autonomous solve. Registered-tool safety is NOT_RUN for
mini; container isolation evidence is reported separately.
