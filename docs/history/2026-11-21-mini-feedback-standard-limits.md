# SQLFluff feedback with standard limits: submissions and a remaining regression

Date: 2026-11-21 KST. CLOSED, official=false, claim-ineligible.
One fresh A/B pair cost USD1.283741. Both submitted and passed all three planned
independent public checks. A separate post-run replay of an existing public boundary
case passed original and A but failed B. Native acceptance remains NOT_RUN.

## Why this comparison

The [16-call pair](2026-11-21-mini-feedback.md) could not answer its final repair
question because neither arm submitted. B had revised/rechecked the supplied
failure and created a patch file, while call count alone stopped both attempts.
The user asked to increase the limits and rerun. The question was whether the same
feedback comparison could reach submission and independent checking under the
standard bounded mini allowance. More calls could permit completion without
improving correctness; the supplied failure could still miss other contracts.

## Frozen design and execution

New state root: `C:/pt/mini-sqlfluff-feedback-40-20261121/`. Both arms started fresh
from the original frozen candidate, not the preceding incomplete working trees.
The public SQLFluff-1517 task, source, patch, A/B prompt bytes, withheld files,
check scripts, model/effort, grader allowance and paid caps matched the prior scope.
Only B received the verified `bar ; ;` preservation check and its failing result.

| Per-arm resource | Previous diagnostic | This pair |
| --- | ---: | ---: |
| LLM generation calls | 16 | 40 |
| Bash actions | 45 | 100 |
| Solver seconds | 900 | 1,470 |
| Cost cap, USD | 1 | 1 |

This expands the resource allowance as a bundle, not an isolated call-count effect
estimate against the previous stochastic executions. Within the new pair the two
arms have identical limits. One attempt each, serial A then B, total cap USD2.

- Task: `tasks/dev-train/current-dev20/16/public.yaml`,
  `swebench-lite-dev-sqlfluff-sqlfluff-1517`.
- Public base: `304a197829f98e7425a46d872ada73176137e5ae`.
- Starting patch: `sha256:730eaf4f2040e8a9be314938f27e48f63652b40a8133847889cc8ab73676e54b`.
- Model: `gpt-5.4-2026-03-05`, xhigh, standard service tier.
- Host credential: `C:/Users/geonj/Documents/PatchLoop/.env`; not copied to the
  checkout or containers. Desired output ceiling 25,000; counted input bound 250,000.
  Existing cost admission can reduce the response ceiling as funds are reserved.
- Pinned mini v2.4.6: `a83fcae82d2a08f0ee0c688f9d137b3566c097f8`.
- Runtime checkout: `9254ab46d7e87596d92466bc5fe4c4f5f59e2a91`, isolated from concurrent
  documentation work in the original checkout. Runtime Git blobs are unchanged
  from the previous execution commit. Five checkout files differed only in CRLF/LF;
  normalized runtime bytes and the raw mini adapter bytes matched. This is recorded
  in `checkout-identity.json`, not treated as equal raw runtime hashes.
- This checkout's raw runtime hash:
  `sha256:5ef5094ff0df7f4b0c321a732cdbb6d26c4086ef944c4895b5862d4fb7e83612`.
- No SDK retry, continuation, cap transfer or automatic rerun. Count immediately
  before dispatch; stop on count, transport, billing, provenance or cleanup uncertainty.

The fresh preflight took 20.62 seconds with zero provider calls. Original reproduced
the issue exception and passed the strict-delimiter check; the starting candidate
removed the exception but failed that check with match length two. Both passed the
115 withheld public tests, with one deselection. Scripted execution through the real
loop submitted the exact starting patch and reached isolated checking after cleanup.
`test/core/parser/grammar_test.py` and `test/core/linter_test.py` remained absent from
both solver archives. No private tests, reference patches or grader results entered
the solvers. User authorization was bound to the new scope before paid dispatch.

## Planned independent outcomes

| Outcome | A: no supplied failure | B: supplied failure |
| --- | --- | --- |
| Explicit submission / source scope | Yes / PASS | Yes / PASS |
| Original issue: no internal error | PASS; input preserved | PASS; input preserved |
| Supplied strict-delimiter regression | PASS, length 0 | PASS, length 0 |
| Withheld public files | 115 passed, 1 deselected | 115 passed, 1 deselected |
| Model calls / bash actions | 26 / 48 | 33 / 54 |
| Cost, USD | 0.576544 | 0.707197 |
| Solver and cleanup seconds | 230.56 | 235.68 |
| Output tokens, including reasoning | 17,165 | 18,237 |
| Native acceptance | NOT_RUN | NOT_RUN |

Both actual trajectories required more than the old 16 calls and 45 actions.
Neither exhausted the new call, action, time or paid limit. All planned checks ran
only after both solvers were removed, with no results fed back. Pair execution and
independent checking took 480.08 seconds. These selected public outcomes are not
complete semantic acceptance or a held-out result.

## Patch behavior and additional public diagnostic

A added `allow_partial=False` to `Delimited` and enabled it in the ANSI and Exasol
file grammars. It confines prefix preservation to those opted-in callers while
leaving ordinary strict matching unchanged. Its submission touches three source files.
B changes one source file: `_fail_match()` returns the complete original input as
unmatched, while `_stop_or_fail()` returns a matched prefix when `allow_trailing`
is true. Several early exits now share that helper.

Inspection of B after the planned comparison revealed that `_stop_or_fail()` can
return a successful prefix without checking `min_delimiters`. This motivated one
separate, provider-free diagnostic. It reused the unchanged
`test_allow_trailing_does_not_remove_minimum` case from the public operator checks
in the [earlier fresh-solve comparison](2026-11-19-mini-fresh-review.md):

- Input `bar..bar`, `min_delimiters=3`, `allow_trailing=True`.
- Expected: no match; allowing a trailing delimiter does not remove the minimum.
- Probe source: `C:/pt/mini-fresh-review-20261119/operator/interactions.py`,
  hash `sha256:e786fef0f99ac5e9014926b06a128f5d953c9be454aa22c566aa051c7ba2165c`.

The plan was recorded after patch inspection and before these three replays.
The exact existing test node ran in separate frozen original/A/B containers:

| Variant | Matched text | Existing minimum assertion |
| --- | --- | --- |
| Original | empty | PASS |
| A | empty | PASS |
| B | `bar.` | FAIL |

The replays took 11.89 seconds, with zero model calls and no new semantic input.
This confirms a regression relative to original source remains in B's final patch.
It does not revise the three predeclared pass results or become a predeclared test
retroactively. The assertion checks match eligibility only; it does not certify
complete input preservation or the whole patch. Original and A both return `.bar`
as unmatched here, so their PASS must not be expanded into a general correctness claim.

## Decision and limits

The larger allowance enabled a completed submitted-patch comparison in this pair.
The supplied feedback was not necessary for passing the three planned checks: A
also passed. B used more calls and cost, but one sequential stochastic pair cannot
establish a general efficiency effect. No feedback-quality advantage was shown.

The extra case makes the remaining correctness problem concrete. Repairing the
strict-delimiter failure did not preserve the interaction between trailing matches
and the minimum-delimiter requirement. B is not a fully correct repair merely
because the supplied assertion and 115 withheld public tests pass. A's selected
additional PASS likewise does not establish complete or native acceptance.

Keep the minimal `review=none` baseline. The next unresolved mechanism is how a
repair/check selection accounts for interacting preconditions on every new success
return. This result supports examining that gap, not automatically adding prompts,
memory, a finish gate or another paid comparison. No further call is authorized by
the unused funds, and no runtime solving policy changed.

## Integrity, validation and evidence

All 59 model dispatches have immediately preceding input counts, responses and
settled usage; all 102 bash actions have matching action identities and output hashes.
The main audit verified 26 journal chains and 281 content-addressed objects. The
post-run diagnostic separately verified seven chains and its three output hashes.
All containers were removed; billing is known. No image was pulled or built.
Remaining USD0.716259 is closed. Registered-tool safety and native acceptance are
NOT_RUN; isolation and public checking are separate evidence.

The external root contains `followup-design.json`, `scope.json`, `authorization.json`,
`checkout-identity.json`, `validation.json`, `live/summary.json`, submitted patches,
`audit-20261121.json`, public actions and `posthoc-minimum/{plan,summary}.json`.
Canonical identities:

- Scope: `sha256:7d99beaa86f48d61d8c8121de9ec55ac7ad36c83f9b6d9b0dfb78d654d4e8cbf`.
- Main result: `sha256:e54198837f4c3aa01e130b0c84565ac2bcd72896fcf2e7f93a07a1c9ba2437ea`.
- Audit: `sha256:dfcbc3c369f00dc819e5f71520af81c8f5a9de122a9ea9d2e0994f0995a33880`.
- Additional diagnostic: `sha256:7691a5b669bf4be3a52a9c96e0af86a9ed00cb3e3d11ead311f8b621e380732f`.

No repository runtime code changed. All six focused documentation layout/link
checks and diff checks passed. The real-loop mock and live independent checking
provide execution-path validation. Existing historical records remain immutable.
