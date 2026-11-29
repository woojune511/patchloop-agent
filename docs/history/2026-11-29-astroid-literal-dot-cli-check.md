# Astroid-1333 literal dot search-root check

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [CLI trace](2026-11-29-astroid-cli-target-selection.md) found that Astroid
compared an absolute filename with the literal search root `.` before Pylint
fell back to the short module name. This check asks whether resolving that root
alone is sufficient for the public caller to inspect the input file.

Two fresh containers used the same base source archive, B's image, Python
3.9.21, the verified Pylint 2.12.2 caller snapshot and the prior uninstrumented
`pylint src/project` runner. The candidate was built directly from public base
`d2a5b3c7b1e203fec3c7ca73c30eb1785d3d4d0a`. In `_get_relative_base_path()` it
resolves `path_to_check` with `os.path.abspath()` only when it equals `.` before
the existing `normcase()` call. The two-line patch changes `astroid/modutils.py`
and has hash `sha256:5e666ca688970d88a24c325d0b49d36b981283dab7b9c8e4d6007cb18ed5b2b9`.

| Source | Missing initializer | Initializer present control |
| --- | --- | --- |
| Base | F0010, no `file.py` diagnostic | No F0010, W0611 on `file.py` |
| Base with literal-dot normalization | No F0010, W0611 on `file.py` | No F0010, W0611 on `file.py` |

The operator-authored change removes the reported symptom and restores analysis
of `file.py` in this public fixture while preserving the initializer-present
control. This check covered two CLI inputs per source. The registered regression
suite and independent native acceptance were not run on this candidate.

External evidence under `C:/pt/astroid-dot-cli-1db8efb7/` includes
`literal-dot.patch`, `scope.json`, `comparison.json` and the per-variant CLI
outputs. Both containers were removed.
