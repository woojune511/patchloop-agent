# DeepSWE mashumaro A/B with a 360-second response timeout

2026-11-30 KST. Closed, `official=false`, claim-ineligible. Two approved
attempts settled USD 6.6009345. Both solvers and evaluators were cleaned up.

## Question and scope

The [180-second run](2026-11-29-deepswe-mashumaro-response-timeout.md) stopped
before submission on A's twentieth request, leaving its final usage unknown.
This fresh pair asked how default mini (A) and checked submission (B) performed
on the already exposed DeepSWE v1.1 mashumaro development row with a longer
model response allowance.

PatchLoop `cebe2684` ran the same pinned mini-SWE-agent v2.4.6, public issue,
base `de139fd51c4d347666d109a8aea9d25451d908f6`, pinned image and verifier as
the earlier attempt. Both first requests contained the same public task
projection and registered test. A used the upstream Bash submission marker.
B used Bash and `submit()` with its checked-submission instructions and fresh
public checker. Both started from the unmodified public base.

Both arms used `gpt-5.4-2026-03-05` xhigh, the user-approved credential path,
USD 8.00, 100 calls, 150 actions and 2,400 solver seconds per arm, with a
360-second response timeout bounded by the solver deadline. The user approved
one run per arm, serial A then B, USD 16.00 total, and the stop conditions for
count, transport, billing or cleanup uncertainty. No previous patch or verifier
details entered the solver requests.

## Results

| Outcome | A | B |
| --- | --- | --- |
| Explicit submission and scope | Submitted, PASS | Submitted, PASS |
| Common fresh public recheck | 29,884 passed | 29,884 passed |
| Public `flatten=True` encode/decode example | PASS | PASS |
| Independent feature cases | 63/66 | 66/66 |
| Independent preservation cases | 30,014/30,014 | 30,014/30,014 |
| Independent verdict | FAIL | PASS |
| Model calls / Bash actions | 71 / 103 | 89 / 98 |
| Seconds through independent grading / USD | 1,149.30 / 2.9517465 | 1,425.38 / 3.6491880 |

A's broader manual checks found a `test_helper.py` failure before submission.
A edited `helper.py` and passed the rerun. B also ran `test_helper.py` with the
registered suite during solving. `submit_99`, its only submission attempt,
passed a fresh run of the 29,884 registered tests. Both exact patch hashes
matched their public recheck and independent verifier receipts.

B's 29th request returned in approximately 236 seconds and settled normally.
It was the only response over 180 seconds in the pair. A's longest observed
response was approximately 110 seconds. All 160 model requests in the follow-up
settled.

## Decision and limits

B reached full independent acceptance in this comparison. Both observed
patches already passed the registered public suite, and B received no
failed-submission feedback. The single pair cannot establish that the
gate improved feature coverage or explain the additional calls. The longer
timeout accommodated an observed response beyond the earlier limit. The
comparison does not rerun or resolve billing for the previous stopped request.

External evidence under `C:/pt/deepswe-mashumaro-timeout360-045a4d2a/` includes
the approval and scope, `comparison.json`, arm audits and model journals,
the two public rechecks, and separate independent reports.
