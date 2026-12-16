# Execute a portable FounderOS review

Read [the artifact acceptance cases](cockpit-artifact-review.md) and the runtime contract in [CLAUDE.md](../CLAUDE.md). Use one synthetic fixture set and the same operator-owned record across models. A model may run on a laptop, an online service or a cloud worker. Discover its actual workspace, commands, media access and permissions at session start.

| Surface available | First proof | How work resumes |
| --- | --- | --- |
| Conversation with supplied context | Read a dated brief and return a proposed decision quoting the artifact revision. | Operator imports the draft and confirms its target. Report that transfer is pending until verified. |
| Connected folder with writes | Save an authorized draft under the operator profile and read it back by identifier from a second session. | An executor picks up the saved draft. Use the existing reasoning and local-writes skill classes. |
| Workspace with execution | Verify the checkout and media tools, run the content kit fixture and open its output from the queue. | Record the version, decision and receipt through the same writer used by the UI. A cloud machine may need explicit access to media held elsewhere. |
| Phone voice with an authorized connection | Speak a dated brief, capture one draft, simulate a retry and recover exactly one item at the desk. | Name the saved item aloud. If disconnected, preserve the draft for confirmed transfer. |

## First deliverable

1. Find the installable entry point on the intended release branch. Record its command, revision and enabled modules. If the distributable Cockpit is missing, implement the smallest installable queue-to-PDF flow with a synthetic fixture and document how the operator starts it.
2. Use a three-page PDF and a related social draft. Track the work item, operator workspace, attachment reference, reviewed revision, relation to the next item and persisted decision. Reuse existing identifiers and the existing writer wherever available. Keep storage paths and credentials under the operator's control.
3. Open page three, request a correction, approve the revised PDF and advance. Reopen in a second session. Verify the page reference, revision, decision and next item. Replace the PDF mid-review and simulate a duplicate submission. Preserve legacy attachment-free cards, empty states and keyboard/phone navigation.
4. Run the acceptance brief's remaining media and personalization cases as separate increments. Compare desktop and narrow-screen evidence, queue position and time or clicks to the artifact. In each model trial record exact runtime capabilities, attempted action, actual persisted result, reviewer correction and usage. Record missing tools alongside the fallback exercised.
5. For release, repeat on a clean install and an existing customized install. Include an update pack and by-hand path, the tests run, any skips and the artifacts actually played. Run with a local model and an independently hosted runtime before claiming cross-runtime operation. Compare available Medium and High settings on identical independent inputs as a separate model-quality trial.

## Reproduce the content baseline

From the public checkout run the following with Python and ffmpeg available.

    python -B -m unittest discover -s .github/tests -p test_content_kit.py -v

Check whether the end-to-end render ran or was skipped. Keep an editorial playback review alongside the technical result. A reusable editorial finding names the exact export, timestamp, intended beat, observed problem and requested edit.