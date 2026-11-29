# Mini-SWE checked submission

Set `check_on_submit` to true in a single-task request with registered
`visible_checks`. The solver has `bash(command)` and `submit()` and uses the
upstream linear history with a short solving prompt. Call `submit()` alone.
Submit source changes only. Keep repository tests unchanged and write temporary
tests and reproductions in `/tmp`. The solver's task projection omits the additive
test allowance. Stage intended new source files with `git add -N`.
In mock mode, use `{"name":"submit"}` in `mock_commands` for a scripted tool call.

The solver prompt suggests a small check if the reported example passes on the
original code or a different input or entry point produces a similar failure.
It asks the solver to preserve the relevant issue conditions or find where
both paths reach the same incorrect state. Reproduction remains optional for
submission.

The operator captures the patch against the initial source and streams its exact
bytes to a fresh public container. It applies the patch, validates scope and test
policy, prepares the project, and runs all registered public checks at `/workspace`
with their declared environment, working directory and exit codes. Submission uses
an action slot and shares the solving deadline. Confirm container cleanup before
returning feedback or submitting the tested bytes. The journal records the candidate
patch hash and public check results when checks complete.

Failures return check IDs and bounded command output. A timeout with usable output
can also return feedback after confirmed cleanup. Unavailable infrastructure or
uncertain execution or cleanup stops the run. The independent native evaluator runs
after submission and solver cleanup.

Bash and check observations label omitted output and retain the bounded capture in
the external artifact store.

## Public callers

For a task with `caller_requirements`, pass its prepared probe dependency
descriptor as `prepared_probe_dependencies`. Use a snapshot for the same public
base, platform and Python major/minor. See [dependency preparation](prepared-probe-dependencies.md).
The operator verifies and copies the snapshot into each isolated solver and
public-check container. It verifies declared imports and versions and creates
Linux launchers for their console entry points before the first model call.
