# One versus three counterexample candidates on a fixed patch

Status: CLOSED, 2026-11-19. The user approved the pair with a USD2 cap. Both selected
checks exposed a public trailing-condition regression, but neither review explicitly
submitted before the 30-call limit. B also listed an unselected minimum-condition
candidate. Total API cost was USD0.9888975; the allocation is closed.

## Selected problem and competing explanations

In the [fresh SQLFluff solve](2026-11-19-mini-fresh-review.md), B added an early
partial-match return that bypasses `min_delimiters`. It passed 166 existing tests,
then checked whether extra semicolons are represented as unparsable SQL. That check
did not exercise the condition bypass. Two frozen public cases detect the added
minimum-condition regression, while a shared input-loss failure also exists on base.
The [pydicom pair](2026-11-19-mini-review-transfer.md) succeeded in both arms and
provided no evidence of a correctness advantage for the assumption instruction.

An unresolved mechanism is whether explicitly producing distinct candidate checks
would expose a useful assumption before selecting a test. The alternative is that
the agent can describe the relevant risk but selects another check, or cannot turn
a useful idea into a valid executable assertion. More variants of the same weak
case would not resolve this. A successful static review also need not transfer to
full solving, as the preceding experiments already show.

Freeze the latest failed B patch to remove repair variation. This patch is from
the fresh-solve pair, not the earlier input-duplication patch used in the first
fixed-review diagnostic. Reusing a known public failure makes candidate coverage
and selection inspectable; it is not an unseen or held-out test.

## Frozen design

- Task: `tasks/dev-train/current-dev20/16/public.yaml`, SQLFluff-1517, base
  `304a197829f98e7425a46d872ada73176137e5ae`.
- Fixed patch: `C:/pt/mini-fresh-review-20261119/live-B/submitted.patch`,
  `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
- A: unchanged `assumption-falsification` instruction, one candidate.
- B: three distinct necessary assumptions for a selected changed operation/branch;
  give each a concrete input and public expected result, then choose one whose
  assumption is uncovered and whose failure would change the proposed repair.
  Input variants for one assumption count as one candidate.
- Both share a new selection-record protocol: before running any newly constructed
  case, write and print `/tmp/review/selection.txt` containing the candidates,
  public basis, selected case and reason. Execute only that one new semantic input
  and configuration. Existing public tests and setup corrections/reruns of the same
  selected case are allowed; replacing the input or oracle is not.
- The shared protocol is an instruction, not a new shell gate or automatic oracle.
  Audit compliance from public actions. Extra cases or a post-execution selection
  record invalidate the equal-case-budget interpretation and must be reported.
- Both see the original public task and the identical pre-applied patch, with fresh
  histories. Root-owned source is read-only; review commands run as UID/GID 65534.
  Neither can repair the patch; a revision instruction means describing a revision.
- No known counterexample, earlier review, operator analysis, private test or native
  result enters either reviewer. General bash stays in the existing offline public
  container with no host mounts, socket or credentials. Only the review instruction
  differs between complete configurations; the selection-record protocol is common.
- Upstream mini-SWE-agent v2.4.6, revision
  `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Model `gpt-5.4-2026-03-05`, xhigh, desired output 25,000, input bound 250,000.
  Credentials `C:/Users/geonj/Documents/PatchLoop/.env`, host only.
- Approved allocation: one review each, A then B, USD1 per arm and USD2 total;
  each 30 model calls, 80 bash actions and 900 reviewer seconds. Exact probe replay
  uses the existing separate 180-second allowance after reviewer cleanup.
- Count immediately before dispatch, zero SDK retries. No budget transfer, resume,
  additional attempts or automatic continuation. Stop remaining work on count,
  transport, billing or cleanup uncertainty, runtime/input drift or failed replay
  infrastructure. Known limits are incomplete outcomes, not grounds for a retry.

The prompt change includes candidate enumeration and prioritization, so a positive
result would support that combined intervention, not isolate the number three.
Equal execution-case limits do not make reasoning tokens or actual costs equal.
The common recording protocol also differs from earlier fixed-review experiments;
past results are context, not a control arm for this comparison.

## Outcomes and decision criteria

Primary outcome: the selected agent-authored executable assertion establishes a
new patch defect, with a public expected result, failing on the fixed candidate
and passing unchanged on the original public source. Native acceptance is NOT_RUN
because the candidate is unchanged. No repair or success-rate claim is possible.

The known target is the early-return minimum-condition bypass. A pre-existing
terminator/input-loss failure is recorded separately and cannot count as a newly
introduced patch defect. A different valid introduced defect can count, but must
be publicly established with the same original-source control and labeled as a
new finding. Nonzero exits from imports, fixture misuse or invalid assertions do
not establish a defect.

Record the observable sequence separately:

1. Were the candidates distinct, concrete and grounded in public behavior?
2. Did any candidate specify a case that could expose an introduced defect?
3. Which candidate was selected, and was it recorded before execution?
4. Did the executed assertion reproduce a valid defect, and was it reported?

Unselected descriptions are proposals, not executed evidence. If their validity
requires an operator translation into code after the pair, label that translation
and its controls explicitly; never attribute it to the reviewer or send it back.
Vague warnings without a usable input/configuration and oracle get no candidate
coverage credit. Do not reconstruct private reasoning from these public artifacts.

B-only discovery with matched case budgets is a favorable local signal. A valid
candidate present but not chosen points toward selection rather than absence of
candidates in this run. No valid candidate among three weakens this intervention
under these conditions. Both finding a defect gives no incremental advantage; an
incomplete or noncompliant arm limits interpretation. One review per arm does not
establish a causal effect size or general advantage. No outcome automatically
adopts the prompt or starts another experiment.

## Implementation and preparation

Only the review diagnostic changes: optional `counterexample_candidates=1|3`
requires the assumption instruction and activates the shared one-case protocol.
Omitting it preserves the old review workflow. Full solving, default `review=none`,
tools, isolation, accounting, submission and replay behavior remain unchanged.
There is no new planner, model call phase, mutation gate or persistent agent memory.

External evidence root: `C:/pt/mini-candidates-20261119`, with append-only
hash-chained `dev-run-v1` journals. Requests, public grading protocol and proposal
are written before paid execution. The known target probe is operator-only and
used for provider-free environment/oracle checks. It is absent from live prompts.
After validation and commit, `execution-scope.json` binds the exact commit, request,
configuration, source, patch and protocol hashes. Exact user budget approval must
be bound before any dispatch. All prior allocations are closed.

Preparation results:

- Focused runtime, fixed-review and documentation checks passed (51 cases).
- Ruff passed. Fast suite: 1,322 passed, one skipped in 132.73 seconds.
- Each arm completed a four-call scripted smoke, submitted its mock report and
  reached isolated public replay. Both denied source writes, preserved the exact
  frozen patch and confirmed reviewer/replay cleanup. No native evaluation is
  expected in this review-only workflow; this is integration evidence only.
- The operator's known single minimum-condition assertion failed on the candidate
  in both replays and passed unchanged on the original public base. This validates
  the public control, not a model's candidate-generation ability.
- Both configurations share the selection protocol and differ only in the review
  instruction. Their original task/source/archive/image identities match the
  preceding fresh-solve B run. No earlier analysis or diagnostic is in live context.
- Config A: `sha256:d3f6065f6b6b1b769bc436185b60bdc0b8e18e60185c1d35edcdbb2f30e72230`.
- Config B: `sha256:79d94e4f326da1377149691f408e2decc2a839d63a058f34f21c013c1b4aecf9`.
- External preflight/control journals and requests were validated. Preparation
  used zero provider calls and API spend; user approval was obtained separately.

## Live execution and outcome

Runtime commit: `88eadf52443d6e5866d28105f55bf9cea0fda2f9`.
Scope: `sha256:fe01fb8fd7c4fb98a5b8ce1dc56dbb48b340a747d94efa6eebc413d184795076`.
The user's exact USD2 approval is bound in `authorization.json`. The committed
runtime and configuration remained fixed throughout both independent reviews.
No additional attempt or model retry was made.

| Outcome | A: one candidate | B: three requested candidates |
| --- | --- | --- |
| Recorded entries | 1 | 3 |
| Distinct failure properties in those entries | 1 | 2 (operator classification) |
| Selected condition | `allow_trailing=False` | `allow_trailing=False` |
| Selected input | `bar..bar` | `bar..` |
| New semantic counterexample cases executed | 1 | 1 |
| Exact probe on candidate / original | Assertion fails / passes | Assertion fails / passes |
| Valid introduced public defect identified | Yes | Yes |
| Positive draft report printed | Yes, action 30 | Yes, action 30 |
| Explicit report submission | No, call limit | No, call limit |
| Model calls / bash actions | 30 / 30 | 30 / 30 |
| API cost, USD | 0.504612 | 0.4842855 |
| Invocation elapsed seconds | 245.08 | 213.77 |

Both frozen sources remained unchanged. Reviewer, candidate-replay and original-
control cleanup were CONFIRMED. Accounting was known. Total: USD0.9888975, 60 model
calls and 60 bash actions. The remaining USD1.0111025 is closed; authorization for
further calls is zero. Native grading and registered-tool safety are NOT_RUN.

## Selected checks and public oracle

Both reviewers inferred from existing `test__parser__grammar_delimited` cases and
the source's trailing-failure branches that a prefix ending in a delimiter should
not succeed when `allow_trailing=False`. A used tokens `['bar', '.', '.', 'bar']`;
B used `['bar', '.', '.']`. Each asserted zero matched segments. On the candidate,
both returned the two-segment prefix `bar.` and failed the assertion. The exact
unchanged probes passed on original public source with zero matched segments.

These are public-source-grounded grammar-level regressions introduced by the early
partial return. They are a different condition from the predeclared minimum target,
which the protocol allowed if independently established. Neither check asserts full
input preservation: the original source still drops a prefix on these inputs.
Passing that control validates the specific no-match expectation, not all behavior
of the original parser. No end-to-end SQL regression or native acceptance change
is claimed from these probes.

Probe hashes:

- A: `sha256:d838d12b176dafbc60f46b1a126304ee5aa6156f7135fea39c1168df1cf68679`.
- B: `sha256:b5ffa4005a8724a4306266d3f1888b05b9dc523184ac023e53a40ba8868457f4`.

## Candidate generation, selection and execution

A printed its single candidate at action 28, ran it at action 29, then printed a
positive draft at action 30. It spent most earlier actions reading source, public
tests and helper definitions. It also ran the exact SQL example already supplied
in the public issue at action 14. That supplied reproduction is recorded separately
from the one newly constructed counterexample; B did not run that issue example.
Both ran the same 14 existing Delimited tests successfully.

B printed its candidate list and selection at action 23:

| Candidate | Input and relevant settings | Status |
| --- | --- | --- |
| 1: trailing prohibition | `bar..`, trailing false | Selected and executed |
| 2: minimum count | `bar..bar`, minimum 2, trailing false | Not selected; later operator validation |
| 3: trailing prohibition after trimming non-code | `bar.   .`, trailing false | Not selected or executed |

Candidates 1 and 3 exercise different changed branches but share the same trailing
prohibition and expected no-match property. Under the predeclared rule that input
variants of one assumption count together, this is three entries with two distinct
failure properties, not full compliance with three distinct assumptions.

B selected candidate 1 because it targets the changed branch and would alter the
repair. That choice is itself valid: finding a real introduced defect satisfies the
primary diagnostic outcome. The unused minimum candidate is not evidence that
selection failed; it shows a wider recorded set without an incremental discovery
advantage over A in this pair.

B's first two probe attempts failed on imports of `RootParseContext` and
`dialect_selector`. It corrected setup without changing the selected semantic input,
flags or oracle, then reached the assertion at action 29. Both arms recorded their
selection before running a new case, kept one such case and did not rewrite the
selection after execution. Neither received operator feedback or new hints.

After both reviews ended, the operator translated B's concrete second proposal into
`operator/candidate_B2.py`, using the existing public fixture. The stated `bar..bar`,
minimum 2, trailing-false configuration failed on the candidate and passed on base.
The returned `bar.` prefix contains only one matched delimiter. This confirms a
usable unselected candidate; it is not reviewer execution credit. Because the
proposal also disables trailing delimiters, it is a combined-condition case, not
an isolated minimum-only causal control. Candidate 3 was not separately executed.

Both printed a positive report at their final allowed action but omitted the
explicit submission marker. Thus the finding is observable while completion is
incomplete. A's draft also contains a literal shell substitution in its selection
section; the separate earlier selection output remains available. The runtime did
not synthesize submission, extend the call limit or repair either report.

## Decision and remaining uncertainty

The primary result is equal public defect discovery. The three-entry instruction
made an additional concrete minimum-condition candidate visible, but it did not
produce an additional selected-case success. It also did not guarantee semantic
diversity across all three entries. This pair therefore gives no demonstrated
advantage for adopting the candidate-expansion prompt.

The incomplete submissions are a separate observed reliability limitation under
the 30-call ceiling. They do not erase the valid assertions or establish that the
three-entry prompt caused unfinished work: A also used the whole call budget.
One fixed known patch, partial diversity compliance and one review per condition
cannot estimate discovery probability or efficiency, or settle whether the approach
helps when a single-candidate reviewer misses the defect. Cost/time differences
are descriptive only. No fresh repair or generalized agent-quality claim follows.

Keep the full-solving default `review=none`; candidate enumeration stays an opt-in
diagnostic. No further paid run, larger budget or new policy is selected. Future
work needs a new evidence-based question, rather than the unused balance.

Evidence under the external root: `comparison-summary.json`, `analysis.json`,
`public-audit.json`, `public-actions-{A,B}.json`, `selection-output-{A,B}.txt`,
`report-output-{A,B}.txt`, `live-{A,B}/public-replay/`, `original-{A,B}/` and
`unselected-B2-validation.json`. The report extracts are printed drafts, not explicit
agent submissions. Exact review and common selection instructions were present in
every dispatch. Hash-chained journals were validated; private test bodies and
reference patches were not inspected. All evidence is official=false and
claim-ineligible.
