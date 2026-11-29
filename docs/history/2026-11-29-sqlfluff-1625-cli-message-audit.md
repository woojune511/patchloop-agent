# SQLFluff-1625 independent failure on CLI warning wording

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [fresh A/B](2026-11-29-sqlfluff-1625-cli-ab.md) passed the original public
CLI assertion and preserved the ANSI warning while correcting the public TSQL
example. This follow-up used the saved independent reports to identify the gap
and replayed the public CLI on the exact submitted bytes.

## Findings

Both reports list the same sole acceptance failure. The independent test has
the same node ID as the original public CLI test, but expects an updated
`L031` description covering both `FROM` clauses and join conditions. Both
submissions still emit the original description. The diagnostic code, line
and column match. The other 64 tracked regression cases passed in both arms.

Fresh isolated public replays on the base, A and B used the original fixture
and CLI entry point. All three produced the same original warning, matching
the base test's asserted output prefix. Substituting only the wording in the
captured output makes the original assertion fail. The retained public
`L031.py` reads were also present in later live requests for both A and B.
That establishes model-visible wording evidence without inferring intent.

The public issue describes a TSQL false positive with two expected passing
queries. It does not prescribe an exact replacement diagnostic message. The
rule documentation already describes the broader scope, while the original
CLI test explicitly expects the previous wording. The independent assertion
thus measures a wording change beyond the two public behavior examples. The
public regression result is valid for the original test and cannot predict
success against the updated assertion.

## Decision and limits

Keep the classification as an independent exact-output mismatch. The results
do not establish a remaining ANSI regression in the submitted patches or a
checked-submission failure to run the public test. This audit replayed the CLI
and compared output strings. It did not modify either patch or rerun the grader.
No evaluator artifact entered a solver request.

Operator evidence under `C:/pt/sqlfluff-1625-message-audit-99bc6784/` includes
the per-variant public CLI outputs and `message-only-comparison.json`. The
original A/B grader logs remain in their respective native result directories.
