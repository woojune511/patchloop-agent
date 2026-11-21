# Current status

Updated: 2026-11-21. Source owns behavior; historical reports are evidence, not a queue.

## Active decision

Keep full-solving `review=none`. The completed
[SQLFluff feedback pair](history/2026-11-21-mini-feedback.md) started both arms from
the same candidate and gave only B a verified public regression check and failure.
Both reached the prepared 16-call limit without explicit submission. A continued
source exploration without a source-edit command. B revised the candidate, passed
the supplied assertion in its own environment and created a patch file, but did not
complete the submission protocol. No final independent checks ran for either arm.

This is evidence of feedback being used in a local revision/recheck sequence, not
an accepted repair or a demonstrated comparative quality gain. The unresolved
question is whether that sequence can reach submission and independent checks
within an appropriate bounded solve allowance. The 16-call diagnostic was below
the standard 40-call baseline; its completion limit prevents the planned repair
comparison. More calls do not guarantee success or authorize an automatic retry.
No solving policy, finish gate or memory mechanism is adopted.

The prior [fixed-pool SQLFluff selection](history/2026-11-20-mini-selection-b-followup.md)
established a valid regression check for one patch. The
[pydicom high-effort comparison](history/2026-11-20-mini-selection-pydicom-high-comparison.md)
showed no selection advantage for the candidate table. Selection stability,
end-to-end repair gain and transfer remain open. The
[November investigation index](history/2026-11/README.md) retains the completed
baseline, review and selection investigations.

## Working baseline

Start new agent development from the pinned mini-SWE-agent loop, as requested on
2026-11-19. Keep isolation, resource/accounting limits, external journals and
independent evaluation around it. Previous PatchLoop solving policies are not
automatically carried over.

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Upstream DefaultAgent, SWE-bench prompts, linear history and bash interface.
- Entry point: `python -m diagnostics.mini_swe --request <request.json>`.
- One fresh checked-in dev-train task per invocation; no resume or automatic replay.
- Explicit model, source, upstream checkout, existing image/evaluator inputs and state root.
- Selected baseline: gpt-5.4-2026-03-05, xhigh, desired output ceiling 25,000.
- Standard limits: 40 model calls, 100 bash actions, 1,470 solver seconds; no edit cap.
- Bash only in the isolated public-task container; no host mounts, credentials,
  private evaluator inputs, Docker socket or network access.
- Explicit agent submission precedes cleanup and independent grading. A call limit
  does not authorize host-side patch capture or grading an unsubmitted working tree.
- Runs remain official=false and claim-ineligible. Cross-run memory, held-out tuning
  and claim execution remain disabled.

See [execution contract](../.agent/mini-swe.md), [operations](operations.md) and the
[transition record](history/2026-11-19-mini-swe-start.md). The registered-tool
`dev`/`repair` commands remain available for compatibility; their gates, context
policies and recovery contracts are not the new improvement baseline. The earlier
intermittent legacy transaction failure remains unresolved.

## Execution boundaries

All paid scopes are closed. The feedback pair settled USD0.6806095 from its USD2
cap; all 32 dispatches and 72 bash actions have complete receipts, and both
containers were removed. The earlier, separate SQLFluff selection timeout still
has unknown billing; it is not part of this pair's known cost.

Unused funds and prior approvals do not authorize further attempts. Live work
needs an exact task/model/credential/repeat/cap scope. Count immediately before
dispatch, use zero retries, and stop on count, transport, billing or cleanup
uncertainty. Never pull/build evaluator images automatically.

Keep historical reports and run artifacts immutable. Private tests/reference
patches stay outside the solver. Public checks, scripted integration and native
acceptance are distinct evidence. The feedback pair has no independent final
public grades and native acceptance is NOT_RUN. Registered-tool safety is NOT_RUN
for mini; container isolation evidence is reported separately.
