# Branch-first selection found a regression in the fixed pool

The [fixed pool comparison](2026-11-20-mini-selection-ab.md) saved A's selection
and stopped at B's 180-second API timeout. This follow-up completed the comparison
with one newly authorized B call. It asked whether selecting by the changed
branch first yields a relevant preservation check from the same 13 candidates.

The follow-up kept the exact B request, including the model, instructions, diff,
public source and original observations. The client response timeout rose from
180 to 360 seconds. The separate USD0.25 scope allowed one count and one
generation with zero retries. The prior A response supplied the comparison
choice. Preflight confirmed the B request hash, compiled the frozen probes and
verified timeout handling with a scripted client. It made no provider calls.

## Observed choices and replays

| Condition | Selected existing case | Original assertion | Candidate assertion | Edited return executed |
| --- | --- | --- | --- | --- |
| A, public rule first | `C09`, `SHOW GRANTS ON ACCOUNT;` | PASS | PASS | No |
| B, changed branch first | `C06`, `['bar', ';', ';']` | PASS, length 0 | FAIL, length 2 | Yes |

A reused the exact Snowflake public expectations of zero violations, no
unparsable segment and at least one `ShowStatementSegment`. Its explanation
connected the file grammar to `Delimited.match()`. The trace recorded no
execution of either edited return in this parse on either source.

B first identified the return for a found delimiter with zero-length preceding
content. It chose `C06` because matching `bar` and the first `;` leaves a second
`;` at the start of the remaining buffer. Its public basis was
`test/core/parser/grammar_test.py:573–574` and the original empty-section return
at `delimited.py:186–189`. The proposed rule expects rejection without a
following element when `allow_trailing=False`. B used the existing ANSI grammar
configuration with `allow_gaps=True` and no minimum delimiter count and asserted
`len(match) == 0`.

The isolated replays confirmed the state that B identified. Original reached
line 189 and rejected the match. Candidate reached edited line 198 while
`allow_trailing=False` and with two accumulated prefix tokens. It returned the
partial match `['bar', ';']` with the final `;` unmatched. The same frozen
assertion detected the regression. Both choices came from the original pool,
and the four replays used the original source and the same frozen patch.

## Decision and accounting

This completed comparison supports the branch-first instruction for this pool
and patch. B selected a check that reached the changed return, preserved a
publicly grounded original expectation and caught a regression. A's test had a
valid public expectation and missed the edited return. One response per
condition on a known development case leaves repeatability and end-to-end repair
effects unresolved. Keep `review=none` for full solving.

B completed in 163.771 seconds and used 7,133 input and 9,038 output tokens.
Its settled generation cost was USD0.1534025. The earlier A charge was
USD0.150760, and the initial timed-out B charge remains unknown. The follow-up
closed after one generation. Since this B response took under 180 seconds, its
success does not establish an effect of the longer timeout. Including the four
replays, the follow-up took 181.260 seconds. All container cleanups were
confirmed. Native grading was NOT_RUN. The evidence is `official=false` and
claim-ineligible.

Evidence root `C:/pt/mini-preservation-select-b-20261120` contains `scope.json`,
`validation.json`, `live/B/selection.json` and the four replay records. Runtime
commit `ad0b68db`. Canonical SHA-256 values:

- Scope `2a49c3f2f3fb1003271d7d1826e4f88324739c6b176e36d7e2d4cc7cd11b154c`.
- Terminal summary `cbf249c037367bcedf71e3b6e423cbe4b03f40822c6522e54c741b5cca2baf56`.
