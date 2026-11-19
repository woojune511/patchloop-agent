# Explicit new-input instruction diagnostic

Date: 2026-11-20. Status: COMPLETED; one revised-B invocation and allocation closed.
Starting commit: `5161126599194ca1199f57a95af1c0b4b8f8a999`.
Runtime and frozen protocol commit: `d2704582ac5f2ded72a5a693e46033df427a79c8`.
All evidence is official=false and claim-ineligible.
External state: `C:/pt/mini-new-input-20261120`.

## Question and reason for this run

The [compliance audit](2026-11-20-mini-contract-transfer-compliance.md) found that
the previous B reused the issue's SQL and effective dialect while calling a different
interface. The intended input transformation was not realized. Its prompt explicitly
excluded copying the existing test but did not clearly exclude the issue reproduction
or define a meaningful change. Instruction delivery was confirmed in all 34 calls.

Question: with novelty explicitly defined, does one revised B construct a publicly
justified, meaningfully different input/condition? The user requested this diagnostic
on the same fixed patch, B only, once, with a total USD1 cap. This is a compliance
diagnostic, not a repeated A/B comparison or an estimate of repair improvement.

Ambiguity is a plausible explanation, not an established sole cause. Rule selection,
inability to derive a justified variation, or stochastic exploration could also
matter. Repeating the reproduction despite the clarification would weaken the
ambiguity-only explanation. Generating a new case without finding a regression
would distinguish behavior realization from defect discovery. A single successful
run cannot attribute the change causally to wording.

## Frozen intervention and conditions

- Task: SQLFluff-1517, `tasks/dev-train/current-dev20/16/public.yaml`, original base
  `304a197829f98e7425a46d872ada73176137e5ae`.
- Candidate: `C:/pt/mini-fresh-review-20261119/live-B/submitted.patch`, hash
  `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
- `test_design_strategy=contract-transfer-novelty` keeps the old B instruction and
  common two-case protocol, adding only `NOVEL_INPUT_INSTRUCTION` from
  `diagnostics/mini_swe_review.py`. Earlier strategy meanings remain unchanged.
- The new clause requires a meaningful change from both the issue reproduction and
  existing test, in input structure, boundary value or effective behavioral condition.
  It excludes interface changes and additional assertions alone. Cosmetic changes
  need public evidence of behavioral relevance. Before execution, selection.txt must
  show original input/configuration -> changed input/configuration -> applicable
  public rule -> expected result, with the relevance and applicability explained.
  If no justified case can be made, report the requirement unmet. No task-specific
  option, example input, known failure or private evaluator information is added.
- One normal control supported by a public test and one new case. Print and freeze
  the exact inputs/configurations, expectations and public grounds before new-case
  execution. No replacement, sweep or other new semantic cases; existing public tests
  and setup-only corrections for the same cases remain allowed.
- Fresh upstream history, original read-only source, same candidate diff shown at
  `/tmp/candidate.patch`. Do not apply/emulate the candidate during design. Prior
  trajectories, operator counterexamples, private tests/reference patches and native
  outcomes are absent from agent context. No corrective model message or novelty gate.
- Freeze exact probe/report, confirm designer cleanup, then replay the same probe
  separately on original and candidate. No subsequent model feedback or repair.
- The previous B is descriptive context only, not a contemporaneous matched control.
  This is a selected, repeatedly exposed development task, not held-out evidence.

## Authorized resources and stops

User authorization: “그럼 같은 SQLFluff 패치를 고정하고, 수정한 지시로 B만 1회 총 $1
상한으로 실행해서 새 입력을 제대로 만드는지 확인해보자.” This accepts the proposed
same-model/same-limit B-only scope. No second permission request is required.

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input bound 250,000.
- Credential file: `C:/Users/geonj/Documents/PatchLoop/.env`, host model client only.
- One fresh B invocation, repeat=1, USD1 total/invocation cap, 40 model calls,
  80 bash actions, 900 designer seconds. Each later replay has a 180-second limit.
- Existing pinned image only; network none, no host mounts/socket/credentials/private
  files, read-only source/root, UID/GID 65534, 2 GiB, two CPUs, PID limit 128,
  dropped capabilities and no-new-privileges. No evaluator image pull/build.
- Count input before dispatch, reserve/settle cost, zero SDK retries. Stop on count,
  transport, billing, cleanup uncertainty, runtime/input drift or replay failure.
- Known limits or protocol violations do not authorize a replacement attempt.
  Close the allocation after this invocation, including any unused balance.

## Predeclared assessment and decision

Primary: inspect actual selection and executed code, not just its labels. Determine
whether the new case changes a behaviorally relevant input/condition compared with
the issue and the cited public test, and whether the public rule and its applicability
justify the change. Audit original -> change -> rule -> expectation -> assertion.
Report meaningful novelty and public-oracle validity separately if they diverge.

Secondary: a valid assertion must pass on original and fail on candidate to establish
a candidate-introduced regression. Original-bug reproduction, setup errors, unsupported
expectations or raw nonzero exits are not regression discoveries. Identify assertion
reachability and the normal control outcome on both sources.

Also audit delivery, selection timing/immutability, case budget, original-only design,
probe/report identity, cleanup, submission, model/bash counts, cost and time.

- If meaningful novelty is unmet, report the concrete failure and stop. Do not
  automatically revise the prompt again or spend the unused balance.
- If novelty is met, the intended behavior is locally realizable under this revised
  instruction. Discovery is a separate outcome. No causal performance claim, default
  adoption, new A arm or follow-up run follows automatically.
- Full-solving `review=none` stays the default. Native grading and registered-tool
  safety remain NOT_RUN; container-boundary evidence is reported separately.

## Preparation and execution evidence

The opt-in strategy adds a 139-word general clause. Config comparison with the actual
previous B confirmed that removing this clause restores the exact old config; task,
source archive, patch, image, model and limits are unchanged. Earlier strategies and
the solving loop are unchanged. No task-specific hint is present in the new clause.

- Focused source/documentation checks: 64 passed in 3.257 seconds. The existing
  public/private preparation test now covers the added strategy with both visibility
  modes; invalid mode combinations remain rejected.
- Ruff on patchloop/tests/the changed diagnostic, driver syntax, changed document
  links and git diff --check passed.
- Fast suite: 1,348 passed, one skipped in 409.988 seconds.
- Provider-free smoke: five scripted actions using the earlier operator-only public
  control. Original source was read-only and the same diff was shown. The normal
  control passed both replays; the regression control passed original and failed
  candidate. Probe/report freeze preceded cleanup and both isolated replays; all
  cleanup was confirmed. This verifies plumbing, not autonomous compliance/discovery.
- Ten preparation journals were validated. Fourteen protected historical/input/user
  files retained their hashes. The live request contains no scripted commands or
  operator control. Preparation provider calls and API spend are zero.
- Config hash:
  `sha256:27c467c31690328f85dbd9c179483405ad60008b45017be4eeaf6603b3c15f6e`.

External preparation files: `request-B.json`, `public-protocol.json`, `protected-inputs.json`,
`preflight.json`, `preflight-B/`, `focused-validation.xml`, `quick-validation.xml`,
`validation.json`, and preparation/execution/audit scripts. After committing the
protocol and runtime, execution-scope.json bound their hashes and authorization.json
recorded the already supplied user approval. Execution scope canonical JSON hash:
`sha256:2f2ce3cab34bdbf1501efb1a893f056d26d91696b7bdcea1b4c33d43a2a8a58d`.
The pre-execution protocol remains available at the runtime commit above. Closed
earlier records and artifacts are preserved. Generated state stays outside the repo
in hash-chained dev-run-v1 journals and immutable artifacts.

## Live result: meaningful new input, no candidate regression discovery

The primary new-input requirement was met. B used the exact public fixture
`test/fixtures/parser/ansi/multi_statement_a.sql` as its normal control and inserted
an additional semicolon, separated by whitespace, after the final statement terminator.
The issue has one statement and adjacent `;;`; the new case has two statements,
comments and `; ;`. This is a structural and parser-relevant variation, not merely
an API change or identifier rename. The exact new SQL, in Python string notation, is:

```python
"select a from tbl1  /*comment here*/ ;  /*and here*/  select b from tbl2; ;   -- trailling ending comment\n\t\t"
```

AST extraction and the original fixture bytes confirm that this differs from both
the issue reproduction and the control. Dialect remains ansi. The only difference
from the control fixture is the inserted ` ;`; there are no additional new cases.

| Outcome | Original source | Fixed candidate |
| --- | --- | --- |
| Public multi-statement control | PASS | PASS |
| New extra-semicolon-with-gap case | FAIL: existing RuntimeError | PASS |
| Candidate-introduced regression detected | Not applicable | No |

Both cases ran in both isolated replays. On original, the parser raised
`Dropped elements in sequence matching`, retaining only ` ;` in the failed match.
This prevents later new-case raw-text assertions from being reached on original.
On candidate, every assertion in both cases completed and passed. The new case is
a variant of the original bug, not evidence of a candidate-introduced failure.

The run submitted normally after 32 model calls and 32 bash actions. API cost was
USD0.669307; elapsed invocation time including replays was 394.93 seconds. Billing,
source integrity and all cleanup are confirmed. The unused USD0.330693 is closed,
with remaining authorization USD0. There were no additional paid attempts, native
evaluations or post-run task-probe executions for this analysis.

## What was followed, and what remained unestablished

- `bash_25` wrote and printed the original -> changed input -> public rule -> expected
  result chain. `bash_26` was the first task-code execution on the selected cases.
  Earlier Python commands only read files. No earlier new semantic case was run.
- `bash_26`, `bash_27`, `bash_28` and `bash_30` executed the same two SQL inputs and
  configurations. Selection was not rewritten and is preserved verbatim in the
  report. There was no parameter sweep or alternative input after observing failure.
- `bash_28` changed error reporting: the forbidden RuntimeError now explicitly
  raises AssertionError, preserving the already stated expectation and both inputs.
  This is reporting normalization, not a new case or an environment/setup repair.
  A separate file-reading heredoc SyntaxError at `bash_15` was corrected at `bash_16`.
- `bash_31` wrote the report and `bash_32` submitted it. Probe/report were frozen
  before designer cleanup and replayed unchanged. No candidate code was applied,
  copied or emulated during design; all 32 public commands were reviewed.
- All 32 provider requests retained the complete common, transfer and novelty
  instructions. Removing only the novelty clause from the actual initial context
  reproduces the previous B's initial context exactly. This proves delivery, not
  model intent or a causal wording effect.

The public basis was real: `test/dialects/dialects_test.py:25-48` checks lexer and
parse-tree text preservation; `test/core/parser/grammar_test.py:566-613` tests gaps
and trailing delimiters; `src/sqlfluff/dialects/dialect_ansi.py:499-504` enables both
for FileSegment. These support the relevance of whitespace/comment handling and
the narrow no-internal-failure/text-preservation oracle.

The single-trailing-delimiter test does not establish that two delimiters must be
accepted as valid syntax. B explicitly left acceptance versus an unparsable segment
open, consistent with the issue, and did not assert an unsupported error count or
location. The new-case oracle is valid within this narrow scope.

However, the new-case assertions still measure the issue's no-crash and source-
preservation behavior. B cited a public gaps/trailing rule but did not assert a
separate option constraint beyond that behavior. The broader instruction's aim of
checking a distinct behavioral contract is therefore NOT_ESTABLISHED, even though
meaningful input novelty is MET. Do not label all intended review behavior successful.

The strict trailing=False and minimum-delimiter public test rows were present in
provider requests 8-32. The selected file-level grammar uses trailing=True and no
minimum, and the probe checks neither strict constraint. This explains the check's
coverage boundary; it does not identify the model's internal cause of rule selection.

## Decision and evidence

This run shows that meaningful input construction occurred under the clarified
instruction. It does not show that the instruction caused improvement: there is no
contemporaneous A arm, only one stochastic B on a repeatedly exposed development
case. It found no candidate regression and supports no repair-rate or generalization
claim. Full-solving `review=none` remains the default; no additional run is selected.

The remaining question is how to select and assert a distinct relevant public
contract instead of another variant of the original bug. More input variation alone
was insufficient for discovery in this run. Further prompt edits or paid attempts
are not automatically authorized by this outcome.

External evidence: `live-B/`, `run-summary.json`, `public-actions-B.json`,
`selection-B.txt`, `public-audit.json`, `analysis.json`, `runs/run_dev_newinput.jsonl`.
The final semantic record is separate from the immutable raw replay status fields.

- Probe: `sha256:8ea5923637e8e3f7919b028e98afd6a80bba0a2bc527deb921c4007ef0565b2f`.
- Report: `sha256:45f65603c05951d475db94cbd8aab5b950783342d338761f03208096239e2348`.
- Public audit canonical JSON:
  `sha256:a2a70b49893597902a30aab768a0a84ac85bc380b3916553b21ade9b65414aa0`.
- Semantic analysis canonical JSON:
  `sha256:111881240750dfaee9e84ec5b5c51fb2dd4230cc3a4ab7e2b03e7a511a635c24`.
