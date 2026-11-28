# Astroid-1333 checked submission pilot

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Two model attempts
settled USD 1.6852355 with confirmed cleanup.

## Question and control

Can a failed checked submission reach the next model call and lead to a changed
patch that passes the same public check and independent acceptance? Astroid-1333
was selected because a prior source change broke an existing symlink test in the
registered public suite. [Historical run](2026-10-30-integrated-dev3-results.md).

Before dispatch, the current clean public checker ran the unchanged base and the
source-only portion of that earlier patch. The base had 1,231 passes. The source
change alone had 1,230 passes and failed
`test_load_from_module_symlink_on_symlinked_paths_in_syspath`. Both environments
were removed. The control used zero model calls. Neither live solver received
the historical patch, regression result, or independent evaluator output.

## Frozen comparison

- PatchLoop `50de6150ffffa74fe042baf820caa85f51750121`, pinned mini-SWE-agent
  v2.4.6, `tasks/dev-train/current-dev20/13/public.yaml`.
- A used default mini-SWE. B set `check_on_submit=true`, which changes the initial
  prompt, tool protocol, and output handling along with the public check gate.
- Both started from the same base, image, public task and evaluator inputs with
  `gpt-5.4-2026-03-05` xhigh, `review=none`, limits of 40 model calls, 100 actions
  and 1,470 solver seconds. The user authorized the repository credential file,
  one run per arm, USD 1.50 each and USD 3.00 total. Execution was serial, A then
  B, with no retries or transfers. Accounting, transport or cleanup uncertainty
  would stop the remaining work.

## Results

| Arm | Submission | Common clean public recheck | Independent native | Model calls / Bash | Solver and cleanup | USD |
| --- | --- | --- | --- | ---: | ---: | ---: |
| A | Submitted; scope PASS | PASS, 1,231 tests | FAIL | 34 / 39 | 328 s | 0.8666425 |
| B | `LimitsExceeded`; no `submit()` calls | NOT_RUN | NOT_RUN | 40 / 40 | 303 s | 0.8185930 |

A ran the full public suite before submitting. Its exact submitted patch passed
the common clean public recheck. B's final Bash action ran the full suite in the
solver environment and passed 1,232 tests. B's `bash_36` displayed changes in
both `astroid/manager.py` and `tests/unittest_manager.py`. The final Bash result
describes the working tree. No unsubmitted B patch was captured or graded.

All 40 stored B requests included the `submit` tool and its instruction. The last
call was used to run the public suite manually. The gate had no invocation, so the
predeclared recovery chain remained unobserved. The new prompt asks for source
edits. The checker also enforces a source-only submitted patch, while the projected
task permits additive test roots. B's displayed test edit makes that distinction
concrete. How B would prepare a submission, and whether the edit contributed to
the call-limit exit, remain unresolved.

## Decision

Keep the default and opt-in modes. This pair found a completion bottleneck before
checked submission. It supplied no comparison of test-failure recovery or general
repair gain. A's public PASS and native FAIL support keeping public regression and
independent acceptance separate. Before another live comparison, make the
submission protocol clear enough to distinguish manual working checks from the
required final check, and state the source-only submission rule explicitly. The
current pair does not establish that those changes would have yielded submission.

External evidence under `C:/pt/astroid-submit-ab-72f47d9a/` includes
`execution-scope.json`, `preflight-result.json`, `comparison.json`,
`trace-audit.json`, `submission-instruction-audit.json`, the A/B journals, and
`postcheck-A/result.json`. The audit
matched source, image, runtime, task and evaluator identities across arms and
reconciled all 74 generation calls and usage settlements.
