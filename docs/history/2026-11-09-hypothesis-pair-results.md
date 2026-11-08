# Optional independent diagnoses: two-task live result

2026-11-09 KST, CLOSED. Development-exposed dev-train only; official=false,
claim-ineligible. **Keep the existing serial policy as the default.** SQLFluff
failed independent acceptance in both arms; pydicom passed in both. The editor
had the option to request two diagnoses on eight pre-edit SQLFluff turns and
three pydicom turns, including the first edit decision in each. It never
requested them. This measures the optional policy as offered; it does not
measure the quality of independently sampled ideas or selection between them.

## Fixed comparison and receipts

[Question and adoption criteria recorded before execution](2026-11-09-pre-edit-hypotheses.md).
A is the existing loop; B offers `independent-pair-v1`. Within each task the
request differs only in policy and external state root. Both use the same
pinned public source, dependencies, model (`gpt-5.4-2026-03-05`, xhigh),
25,000-token output ceiling, 40 model calls, 100 actions, 12 accepted edits,
1,800 s including a 330 s evaluation reserve. Same registered checks and isolated
evaluation. One fresh draw per arm, in order A16, B16, B9, A9. No previous
operator diagnoses, patches or private results entered any solver run.

| Row / task | Independent acceptance / safety | Final public check | Calls / actions / edits | Active s | Settled USD |
| --- | --- | --- | ---: | ---: | ---: |
| A16 SQLFluff1517 | FAIL / PASS | 167 passed | 17 / 30 / 2 | 870.142 | 1.851795 |
| B16 SQLFluff1517 | FAIL / PASS | 167 passed | 17 / 27 / 2 | 766.806 | 1.501465 |
| B9 pydicom1694 | PASS / PASS | 27 passed | 10 / 16 / 3 | 293.743 | 0.6397105 |
| A9 pydicom1694 | PASS / PASS | 27 passed | 14 / 23 / 2 | 354.267 | 0.849561 |

All four submitted once. All recorded `unverified_delivery`: no accepted
original-versus-candidate reproduction was bound at submission; an independent
acceptance receipt is a separate result. Each of 58 generations has a distinct
completed pre-dispatch count and a settled cost. No outstanding actions, scope
changes, retries or replacements. A16 had one settled output-limit response;
a subsequent ordinary decision continued the run. Each row stayed within the
approved USD4. **USD4.8425315 of USD16** spent; invocation closed after
2,296.600 s (38 min 17 s). A totaled USD2.701356, B USD2.1411755. With zero
sample invocations and one attempt per cell, the difference in cost or elapsed
time is not an estimate of the cost or speed of parallel reasoning. The host
also ran local tests during part of the panel.

## What the solver actually did

**SQLFluff.** Both solvers found the delimiter matcher and preserved an already
matched prefix on several early returns. A added a grammar test of an adjacent
double delimiter with trailing delimiters allowed. B added a linter test of
normal and doubled semicolons and also preserved full input at two unmet-minimum
returns. Each first patch broke the same existing no-trailing case. A corrected
both the return behavior and its new test; B ran 15 targeted tests (one failed)
before correcting its return behavior. Their final ordinary probes exercised
the public doubled semicolon and a normal control, not the grammar option
combinations below. B proposed a probe in a mixed read/action batch before its
first edit; it was rejected by the ordinary tool contract and was not an
executed observation. Neither solver identified the private reason for failure.

**Pydicom.** The public issue itself suggested moving element retrieval into an
existing exception handler. Both did that. A's first original-source probe used
default validation and the bad value was converted without exception. Its new
strict test initially expected the wrong exception class. After correcting the
test, a candidate probe still left validation at its default and its assertion
failed. A then set `reading_validation_mode = RAISE`: unsuppressed conversion
raised `ValueError`, and suppression omitted the bad tag while keeping a normal
IS value of 7. B's first test did not force strict validation; the first correction
exercised the exception but expected the wrong type. The next correction passed;
its strict candidate probe observed an invalid element omitted and a valid
element serialized. The paired diagnoses were not involved in either repair.

**Was the relevant source even available?** An operator reconstructed what the
samplers *would* have seen at the actual B first edits, without dispatching a
model request. SQLFluff retained 24,000 source characters including the entire
`delimited.py` span 45–251 with the trailing/minimum branches; pydicom retained
14,043 including `dataset.py` 2458–2525. This rules out absence of the changed
function from those specific snapshots, not misunderstanding of the function.
Journal: `run_dev_pair_actual_opportunity`; terminal event
`sha256:1ed4e1738300703cbff742ea4da0ee96c52ff9f832b873dab05ba01b19a95c29`.

## Public comparison of the submitted SQLFluff patches

After the paid panel closed, a separate operator replayed the existing
[public October delimiter diagnostic](2026-10-30-sqlfluff1517-public-contract-diagnosis.md)
on the exact original and both submitted patches in fresh workspaces. Same pinned
source and already-installed image, same public API/grammar/CLI program; the
old test-collection section was excluded. No provider or independent evaluator
was invoked. The loaded grammar file's hash was checked in each condition.
Each program completed without timeout, truncation or cleanup failure.

| Public case | Original | A16 | B16 |
| --- | --- | --- | --- |
| Single terminator or two valid statements | Raw preserved, parses | Same | Same |
| Adjacent semicolons, including final newline, or a space/newline/comment between them | Parse and lint raise token-loss RuntimeError | No exception, raw preserved | Same as A |
| Exact CLI stdin: adjacent or space-separated semicolons | Exit 1 with traceback | Exit 65 with parse violation, no traceback | Same as A |
| `bar..`, trailing forbidden | No match, loses prefix | Matches `bar.` | Matches `bar.` |
| `bar..`, minimum 3, trailing allowed | No match, loses prefix | Matches `bar.` despite minimum | Same as A |
| `bar.bar`, minimum 2 | No match, loses prefix | No match, loses prefix | No match, preserves full input |
| Valid `bar.bar` or allowed `bar.` | Matches, preserves input | Same | Same |

These are broader repairs than the earlier patch that still crashed on
whitespace. They also demonstrate a remaining public defect: keeping consumed
text by declaring a partial match can bypass required grammar options. B really
did preserve the full input on one additional minimum-count failure. Both
patches still accepted a prefix in the adjacent/minimum case. Neither the exact
private failing assertion nor the contribution of B's unused sampler is known.
The issue itself left ignoring a duplicate versus a normal parse violation open.

## Decision and next question

The predeclared adoption condition required an independently proposed distinction
that changed an actual repair, an improved independent verdict and no regression.
Neither the first nor the second occurred. Keep the feature opt-in, with no
rollout, model router or automatic paid follow-up. One draw on two exposed tasks
cannot establish whether more reasoning, a different model or a mandatory branch
would help. The treatment did change what the editor was offered, so differences
in its ordinary actions cannot be attributed to sampled diagnoses.

The most informative next comparison would isolate the decision the live pilot
never exercised. Freeze SQLFluff's actual first-edit public context and compare
an ordinary diagnosis with two required independent diagnoses, using the same
model and total allowance. Look for a proposed *public input with different
predicted match outcome or preserved input*, then check which prediction holds
before considering another end-to-end panel. Keep the known operator cases out
of solver inputs. This is an unanswered question, not a scheduled run.

## Scope, validation and artifacts

- Frozen commit `3d80c22930a02a0f54a9f39663f4151cc0fedd80`;
  runtime `sha256:ffd2f213de18d1083485e164de0a0702bce16b65caec2d3dadc7af2c0e69ffd2`;
  manifest `sha256:7d297c6e777b502db81bcf6716512d629edbed105b4ffb3d0e379b8e53dd0ef6`.
  Human approval and local-only image preflight were recorded before the panel.
  Credential contents are not recorded.
- External root: `C:/pt/hypothesis-pair-20261109`. `results.json` maps all
  four run, action and patch IDs to receipts. Content-addressed operator summary:
  `sha256:fe2668c8645da9cf44ad8a3dbdfe466e51eb80cbdb5097e525481a8e421316ca`.
  Panel journal: `runs/run_dev_hypothesis_pair_panel.jsonl`. Public replay:
  `public-replay/cases.json`, hash of the stored summary
  `sha256:2e5af064d9c3a5f2ee977ffaf5210c0bd99af925ad52db057f7d09f7c49818e1`.
- Focused local checks: 13 passed in 30.78 s. Fast suite: 1,290 passed, one
  skipped. Ruff passed. The scripted CSV A/B reached isolated evaluation with
  the same passing patch in both arms; its provider calls were simulated.
- Full Windows suite: **7,307 passed, 23 skipped, 307 failed, 197 errors**;
  it is not green. Retesting all 504 failing node IDs on the exact unchanged
  parent `6b50640f4bf1ce9117fb86b813a6a0bfe3df7351` yielded 304 failures,
  197 errors and 3 passes. Replaying those three individually as a group on
  both commits gave the same two file-transaction admission failures and one
  pass on each. Other recurring parent failures include obsolete tool-contract
  expectations and journal fixtures missing their verification cache. This
  found no reproducible new failing node; it does not certify the full suite.
  Comparison receipts: `C:/pt/tmp/hp1109-basefails.xml`,
  `hp1109-parent3.xml`, `hp1109-focus3.xml`.
