# DeepSWE mashumaro A/B stopped at the model response timeout

2026-11-29 KST. Closed, `official=false`, claim-ineligible. A ran once and
stopped. B was not dispatched. Final billing is unknown for A's last request.

## Question and scope

The [provider-free A/B](2026-11-29-deepswe-mini-windows-transport.md) verified
long-command transport, public checks, and submission on the exposed DeepSWE
v1.1 development task `mashumaro-flattened-dataclass-fields`. The live pair asked
how default mini and checked submission performed from the same original base.

Execution used `e83bc385`, mini-SWE-agent v2.4.6, the prepared public base and
cached pinned image, `gpt-5.4-2026-03-05` xhigh, and `review=none`. The user
approved one fresh A and one fresh B, serial, at USD 8.00, 100 model calls, 150
actions, and 2,400 solver seconds per arm. The USD 16.00 total cap allowed no
retry or transfer. Both arms were bound to the same public check and projection.
The planned common postchecks covered the registered suite, the public flatten
round trip, and independent feature and preservation counts on submitted bytes.

## Observed outcome

Record inspection confirmed the shared public task text in A's first actual
model request. A completed 35 Bash actions. The longest script was 233 UTF-8
bytes. Requests 1–19 returned and settled at USD 0.448826. Request 20 was counted
and dispatched at 23:28:18 KST and recorded `APITimeoutError` 180 seconds later,
at the configured provider response deadline. The host captured neither a
response nor usage for that request. A ended after 370.08 seconds without an
explicit patch submission. Solver cleanup was confirmed.

The stop rule prevented B from starting after the billing uncertainty. Neither
mode has a live patch, public-check result, or native result in this comparison.
The preflight transport observations remain a separate record.

## Decision and limits

The observed blocker was the per-request response deadline. A was below the
approved run-wide time, action, call, and settled cost limits. The pair supplies
no comparison of repair behavior. Examine response-time handling before another
paid scope and keep count, cost reservation, zero SDK retries, and stop-on-
uncertainty semantics in that investigation.

External evidence under `C:/pt/deepswe-mashumaro-live-ab-20117bce/` includes
`scope.json`, `authorization.json`, `comparison.json`, `audit-A.json`, and A's
model and environment journals.
