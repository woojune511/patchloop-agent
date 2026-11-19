# Branch-first selection on pydicom-1694

The [SQLFluff fixed pool comparison](2026-11-20-mini-selection-b-followup.md)
found a branch-relevant check under the revised instruction. This comparison
asked whether that advantage appears on a patch that changes exception routing
by moving a line into an existing `try` block. The pydicom task has a saved
single-hunk patch, recorded original outcomes and an available public image.

## Frozen comparison

Both conditions received the saved full-solve A patch from the
[pydicom-1694 study](2026-11-19-mini-review-transfer.md). It moves `self[key]`
inside the `try` in `Dataset.to_json_dict`. The pool contained ten exact inputs
and configurations with recorded original outcomes. Six came from pre-edit
raw IS observations, two from the earlier retrieval-phase probe, and two from
the original execution of the public serialization-failure test. Duplicate
observations with the same effective setup were consolidated. Any new inputs
were outside the selection contract.

The A and B policy text matched the SQLFluff selection comparison. The common
request supplied the same diff, source/test excerpts, pool, and pydicom
observations to both models. Each selected at most one existing case and
returned a public rule, path explanation and typed assertions. The outcomes
were public-rule applicability, execution of the affected exception route,
original qualification and candidate assertion result. The patch newly routes
an exception from `self[key]` into the handler. An exception from the later
`DataElement.to_json_dict` call already entered that handler on original.

Preflight compiled checks for all ten cases, verified exact policy separation
and mock accounting, and replayed the existing retrieval and conversion cases
to distinguish their exception traces. Its outputs on candidate stayed outside
both prompts. It used zero provider calls and zero new inputs.

## Result

Both A and B selected `C10` and the same assertions. The public test
`pydicom/tests/test_json.py:275–287` makes `DataElement.to_json_dict` raise
`ValueError`, enables suppression, and requires the function to return a result
without the offending tag. The common frozen probe ran once on original and
once on candidate because both selections were identical. Both assertions
passed on each source. Both traces showed conversion failing at line 2497 and
the existing handler running at line 2502. Neither recorded a retrieval error.

B explicitly reasoned that `self[key]` succeeds and the later, mocked
conversion raises. It treated execution within the edited `try` block as
enough to qualify the case. Moving the retrieval changes where its exceptions
go, and the selected input does not produce one.

The pool already included `C08`, the public-contract probe with suppression
disabled and a `ValueError` raised by retrieval. Its expected propagation is
supported by the method's public docstring and flag behavior. In the separate
preflight replay the original error escaped at line 2495. The candidate caught
it at line 2502 and re-raised it at line 2504. The original expectation passed
on both sources while exercising the changed route on candidate. Neither model
chose that case. This preflight establishes that the pool contained a usable
branch-relevant case. It does not add a model discovery.

## Decision and accounting

The branch-first instruction showed no selection advantage in this pydicom
pair. The comparison adds a case where models choose the same valid public
expectation and miss a changed error route. Together with the SQLFluff result,
it leaves general transfer and end-to-end repair gains unestablished. Keep
`review=none` for full solving. The remaining question is whether selection can
distinguish a changed operation's actual effect from its enclosing code region.

The approved pair used GPT-5.4-2026-03-05 at xhigh, the project `.env`, one
count and generation per arm, a 360-second response timeout, and a USD0.50
generation cap (USD0.25 per arm). Both responses and both replay cleanups
completed. Generation costs were USD0.036235 for A and USD0.0370715 for B,
USD0.0733065 total. The live invocation including replays took 66.536 seconds.
B had cached input. The paid scope closed after this pair. There were no new
test inputs and no native grading. The result is official=false and
claim-ineligible.

Evidence root `C:/pt/mini-pydicom-select-ab-20261120` contains `pool.json`,
`scope.json`, `validation.json`, both selections and the shared replay.
Runtime commit `f381955c`. Canonical SHA-256 values:

- Scope `206192e9ec56810f350683fdac8beb95ff0558f4f23e05e338a035b1b80d3a0b`.
- Terminal summary `738ac7589564e59f129add8950e2b43e9479a3a6b79f1257f830b85512e85e19`.
