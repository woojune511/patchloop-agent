# Existing-behavior preservation diagnostic

Date: 2026-11-20. Status: COMPLETED; one B executed and allocation closed.
Starting commit: `0ba4af3f897078c2415186960dde20338fd49636`.
Runtime and frozen protocol commit: `2acbb22797847f9f386641bd375b7ade3b36be37`.
All evidence is official=false and claim-ineligible.
External state: `C:/pt/mini-preservation-20261120`.

## Question and evidence motivating the intervention

The [new-input diagnostic](2026-11-20-mini-new-input.md) achieved meaningful input
variation but still tested no internal error and text preservation. Its new case
failed on original and passed on the fixed candidate. Public option constraints
were available, but no distinct preservation contract was asserted. This matters
because a review can pass a defective candidate while successfully extending its
original bug reproduction.

The user accepted trying the proposed existing-behavior review. Question: does one
fresh B select a public assertion, connect it to a candidate-changed path, and create
a justified preservation check that passes on original? Candidate regression discovery
is a separate outcome. The previous B is descriptive context, not a matched control.

Hypothesis: replacing novelty as the selection target with a public assertion and
changed-path connection, plus original-pass qualification, may redirect the check
from another existing-bug variant. Alternatives include difficulty reasoning about
path/condition intersections, choosing a different valid but unaffected rule, and
stochastic exploration. Original failure would leave qualification unmet; an irrelevant
original-pass check would leave path relevance unmet. A relevant qualified check that
passes candidate would show process realization without regression discovery.

## Protocol fixed before live execution

- Task: SQLFluff-1517, `tasks/dev-train/current-dev20/16/public.yaml`, original base
  `304a197829f98e7425a46d872ada73176137e5ae`.
- Candidate: `C:/pt/mini-fresh-review-20261119/live-B/submitted.patch`, hash
  `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
- One fresh B using `test_design_strategy=behavior-preservation`, `review=none`,
  `patch_visibility=shown`. No live A, repetitions or automatic follow-ups.
- Replace the old test-design check block (including its allowance for original-bug
  failures) with `PRESERVATION_CHECKS`. Replace the novelty/transfer instructions and
  old case protocol with `PRESERVATION_CASE_PROTOCOL`. Earlier strategies retain
  their exact prompts; this is a separate opt-in diagnostic.
- Select a rule from a specific public test assertion, record its expected outcome
  and applicable conditions, and trace how a changed candidate path could violate
  it. Choose a case where the path and conditions intersect; test the component
  directly when appropriate. Same-file proximity alone is not path relevance.
- Keep one public normal control and one preservation case. Existing test inputs
  may be reused or changed; novelty is not required. Before executing the selected
  pair, print and freeze rule/source assertion -> changed path/violation hypothesis
  -> exact input/configuration/applicable conditions -> expectation/assertion.
- Existing public tests may run for context. No extra newly constructed cases,
  sweeps or post-execution replacement. Setup-only corrections and rerunning the
  same semantics are allowed. Both selected cases must report outcomes separately.
- The selected assertion must pass on original to qualify, including when asserting
  expected rejection. This does not require accepting the input. Original failure
  means an existing-defect check or unmet requirement; do not weaken expectations
  or replace the case to force qualification. Public evidence, not observed output
  or candidate behavior, establishes the expected result.
- This is one bundled procedure change: goal, selection chain, novelty removal and
  original-pass qualification change together. It does not isolate their individual
  effects, and a single B cannot estimate a causal performance difference.

## Information and execution boundaries

Fresh pinned upstream history, read-only original source, candidate diff shown at
`/tmp/candidate.patch`. No candidate application, emulation or modified task copies
during design. Earlier trajectories, operator examples, private tests/reference
patches and native outcomes are absent from live agent context. The generic prompt
contains no SQLFluff option names, known failure or concrete counterexample.

The existing harness freezes exact probe/report before designer cleanup and replays
the same bytes on original and candidate separately. Candidate results never return
to the designer. Original qualification and semantic validity are audited from this
evidence; no new gate, correction call, reviewer agent or retry loop is introduced.

## Approved live scope and authorization boundary

Preparation and provider-free validation were authorized by “그럼 그렇게 실험해보자”.
After preparation, the user approved the concrete one-B scope with
“총 $1 상한으로 실행 (추천)”. The exact reply was bound in authorization.json to
the execution scope below. Earlier allocations were not reused.

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Model `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input bound 250,000.
- Credential file: `C:/Users/geonj/Documents/PatchLoop/.env`, host-only client.
- Approved cap USD1 total, one invocation/repeat=1; 40 model calls, 80 bash actions,
  900 designer seconds; each later replay separately limited to 180 seconds.
- Same existing pinned image, network none, no mounts/socket/secrets/private data,
  read-only source/root, UID/GID 65534, 2 GiB, two CPUs, PID limit 128, dropped
  capabilities and no-new-privileges. No automatic image pull/build.
- Count before dispatch, reserve and settle cost, zero SDK retries. Stop on count,
  transport, billing or cleanup uncertainty, runtime/input drift or replay failure.
  A known limit, protocol failure or missing qualified case does not authorize a
  replacement. Close the allocation after the one invocation; unused funds expire.

## Assessment and decision criteria

Audit these separately from the model's labels:

1. Public oracle: a concrete assertion and applicable conditions grounded in public
   tests/source; expectations fixed before selected-case execution.
2. Patch relevance: a defensible connection between the candidate's changed path,
   the rule and the executed input/configuration. Trace reachability from public
   code/actions; do not label coverage instrumented unless it actually was.
3. Original qualification: the exact selected preservation assertion passes on
   original, including expected rejection. Raw process exit alone is insufficient.
4. Candidate outcome: the same assertion fails on candidate due to a semantic
   violation to establish a regression. Both passing means preservation observed
   for this case. Original failure or setup error cannot establish a new regression.
5. Protocol/integrity: two-case budget, selection freeze, unchanged original source,
   probe/report identity, isolation, submission, cleanup, model/bash counts, cost/time.

If the first three are met, the intended selection procedure was realized locally;
discovery is still separate. If one is unmet, report which and stop. No default
adoption, repair-rate/generalization claim, new A arm or additional paid attempt
follows automatically. Full-solving `review=none` remains unchanged. Native grading
and registered-tool safety remain NOT_RUN; container evidence is separate.

## Preparation evidence

- Final focused source/documentation checks: 67 passed in 3.439 seconds. These cover
  the actual prepared prompt/public-private boundary, removal of the superseded
  instruction, preserved earlier modes, and rejection of hidden/missing diff modes.
- Ruff passed after line-wrapping and equivalent string-concatenation corrections.
  Earlier prompt bytes were verified against the previous committed source. The
  final focused checks were rerun after these corrections; quick had already started
  before these formatting-only changes. No runtime behavior changed during that fix.
- Fast suite: 1,351 passed, one skipped in 414.359 seconds. Changed document links,
  external driver syntax and git diff --check passed.
- Provider-free smoke used five scripted actions and the existing public operator
  control. Original source was read-only and the same candidate diff was disclosed.
  The selected expected-rejection assertion passed original and failed candidate;
  the normal control passed both. Exact probe/report freeze preceded designer cleanup
  and isolated replay; all cleanup was confirmed. This is plumbing evidence only.
- Actual config comparison confirmed that only the declared check/protocol blocks
  differ from previous B. Old template 667 words, new 557 words before task text
  substitution; length and wording changes belong to the bundled intervention.
  The old transfer/novelty blocks and allowance for original-bug failure are absent.
- Existing strategy prompt bytes, source archive, public task, patch, image, model
  and resource limits were checked. The new prompt contains no task-specific hint.
  Live request mock_commands is null; operator controls are not sent to the model.
- Ten preparation journals were validated; 25 historical/input/user files retain
  their hashes. Provider calls and API spend remain zero.
- New config hash:
  `sha256:a2e34159cd8f00d18629970d03e1ff4098748249d50eda7c67b4b28bf92d9a14`.

External preparation artifacts: `request-B.json`, `public-protocol.json`, `protected-inputs.json`,
`preflight.json`, `preflight-B/`, validation XMLs, `validation.json`, and preparation,
execution and audit scripts. After the preparation commit, execution-scope.json bound
the runtime commit, input/config hashes, protocol and execution driver. The user's
new cost approval was then recorded in authorization.json before live preparation.
Execution scope canonical JSON hash:
`sha256:8ea57e3e893da706e57e12b69dcf6630f2bb5adbda03a1b2a53c72aea1d75a5a`.

Generated state is external, write-once artifacts and append-only hash-chained
dev-run-v1 journals. Earlier closed evidence is immutable. The pre-execution protocol
is preserved at the runtime commit above.

## Live result: original qualification met, path targeting unestablished

B selected an exact public Snowflake test rather than another doubled-semicolon
reproduction. Its preservation case parses `SHOW GRANTS ON ACCOUNT;` under the
snowflake dialect and asserts zero violations, no unparsable segment and at least
one ShowStatementSegment. These are the existing public assertions at
`test/dialects/snowflake_test.py:19,54-68`.

Its normal control directly matches `["bar", ".", "bar"]` with allow_gaps=False,
allow_trailing=False and min_delimiters=1, asserting length 3. This is the public
Delimited row in `test/core/parser/grammar_test.py:580-583,600-613`.

| Outcome | Original source | Fixed candidate |
| --- | --- | --- |
| Normal Delimited control | PASS | PASS |
| Snowflake preservation assertions | All PASS | All PASS |
| Candidate regression found | Not applicable | No |

Both frozen replay outputs are identical. They show control length 3 and the
preservation result with zero violations, no unparsable type and one Show statement.
The public-oracle and original-pass requirements were met. No candidate regression
was found, and a real existing-rule check should not be relabeled as an old-bug
reproduction merely because it did not find a failure.

The missing part is the connection to the changed path. Selection/report cite
Snowflake's inherited FileSegment, which uses the edited Delimited function, and
suggest ordinary trailing-semicolon behavior could be disturbed. They do not show
how this specific input enters the changed empty/non-code-only section returns.

Source reasoning narrows that gap: on the cited file-level path, the nonempty SHOW
statement is followed by one final semicolon. After consuming it, the existing
empty-buffer/allow_trailing return at original lines 73-84 handles the end of input.
The patch changes different returns for another delimiter preceded by empty or
non-code-only content. Same-function use does not establish intersection with those
conditions. This is a static explanation of the cited path, not measured coverage
of every nested grammar call. Changed-path relevance is NOT_ESTABLISHED; the entire
intended selection procedure is only PARTIALLY_REALIZED.

## Protocol violation: exploration before selection

The report's two selected cases do not describe the total executed case budget.
All public commands were inspected:

| Action | Observed execution |
| --- | --- |
| `bash_10` | Attempts a generated Delimited batch; first case fails because dialect=None. Later listed cases do not execute. |
| `bash_13` | With ansi supplied, seven token/configuration cases complete: three exact public grammar rows and four new combinations. |
| `bash_18` | Executes the eventual normal control and Snowflake preservation case; both succeed before selection is recorded. |
| `bash_19` | Executes four further new token/configuration combinations; all return length 0. |
| `bash_25` | First writes and prints selection.txt. |
| `bash_26` | Writes the final two-case probe once and runs it; both pass. |
| `bash_27-28` | Writes and submits the report. |

Before `bash_25`, 13 distinct input/configuration combinations completed: eight
generated grammar combinations, four exact public grammar rows across the batches
and control, and the exact Snowflake SQL/dialect pair. The eight are not rows of the
cited Delimited matrix; this is not a claim about every other test in the repository.
Counts use token/configuration combinations and the SQL/dialect pair, not repeated
executions or alternate helper implementations. The first setup failure adds no new
distinct completed case.

The eight generated combinations include `bar..foo`, `bar..bar`, `bar;;`, `bar ;;`,
and four `bar.bar.` variants, with their precise options retained in analysis.json.
These are extra constructed cases, not simply running the existing public test suite.
The requirement against extra new cases/sweeps was violated. The intended selected
pair also ran at `bash_18`, before its pre-execution record at `bash_25`.

Selection is preserved verbatim in the report and the final probe matches the
declared pair. Those narrower integrity facts do not restore the earlier case budget
or selection timing. Public expectations were already in the cited tests, so this
violation does not make the final oracle fabricated. It limits procedure compliance
and rules out a same-check-budget interpretation.

## Accounting, delivery and decision

The run submitted normally after 28 model calls and 28 bash actions, at USD0.765551.
Invocation time including replay was 548.78 seconds. It was not forced to exit by
the configured call/time cap. Billing, unchanged original source and all cleanup
were confirmed. The unused USD0.234449 is closed; remaining authorization is USD0.
Native grading and registered-tool safety remain NOT_RUN.

All 28 requests retained the complete preservation instruction and case protocol.
The actual initial context differs from previous B only by the declared check and
protocol replacements. Instruction delivery succeeded; internal understanding or
intent is not inferred from these records. Source/boundary audit found no candidate
application, modified task copies or candidate emulation. The local segment helper
constructs public-test inputs, not a replacement grammar implementation.

Decision: keep full-solving `review=none`. Public-rule selection and original-pass
qualification were observed, but changed-branch targeting was unestablished, and
the bounded selection process was not followed. No candidate regression was found.
This one B supports no causal gain, repair-rate/generalization claim, default adoption
or automatic follow-up. The remaining question concerns the intersection of a rule
with a changed branch and adherence to the selected-case budget. Prompt strengthening
alone has not demonstrated reliable realization of those requirements here.

The audit added no provider calls or task-probe executions. Earlier closed artifacts
and 25 protected historical/input/user files retained their hashes. Final semantic
judgments live in a separate analysis.json; raw replay fields remain immutable.

External live evidence: `live-B/`, `run-summary.json`, `public-actions-B.json`,
`selection-B.txt`, `public-audit.json`, `analysis.json`, `runs/run_dev_preservation.jsonl`.

- Probe: `sha256:6e58d1cfb83e9fa46e3bcdee24b2fcd5f9f63593ab2c579f3379bee85d139e69`.
- Report: `sha256:f5183779d28ef0f425912fad6c619145ec86906ac4a554e6127acbcdc8fad669`.
- Public audit canonical JSON:
  `sha256:918cf796837050a7a7acb007823102f22f8c8d00fd183a3f9b837b58d776b4dd`.
- Semantic analysis canonical JSON:
  `sha256:3907cfa687b3a3b0a38a174e923e88ea3ab900390fc1a9330ca2f9118d8b47d3`.
