# Existing-behavior preservation diagnostic

Date: 2026-11-20. Status: PREPARED; live execution NOT_RUN, new cost scope pending.
Starting commit: `0ba4af3f897078c2415186960dde20338fd49636`.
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

## Proposed live scope and authorization boundary

Preparation and provider-free validation are authorized by “그럼 그렇게 실험해보자”.
This message did not establish a new dollar cap; all preceding allocations are closed.
Prepare and bind the concrete scope before requesting its one remaining cost approval.

- mini-SWE-agent v2.4.6, revision `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Model `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input bound 250,000.
- Credential file: `C:/Users/geonj/Documents/PatchLoop/.env`, host-only client.
- Proposed cap USD1 total, one invocation/repeat=1; 40 model calls, 80 bash actions,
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

External artifacts: `request-B.json`, `public-protocol.json`, `protected-inputs.json`,
`preflight.json`, `preflight-B/`, validation XMLs, `validation.json`, and preparation,
execution and audit scripts. After the preparation commit, execution-scope.json binds
the runtime commit, input/config hashes, protocol and execution driver. A new
authorization.json must be supplied from the user's exact cost approval before the
driver can prepare a live root or initialize the model client. None exists yet.

Generated state is external, write-once artifacts and append-only hash-chained
dev-run-v1 journals. Earlier closed evidence is immutable. Live findings remain
NOT_RUN and this investigation stays open pending the new cost scope decision.
