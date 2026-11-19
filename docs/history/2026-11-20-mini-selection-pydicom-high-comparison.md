# Branch-first A and compact B at high effort

The [compact high B pair](2026-11-20-mini-selection-pydicom-table-high.md)
completed two qualifying selections. This follow-up ran the existing
branch-first A instruction at the same effort to determine whether the table
changed selection outcomes when both conditions receive the same budget.

A used the archived branch-first A request with only `reasoning.effort`
changed to `high`. Both conditions used the same GPT-5.4 snapshot, frozen
pydicom-1694 patch, ten existing inputs, recorded original observations,
12,000-token output limit and 360-second response timeout. The new scope
authorized two A generations and two counts, USD0.25 per generation and
USD0.50 total. The comparison uses the completed B pair from its earlier
scope. No B generation or new semantic input was added. Preflight confirmed
the exact A change, identical provider settings to B and the two-call plan.

## Observed comparison

| Condition | Qualifying selections | Reasoning tokens per call | Response seconds per call | Generation cost |
| --- | ---: | --- | --- | ---: |
| A: branch-first, `high` | 2/2 | 1,747 / 1,491 | 34.599 / 28.709 | USD0.060988 |
| B: compact candidate table, `high` | 2/2 | 5,171 / 4,504 | 97.610 / 83.865 | USD0.205415 |

All four selected C08, setting `suppress_invalid_tags=False` on a dataset
whose tag retrieval raises `ValueError`. Both prompts grounded the required
propagation in the public test for the suppression flag and the method's
docstring. Assertion order differed between the conditions, but both checked
the same exception type and absence of a normal return. Within each condition,
identical probe bytes allowed one replay per source. All assertions passed on
original and candidate. The candidate handler executed at line 2502 after
the retrieval error and re-raised at line 2504. Both conditions therefore
selected a check that preserves the original expectation on the changed route.

B records the paired paths and exclusion reasons, including the distinction
between C08 and C10. A supplied the qualifying check without that comparison
artifact. There was no observed selection advantage for the table. A used
1,989 and 1,736 total output tokens, versus 6,393 and 5,997 for B. A had 2,816
cached input tokens per call, while B had none. The two sequential scopes
and small sample limit attribution of the observed time and cost differences.
The result leaves selection stability across other inputs and tasks unresolved.
Keep `review=none` for full solving.

## Accounting and evidence

The new A scope settled USD0.060988 and took 76.241 seconds including replay.
The B cost in the comparison is historical for this follow-up. Both A replays
confirmed cleanup, billing is known, and the A scope closed after its two
generations. Native grading was NOT_RUN. The evidence is official=false and
claim-ineligible.

Evidence root `C:/pt/mini-pydicom-select-branch-high-20261120` contains the
scope, exact A request, validation, responses and shared replay. Runtime
commit `60c14409`. Canonical SHA-256 values:

- Scope `ad6c5ce67c997a493bf15c8fccd4c8013bb3f5ae0ff7a736907978b6670ceebb`.
- Terminal summary `4a4d3db9f8ea0b157da938f2d49b97b15ddbb15b1ee8529cf5b55afef93983a6`.
