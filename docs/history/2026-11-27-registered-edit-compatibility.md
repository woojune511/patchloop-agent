# Registered edit compatibility

The edit-tool consolidation at `b2bf9c99` left offline diagnostics and tests tied
to the old mutation name, input shape or write boundary. The full Windows suite
ran 7,895 tests on both that commit and its parent `579c9301`. Of the 849 failures
or errors at `b2bf9c99`, 497 also failed at the parent. Six of the 352 apparent
new failures reproduced the existing intermittent transaction admission error
on both commits. Keeping those six in the comparison exposed a false attribution
that a single full run could not resolve.

In the remaining set, 96 cases rejected the new advice because their checkpoint
consumer matched the old tool and wording. Journal inspection found scripted
`replace_text` calls rejected by the fresh gate. Two representative workflows
passed after changing only the scripted calls to the offered `edit_files` shape.
This supported correcting the consumers without adding another fresh mutation tool.

The follow-up recognizes both receipt types where current diagnostics consume
admitted edits. Offline restoration checks exact pre-images and candidate diffs
and uses the saved file images for a transaction. A recorded replacement retains
the previous restoration path. Read-only diagnostic roles block the entire
mutation family. Fresh test scripts use the current offer and inject failures at
the transaction write boundary. The registered runtime and its resume identity
are unchanged by this follow-up.

The 346 selected cases passed locally with simulated providers. This evidence
covers those scripted paths. The cause and frequency of intermittent transaction
admission failures remain unresolved. There was no live model or paid execution.
