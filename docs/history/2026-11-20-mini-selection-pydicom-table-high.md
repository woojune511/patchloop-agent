# High effort for the compact pydicom candidate table

The [compact B follow-up](2026-11-20-mini-selection-pydicom-table-compact.md)
completed one of two attempts at xhigh. The other used all 12,000 output
tokens for reasoning before returning any text. This follow-up changed only
`reasoning.effort` from `xhigh` to `high` in the provider request to see whether
the same bounded selection would complete and still reach the affected route.

The model snapshot, prompt, patch, ten inputs and original observations were
identical to the compact pair. The validator, 12,000-token ceiling and
360-second response timeout were also fixed. The newly authorized scope was
two attempts and a USD0.50 generation cap, with USD0.25 per attempt. Preflight
verified the exact request delta, two counted dispatches under a scripted
client and probe compilation. It made no provider calls or task executions.

## Result

| Effort | Attempt | Reasoning tokens | Total output tokens | Qualifying selection |
| --- | --- | ---: | ---: | --- |
| Prior `xhigh` | B1 | 12,000 | 12,000 | Output limit before any text |
| Prior `xhigh` | B2 | 9,185 | 10,565 | `C08` |
| `high` | B1 | 5,171 | 6,393 | `C08` |
| `high` | B2 | 4,504 | 5,997 | `C08` |

Both new responses returned a string `changed_condition` and ten table rows.
B1 wrote one physical line per row. B2 used multiline row objects. Both
passed the unchanged validator, which checks structure and eligibility.
Each chose the existing `C08` retrieval error with suppression disabled and
gave the same assertions. Their probe bytes were identical, so the operator
replayed once per source. The original error propagated directly. On candidate
the retrieval exception entered the handler at line 2502 and re-raised at
line 2504. Both sources passed the expected `ValueError` propagation check.
Neither generation proposed a new test input.

In these two attempts, `high` used fewer reasoning and output tokens and both
selections reached the changed route, compared with one of two at `xhigh`.
The result provides a local completion signal under the fixed ceiling. It
leaves the typical effect on completion, table formatting and selection on
other tasks unresolved. There was no new A arm or end-to-end repair run.
Keep `review=none` for full solving.

## Accounting and evidence

B1 responded in 97.610 seconds at USD0.1056775. B2 responded in 83.865 seconds
at USD0.0997375. The pair settled USD0.205415 and took 193.503 seconds including
shared replays. The prior compact xhigh pair settled USD0.345368. Prior calls
had cached input and these calls did not. Cleanup was confirmed and the paid
scope closed after two generations. Native grading was NOT_RUN. The evidence
is official=false and claim-ineligible.

Evidence root `C:/pt/mini-pydicom-select-table-high-20261120` contains the scope,
high request, validation, both responses and tables, and the shared replay and
terminal summary. Runtime commit `f73de9a3`. Canonical SHA-256 values:

- Scope `8386d02a595dc5a394fad0dc0e2523f8ea0c6d2dd4109c6d30e76d9c85bd1ec2`.
- Terminal summary `dbd2fff6846f68d3c6ad9d2f8d07b0f6b1f63481252912bac6eb1a574e24681e`.
