# SQLFluff-1625 public check coverage for an ANSI regression

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [earlier patch replay](2026-10-02-lite-dev20-failure-diagnosis.md) showed a
SQLFluff #1625 submission removing the reported TSQL `L031` warning and an existing
ANSI warning. Before choosing a fresh A/B comparison, this check asked whether
the current registered public suite would reject those exact historical bytes.

## Method

The comparison used current runner `2c1b1fef`, the [public task](../../tasks/dev-train/current-dev20/17/public.yaml),
base `14e1a23a3166b9a645a16de96f694c77a5d4abb7`, and the same local pinned image
in fresh, isolated public containers. The historical submission was read from
recorded predictions and matched the original summary and applied diff at
`sha256:b9a7f874e2d66f8eb7551e3d368eb2d8bb122590d006814bf388ac551a258578`.
It changes only `src/sqlfluff/rules/L031.py`.

The unchanged registered command ran `test/rules -m 'not dbt'`. The same
source variants ran three public L031 queries and, in separate containers, the
existing `test/cli/commands_test.py::test__cli__command_directed` test using the
same wrapper and environment. All four containers were cleaned up.

## Results

| Observation | Original | Historical patch |
| --- | --- | --- |
| Registered `base-regression` | PASS, 500 passed, 1 deselected | PASS, 500 passed, 1 deselected |
| TSQL `SELECT [hello] FROM mytable` | No `L031` | No `L031` |
| TSQL `SELECT a.[hello] FROM mytable AS a` | `L031` | No `L031` |
| ANSI `SELECT a.id FROM tbl AS a` | `L031` | No `L031` |
| Existing directed CLI test | PASS | FAIL, missing `L031` output |

The failing CLI assertion expected L003, L010 and L031 in its output. The
historical patch still emits the other two lines and omits L031. The registered
suite selects only `test/rules` and has no test failure for these patch bytes.
The existing CLI test covers the ANSI behavior outside that selection.

## Decision and limits

Treat this as a public test-selection gap. Comparing default and checked
submission on the unchanged suite would leave this known regression untested
by the gate. The existing CLI node is a public check that can discriminate the
two sources in a later experiment. The task configuration and runtime are
unchanged. Independent evaluation and a fresh repair comparison were not run.

External evidence under `C:/pt/sqlfluff-1625-public-ansi-4131108f/` includes
`scope.json`, `comparison.json`, `cli-comparison.json`, and full per-variant
check output artifacts.
