# Repeatability of required candidate tables on pydicom-1694

The [first matched pair](2026-11-20-mini-selection-pydicom-table.md) tied on
selection. The same branch-first payload had earlier selected a different
case. This follow-up tested whether the table produces a qualifying selection
more consistently within the same resource limits.

## Frozen comparison

Two fresh matched pairs used the same saved patch, ten cases, original
observations and exact A/B provider payloads. A was branch-first and B required
the candidate table. Order was A then B in pair 1 and B then A in pair 2. The
model was GPT-5.4-2026-03-05 at xhigh. The approved scope allowed one count and
generation per trial, a 360-second response timeout, 12,000 output tokens,
USD0.25 per trial and USD1.00 total. The preflight checked exact request
identity, mock scheduling, probe compilation and stopping on transport error.
It made no live calls or task executions.

A qualifying result required a valid selection, an applicable public rule,
an assertion that passed on original, and the patched handler running after
an error from the moved retrieval. All responses were frozen before replay.
The earlier matched pair is included only as a descriptive reference. The
primary comparison uses the two fresh pairs.

## Results

| Trial | A, branch first | B, branch first with table |
| --- | --- | --- |
| Pair 1 | `C08`, qualified | Complete reply selected `C08`. The table validator rejected `changed_condition` as an object. |
| Pair 2 | `C08`, qualified | The partial table marked `C08` selected. The reply ended at the output ceiling before the final choice and assertions. |

Both accepted A probes checked `ValueError` propagation with suppression
disabled. The assertion order differed, so four actual replays checked two
probe byte sequences against both sources. Original propagated directly.
Candidate took the retrieval exception into the handler at line 2502 and
re-raised it at line 2504. Both assertions passed on both sources. The
preservation checks reached the changed route and found no regression.

For B in pair 1, the prompt requested the changed operation and triggering
condition without specifying the JSON type of `changed_condition`. The
validator required a string, and the model returned both facts in an object.
In a read-only check, converting that object to a string in memory made the
rest of the response pass validation. Its intended probe bytes exactly matched
the verified C08 probe in the earlier matched pair and in P2-A. The original
rejection stands. This outcome reflects a mismatch between prompt and validator.

For B in pair 2, the provider reported `max_output_tokens` at 12,000, including
10,764 reasoning tokens. The saved output contains a complete C08 row marking
it selected. The table stopped inside C09. There is no completed check or
accepted selection. No paid retry or additional replay followed either B result.

## Decision and accounting

Under the frozen protocol, qualifying selections were A 2/2 and B 0/2 in the
fresh pairs. With the earlier matched pair, the descriptive counts are A 3/3
and B 1/3. Both B responses pointed to C08, so these failures do not establish
inferior choice among the cases. They do show two completion failures under
the same resource limits. The run does not support a selection stability gain.
Keep `review=none` for full solving. The prompt and validator should agree on
the output shape before any comparison attributes a format rejection to choice.

The four generations settled USD0.469113, with USD0.132805 for A and
USD0.336308 for B. Invocation time including replays was 380.457 seconds.
Accounting and both original/candidate cleanup receipts were confirmed for
each distinct probe. The approved scope is closed. No new semantic inputs
were created, and native grading was NOT_RUN. The evidence is official=false
and claim-ineligible.

Evidence root `C:/pt/mini-pydicom-select-table-repeat-20261120` contains the
scope, preflight, all four original replies and `analysis.json`. The latter
records the typed field mismatch and the partial C08 row without changing the
frozen statuses. Runtime commit `859c2f2d`. Canonical SHA-256 values:

- Scope `1ed1959c4816ea114f676dd2f656b1d67f8c8a151336ded7c4ccf5ce0d988d51`.
- Terminal summary `b71de26a125b44a6b50ad5a1726cfb79412633cc413950865eea69c024b60c7e`.
- Analysis `42cf5b4b2a2b287f54b623facae3ad01dad61f8974f079d39af54e87915dc48a`.
