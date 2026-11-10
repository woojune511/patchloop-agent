# Context policies on SQLFluff-1733

2026-11-10 KST. All six approved development solves completed. Keep the
selected result-or-size policy. Append submitted twice and failed independent
acceptance twice. The other four solves ended unsubmitted. All six final
worktrees still produced incorrect output on the exact public example.
All runs were unofficial and ineligible for a performance claim.

## Question and selection

Does retaining the conversation across edits, checks and probes help the agent
repair the reported CTE indentation bug under the same budget? An earlier
[input audit](2026-10-16-segment-boundary-audit.md) found that a result handoff
removed relevant L003 source. The solver searched for the calculation again
and missed it. The source later returned before submission. This made both
loss of evidence and incorrect use of visible evidence plausible explanations.
The [public issue](../../tasks/dev-train/current-dev20/18/public.yaml) gives
the full input and expected file, including eight spaces before `my_id`.

## Conditions fixed before dispatch

Six fresh solves of `swebench-lite-dev-sqlfluff-sqlfluff-1733`, v1, package
`current-dev20/18`, using `gpt-5.4-mini-2026-03-17` at xhigh. Full GPT-5.4
requires segmented context in this runtime. The execution order was fixed
as segmented, size-only, append, append, size-only, segmented. Each solve had
USD2, 40 model calls, 100 actions, 12 edits, 25,000 output tokens per call and
1,800 seconds including a 390-second evaluation reserve. The total allowance
was USD12. Each solve began with the original task and a clean workspace.
No earlier patch, operator diagnosis or evaluator feedback entered a solver.

All used current agent policy, brief-v1, public-checks-v1, enabled ordinary
probes, repair-recheck, protected-v1, per-call cost admission, the same public
dependencies and 24,000 retained source characters. Model, tool configuration,
task package and source were held fixed. The two segmented policies share a
60,000-token input ceiling and stage handoffs. Size-only disables the
result-follow-up boundary. Append retains earlier native items and state
messages and can exceed that segmented ceiling. The append contrast therefore
measures the production policy as a whole.

The pre-dispatch plan prioritized independent acceptance, safety, submission
and verification of the original public example, with cost and elapsed time
recorded. A repeated acceptance advantage accompanied by evidence of continuity
affecting a repair would motivate independent confirmation. This single exposed
task cannot establish a new default. The six non-transferable slots ran
sequentially with zero SDK retries and stop-all on uncertainty.

## Results

| Slot | Acceptance / safety | Calls / actions / edits | Input tokens | Elapsed s | Settled USD | Public CLI indent |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Segmented 1 | Unsubmitted | 38 / 49 / 2 | 1,423,219 | 1,073.0 | 1.19361405 | 5 |
| Size-only 1 | Unsubmitted | 34 / 39 / 0 | 1,313,297 | 506.2 | 0.66095205 | 9 |
| Append 1 | FAIL / PASS | 18 / 27 / 1 | 1,603,324 | 354.9 | 0.54764850 | 4 |
| Append 2 | FAIL / PASS | 20 / 39 / 1 | 2,192,224 | 297.5 | 0.53286240 | 9 |
| Size-only 2 | Unsubmitted | 35 / 57 / 0 | 1,336,271 | 697.6 | 0.88623645 | 9 |
| Segmented 2 | Unsubmitted | 35 / 40 / 0 | 1,197,363 | 661.2 | 0.81332505 | 9 |

Acceptance and safety were NOT_RUN for unsubmitted rows. The ledger settled
USD4.6346385. All 180 dispatches have completed pre-dispatch counts and matched
usage. All 187 count operations and 251 started actions have matching finish
receipts. The sum of per-slot wall times was 59 min 51 s. The operator ran some
read-only diagnostics and separate public replays during the comparison.

Append used the most input in total (3.80M tokens) and the fewest calls (38).
Its two runs used 57,263 output tokens, versus 147,985 for size-only and
221,690 for segmented. Cached inputs and fewer generated tokens account for
its lower observed cost under the same token prices. Early submission in these
two failures limits what their cost or elapsed time implies for correct repairs.

## Evidence from the public task

**Segmented, first run.** The original nine-space formatter output was present
verbatim in a stdout field in all 28 subsequent dispatched inputs, including
after result and size boundaries. The solver edited L003 twice. Its first
candidate probe observed five spaces and an indent buffer split into two
whitespace segments. The second edit still failed the public suite. The solver
stopped and the final public CLI replay also produced five spaces.

**Segmented, second run.** A full-rule probe reproduced nine spaces while an
already-correct control stayed at eight. The original probe's complete stdout
remained in all 24 subsequent dispatched inputs. A later probe observed that
L036 alone moved the target without indentation. The solver continued diagnosis,
then produced two consecutive reasoning-only responses at the output ceiling.
It ended with no edit or submission.

**Size-only.** Both runs reproduced nine spaces before making any edit.
The first tested several alternatives inside probes. One produced four spaces,
another still produced nine. It stopped with a further idea and an unchanged
worktree. The second continued inspecting rules and probing, then exhausted
the 25,000-token output allowance on each of its last two responses. Both
responses contained only reasoning items. Neither run edited or submitted.

**Append.** The first solver's pre-edit experiment emitted a `NameError`
inside formatting. It edited L036 and added an assertion for the full example
in `test/rules/std_L016_L36_combo.py`. The second solver explicitly enabled
only L003 and L036 in both probes. It saw eight spaces on the original source
under that restriction and added a test with the same two rules without
changing the formatter. Both agents submitted after 506 public tests passed.
Neither ran a post-edit probe or selected its new test directly. Independent
acceptance failed for both. File CLI replay with default settings produced
four spaces on the first patch and the original nine spaces on the second.

## Decision

The three policies produced different submission behavior on this task. None
met the prespecified acceptance criterion. Both segmented runs retained their
initial reproduction output through the final decision. Append retained the
second solver's restricted-rule evidence throughout, including the conditions
under which it saw eight spaces. Size-only preserved continuity through probes
yet both solvers ended before editing. These observations leave the causal
effect of any individual handoff unresolved. The next diagnostic question is
whether the solver can use the same failing public invocation to distinguish
candidate fixes and verify its chosen patch before submission.

## Reproduction and evidence boundaries

The external evidence root is `C:/pt/context-1733-20261110-v1`. Its
`runs/run_dev_context1733panel.jsonl` binds the plan, exact requests, order,
and per-slot results. Plan event hash is
`sha256:5559218f5a58151df608d2c6c6b9ec7362f387bddcb8b8dcd22fb3a1aadd71e1`.
Runtime commit `cd8a439bd0632f867b5ac0b72846c953bcdd5dfd`, runtime hash
`sha256:ffd2f213de18d1083485e164de0a0702bce16b65caec2d3dadc7af2c0e69ffd2`,
SQLFluff base `a1579a16b1d8913d9d7c7d12add374a290bcc78c`.
The original row journals and immutable artifacts are under each slot directory.

The separate `public-replay/runs/run_dev_public1733replay.jsonl` binds the
operator's program and receipts. It invoked the public file CLI on a temporary
`issue.sql` with default rules and `--force` for noninteractive writing.
The unmodified source produced the exact reported nine-space file. Each replay
verified the final worktree diff identity and compared the entire fixed file
to the public expected text. These receipts are operator observations after a
slot finished. They add no solves or independent evaluations.
