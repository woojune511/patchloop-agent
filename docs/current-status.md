# Current status

Updated: 2026-11-20. Source owns behavior; historical reports are evidence, not a queue.

## Active decision

Keep full-solving `review=none`. The completed
[existing-behavior preservation diagnostic](history/2026-11-20-mini-preservation.md)
selected a valid public assertion that passed original, but did not establish that
the chosen case reaches the candidate's changed branch. Both final cases also passed
candidate; no regression was found. Before recording its selection, B executed eight
extra generated combinations, violating the case budget and timing protocol. The
procedure was only partly realized, with no causal gain or policy-adoption evidence.
The [operator replay](history/2026-11-20-mini-preservation-replay.md) turned one
explored input into a preservation assertion. It passed on original and failed on
the fixed patch, confirming a regression missed by the submitted probe. The replay
used zero model calls. The live allocation closed at USD0.765551.
The [fixed pool follow-up](history/2026-11-20-mini-selection-b-followup.md) completed
B after the original timeout. A's Snowflake case passed both replays and missed
the edited returns. B chose the previously explored `bar ; ;` input and reached
the changed return, with a match length of zero on original and two on candidate.
This supports the selection instruction for this pool and patch. Repeatability
and repair gains remain unestablished.
In the [pydicom transfer pair](history/2026-11-20-mini-selection-pydicom.md),
both instructions chose the same public conversion exception check. It passed
on both sources and missed the changed retrieval exception route, even though
the fixed pool contained an original-passing case that exercised it.
The [comparison table follow-up](history/2026-11-20-mini-selection-pydicom-table.md)
then found valid selections under both the exact prior branch-first request and
the table requirement. The table recorded the alternative paths and exclusions.
This pair showed no selection advantage, and the same baseline request varied
between attempts.
Two [fresh matched repeats](history/2026-11-20-mini-selection-pydicom-table-repeat.md)
qualified both A selections and neither B selection. B identified C08 in both
replies but encountered a prompt/validator type mismatch and an output limit.
The table did not improve completed selection in this sample.
The [compact B follow-up](history/2026-11-20-mini-selection-pydicom-table-compact.md)
required a string and a one-line row for each candidate. One of two attempts
completed with a qualifying C08 check. The other spent its full 12,000-token
allowance on reasoning before returning any text.
The [high effort follow-up](history/2026-11-20-mini-selection-pydicom-table-high.md)
changed only the effort setting. Both attempts produced a qualifying C08
selection at the same ceiling and used fewer reasoning tokens than the compact
xhigh pair. One response used multiline rows. This is local completion evidence.
The [high effort comparison](history/2026-11-20-mini-selection-pydicom-high-comparison.md)
also qualified both branch-first A selections. Compact B added candidate
comparison records and used more output tokens. There was no observed selection
advantage in this fixed pool at high effort.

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

The [new-input B](history/2026-11-20-mini-new-input.md) created a meaningful variation
but retained the original no-crash/text-preservation predicate. Its successor replaced
novelty with public-assertion selection, changed-path linkage and original-pass
qualification. B then reused the Snowflake `SHOW GRANTS ON ACCOUNT;` public test,
whose assertions passed on both sources. Its stated link reaches the edited function,
but does not establish the changed empty/non-code-section branch conditions. Coverage
was not instrumented. The actual exploration also preceded selection and exceeded
the new-case budget, despite the full protocol remaining in all 28 model requests.
The [selection audit](history/2026-11-20-mini-preservation-selection.md) found direct
grammar inputs with expected-rejection potential in the pre-selection context. The
reviewer submitted the exact public SQL case without recording a comparison against
those inputs. For `bar . bar . .`, the operator measured match length zero on
original and four on candidate with `allow_trailing=False`. The completed fixed pool
follow-up shows one model selection with the same kind of preservation check.
Pydicom supplied a structured contrast between retrieval and conversion errors.
The [response audit](history/2026-11-20-mini-selection-pydicom-audit.md) verified
delivery of the branch-first policy and all candidates. B described successful
retrieval on its chosen path and gave no reason for excluding the retrieval-error
case. A later table made the changed operation and candidate comparison explicit.
Both arms chose the changed route in that pair. The repeats exposed two ways
the table can fail to complete despite pointing to the relevant case. Selection
reliability, repair gain and generalization remain unestablished. The compact
B follow-up demonstrates a valid format in one response and continued output
exhaustion in the other. At high effort, two attempts under each policy chose
the same qualifying case. The effect beyond this fixed pool remains open.

Preservation diagnostic validation: 67 focused/documentation checks, Ruff and 1,351
fast checks (one skip) passed. Scripted smoke and live execution confirmed original-only
design, diff disclosure, frozen probes and isolated replay. The final probe had two
cases, but the trajectory's earlier extra cases prevent a two-case-budget claim.
The run submitted within limits; billing and cleanup are known. Analysis added no
provider calls or task-probe executions and preserved all closed evidence.
The earlier intermittent legacy transaction failure remains unfixed.

## Execution boundaries

All paid scopes are closed. The two high effort A calls settled USD0.060988.
The initial SQLFluff B timed out after dispatch and its cost remains unknown.
Unused reservations and prior allocations do not authorize another attempt.
Live work needs an exact task/model/credential/repeat/cap scope.
Count immediately before dispatch, use zero retries and stop on count, transport,
billing or cleanup uncertainty. Never pull/build evaluator images automatically.

Keep historical reports and run artifacts immutable. Private tests/reference patches
stay outside the solver. A submitted patch or passing public check is not acceptance;
a scripted mock is not an autonomous solve. Registered-tool safety is NOT_RUN for
mini; container isolation evidence is reported separately.
