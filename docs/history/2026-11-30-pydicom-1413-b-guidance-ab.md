# pydicom #1413 checked submission prompt comparison

2026-11-30 KST. Closed, `official=false`, claim-ineligible.

## Question and scope

The [historical mini trajectory](2026-11-30-pydicom-1413-mini-submission.md)
fixed writing integer lists and left the reported binary-input path broken.
This follow-up asked whether the conditional reproduction-evidence paragraph
changes test selection or issue repair when both solvers use checked submission.

The current runtime at `251e5b25` used the committed template from `78147945`
for the original B and its current template for the guidance B. A provider-free
check verified identical first requests after removing the new paragraph.
The first live generation requests matched their respective preflight
envelopes before dynamic output reservation. Both started fresh on public
base `f909c76e31f759246cec3708dadd173c5d6e84b1`, with the same source archive,
mini revision, image, task, registered checks and independent evaluation.
Neither solver received the prior patch, diagnostic probes or private tests.

The approved serial pair used `gpt-5.4-2026-03-05` xhigh, 80 model calls,
100 actions, 1,470 solver seconds, and a 360-second response timeout per
arm, at USD 4.00 per arm and USD 8.00 total. There was one fresh solve per arm.

## Results

| Outcome | Original B | Guidance B |
| --- | --- | --- |
| First observation that `0x5c` in `OL` bytes causes `MultiValue` | Request 10 | Request 13 |
| First submit and registered checks | PASS, 212 tests | PASS, 212 tests |
| Independent public byte save/read plus controls | PASS | PASS |
| Native evaluation | PASS, 304/304 | PASS, 304/304 |
| Source files in final patch | 1 | 4 |
| Model calls / Bash actions | 44 / 48 | 53 / 53 |
| Seconds through native grading | 265.98 | 306.28 |
| Settled USD | 0.9062265 | 0.9405410 |

The original B's request 10 probed assignment and `save_as` across VRs.
The guidance B's request 13 checked the assignment state, then request 31
confirmed the split using bytes derived from the array type in the report.
Both stopped splitting the affected raw bytes at `DataElement.value` and
passed the same external save/read byte-preservation assertion. The original
B confined its change to the setter's exception list. The guidance B also
changed binary representation and explicit VR handling in other code paths.
Registered and native tests passed on both exact submissions. Neither
solver received a failed-submission response.

The 97 requests all settled at USD 1.8467675. Solver, check, public replay
and native cleanup were confirmed. External evidence is under
`C:/pt/pydicom-1413-b-guidance-ab-d72e04/`, including the frozen scope,
first-request comparison, journals, audited actions, patches and replay.

## Decision and limits

The original prompt also led to an issue-shaped diagnosis in this pair.
This comparison supplied no observed correctness or test-selection advantage
for the additional paragraph on this case. The guidance run took more calls
and submitted a broader patch. One serial pair on a previously inspected row
cannot attribute those differences to the instruction or establish equivalence.
No additional run or runtime change was made on the basis of these outcomes.
