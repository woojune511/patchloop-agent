# Two independent diagnoses before the first edit

2026-11-09 KST. Development only; official=false. This is an opt-in experiment.

## Question and alternatives

Can two independent readings of the same public evidence expose a different repair
and help the single solver choose it using an observation? In the
[October 30 run](2026-10-30-contract-guidance-3916-results.md), SQLFluff1517's
five probes stayed on adjacent semicolons; pydicom1694's initial WARN-mode checks
did not distinguish the repair. A different explanation may never be generated,
selection may ignore a useful explanation, or the two explanations may be
indistinguishable with the available evidence. Missing source, a wrong regression
test, or insufficient time to finish also need not improve with extra inference.

Earlier [candidate comparison](2026-09-26-independent-candidate-comparison.md)
and [verification roles](2026-10-22-verification-role-results.md) did not establish
a benefit. This variant changes **when and how** an alternative is used: one
optional comparison after source inspection and before any edit, with ordinary
registered public probing. No second editor, special task hints, private
feedback, cross-run memory, model routing, or extra budget.

## Fixed comparison before execution

- A uses the current serial loop; B changes only `hypothesis_policy` to
  `independent-pair-v1`. Both start clean from the same public task and pinned
  source/dependencies. Use dev-train 16 (SQLFluff1517, prior failure) and
  9 (pydicom1694, prior pass with initially weak probes), once per arm. Use
  A then B on 16; B then A on 9. These are development-exposed cases.
- Proposed live scope: `gpt-5.4-2026-03-05`, xhigh, 25,000 output tokens,
  project `.env`; four fresh attempts total. Per attempt: USD4, 40 model calls,
  100 actions, 12 accepted edits, 1,800 seconds including 330 for evaluation;
  invocation-wide maximum USD16. No transfers, replacements, or resumption.
  Count before dispatch, zero SDK retries, stop all on counting, transport,
  billing or cleanup uncertainty. Do not start Docker or obtain images automatically.
- Both arms use current/brief-v1, segmented-v1/result-or-size-v1, public-checks-v1,
  ordinary probes, repair recheck, protected inspection, per-call cost admission.
  Both independent proposals are real decision calls within B's existing limits.
  They run in sequence with identical isolated inputs so one accounting owner
  can stop before the next dispatch; this pilot makes no parallel-latency claim.
- Record independent task acceptance, regressions/safety, delivery, cost and
  elapsed time for both arms. In B trace whether the option was used, whether
  there were materially different predicted outcomes, what was actually observed,
  which repair the final diff implemented, and what a later public check established.
  Equivalent predictions, unanswered questions, and failed probes are valid outcomes.
- Retain for a larger dev-train comparison only if a useful distinction changed
  an actual repair, a paired independent acceptance improved, and neither the
  control nor safety regressed, within the fixed caps. Otherwise keep the default;
  do not infer a win from tool counts, submission, or two scripted proposals.
  One draw per arm is diagnostic, not an accuracy estimate or a causal claim.

The model-free comparison uses the existing CSV smoke task with scripted replies
and trusted local probe programs. It tests isolation, real tool delivery and
completion behavior; it cannot test reasoning quality. Live execution is separate.

## Implemented and exercised locally

The optional tool is offered only after public source inspection, on an untouched
workspace with four spare exploration decisions/actions. It can be bypassed.
The two samplers see only the same frozen task and bounded observed source. The
editor then either runs a new registered public helper or records why the
predictions cannot be distinguished. The actual stdout/stderr, error status and
diff identity accompany the diagnoses through repair and submission. An invalid
diagnosis releases the editor; an inconclusive probe grants no completion credit.
All four decisions use the ordinary journal, tool slots and cost ledger.

In the scripted CSV pair, both arms submitted the same patch and passed isolated
task acceptance; mock safety was NOT_RUN. A used 4 model turns / 5 actions, B
8 / 9, zero provider cost for both. On the unedited parser the registered helper
actually returned two rows for one quoted multiline record. The scripted editor
consumed that observation before editing; it remained explicitly historical after
the edit. Both blind input artifacts had hash
`sha256:7cf9a04516eb6cae49adb394994f7e5090480792f8009e6421e864cf4d67eaac`.
Journals: `C:/pt/tmp/hyp1109g/popen-gw0/test_same_budget_baseline_and_0`,
A `run_dev_10aab5bd658a41e2`, B `run_dev_f3e5a864ed7f4db3`.
Active time was 6.7s / 10.1s in this concurrent local test, not a model latency estimate.

Separate tests cover an invalid first diagnosis, nonzero probe exit, equivalent
or untestable alternatives, low call budget and restart after saving the first
diagnosis. A simulated provider verified identical counted request hashes and
distinct count/dispatch receipts with no peer ciphertext. The panel dispatcher
stops before the next arm on uncertainty. Keep A as the default. No live
quality result follows from these fixtures.
