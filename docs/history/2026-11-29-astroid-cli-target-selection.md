# Astroid-1333 target selection in the public Pylint caller

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [public CLI replay](2026-11-29-astroid-submitted-patch-cli-replay.md) reproduced
F0010 on both the base and the submitted B patch. This follow-up kept the CLI
arguments, prepared Pylint 2.12.2, Python 3.9.21, base, submitted patch and fixture
controls and added a Python trace around the same `pylint:run_pylint` entry point.
The traced exit status and diagnostics matched the uninstrumented replay.

In `pylint/lint/expand_modules.py`, `get_python_path()` checks initializer
existence at line 26 to find a search root. For the missing-initializer fixture
it returned `/tmp/repro/src/project`. `expand_modules()` starts with `.` and that
directory at line 61. Astroid's `_get_relative_base_path()` compared `.` with
the absolute filename and returned `None`. Comparing against the directory
itself returned `[]`. Pylint took the module-name fallback `project` at line 69.

At line 71 Pylint forms `src/project/__init__.py` by joining the directory and
filename. At line 101 it adds that path as an analysis target after namespace
lookup falls back to `is_namespace=False`. The later `has_init` calculation
checks the path's filename and module-name shape. The trace shows
`get_module_files(list_all=False)` returns `[]` in the missing-initializer case,
so `file.py` never enters the target list. The only target is the nonexistent
initializer. Pylint `get_ast()` then passes it with `source=True` to Astroid
`ast_from_file()` → `file_build()` → `open_source_file()`.

B changes the package callback arguments after a module path has been found.
The trace shows that the failing CLI still took the same earlier search and
fallback path in both arms. In the initializer-present control the search root
became `/tmp/repro`, the module name became `src.project`, and both the
initializer and `file.py` reached `get_ast()`. This identifies the public caller
path and why the B intervention missed it under this fixture. No runtime change,
new candidate patch, or private evaluation was part of the trace.

External evidence under `C:/pt/astroid-cli-trace-831da087/` includes the tracer,
the comparison, and per-variant JSON with the trace records in `stderr`.
Both containers were removed.
