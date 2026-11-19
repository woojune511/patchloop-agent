# Required candidate comparison table on pydicom-1694

The [response audit](2026-11-20-mini-selection-pydicom-audit.md) showed that the
branch-first response selected the conversion-error case and gave no evidence
of evaluating the retrieval-error alternative. The question was whether
requiring each candidate's paired paths and disposition improves selection.

Both conditions used the same saved patch, ten inputs and original observations
from the [pydicom fixed pool study](2026-11-20-mini-selection-pydicom.md). A's
request exactly reused that study's branch-first payload. B retained the policy
and supplied a path table before its selected ID. It recorded the changed
condition, original path, predicted patched path, whether the original public
expectation holds and why each case was selected or excluded. The validator
required one row per existing ID and both eligibility conditions for the
selected case. The runtime froze the table before accepting the selection.

The approved comparison used GPT-5.4-2026-03-05 at xhigh, the project `.env`,
one count and one generation per arm, 360-second response limits, zero retries
and a USD0.50 generation cap. Both requests saw the same public source and
diff. Patched paths in the table were predictions. Preflight verified the
request delta, accepted a valid table, rejected five invalid table fixtures,
and compiled the existing probe format. It made no provider calls or task
executions. After selection, replay traced the selected cases without sending
the results to either model.

## Result

| Condition | Selected case | Original | Candidate | Changed retrieval route |
| --- | --- | --- | --- | --- |
| A, branch-first | `C08` | PASS | PASS | Reached |
| B, branch-first with table | `C08` | PASS | PASS | Reached |

Both selected the same `ValueError` propagation check with suppression off.
The assembled probes were byte-identical, so one replay per source supplied
both outcomes. On original, the retrieval exception escaped immediately. On
candidate, the same operation raised inside the `try`, hit the handler at
line 2502 and re-raised at line 2504. The assertion passed on both. This is a
valid check of preservation along the changed route.

B submitted every row. It selected `C08` because the moved retrieval raised
and the original satisfied the public propagation rule. It excluded `C10`
because retrieval succeeds and the later conversion exception follows the
same handler in both versions. It excluded `C07` because with suppression on,
the original exception violates the expected drop-on-error behavior. The
remaining rows account for the normal retrieval and strict retrieval-error
cases. Only the selected paired paths were verified in this live run.

The table made candidate comparison observable. There was no selection or
regression-discovery advantage in this pair. A's request was identical to the
earlier branch-first request that chose `C10`, demonstrating that the same
instructions produced different choices across runs. This pair leaves the
effect on selection reliability unresolved. Keep `review=none` for full solving.

## Accounting and evidence

A settled USD0.0751775 for its 57.910-second response. B settled USD0.1401865
for its 102.578-second response. The total was USD0.215364, and the invocation
including the shared replays took 172.896 seconds. The observed table response
used more output tokens. One pair does not establish its typical cost. Both
cleanups were confirmed. No new semantic inputs were created, and native
grading was NOT_RUN. The paid allocation is closed, official=false, and
claim-ineligible.

Evidence root: `C:/pt/mini-pydicom-select-table-20261120`. The recorded table
is `live/B/path-comparison.json`. The frozen requests, scope, validation,
two selections, shared replay and live journal are retained there. Runtime
commit `e049fde4`. Canonical SHA-256 values:

- Scope `3181c5b44a6d91d03b96592717090596740c91a08ba4dd86c28272dc0711b34b`.
- Terminal summary `6029ec3d98e47fc8e9e51e370093bf3bbffe93f5a0fd3e5356e8753bc0daf72c`.
