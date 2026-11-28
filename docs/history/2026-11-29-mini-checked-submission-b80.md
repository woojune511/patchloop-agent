# Astroid-1333 checked submission with a larger allowance

2026-11-29 KST. Closed, `official=false`, claim-ineligible. One fresh B run
settled USD 1.0015805 with confirmed cleanup.

## Question and scope

The [pilot](2026-11-29-mini-checked-submission-pilot.md) reached its 40-call limit
at a successful Bash test run before the first `submit()`. The follow-up asked
whether the checked-submission path would be reached with more headroom and, if
a public check failed, whether its result would lead to a repair and acceptance.

The user approved one fresh B on dev-train Astroid-1333 with `gpt-5.4-2026-03-05`
xhigh, the repository `.env`, 80 model calls and a USD 4.00 invocation cap.
The 100-action and 1,470-second limits stayed fixed. `check_on_submit=true` and
`review=none`. No A run, resume, retry, or cap transfer. Count, transport,
billing or cleanup uncertainty would stop execution. The registered check stays
fixed, and the prior failure and candidate are operator evidence only.

The execution commit `67689ab5dafad1a91ebb0850e76a57923ea89f6a` adds documentation
to the prior runtime. The preflight matched runtime and adapter bytes, task,
prepared source, public projection, native row and harness, the image and pinned
upstream. The agent config matched after accounting for the new call limit. The
follow-up starts fresh, so its trajectory cannot identify the isolated effects
of the call ceiling, cost ceiling, or sampling variation.

## Observed sequence

| Model call | Submission attempt | Result |
| ---: | --- | --- |
| 42 | `submit_55` | Scope rejected the existing test file change in `tests/unittest_modutils.py`. The public check was not started. |
| 50 | `submit_64` | Scope rejected a new test file, `tests/test_modutils_namespace_directory.py`. The public check was not started. |
| 54 | `submit_68` | `base-regression` passed and the checked patch was submitted. |

The actual requests for calls 43 and 51 included the respective rejection
outputs. After the first, `bash_57` restored the original test file and wrote
a new test file. After the second, `bash_65` and `bash_66` removed and unstaged
that new file. The submitted diff changes only `astroid/modutils.py`. The
clean operator recheck passed 1,231 tests on those exact submitted bytes.
Independent native acceptance was **FAIL**. The first two attempts took about
1 s each and the third about 11 s. The run used 54 model calls and 65 Bash
actions, with about 302 s through solver cleanup and 322 s including native
evaluation. All 54 counts, dispatches, responses and settlements reconciled.

## Decision and limits

This run exercised live checked submission and showed that the model received
and acted on submission-policy feedback. The first attempt occurred beyond the
previous 40-call limit. The registered public suite ran once inside the live
submission path and passed, so the intended public-test-failure recovery was
still unobserved. Native acceptance and broader repair gains were not established.

Both observed rejections concern the submission contract. The public projection
advertises additive test roots, the short prompt requests source edits, and the
checked-submission path enforces a source-only diff. The model's replacement of
an edited test with a new one is direct evidence that these rules warrant a clear
submission-time explanation. Keep checked submission opt-in. This run does not
test whether clearer instructions would remove either rejection.

External evidence under `C:/pt/astroid-submit-b80-928b11b8/` includes `scope.json`,
`authorization.json`, `result-summary.json`, `trace-audit.json`, the B journals,
and `postcheck/result.json`.
