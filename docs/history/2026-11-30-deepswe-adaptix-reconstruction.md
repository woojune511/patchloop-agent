# Adaptix provider-free reconstruction of the final logged edits

2026-11-30 KST. `official=false`, claim-ineligible.
Separate from the [live run](2026-11-30-deepswe-adaptix-baseline.md), which
remains unsubmitted with independent grading `NOT_RUN`.

The user authorized an operator reconstruction to learn whether the code
at the cutoff could pass the public and independent checks. A fresh public
container used the same verified source archive and image. It replayed
twenty completed source mutations in order, identified by matching
`action_id`, `input_hash` and command bytes against the original journal.
The raw outputs of all twenty commands matched. After replay, both the
recorded four-file diff stat and the recorded first 260 diff lines matched
byte for byte. The reconstructed patch has 773 lines. Full original bytes
are unavailable for direct comparison beyond the logged portion.

The operator submitted the reconstructed patch in the fresh environment to
exercise the public gate. Its SHA-256 was
`30f3e5db5b760703332be7c0466638ff244ca7582b46841cb53e8ba0f02cbc93`.
That same hash was checked again on a clean public base and passed to the
unchanged isolated evaluator after cleanup.

| Check | Reconstruction |
| --- | --- |
| Registered public tests | 203 passed |
| Alias-only load under ExtraForbid | PASS |
| Primary plus alias conflict | PASS |
| Existing key, unrelated-key rejection, and load-only dumping controls | PASS |
| Independent feature cases | 43/44 |
| Independent preservation cases | 2,738/2,738 |
| Independent verdict | FAIL |

The single failure was `test_alias_overlay_first_wins_per_field`. No models
were called. The original result, trajectory and journals were verified
unchanged. Artifacts and cleanup receipts are under
`C:/pt/deepswe-adaptix-reconstructed-e2c5ad/`.
