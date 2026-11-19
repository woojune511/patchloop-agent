# Why the preservation review chose the Snowflake case

The [preservation diagnostic](2026-11-20-mini-preservation.md) submitted a valid
public check with an unestablished link to the changed branch. This follow-up
examines whether the reviewer lacked relevant inputs or failed to carry one
from exploration into its final assertions.

## What the reviewer did

| Action | Recorded evidence |
| --- | --- |
| `bash_10`–`bash_13` | The first direct `Delimited` probe hit a setup error with `dialect=None`. After switching to ANSI, the reviewer observed a zero-length match for `bar . . bar`. It also observed the public trailing-delimiter row return length zero with `allow_trailing=False` and length three with `True`. |
| `bash_14`–`bash_18` | The reviewer read Snowflake's public tests and traced the file grammar to `Delimited.match()`. It labelled `SHOW GRANTS ON ACCOUNT;` as the preservation case in an exploratory command and observed the expected parse. The same command ran the eventual normal control. |
| `bash_19`–`bash_24` | The reviewer obtained zero-length matches for `bar . bar .` and `bar . bar . .` with `allow_trailing=False`, `allow_gaps=True` and `min_delimiters=1`. It then read public fixtures, both test sources and the relevant parser code again. |
| `bash_25`–`bash_28` | The first selection record and final probe reused the pair already run at `bash_18`. The report called the selection pre-execution and qualified the check on the basis of passing on original. Submission was explicit and within the run limits. |

The captured input to model call 25 contained the results from actions 13, 18
and 19. The branch-adjacent inputs and their results were available at selection
time. The exploratory scripts printed outcomes without asserting an expectation.

The selection record gives two reasons for the Snowflake case. Its input and
three assertions exactly reproduce a public test, and Snowflake uses the ANSI
file grammar, which calls the edited `Delimited.match()`. The record treats the
reported crashing SQL as unsuitable for a check that must pass on original and
proposes ordinary semicolon parsing as adjacent behavior worth preserving. The
record and final report give no comparison against the direct grammar cases.
The recorded choice therefore establishes how the selected case was justified.
It leaves the reason for discarding those alternatives unresolved.

## The missing connection

The selected file grammar sets `allow_trailing=True`. At that level, the parser
can match the nonempty statement, consume its only semicolon and finish through
the existing trailing return at original `delimited.py:73–84`. The changed
returns require another delimiter preceded by empty or non-code-only content.
This is a static trace of the cited file grammar. Coverage of nested grammar
calls was not measured.

The direct `bar . bar . .` example offers a stronger link to the change. The
public `grammar_test.py:572–574,613` cases establish rejection when a trailing
delimiter has no element and `allow_trailing=False`. Applying that expectation
to the two-delimiter example requires explaining that both inputs lack the
required following element. The original run observed length zero for the
example, so the expectation of rejection is compatible with an assertion that
passes on original. At the final delimiter, the code has an empty section and
the patch returns the accumulated `bar . bar .` prefix. That predicts a
nonzero match by source inspection. The frozen replays used the submitted pair,
so there is no measured candidate outcome for this exploratory example.

The recorded selection satisfies the exact public assertion and original-pass
checks while treating a call to the edited function as sufficient evidence of
path relevance. This places the observed failure between finding relevant
inputs and selecting an assertion that depends on the changed condition. The
run provides no basis for inferring a preference for successful parses or an
intent to avoid a harder case. The instructions explicitly allow an assertion
of expected rejection.

## Decision and evidence

Keep `review=none` for full solving. Finding more inputs alone would leave the
observed selection problem in place. The open question is whether a reviewer
can explain which condition of a proposed case reaches the changed return and
derive its expected result from public evidence within the existing case budget.
This follow-up used the saved public commands, source, request context and report.
It added zero provider calls and zero task-probe executions.

Evidence root: `C:/pt/mini-preservation-20261120`. The action sequence is in
`public-actions-B.json`, the pre-selection observations are in the captured
requests, and the stated reasons are in `selection-B.txt` and
`live-B/design-report.txt`. The report's SHA-256 is
`f5183779d28ef0f425912fad6c619145ec86906ac4a554e6127acbcdc8fad669`.
