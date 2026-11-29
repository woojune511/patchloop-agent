# DeepSWE mashumaro flattened child alias diagnosis

2026-11-30 KST. Closed, `official=false`. Follow-up to the
[360-second A/B](2026-11-30-deepswe-mashumaro-live-ab.md).

## Question and evidence

Both exact submissions passed the same 29,884 public tests and the simple public
flatten round trip. Independent grading passed 63/66 new feature cases for A
and 66/66 for B. Both passed 30,014/30,014 preservation cases. Reading the
recorded verifier result localized the difference to one interaction:

| A's failed feature case | A's serialized key | Expected key |
| --- | --- | --- |
| `test_flatten_rename_with_child_serialize_by_alias` | `myField` | `custom_field` |
| `test_flatten_rename_partial_with_child_serialize_by_alias` | `fieldA` | `custom_a` |
| `test_flatten_rename_with_child_alias_roundtrip` | `myVal` | `custom_val` |

The second assertion differed only on the renamed field. The third stopped at
the serialization assertion, before its deserialization check.

A merges the serialized child dictionary and looks up each emitted key
literally in the rename map. The child can emit its alias while the rename
entry names the original field. A also transforms the child's accepted input
spellings separately by literal key. B resolves rename entries to the
underlying field path, maps both its plain name and alias to the requested
flat output key, and maps that output key back to the child's primary input
key. Unmapped fields keep their own alias behavior.

Both solvers inspected upstream `tests/test_aliases.py`. A ran alias-only
and rename-only examples and also ran a combined example with separate rename
entries for both the field names and the aliases. That example exercised
literal key mappings and could pass while a field-name-only rename was
ineffective for an alias emitted by the child.

## Public-input check

The public issue explicitly names `flatten_rename`, alias collisions and
retaining the child's config. Upstream
`test_serialize_by_alias_config_option` demonstrates the emitted child
alias, and the nested and deserialization cases show how child configuration
and input aliases affect behavior. Existing tests did not combine these
options with flattening. The brief does not spell out rename precedence or
whether original names, aliases or both may index the mapping. Applying an
explicit field rename to both emitted spellings and keeping the original
behavior on unmapped fields is a reasonable inference from those visible
inputs. The expected input key is testable by reading the newly renamed output.

A provider-free diagnostic used new fixtures on the original public archive
at `de139fd51c4d347666d109a8aea9d25451d908f6` and the same pinned image.
It applied the A and B patches with the hashes from the closed comparison to
separate clean environments and held the fixture and expected keys fixed.
The probe would weaken the interaction explanation if A also failed either
single-option control or produced and read the requested keys with aliases
enabled. No private tests or reference patches entered the environments.

- The base emitted nested dictionaries.
- A and B both produced and read the requested flat keys when aliasing and
  renaming were exercised separately.
- With both options set, A emitted its original aliases and rejected the
  requested renamed keys on input. Reading back its own output still worked,
  so an equality-only round-trip check would miss the contract violation.
- B emitted and read the requested keys with full and partial renaming. The
  unrenamed field retained its alias.

External artifacts are under `C:/pt/deepswe-mashumaro-alias-diagnosis-7e8c9a/`
(`alias-probe.py`, `result.json`, per-arm isolation receipts). The original
patches, trajectories and evaluator reports remain in the closed A/B state
root. The diagnostic made zero model calls and cleaned up all three containers.

## Decision and limit

For this pair, the gap was behavioral coverage of a publicly motivated option
interaction. The new probe was constructed after the failure and establishes
that a test from the public contract could expose the gap. It does not estimate
how often a solver writes such a test. B's first and only submission passed
the registered suite, so these data do not attribute its implementation to
failed-check feedback. No gate or task inputs changed. A future comparison
would need to establish whether solvers independently derive such cases
before submitting.
