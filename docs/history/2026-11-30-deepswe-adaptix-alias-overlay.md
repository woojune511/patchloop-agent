# Adaptix alias overlay failure diagnosis

2026-11-30 KST. Provider-free, `official=false`.
Follow-up to the [operator reconstruction](2026-11-30-deepswe-adaptix-reconstruction.md).
The reconstruction's single native feature failure exercised two
`name_mapping` providers assigning different explicit aliases to the same
field. The first provider's alias loaded and the later provider's alias also
loaded, where the grader expected a missing-field error for the latter.

The public issue says `overlay-mergeable aliases` and `first-wins-per-field`.
Public upstream documentation explains recipe ordering and
`OverlayProvider` implements first-provider priority. The later provider
can supply aliases for fields the first provider omits. For a field present
in both, the first provider's whole alias tuple wins. The reconstructed
`_merge_aliases` used `aliases + old.get(field_id, ())`, which kept both
tuples. The loader then tried the primary key followed by every retained
alias. This is distinct from the list of alternative keys inside one
provider or from the generation of aliases by `alias_style`.

The solver's last probe used a base and derived class and asserted that both
classes' explicit aliases for the same field load. It also exercised two
generated naming styles. The final turn changed `UPPER` to `UPPER_SNAKE`.
Those assertions accepted the concatenation behavior and did not exercise
rejection of an overridden alias.

A public-input probe on the exact reconstructed patch used new sample names
and a second field to distinguish replacement by field from discarding a
whole provider. A diagnostic that changed only the alias-map merge rejected
the overridden alias and preserved both aliases within the winning list,
along with the lower provider's alias for the second field. Reversing the
provider order reversed which alias was accepted. The unchanged final solver
probe passed on the reconstruction and failed at the explicit parent alias
assertion with the diagnostic change. Both passed the 203 registered public
tests. No new native or model execution took place. The diagnostic changes
were confined to disposable public containers.

Evidence is under `C:/pt/deepswe-adaptix-alias-overlay-diagnosis-b4e63/`.
The original live attempt remains unsubmitted.
