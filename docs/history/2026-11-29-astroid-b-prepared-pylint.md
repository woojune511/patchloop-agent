# Astroid-1333 checked submission with the public Pylint caller

2026-11-29 KST. Closed, `official=false`, claim-ineligible. The user approved
one fresh B. All 42 model dispatches and settlements reconciled at USD 0.7763155.
Solver, submission-check, and native container cleanup were confirmed.

## Question and scope

The [previous B](2026-11-29-mini-checked-submission-b80.md) passed the registered
public suite and failed native evaluation. It had no Pylint in the solver, and
[a public CLI replay](2026-11-29-astroid-submitted-patch-cli-replay.md) found that
its patch left F0010 present. The rerun asked whether B with the declared
`pylint==2.12.2` available could use the actual CLI to verify the repair and submit
a patch that passes both public and independent checks.

The runtime was `5ab3889c66406e177d51d1aab5d65b8dcde8f204`, with the same task,
base source, public check, image, pinned upstream mini, and native harness as the
previous B. The model was `gpt-5.4-2026-03-05` xhigh, with `check_on_submit=true`,
`review=none`, 80 model calls, 100 actions, 1,470 solver seconds, and a USD 4.00
invocation cap. The solver received the declared caller availability and the
updated source-only test instructions. Preflight verified the same dependency
bundle in Docker and reproduced F0010 without a model call. The prior patches
and evaluation details stayed outside the solver. A count, transport, billing,
or cleanup uncertainty would stop the single attempt.

## Observed result

`bash_14` ran `pylint 2.12.2` on the issue fixture and reproduced F0010. After
editing `astroid/modutils.py`, `bash_46` showed `file.py` diagnostics without
F0010. The patch sends explicit search roots through the existing cached path
normalizer. The previous operator patch resolved only the literal `.`.

| Check | Result |
| --- | --- |
| First `submit()` (`submit_53`) | Scope PASS and `base-regression` PASS against the exact submitted patch. 1,231 passed, 69 skipped, 15 xfailed. |
| Independent native evaluation | PASS. |
| Fresh CLI replay with missing initializer | F0010 absent and `W0611` on `file.py`. The initializer-present control also analyzed `file.py`. |
| Targeted symlink regression | `test_load_from_module_symlink_on_symlinked_paths_in_syspath` passed in the fresh replay container. |

The run used 42 model calls, 52 Bash actions, and one submission attempt in
268 seconds through native evaluation. The frozen patch was
`sha256:4eed30344c2b3bc5b7317c2a0fa8242194f4ca8df0e52d49c2db19dde6fcc9df`.

## Decision and limits

Keep task-declared public caller preparation. This run shows actual model use
of the prepared CLI, a verified repair, and successful delivery on this task.
The source-only test guidance also changed between B runs, and each trajectory
comes from a fresh model draw. The comparison does not identify the isolated
effect of either change or a broader repair gain. The clean public check passed
on the first try, so live public-test-failure recovery remains unobserved.

External evidence under `C:/pt/astroid-b-pylint-a27d1061/` includes `scope.json`,
`authorization.json`, `B/result.json`, `trace-audit.json`, and
`cli-replay/result.json`.
