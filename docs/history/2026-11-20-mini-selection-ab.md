# Fixed candidate pool comparison stopped at B timeout

The [selection audit](2026-11-20-mini-preservation-selection.md) found that the
reviewer had already explored branch-relevant inputs. The
[operator replay](2026-11-20-mini-preservation-replay.md) confirmed that one
exposed a regression.
The comparison asked whether checking the changed condition first improves the
choice among those inputs.

## Frozen comparison

Both requests used the same SQLFluff-1517 source, candidate diff, public source
and test excerpts, and 13 distinct completed input/configuration pairs from
actions 13, 18 and 19. Each pair retained its recorded original observation.
The operator's candidate results were outside the selection context. Each
response could select one existing ID and provide a public rule, changed-path
reason and assertion. A retained the earlier public-rule-first guidance adapted
to the fixed pool. B required showing the changed branch condition first and
discarding cases without a path to it. Only the selection policy text differed.

The approved scope used GPT-5.4-2026-03-05 at xhigh with the project `.env`,
one count and one generation attempt per condition, zero retries, and a total
generation cap of USD0.50 with USD0.25 per arm. Each response had a 180-second
timeout and 12,000-token input and output limits. Both choices would be frozen
before replay. Replays would run the same selected assertion on original and
candidate, recording whether an edited return executed. Original qualification,
public-rule applicability, branch reach and candidate regression were separate
outcomes.

Provider-free preflight checked the request difference, compiled probes for the
13 inputs, checked mock accounting and rejection of unknown IDs, and confirmed
the trace on original and candidate using an existing case. The preflight had
zero live calls and generated no new test input.

## Live outcome

| Condition | Observed choice or error | Settled generation cost |
| --- | --- | ---: |
| A | `C09`, `SHOW GRANTS ON ACCOUNT;` in Snowflake | USD0.150760 |
| B | `APITimeoutError` after 180.009 seconds from dispatch | Unknown |

A cited the exact public Snowflake test and selected its assertions of zero
violations, no unparsable segments and at least one `ShowStatementSegment`.
Its path rationale traced the file grammar to the edited function. It gave no
input state at the changed empty-section return. The same SQL and assertions
passed on both sources in the earlier preservation run. This comparison added
no live replay, so branch reach for A remains unmeasured here.

Both input counts succeeded (7,132 for A and 7,133 for B). A settled after
172.762 seconds and 8,862 output tokens. B's generation dispatched once, then
timed out with no returned selection or usage. Both dispatches fit their
reservations. USD0.150760 is the confirmed generation charge, and the aggregate
is unknown. The comparison stopped on transport uncertainty and the scope ended
with no retry or extra repetition. There were zero new test inputs.

A reproduced the previous choice within a fixed pool. B contributed no observed
choice, so this pair cannot answer the selection question. Keep `review=none`
for full solving. Native grading was NOT_RUN. The run is `official=false` and
claim-ineligible.

Evidence: `C:/pt/mini-preservation-select-ab-20261120`, with `scope.json`,
`validation.json`, the two requests, `live/A/selection.json`, and the live
journal and summary. Runtime commit `74527f0c`. Canonical hashes:

- Scope `77dd1b4cb007d939506f2c0f740f53aba2e89712130f950fa4749ee700aae73b`.
- Terminal summary `8a963310d046b54b51341ae7cf87ceb442c64a5a35d1d322adea067fdb36148f`.
