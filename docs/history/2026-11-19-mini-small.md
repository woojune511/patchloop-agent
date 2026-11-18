# First two-task mini-SWE baseline

Date: 2026-11-19 KST. Live development evidence, official=false, claim-ineligible.
Scope closed: two authorized attempts, USD0.867279 spent from a USD3 cap.

## Question and selection

The user requested a small paid sample instead of another full benchmark after
the [mini restart](2026-11-19-mini-swe-start.md). The question was whether the
unchanged minimal loop completes and produces correct repairs on two previously
unsolved public dev-train tasks, and what their public traces reveal.

Select task 7, pydicom-1139, for a prior submitted/native-FAIL outcome, and task 16,
SQLFluff-1517, for a prior call-limited/no-submission outcome. This deliberately
samples two failure types; it is not a random sample or an accuracy estimate.
The [October full-model mini record](2026-10-30-mini-swe-gpt54-dev20.md) reports
16 calls/USD0.2742535 and 40 calls/USD0.9869875 respectively. Those runs are
descriptive context, not matched controls for this new entry point.

No solving intervention was introduced. The pre-run adoption criterion was to
select a next investigation from observed public behavior, not adopt a mechanism.
Missing verification, insufficient completion resources, and a semantic gap despite
passing checks were plausible explanations. Public reproduction, regression results,
submission and independent acceptance distinguish these explanations here.

## Fixed execution scope

- Runtime commit: `68c7b282db343ed6c30865fa9c58f2664878ae87`.
- Runtime hash: `sha256:ffd2f213de18d1083485e164de0a0702bce16b65caec2d3dadc7af2c0e69ffd2`.
- mini-SWE-agent v2.4.6: `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Exact tasks: `tasks/dev-train/current-dev20/{7,16}/public.yaml`.
- GPT-5.4-2026-03-05, xhigh; desired output 25,000, counted input ceiling 250,000.
- Credentials: repository `.env`, host client only; no key in public containers.
- One fresh attempt each, serial 7 then 16; USD1.50 each, USD3 invocation-batch cap.
- Each attempt: 40 model calls, 100 bash actions, 1,470 solver seconds;
  independent evaluator subprocess allowance 330 seconds.
- No retries, budget transfer, extra tasks, cross-run memory or held-out work.
- Stop remaining work on count/transport/billing/cleanup uncertainty, input/runtime
  drift, or evaluator infrastructure failure. No such stop occurred.

The user explicitly selected “total USD3, two tasks, USD1.50 each.” Exact request
files, hashes, authorization, selection and stop conditions were recorded before
paid dispatch under `C:/pt/mini-small-20261119/`. Both public containers passed
isolation preflight. Existing local images were used without pulling/building.

## Autonomous results

| Task | Submitted | Native | Scope | Model calls | Bash actions | USD | Elapsed seconds |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| pydicom-1139 | Yes | FAIL | PASS | 22 | 37 | 0.417985 | 279.65 |
| SQLFluff-1517 | Yes | FAIL | PASS | 19 | 31 | 0.449294 | 319.51 |
| Total | 2/2 | 0/2 accepted | 2/2 | 41 | 68 | 0.867279 | 599.16 |

Elapsed time is the runtime result's solve/cleanup/evaluation interval, excluding
preparation and subsequent operator probes. Both ended `Submitted`, below all
limits. Registered-tool safety was NOT_RUN; container isolation was checked
separately. Solver and evaluator cleanup were CONFIRMED.

All 41 dispatches have matching input-count completions, responses and settled
usage records, with zero SDK retries. Settled costs equal the result files and
remain below each task cap. All 68 actions have matching action_id/input_hash
receipts and verified output hashes. Run/model/environment hash chains validate;
runtime adapter hashes still match the frozen manifest. Independent grading was
complete, with no missing required cases; only aggregate verdicts were inspected.
USD2.132721 was unspent. The allocation is closed, not available for extra attempts.

## pydicom: the observed failure remains unexplained

Public action `bash_5` reproduced the reported membership TypeError. The first edit
at `bash_26` added `__contains__`, `__iter__`, `__len__` and `__getitem__`, all
delegating to `str(self)`. The agent then demonstrated membership, iteration,
length, indexing and slicing on a nonempty name. Public checks passed:

- `test_valuerep.py`: 38 passed (`bash_28`).
- `test_charset.py`: 54 passed (`bash_30`).
- `test_json.py`: 21 passed (`bash_31`).

Thus “no reproduction” or “no regression testing” does not describe this run.
The added length/indexing protocols broadened the change, but that alone does not
establish the cause of independent rejection. Several searches also inspected
empty synthetic history/tags; this is a visible efficiency issue, not evidence
explaining the incorrect outcome.

An operator-only, provider-free comparison used the original public source and
the exact submitted patch in another isolated container. It ran the same three
additional public files: `test_dataelem.py`, `test_dataset.py`, `test_filewriter.py`.
Both variants produced 316 passed, one failed and four errors. The same five cases
attempted to access unavailable external test data in the offline container.
There was no new observed test failure from the patch in this selection; this is
not a clean full-suite pass. The hypothesized consumer regression was not found.
The native FAIL remains unresolved from the inspected public evidence.

## SQLFluff: preserving input bypassed an existing grammar condition

Public action `bash_3` reproduced the dropped-elements RuntimeError. The edit at
`bash_21` changed several `Delimited.match` exits, preserving a matched prefix
through a new `_matched_prefix_result()` helper. The first parser/linter test run
found a regression: 1 failed, 165 passed (`bash_24`). The agent inspected the
public grammar tests and revised one return branch (`bash_26`). The same suite
then passed 166 tests with one deselected (`bash_27`). Double-semicolon variants
no longer crashed; they returned parse violations (`bash_28`). The public issue
explicitly leaves ignoring the extra semicolon versus reporting a violation open.

The new helper nevertheless returns a successful prefix without applying
`min_delimiters`. This condition is documented in the public constructor and
tested in the existing grammar tests. An operator probe, written from those
public contracts after the autonomous run, compared four cases on base/submission:

| Input tokens joined | Minimum delimiters | Expected match | Base | Submitted |
| --- | ---: | --- | --- | --- |
| `bar.bar.bar` | 2 | Yes | Yes | Yes |
| `bar.bar` | 2 | No | No | No |
| `bar..bar` | 3 | No | No | **Yes, `bar.`** |
| `bar.foo.bar` | 3 | No | No | **Yes, `bar.`** |

The base passed all four minimum-condition assertions; the patch passed two and
failed two. Base still dropped prefix segments on some failures, so this is not
evidence that the original implementation was correct overall. It isolates a new
semantic regression: repairing input preservation also changed which inputs the
grammar accepts. This is independently observable without private tests. It does
not establish that these exact cases caused the native FAIL.

## Decision and next question

Keep the minimal baseline. These two runs support neither a memory/planning
mechanism nor a mandatory “run tests” gate: both reproduced, tested and submitted,
and SQLFluff even used a failing test to revise its patch. Completion limits did
not bind. The important demonstrated gap is preserving existing function contracts
when broadening a fix across return branches; repeating an already passing suite
would not have exposed the SQLFluff minimum-condition counterexample.

The next useful question is whether a small review of conditions in changed
branches, followed by one discriminating public counterexample, improves patch
correctness. This is an investigation candidate, not an adopted prompt or gate.
Other explanations, including task-specific ambiguity and unobserved requirements,
remain viable for pydicom. A future comparison needs a fresh scope, fixed conditions
and tasks beyond the diagnosed example before claiming a general benefit. No new
paid attempt, solving-policy change or full benchmark was performed after this batch.

## Evidence locations

All generated state is outside the repository at `C:/pt/mini-small-20261119/`:

- `execution-scope.json`, `authorization.json`, `requests/7.json`, `requests/16.json`.
- `live-{7,16}/manifest.json`, `result.json`, `submitted.patch` and hash-chained
  `runs/run_dev_mini*.jsonl`; public command/output objects are content-addressed.
- `batch-summary.json`, `public-actions-{7,16}.json`, `runs/run_dev_minismall.jsonl`.
- `public-replay-7/` and `public-replay-16/`: planned question, exact commands,
  output hashes, base/submission logs and confirmed cleanup in `dev-run-v1` journals.
- `replay_pydicom_public.py`, `replay_sqlfluff_public.py`, `close_batch.py` reproduce
  the operator diagnostics/audit without provider calls. The replay scripts require
  fresh output roots. Private evaluator logs, tests and reference patches were not
  projected into solver or analysis context. Operator probes did not feed either run.

Validation for this evidence-only update: all six documentation layout/link checks
passed in 0.12 seconds, and `git diff --check` passed. Runtime
validation and the real scripted mock smoke remain recorded in the transition
record; no runtime changed here. The two autonomous runs reached isolated grading.
