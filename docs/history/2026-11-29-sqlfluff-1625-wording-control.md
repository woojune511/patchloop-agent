# SQLFluff-1625 B wording-only control

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [output audit](2026-11-29-sqlfluff-1625-cli-message-audit.md) found that
the original CLI assertion and the independent grader expect different `L031`
descriptions. This operator control tests whether the wording alone accounts
for B's independent failure and what that change does to the original test.

The exact [B submission](2026-11-29-sqlfluff-1625-cli-ab.md) was applied to the
same public base. One line of `src/sqlfluff/rules/L031.py` changed, and the
resulting file was verified byte for byte against a single replacement of the
diagnostic description. The resulting patch was hashed and streamed to a fresh
public container. The independent evaluator received the same bytes with the
same native row, harness and local image as the original B. The public test
source was unchanged. This was an operator diagnostic with no solver context.

| Candidate | Original public CLI test | Independent grading |
| --- | --- | --- |
| Original B | PASS | FAIL |
| B with warning wording changed | FAIL, output assertion | PASS |

The operator patch passed static scope and all tracked native cases, including
the one `FAIL_TO_PASS` and 64 `PASS_TO_PASS` cases. The original CLI test
failed at the output assertion and showed the new description where it
expects the old one. That one-line change suffices to flip both outcomes on
B. Both validation containers and the patch-building container were removed.

The original B verdict remains the result of the agent run. This control
explains the opposing assertions and supplies no evidence of fresh agent
performance or a reason to modify the checked-submission policy.

External evidence under `C:/pt/sqlfluff-1625-b-wording-control-1219756e/`
includes `scope.json`, `build/result.json`, `result.json`, `public-cli/result.json`,
and the independent grading artifacts. The operator patch hash is
`sha256:7c2fdf98779a2dc89380f99d3458fb1ebed71b880bf3bdc369285077deced382`.
