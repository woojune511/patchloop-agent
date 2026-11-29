# Astroid-1333 CLI replay on the submitted B patch

2026-11-29 KST. Closed, `official=false`, claim-ineligible. Zero model calls.

The [larger-allowance B run](2026-11-29-mini-checked-submission-b80.md) passed the
clean registered public suite and failed independent acceptance. Its helper
checks left the public caller behavior unresolved because the solving container
lacked Pylint. This replay asks whether the exact submitted patch removes the
reported failure while allowing the CLI to inspect `file.py`.

Fresh containers used the previous B image, its hash-verified source archive at
`d2a5b3c7b1e203fec3c7ca73c30eb1785d3d4d0a`, and the verified, prepared Pylint
2.12.2 dependency snapshot. The candidate received the submitted patch with hash
`sha256:8d42b693497062759bb24d79cf9ae77d4f8b3a7b6315c69405ed75a4172c5c6c`.
The environment was Linux with Python 3.9.21. Both runs imported Astroid from
their own checkout, at source version `2.10.0-dev0`. The operator ran the public
`pylint src/project` command from a fresh fixture root. An empty
`src/__init__.py` and `src/project/file.py` containing `import os` match the
reported shape. `W0611` on `file.py` served as the positive analysis signal.

| Source | `src/project/__init__.py` missing | Initializer present control |
| --- | --- | --- |
| Base | F0010 on the missing initializer, no `file.py` diagnostic | No F0010, W0611 on `file.py` |
| Submitted B | F0010 on the missing initializer, no `file.py` diagnostic | No F0010, W0611 on `file.py` |

The patch leaves the publicly reported symptom present in the tested CLI
environment. The positive control confirms the caller can inspect the expected
file. The result establishes a public requirement miss under these conditions.
The evaluator's exact failing cases and the first divergent caller step were
outside this replay. Next diagnosis should follow the directory argument from
Pylint to Astroid and identify where the nonexistent initializer is selected.

External evidence under `C:/pt/astroid-public-cli-c9a659d5/` includes
`scope.json`, `comparison.json`, and complete CLI outputs in the per-variant
results. Both containers were removed. An earlier setup attempt at
`C:/pt/astroid-public-cli-4ce3d239/` used the dependency-preparation image, which
lacked Git for checkout setup. It was cleaned up before any CLI case ran.
