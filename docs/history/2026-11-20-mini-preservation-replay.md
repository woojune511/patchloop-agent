# Direct replay of the explored Delimited case

The [selection audit](2026-11-20-mini-preservation-selection.md) found that the
reviewer had tried `bar . bar . .` on original source before submitting the
Snowflake check. The operator froze one assertion to determine whether that
explored input would have detected a regression in the same candidate.

## Check and result

The input is the five segments `['bar', '.', 'bar', '.', '.']`. The check uses
ANSI, `allow_gaps=True`, `allow_trailing=False`, and `min_delimiters=1`, matching
the configuration in reviewer action 19. The public assertion in
`test/core/parser/grammar_test.py:572–574,613` expects length zero for a trailing
delimiter without a following element when trailing is disabled. The operator
applied that expectation to the two trailing delimiters and froze
`assert len(match) == 0` before execution.

| Source | Match length | Matched tokens | Unmatched tokens | Assertion |
| --- | ---: | --- | --- | --- |
| Original | 0 | none | `.` | PASS, exit 0 |
| Same frozen patch | 4 | `bar . bar .` | `.` | FAIL, exit 1 |

The final delimiter follows an empty section. The patch's changed return
preserves the preceding four matched segments, producing a partial match even
though trailing is disabled. The assertion failed with the observed length of
four, confirming the source prediction for this input.

## Scope and evidence

Both runs used the same probe bytes, original archive at SQLFluff base
`304a197829f98e7425a46d872ada73176137e5ae`, and existing public image from the
preservation run. The candidate alone received the frozen patch. The replay
helper in `diagnostics/mini_swe_review.py` at `c185369b` used separate isolated
containers with a 180-second limit per replay. Both cleanups were confirmed.
Provider calls and API cost were zero. Native grading was NOT_RUN.

The operator confirmed that an input already explored by the reviewer exposes
a regression in the fixed patch. The prior run submitted the Snowflake
assertion. Keep `review=none` for full solving. The remaining question is whether
the agent can choose and justify this kind of assertion within the case budget.

Evidence root: `C:/pt/mini-preservation-check-20261120`. `plan.json` records the
prediction and pass/fail criterion. `summary.json` binds `probe.py`, the patch,
both `probe-output.txt` files and their exit codes. Its canonical SHA-256 is
`3166d94b954a2d28447d4ef616d2e28650ac85923fa8f1cab521467406e0a718`.
The patch SHA-256 is
`730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
