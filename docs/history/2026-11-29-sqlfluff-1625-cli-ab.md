# SQLFluff-1625 fresh A/B with the existing public CLI test

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Two user-approved
attempts settled USD 1.1339065. Accounting and all container cleanup reconciled.

## Question and scope

The [coverage check](2026-11-29-sqlfluff-1625-public-ansi-coverage.md) found that
`base-regression` let a historical patch suppress an existing ANSI `L031`
warning. The original source's `test/cli/commands_test.py::test__cli__command_directed`
detected the missing output. The fresh comparison asked whether checked
submission changed the result when both agents knew about that public test.

The operator driver added `public-cli-l031` to the same public projection in
both arms for this experiment. The repository task package and the independent
grader were unchanged. A kept the upstream template and Bash. B used its usual
checked-submission template, Bash and `submit()`, which ran both public checks.
Both first dispatched requests contained the byte-identical public projection.
Neither arm received the historical patch, prior results, or private grader data.

The run used PatchLoop `2f56d98e`, pinned mini-SWE-agent v2.4.6, the same fresh
base source and image, and `gpt-5.4-2026-03-05` xhigh with `review=none`. The
user approved one A and one B, serial, at 80 model calls, 100 actions, 1,470
solver seconds, and USD 4.00 per arm with USD 8.00 total. No repeats or cap
transfers. Accounting, transport or cleanup uncertainty would stop the pair.

The provider-free preflight validated the common projection. The base passed
both checks. B rejected the exact historical patch after `base-regression`
passed and `public-cli-l031` failed, and the CLI failure appeared in the mock
tool observation. The historical patch was used only for that preflight.

## Results

| Outcome | A | B |
| --- | --- | --- |
| Direct CLI test during solving | Ran twice and passed | Ran once and passed |
| Submission | Scope PASS | Scope PASS, both automatic checks passed on `submit_47` |
| Common recheck of exact submission | 500 rule tests and one CLI test passed | 500 rule tests and one CLI test passed |
| Public TSQL inputs, with and without alias | No `L031` on either input | No `L031` on either input |
| Public ANSI alias input | Original `L031` retained | Original `L031` retained |
| Independent native evaluation | FAIL | FAIL |
| Model calls / Bash actions | 22 / 43 | 44 / 46 |
| Seconds through native evaluation / USD | 234.25 / 0.4391365 | 363.56 / 0.6947700 |

Both changed only `src/sqlfluff/rules/L031.py` and limited their exception to
TSQL single-table queries. The submitted patch hashes and public replay hashes
matched for both. The checked submission produced no live test-failure feedback
because B's sole attempt passed both checks. The independent grading outcomes
are recorded without opening private failure details.

## Decision and limits

This comparison found no observed repair advantage for mandatory checked
submission on this task. The supplied CLI check caught a known regression in
preflight and both solvers chose to run it during fresh solving. Both fresh
patches passed the two public checks and stayed independently unresolved. One
run per arm cannot distinguish a cost effect from trajectory variation. The
observable gap is now between the verified public behavior and broader
acceptance. No default change follows from this pair.

External evidence under `C:/pt/sqlfluff-1625-cli-ab-9455845e/` includes
`scope.json`, `preflight.json`, `authorization.json`, `comparison.json`, arm
audits, and the two public postchecks.
