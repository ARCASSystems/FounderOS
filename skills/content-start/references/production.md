# Direct a piece of content

Identify the business and format before selecting any reference. Read only its approved preferences and cleared sources. Start from the intended audience and the one change the piece should make. Give a short sample before proposing a batch.

| Format | First editorial choice | First check |
|---|---|---|
| Talking clip | Start at a complete thought. Keep the words that explain it. | Compare the cut with the transcript, especially names and negatives. |
| Trailer | Set up a question. Time a reveal to the music or silence. | Confirm rights to the recording and identify the exact beat that changes the story. |
| Product demonstration | Show the problem, the action and the observable result. | Verify the same product and claim appear in the evidence. |
| Testimonial | Preserve the speaker's meaning and their qualifications. | Confirm consent and check any translation against the original. |
| Event | Lead with why someone was there. Use an action to connect two views. | Check permission for recognizable people and listen to the room sound. |

For each beat give source and time range, spoken line, visible change, sound cue and purpose. Drop shots that repeat the previous point. For a carousel use panel numbers instead of times. A cover should remain legible at feed size. Check that body text and captions leave the subject visible.

Use video-edit for talking clips. For other production work check the founder's installed editor against the specific operation. If unavailable, return the shot list and edit notes. Connecting an outside editor follows rules/outside-capability.md. Never promise an export on a machine that only supports planning.

## Review the delivered file

Open the exported revision. For video, watch at normal speed muted, listen separately and check the combined result. Identify the moment the point becomes clear. Check speech against the picture, caption readability, unexpected cuts and whether music covers a word. Ask for a human phone check if unavailable here. A measured loudness or a frame sheet cannot answer these questions. Report each unperformed check.

For a local review, first confirm user/review/ is excluded from history. With permission for the exact files, put a copy under user/review/media/ and add it to user/review/reviews.sqlite3. Use simple approved filenames and one specific project name. For example:

    python scripts/cockpit_review.py add --title Demo --artifact media/demo.mp4 --entity spring --destination Instagram --draft-file media/caption.txt
    python scripts/cockpit_review.py add --title Cover --artifact media/cover.jpg --entity spring --destination Instagram
    python scripts/cockpit_review.py

Open http://127.0.0.1:8766 on that computer. The caption file is read at review time. Changing it requires a fresh decision. A project groups related items for successive review. Inspect each item individually. To revise, keep the old export privately, replace the working copy after permission and reload. Verify the new revision and any previously approved detail that should stay.

Record the exact revision, page or timestamp, issue and requested change. A one-off correction stays here. Offer a lasting rule only on request or a repeated preference through hire. A ready item is still unpublished. For a calendar handoff give the destination, intended time and timezone, approved revision and open rights checks as a draft. Never schedule from a review decision.
