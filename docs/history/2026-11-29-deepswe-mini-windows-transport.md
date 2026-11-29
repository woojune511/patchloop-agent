# DeepSWE mini A/B with Windows script transport

2026-11-29 KST. Development smoke, `official=false`, claim-ineligible. Zero
model calls. Both arms used the previously exposed DeepSWE v1.1 task
`mashumaro-flattened-dataclass-fields` and the same cached, pinned image and
public source archive.

## Problem and change

The earlier DeepSWE pilot recorded `WinError 206` before dispatching a long
Bash script as a Windows command-line argument. Porting `645f0954` to the
current mini adapters lets both solver and public-check shells stream UTF-8
scripts through `docker exec -i`. The receiver waits for the terminator and
redirects the executing script's stdin to `/dev/null`. The checked-submission
workdir, execution-user handling, deadlines, and bounded capture still apply.

## Verification

Both arms executed the same 140,212-byte UTF-8 script on the Windows host.
The script checked empty implicit stdin, a here-document and pipeline, and
appended a one-line source comment. An incomplete frame left its sentinel
file absent. The two submissions were byte-identical.

| Arm | Submission | Existing public checks |
| --- | --- | --- |
| A, pinned default mini | Upstream marker | A ran selected tests inside its working container. A fresh recheck of the exact submitted bytes passed all 29,884 registered tests. |
| B, checked submission | `submit()` | The fresh checker passed all 29,884 registered tests before accepting those same bytes. |

An initial mock A ran the full suite in one Bash action alongside the host
`quick` suite. That action reached the existing 60-second Bash timeout, and
the solver was cleaned up. The successful fresh mock used the default Bash
and submit contract, ran selected tests during the solve, and used the full
registered check timeout for the separate clean public replay.

This experiment exercises command transport, testing and delivery with a
scripted source-comment patch. Both submissions reached the independent
verifier after solver cleanup. All 30,014 preservation cases passed in each
arm. Feature grading reported FAIL, as expected for the comment-only change.
The smoke supplies no comparative model-performance evidence.

Focused runtime checks, Ruff, and `quick` passed. `quick` reported 1,367 tests
passed and one skipped, including both isolated mock evaluation paths.

Verification artifacts are under `C:/pt/deepswe-mashumaro-transport-ab-1f7a3a8a/`.
The prior mock attempt is preserved under `C:/pt/deepswe-mashumaro-transport-ab-a677aee0/`.
