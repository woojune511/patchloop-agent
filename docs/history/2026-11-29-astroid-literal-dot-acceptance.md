# Astroid-1333 validation of the literal-dot patch

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [CLI check](2026-11-29-astroid-literal-dot-cli-check.md) showed that resolving
the literal search root `.` removes the reported F0010 and lets Pylint analyze
`file.py`. This follow-up checks broader public regression, the specific
symlink case broken by a historical change, and independent acceptance.

The operator-authored two-line patch was read from the CLI check and verified
against its recorded hash before execution. All checks used that artifact
`sha256:5e666ca688970d88a24c325d0b49d36b981283dab7b9c8e4d6007cb18ed5b2b9`
on the original Astroid base `d2a5b3c7b1e203fec3c7ca73c30eb1785d3d4d0a`. The
two public checks each ran in a fresh isolated public environment. After those
containers were removed, the pinned native evaluator used its own environment
and the same patch bytes.

| Check | Result |
| --- | --- |
| Registered `base-regression` over `tests` | PASS, 1,231 passed, 69 skipped, 15 xfailed |
| `tests/unittest_modutils.py::ModPathFromFileTest::test_load_from_module_symlink_on_symlinked_paths_in_syspath` | PASS, one test run independently |
| Independent native evaluation | Complete, resolved, scope PASS |

Public and native cleanup were confirmed. This establishes acceptance for the
operator-authored patch on this task and preserves the previously broken symlink
case. The evidence leaves live agent repair gain and public-test-failure recovery
open.

External evidence under `C:/pt/astroid-dot-validation-aca455b2/` includes
`scope.json`, `result-summary.json`, `public-full/result.json`, and
`public-symlink/result.json`.
