# Adaptix model-call cutoff audit

2026-11-30 KST. Read-only audit of the
[completed Adaptix diagnostic](2026-11-30-deepswe-adaptix-baseline.md).
No model calls, patch reconstruction or runtime changes.

| Requests | Bash actions | Observed work |
| --- | ---: | --- |
| 1–38 | 49 | Inspect source, existing tests and initial Git state |
| 39–79 | 42 | Start source edits, implement alias layout and loading, continue reading |
| 80–84 | 5 | Hit a regression-suite collection error and clear it |
| 85–94 | 10 | Build and refine a manual alias, conflict and schema check |
| 95–100 | 6 | Pass the manual check, check more combinations and inspect the diff |

All 100 actual generation request bodies matched their journal hashes. Request
85 received the passing registered-suite output. Request 96 received the
successful manual alias and schema check. Request 97 received the passing
edge-case output. The next actions inspected the diff and constructed an
alias-style merge example. Request 100 received the failed assertion from
that example, changed `NameStyle.UPPER` to `NameStyle.UPPER_SNAKE`, and the
script passed. There was no subsequent model request to receive that last
result or choose submission.

The rendered prompts and tool observations did not disclose the 100-call
ceiling or remaining calls. The upstream host agent enforced that ceiling
in `DefaultAgent.query`. Once the final Bash action returned, the next loop
iteration emitted `LimitsExceeded` before dispatch. The run had consumed
112/150 actions, 786.90/2,400 seconds and USD 3.390689/8.00.

The evidence isolates late submission timing rather than a failed checked
submission. It cannot establish whether an earlier explicit submission
would have passed independent grading or whether a budget notice would change
the model's choice. The underlying dev evidence and derived phase breakdown
are under `C:/pt/deepswe-adaptix-baseline-19ae63/`, including
`call-cutoff-audit.json`.
