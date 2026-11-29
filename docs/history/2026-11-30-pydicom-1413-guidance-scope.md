# pydicom #1413 guidance patch scope replay

2026-11-30 KST. Provider-free, `official=false`. Follow-up to the
[checked submission prompt pair](2026-11-30-pydicom-1413-b-guidance-ab.md).

## Question and trajectory

Both solvers passed the reported OL byte-input replay. The guidance patch
touched four files. This comparison locates the change in scope and tests
whether the added edits were necessary for the reported behavior or the
observed acceptance.

Original B reproduced the failure by assigning and saving bytes at request
10. It inspected related code but kept its change inside `dataelem.py`.
Request 40 showed the formerly failing OL bytes remained intact and saved.
The solver ran the existing data-element and writer tests before submitting.

Guidance B observed the OL split at request 13. Request 34 changed only the
`DataElement.value` separator exceptions to include OD, OL and OV. Request
35 showed the array-derived bytes remained bytes and the writer accepted
them. The output entered request 36. Request 42 then probed a different
operation. `Dataset.to_json()` on the OV `ExtendedOffsetTable` raised
`TypeError: Object of type bytes is not JSON serializable`. That result
entered request 43. Request 43 added the OV JSON encoder/decoder
classification and length display changes in `dataelem.py` and
`jsonrep.py`. It also enlarged the lists for four-byte explicit VR lengths
in `valuerep.py` and the separate lightweight reader `util/leanread.py`.
The preceding investigation had inspected both length tables. Its targeted
OV fixture test had already passed in request 25. The new edits preceded
the first submission, so there was no submission rejection or feedback
during this expansion.

## Controlled replay

Retain the exact setter hunk from the guidance submission
`sha256:ac00c868e742dccd71dfd557eef73222b39b3c09ef9bc940f0fa43a47d1dc773`.
Remove every other hunk. The scripted submission was exported as
`sha256:78e08e23caa5386e3f8f133c27e009fd29c77a6666a8895fb1a0bddfe9265aef` on
the same public base and pinned image. No provider calls were made.
Failure of the reduced patch on the frozen OL replay or the same acceptance
checks would have shown that the extra changes mattered to those outcomes.

| Check | Setter only | Full guidance patch |
| --- | --- | --- |
| OL byte save/read, with ordinary OL and OB controls | PASS | PASS |
| Registered public regression | 212 passed | 212 passed |
| Independent native grading | 304/304, PASS | 304/304, PASS |
| Existing JSON suite and two OV/UV reader fixtures | 26 and 2 passed | 26 and 2 passed |
| Targeted OV JSON byte round trip | TypeError on encode | InlineBinary, original bytes recovered |
| Lightweight reader on identical OV bytes with a four-byte length | Zero-length value | Eight original value bytes |
| Emitted explicit little-endian UV header in the probe | 8 bytes | 12 bytes |
| Display of a 32-byte OL field | Bytes literal | Length summary |

The report establishes that the extra hunks were unnecessary for the
reported OL problem and the observed acceptance. The OV JSON change fixes
another observed path. The header and lightweight reader probes establish
local behavior differences with controlled inputs. They do not evaluate
full format compatibility. The trajectory shows why the solution grew
during this run, while the single prompt pair cannot isolate the cause of
that expansion. No runtime or task changes were made.

External evidence is under `C:/pt/pydicom-1413-b-guidance-setter-only-c2d1ad/`,
including the reduced patch, independent acceptance, public receipts,
verified request delivery and neighboring behavior probes.
