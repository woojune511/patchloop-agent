# DeepSWE Adaptix checked submission diagnostic

2026-11-30 KST. Closed, `official=false`, claim-ineligible.

## Question and scope

Observe whether the current checked solver independently checks successful
alias-only loading and rejection of a primary key sent together with its alias.
The public Adaptix task explicitly specifies both outcomes and recognizes alias
keys under ExtraForbid. The operator's probe paired those requirements and
added load-only dumping and existing-key controls. The solver received the
release instructions and three existing upstream test modules. It did not
receive the probe, verifier inputs or any previous patch.

PatchLoop `9607295c`, mini-SWE-agent `a83fcae8`, DeepSWE v1.1 release
`0b9fabbb`, Adaptix base `a691069f`, image digest
`sha256:528654670f3c591e6491fc6fa01a0b8905bc8dee1b0557c5e76231bcc206f8fe`.
One approved fresh B with `gpt-5.4-2026-03-05` xhigh. Limits were USD 8.00,
100 model calls, 150 actions, 2,400 solver seconds and a 360-second response
timeout. There was no repeat or additional live run.

## Preflight

The original base passed 203 registered public tests on host Python 3.12 and in
the pinned image. The scripted no-op submission's first isolated native
application failed because the Windows Git archive contained CRLF-converted
bytes. Re-exporting without conversion reproduced all 488 archived file
blobs byte for byte. The second scripted run reached submission, public
checks and independent grading, with 0/44 feature and 2,738/2,738
preservation. The base probe confirmed absence of the aliases parameter and
passed both pre-existing behavior controls. No provider calls occurred in
preflight.

## Live result

| Model request | Recorded action |
| --- | --- |
| 39 | First source edit, followed by changes to the facade, layout and code generator |
| 80 | Existing public checks hit an unhashable dict during collection |
| 84 | Same public checks passed after the model changed the overlay handling |
| 90 | Started manual alias and conflict verification. The conflict was reported as ExtraFieldsLoadError inside an aggregate error |
| 95 | Manual script passed alias-only load, primary-plus-alias rejection, primary-only dump, actual alias trail and schema properties |
| 96 | Alias collection and further collision cases passed. The collection case used ExtraCollect behavior |
| 100 | Adjusted an alias-style example and passed it, then reached the call limit before issuing submit |

The checked-in test run was performed by Bash within the solving environment.
The logged manual scripts do not establish alias-only loading under ExtraForbid.
No `submit()` call occurred, so no clean submission check, operator replay or
native verdict was produced for the live attempt. The working-tree diff was
not used for grading. Final status `LimitsExceeded`, submitted false,
native `NOT_RUN`, 112 Bash actions, 786.90 seconds and USD 3.390689 settled.
All 100 counts and generations reconciled and solver cleanup was confirmed.

The run shows that the current solver can discover a key conflict check from
the public task. The absence of a final artifact leaves correctness open.
The observed cutoff occurred during further public case checks after the
registered suite and several feature examples had already passed. It raises
a separate question about when the agent hands its candidate to checked
submission under a call limit.

External evidence is under `C:/pt/deepswe-adaptix-baseline-19ae63/` with the
frozen scope, preflight results, live journals, and trajectory audit. The
failed archive preflight remains under `C:/pt/deepswe-adaptix-baseline-19ae62/`.
