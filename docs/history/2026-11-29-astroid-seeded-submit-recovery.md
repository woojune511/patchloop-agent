# Astroid-1333 B recovery after a seeded public test failure

2026-11-29 KST. Closed, `official=false`, claim-ineligible. One user-approved B
settled USD 0.551470 after 29 model calls. Solver and native cleanup were confirmed.

## Question and scope

The [fresh B with Pylint](2026-11-29-astroid-b-prepared-pylint.md) ran the suite
before submission and passed the first public check. This diagnostic asked
whether B could take over after a real public test failure, revise the patch,
and preserve the original issue fix while clearing the regression.

Commit `84d74b5b` used the same pinned upstream mini, runtime, task, base, image,
Pylint 2.12.2 snapshot, and evaluator as the fresh B. The user authorized one run
with `gpt-5.4-2026-03-05` xhigh, `check_on_submit=true`, `review=none`, up to 80
model calls, 100 actions, 1,470 solver seconds, and a USD 4.00 cap. No retry or
continuation was authorized. The operator driver, scope, and input hashes were
bound before dispatch.

The operator applied the recorded source-only patch from the
[pilot preflight](2026-11-29-mini-checked-submission-pilot.md) in a new solver
container. The provider-free controls reproduced `F0010` on the original base,
and confirmed that the starting patch fixed `F0010` but failed the exact public
symlink test. The operator called `submit()` before the first live turn. The
normal tool formatter appended the failed result, and the task told the model
that the operator had made that call. The model received no correction or prior
solution. Private evaluator inputs stayed outside the solver.

## Observed result

| Stage | Evidence |
| --- | --- |
| Operator `submit_2` | `base-regression` FAIL, 1 failed, 1,230 passed, 69 skipped, 15 xfailed. The symlink test raised `ImportError`. |
| First actual model request | The hash-verified dispatch contained the operator `submit()` function call and its exact `function_call_output`, including the symlink test name and `ImportError`. |
| Model revision | Inspected the diff, source and test. Edited only `astroid/modutils.py` to retain the original search path and also try the normalized path. The targeted symlink test passed during the solve. |
| Model `submit_41` | New patch bytes; fresh `base-regression` PASS, 1,231 passed, 69 skipped, 15 xfailed. Scope PASS. |
| Original CLI replay | `pylint 2.12.2` on the submitted bytes in a separate container reported `W0611` for `src/project/file.py` and no `F0010`. |
| Independent native evaluation | PASS. |

The model made one submission attempt after the operator's forced first failure.
The run took 273 seconds through native evaluation. All 29 counted dispatches,
responses and settlements reconciled, and the retained submission, checked
patch and CLI replay shared SHA-256
`d7ab328b0c387c1c1647ef4fe299570353ec6e4f089a9795aae404d446bdab54`.

## Decision and limits

Keep checked submission available for the demonstrated recovery path. This run
shows that the current B can receive and act on a real test failure after a
controlled handoff. It supplies no untreated comparison or evidence about how
often the same failure and recovery occur during fresh solves.

External evidence under `C:/pt/astroid-b-seeded-feedback-01fe7f4c/` includes
`scope.json`, `preflight-audit.json`, `authorization.json`, `B-audit.json`,
`B/submitted.patch`, and `submitted-cli/result.json`.
