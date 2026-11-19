# Compact candidate table follow-up on pydicom-1694

The [matched repeats](2026-11-20-mini-selection-pydicom-table-repeat.md)
found two B completion failures despite indications of the relevant case. One
returned an object where the validator expected a string. One exhausted its
output allowance before the final selection. This B-only follow-up asked
whether aligning the field type and shortening each row helps at the same cap.

The follow-up kept the frozen patch, ten inputs, original observations, model,
reasoning effort, output contract and validator. It changed two prompt blocks.
`changed_condition` explicitly required a JSON string, and each candidate row
was requested as a compact one-line object. No new input was created. The
approved scope was two B attempts, USD0.25 each and USD0.50 total, one count
per attempt, a 360-second response timeout and the same 12,000-token output
limit. Preflight verified the exact prompt delta, limits and inherited parsing
with scripted responses. It made no provider calls or task executions.

## Result

| Attempt | Output tokens | Reasoning tokens | Public response and qualification |
| --- | ---: | ---: | --- |
| B1 | 12,000 | 12,000 | Output limit with no returned text, comparison or choice |
| B2 | 10,565 | 9,185 | String condition, ten single-line rows and a qualifying `C08` selection |

B1 had an observed output limit and known usage. It produced no field to
evaluate for type or brevity. B2's response passed the existing validator and
its ten serialized row objects each occupied one line. B2 selected the
existing `C08` retrieval fault with suppression disabled. The same frozen
`ValueError` propagation check passed on original and candidate. The trace
confirmed that the candidate caught the retrieval error at line 2502 and
re-raised it at line 2504. No regression was found in that check.

One of two follow-up attempts completed and qualified. The earlier two B
repeats qualified zero. This is a B-only follow-up, and the two prompt changes
were applied together. The completed reply demonstrates compliance with the
revised format. B1 demonstrates that the same ceiling can still be spent
before a table is emitted. The result does not establish a reliable completion
or selection gain or a comparison against a fresh A arm. Keep `review=none`
for full solving.

## Accounting and evidence

B1 settled USD0.1834465 in 175.422 seconds. B2 settled USD0.1619215 in
150.520 seconds. The follow-up settled USD0.345368 total and took 337.204
seconds including the original and candidate replays. Cleanup was confirmed
and the paid scope closed after two generations. Native grading was NOT_RUN.
The evidence is official=false and claim-ineligible.

Evidence root `C:/pt/mini-pydicom-select-table-compact-20261120` contains the
scope, revised request, validation, both responses, B2 table and trace, and
the live summary and journal. Runtime commit `9b442576`. Canonical SHA-256:

- Scope `16b1e670b1497f49237430e8793f31e00031054d3fc5777a0612db7c35462762`.
- Terminal summary `321d8c3d0a3d7de7684e6a0aba0824573c1ffa26b8dafa1a77e288f7b5767f6c`.
