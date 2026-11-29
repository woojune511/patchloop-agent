# Astroid public failure detail comparison preflight

2026-11-30 KST. Provider-free preflight, `official=false`.

## Question and provider-free result

The [seeded B recovery](2026-11-29-astroid-seeded-submit-recovery.md) showed one
repair after receiving detailed public failure output. It did not measure how
the solver would perform with a rejection status alone. Astroid was selected
because the same public failure can be reproduced while the original F0010
issue remains fixed on the starting patch.

Apply the same source-only patch to two fresh isolated solver environments
and run the normal checked submission on a fresh public base for each arm.
Keep the status and the retry path in both conditions. Intercept the normal
Responses request construction at the first admission boundary, before
provider counting, reservation and dispatch.

Both checks used the original Astroid base, pinned image, registered public
suite and Pylint 2.12.2 snapshot. The operator submissions used patch hash
`sha256:cffe29d4db01bd77b38be2434c00770482cc29896f5ed450d3da3d3269f4bb01`
and returned `base-regression: FAIL (exit 1)` with 1 failed, 1,230 passed,
69 skipped and 15 xfailed. Both public check containers and both solver
containers were removed.

The status-only observation retains the return code, check ID, failure status
and check exit code. The detailed observation appends the actual bounded
pytest output containing
`test_load_from_module_symlink_on_symlinked_paths_in_syspath` and
`ImportError`. The first request envelopes and locally derived count
payloads are identical after replacing `input[3].output` with the status-only
observation. The system and task messages, synthetic operator `submit()`
call ID, model settings and tool schemas all match.
The adapter never contacted a provider. No credentials were read, no
tokens were counted remotely and no native evaluation was run.
The normal runtime will count the different inputs and reserve actual cost
if a separate live trial is approved.

External artifacts are under `C:/pt/astroid-feedback-detail-preflight-b41e85/`
and include the driver, comparison, per-arm first requests, public check
outputs and cleanup receipts. Both initial captures were also verified under
`C:/pt/astroid-feedback-detail-preflight-b41e84/` after correcting the comparison
script's assumption about the closing tag in the status-only observation.

## Proposed live comparison

Use three pairs of fresh seeded repairs, alternating the order within each
pair, with separate state and no cross-trial context. Both conditions use
the current checked submission prompt and tools. Give the status-only arm
the same status on later public check failures and keep bounded output on
those failures for the detailed arm. Both arms can reproduce the public
checks through Bash. Bind the starting patch, input and tool schemas, public
test and CLI replay commands, and the initial feedback used in each arm
before dispatch. The time and action limits start after the operator's
seeded rejection. Stop the comparison on transport, accounting or cleanup
uncertainty. Do not replace missed submissions or budget-limited trials.

Proposed limits per trial are `gpt-5.4-2026-03-05` xhigh with the same
25,000-token desired response ceiling, a 360-second request timeout,
60 model calls, 100 actions, 1,470 recovery seconds, and USD 2.50
with a USD 15.00 aggregate cap. The previous detailed repair needed 29 model
calls, 39 Bash actions and USD 0.551470. The limits leave room for both arms
to run and investigate public tests independently.

The primary outcome is an explicit resubmission whose exact patch passes
public regression and the independent public CLI replay, which must both
inspect `file.py` and avoid F0010. Report each trial, including failures to
submit, along with calls, actions, wall time and settled cost through success
or termination. Run native grading only after a submitted patch and solver
cleanup; report it separately. More recoveries without loss of original issue
correctness, or comparable recoveries with fewer calls, less time or lower
cost, would support using the detailed output for this failure. Three pairs
can reveal a large difference or a repeated recovery path in this case, with
no general conclusion from a small or inconclusive difference.
