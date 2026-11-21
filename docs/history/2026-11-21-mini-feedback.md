# SQLFluff feedback pair: local revision observed, no submissions

Date: 2026-11-21 KST. CLOSED, official=false, claim-ineligible.
Two authorized attempts consumed USD0.6806095 of a USD2 cap. Both stopped at the
16-call limit without explicit submission. This is an incomplete repair-quality
comparison, not two independently evaluated repair failures.

## Problem, evidence and question

The [fixed-pool selection](2026-11-20-mini-selection-b-followup.md) found a public
preservation check that passes original SQLFluff-1517 and fails its fixed candidate:
`bar ; ;` must return match length zero with `allow_trailing=False`, but the
candidate returns two. The candidate already removes the reported parser crash.
This separates finding a useful check from turning its failure into a correct repair.
The [pydicom comparison](2026-11-20-mini-selection-pydicom-high-comparison.md) gave
no evidence that the more elaborate candidate table improved selection.

The user requested proceeding with the prepared feedback pair. The question was
whether supplying a verified public failure helps mini-SWE revise this same
candidate. A useful local signal required explicit submission and independent
passes on the original issue, supplied regression and two withheld public files.
The task/source alone could be sufficient for A, B could overfit its supplied
assertion, or resource limits could prevent either repair from completing.

## Frozen comparison and preparation

The previously prepared, unexecuted scope was reused byte-for-byte:

- A receives the public issue and pre-applied candidate; B receives exactly that
  material plus the verified check and its original/candidate outputs.
- Task: `tasks/dev-train/current-dev20/16/public.yaml`,
  `swebench-lite-dev-sqlfluff-sqlfluff-1517`.
- Base: `304a197829f98e7425a46d872ada73176137e5ae`.
- Initial patch: `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
- Runtime commit: `100b0ae17638aa8275c0b70e8234680383c196cf`.
- Runtime hash: `sha256:ffd2f213de18d1083485e164de0a0702bce16b65caec2d3dadc7af2c0e69ffd2`.
- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- GPT-5.4-2026-03-05, xhigh, standard service tier; host credential file
  `C:/Users/geonj/Documents/PatchLoop/.env`.
- One fresh attempt each, serial A then B; USD1 per arm, USD2 invocation cap.
- Each arm: 16 model calls, 45 bash actions, 900 solver seconds. The unchanged
  CountedModel requests up to 25,000 output tokens with a 250,000-input ceiling.
  The earlier selection-only 12,000-token limit is not this repair configuration.
- Independent public checking allowance: 180 seconds per submitted patch.
- Zero SDK retries; no continuation, cap transfer or automatic rerun. Stop remaining
  paid work on count, transport, billing, provenance or cleanup uncertainty.

Both solver archives omit `test/core/parser/grammar_test.py` and
`test/core/linter_test.py`; their exact original bytes are retained for independent
checking only. Those are the only omitted files, and every retained file matches.
Prompts, source, candidate, runtime, runner and check hashes matched the prepared
scope. No private test bodies or reference patches were inspected or projected.

Docker Desktop was initially stopped. Starting the installed application restored
its existing engine/image; no image was pulled or built. A fresh provider-free
preflight took 16.43 seconds and exercised the real pinned loop, isolated container,
scripted submission, cleanup and independent public checker:

| Preflight input | Original issue | Strict-delimiter assertion | Withheld public files |
| --- | --- | --- | --- |
| Original source | Reported exception reproduced | PASS, length 0 | 115 passed, 1 deselected |
| Starting candidate | No internal error; input preserved | FAIL, length 2 | 115 passed, 1 deselected |

The mock delivered B's prompt and submitted the exact starting patch. It made no
provider calls and supplies integration evidence only. Current-chat authorization
was recorded against the exact prepared scope before the first live dispatch.

## Live results

| Outcome | A: no supplied failure | B: supplied failure |
| --- | --- | --- |
| Terminal | LimitsExceeded | LimitsExceeded |
| Model calls / bash actions | 16 / 35 | 16 / 37 |
| Explicit submission | No | No |
| Independent issue/regression/public grades | NOT_RUN | NOT_RUN |
| Native acceptance | NOT_RUN | NOT_RUN |
| Cost, USD | 0.295287 | 0.3853225 |
| Solve and cleanup seconds | 145.00 | 175.65 |
| Output tokens, including reasoning | 8,578 | 12,595 |
| Reasoning output tokens | 5,017 | 7,750 |

The pair took 321.09 seconds. Both were known upstream step-limit stops:
DefaultAgent checks `step_limit <= n_calls` before another query and returns an
empty submission. Neither time, action count nor paid cap was exhausted.
No budget was extended. Both containers were removed, and no unsubmitted working
tree or printed diff was promoted into a submitted candidate.

## Observable repair behavior

A inspected the diff, source, callers and original behavior, including an original
source copy under `/tmp`. Its 35 public commands contain no source-edit command.
It ended after a dialect-segment inspection raised a TypeError. There is no final
patch to grade; absence of submission is not an independent semantic FAIL.

B used the supplied check at action 7 and printed match length two. At action 28
it changed both relevant empty-section exits to respect `allow_trailing`: allowed
trailing delimiters preserve the accumulated match; strict matching returns the
original input as unmatched. It then:

- Parsed the original issue input and three related inputs without an internal
  exception at action 29. This is solver-side parse evidence, not execution of
  the frozen independent issue checker.
- Repeated the supplied assertion at action 30: match length zero, no matched
  tokens, and all three tokens retained as unmatched; exit code zero.
- Checked the trailing-allowed variant at action 31, which retained a two-token match.
- Ran its available parser test selection at action 34; the command exited zero.
  The two withheld public test files were still absent.
- Inspected the diff and at action 37 created a 2,462-byte, 45-line `patch.txt`.
  It did not inspect that patch file or execute the explicit submission command
  before the next query hit the 16-call limit.

B also had a missing-file read and a temporary probe-construction TypeError before
the edit. These are visible setup costs; this pair does not isolate their effect
on completion. The whole assigned prompt remained in every dispatch in both arms.
Analysis uses public actions, outputs and diffs, not private model reasoning.

## Decision, limits and next question

The feedback was acted on: B reproduced, revised and locally rechecked the known
regression. That positive mechanism observation survives the completion failure.
However, neither arm reached the primary submitted-and-independently-checked
outcome. There is no measured independent repair advantage, no native result and
no basis for adopting feedback or another review policy as the default.

The comparison changes the immediate diagnostic priority: delivery under the
prepared 16-call allowance prevented the planned final-quality comparison. The
standard minimal baseline allows 40 calls. B's patch-file creation shows where
its attempt stopped, but does not prove that more calls would submit a correct
patch; A had not edited, and B's broader correctness is still unknown.

Keep `review=none`. A justified next comparison would first specify an appropriate
matched completion allowance, retain the same feedback difference, and use fresh
attempts with independent final checks. It must not resume these terminated runs,
grade reconstructed drafts as submissions, tune to private outcomes, or infer
authorization from unused money. Another comparison requires its own exact scope.
No additional attempt, finish gate, memory change or policy adoption was made.

## Accounting, integrity and evidence

All 32 dispatches have immediately preceding successful input counts, responses
and settled usage. All 72 actions have matching `action_id + input_hash` receipts.
Audit verified 28 journal hash chains and 177 content-addressed objects across
preparation/preflight/live evidence. Both live containers had no mounts/network
and read-only roots, with existing resource/security controls verified before
dispatch. No uncertain call, retry, unknown cost or cleanup failure occurred.
The earlier selection timeout with unknown billing is a separate historical scope.

The unused USD1.3193905 is closed. Native acceptance and registered-tool safety
remain NOT_RUN. Existing user changes to AGENTS.md and the unrelated temporary
directory were preserved. Runtime and closed historical evidence were unchanged.

Evidence root: `C:/pt/mini-sqlfluff-feedback-v2-20261120/`. Its preparation date is
November 20; the authorized live pair ran on November 21.

- `scope.json`, `authorization.json`, `execution-context-20261121.json`.
- `preflight-20261121/validation.json` and original/candidate/scripted records.
- `live/summary.json`, `live/{A,B}/result.json`, trajectories and journals.
- `audit-20261121.py`, `audit-20261121.json`, `public-actions-20261121.json`.
- Scope: `sha256:5aa5329162b77df6467e2bb19b7b179a23dff4e9373f73331cd7b651ca6e2f08`.
- Summary: `sha256:cd0dac72bae2a82ae31dc41419caffb2d5f33738be277d4ce66651f4e5f716e7`.
- Audit: `sha256:23d28ee1325c29d63267a4ffd365ca50653f064023cd89ddbbb4b0420372b114`.
- Public actions: `sha256:ad3d0c1f99f80688c2cb6b8cd0a650ed1d615fab78909666c54476e9ff0fef32`.

The post-run audit made zero provider or probe calls. The documentation suite had
five passes and one failure: concurrent changes outside this experiment increased
`docs/operations.md` to 16,378 bytes against its 16,000-byte limit (the execution
commit has 15,971 bytes). Those changes also touched contributor guidance, CI and
the documentation test, and were left intact. This experiment changes only current
status, this new record and its index entry. Their links, current-status size and
diff checks pass. No runtime code changed; no additional broad runtime test or
native evaluation was selected.
