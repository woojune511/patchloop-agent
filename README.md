# PatchLoop

**A single coding agent that reads an issue, repairs a repository, and checks its work within a fixed budget.**

[![CI](https://github.com/woojune511/patchloop-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/woojune511/patchloop-agent/actions/workflows/ci.yml)

[See a repair](https://woojune511.github.io/patchloop-agent/) ·
[Design decisions](docs/product.md#design-choices-and-costs) ·
[Results and limits](docs/evidence.md) · [Run locally](#run-mini-swe-locally)

[![PatchLoop saved repair walkthrough](docs/showcase/preview.png)](https://woojune511.github.io/patchloop-agent/)

The main runtime uses **mini-SWE-agent with isolated bash**. See the
[execution contract](.agent/mini-swe.md) and [current status](docs/current-status.md).
The saved repair examples were produced by the retained registered-tool runtime.

## A real repair, with the original evidence

For **python-dotenv #715**, the agent added a regression case for an empty
environment variable and changed the default-value resolver.

| Same model-written test | Recorded result |
| --- | --- |
| Added to the original implementation | 1 failed, 218 passed |
| With the returned implementation | 219 passed |

The saved solve used 7 model calls, USD 0.12695715, and 98.97 seconds of CLI time,
excluding preparation and external verification. The test covers an empty
environment variable; the issue's empty file value was checked separately.
Independent acceptance is **NOT_RUN**. These are saved results, not a live demo.

[Walkthrough](https://woojune511.github.io/patchloop-agent/#repair) ·
[Original patch](examples/saved-repair/returned.patch) ·
[Verification JSON](examples/saved-repair/verification.public.json) ·
[Provenance and reproduction](examples/saved-repair/README.md)

## How the agent works

```mermaid
flowchart LR
    task[Public issue + source] --> loop[mini-SWE in an isolated container]
    loop --> patch[Explicit patch submission]
    loop --> journal[Durable run journal]
    patch --> cleanup[Remove solver container]
    cleanup --> evaluator[Independent evaluation]
```

Private evaluation stays outside the solver; public checks do not prove acceptance.

| Engineering decision | Problem it addresses | Tradeoff / implementation |
| --- | --- | --- |
| Run bash in a disposable container | Keep repository commands away from host and evaluator inputs | [Container adapter](diagnostics/mini_swe_runtime.py) |
| Journal each dispatch by action ID and input hash | Keep a record of the exact commands attempted | Fresh runs only; [journal](patchloop/dev/state.py) |
| Admit cost immediately before a call | Work must fit the remaining invocation budget | A run may stop before solving; [counted model](diagnostics/mini_swe_runtime.py) |

[Architecture and contract tests](docs/product.md)

## What a passing test missed

In **Click #2786**, the first patch fixed a value overwrite, but skipped callback
validation for an omitted option. Public review reproduced that regression. The
agent then corrected the patch using the supplied feedback, preserving callback
processing and restricting the overwrite instead.

Across three saved public uses, all original red/green comparisons passed; review
found one scoped candidate and two patches needing changes. Corrections are
recorded separately from first attempts. Human final approval is unreported.

[Original and corrected patches](examples/reviewed-repairs/README.md) ·
[Explore the review case](https://woojune511.github.io/patchloop-agent/#review)

## Evaluation checkpoints

| Recorded development panel | PASS / FAIL / NOT_RUN | Model-call cost | Scope |
| --- | --- | --- | --- |
| [2026-10-06 dev20](examples/portfolio-dev20/README.md) | 9 / 11 / 0 | USD 3.46111455 | Frozen remeasurement; historical result 10/20 |
| [2026-10-16 dev20](docs/history/2026-10-16-patchloop-mini-dev20-results.md) | 8 / 10 / 2 | USD 7.01172285 | Later runtime; two tasks stopped at row cost caps |

These are development-exposed tasks under different recorded conditions, not a
held-out score or a causal comparison. Every run is `official=false`; general repair
improvement has not been established. [Evidence boundaries](docs/evidence.md) and
[current decisions](docs/current-status.md) preserve failures and closed experiments.

## Run mini-SWE locally

Run from the checkout with Git, Python 3.12+, [uv](https://docs.astral.sh/uv/),
and Docker. Use an [explicit request](.agent/mini-swe.md#explicit-execution-request)
with a prepared public source, pinned upstream checkout, existing evaluator inputs
and image, and a fresh state directory outside the repository.

```sh
uv sync --extra dev --locked
uv run --locked patchloop run --request /path/to/request.json
```

Set `provider` to `mock` and supply `mock_commands` to exercise the mini runtime
without an API key. For a Docker-free check, use the
[registered-tool smoke](docs/operations.md#registered-tool-mock-end-to-end).
The retained `repair` command supports [public patch delivery](examples/repair/README.md).

## Read the code

- [mini runtime](diagnostics/mini_swe.py) and [adapters](diagnostics/mini_swe_runtime.py)
- [Registered-tool loop](patchloop/dev/runner.py) and [tool gateway](patchloop/dev/tools.py)
- [Registered public repair](patchloop/repair.py) and [before/after test comparison](patchloop/repair_verification.py)
- [Runtime and recovery tests](tests/) · [Documentation index](docs/README.md)

Cross-run memory, held-out tuning, and claim execution are disabled. Historical
records under `docs/history/` are evidence, not current runtime instructions.
