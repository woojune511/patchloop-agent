# One versus three counterexample candidates on a fixed patch

Status: READY / LIVE NOT_RUN, 2026-11-19. The user requested a small comparison
of the existing assumption-falsification instruction and a three-candidate version.
No new API allocation has been approved. The proposed pair costs at most USD2.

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
- Proposed allocation: one review each, A then B, USD1 per arm and USD2 total;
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
- External preflight/control journals and requests were validated. Provider calls
  and API spend remain zero; no new live scope is authorized.
