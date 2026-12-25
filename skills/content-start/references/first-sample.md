# Set up my content system

Use this on first setup, an editor change or a request to try the job again. A content job can start in chat. Ask for access only for a step that really needs it.

When a business has a work history, consult docs/founder-work.md and its format-specific content plan. Apply the latest approved keep and avoid choices to one sample. For a correction, distinguish a one-off edit from a lasting creative direction. If the kit is missing still deliver the portable brief.

1. Identify the business and a real buyer question or useful idea. Read only approved context for that business. Check an open test before suggesting a new one. Use the question without identifiable client details unless cleared. If nothing is available, ask for the last problem they saw. Do not manufacture a testimonial.
2. Offer one choice at a time with the host's question control when available. Ask for the outcome (explain, demonstrate, invite a research conversation or another goal), then the format (post, short clip, carousel or another format). Respect a combined brief. Use their channel, language, existing preferences and budget. Ask for missing details only.
3. Offer "Use my editor", "Check the local kit" or "Give me a handoff". Accept any tool name or later change. Check whether the selected tool is installed, reachable, allowed and able to do this operation. If unknown, ask what it accepts and keep the handoff portable. Never assume a plug-in, supported import, current price or that you can control an app. Do not install anything just because a tool was selected.
4. Produce one useful sample immediately. For a post, write the actual opening, one specific observation and a question. For a carousel, give each panel its copy, visual and source. For a clip, give a spoken opening, shot order, caption text and edit notes. Use only real timecodes and mark missing media. Until selling permission is confirmed, stick to research. Check rights, private material and any claims before review.
5. For local video with execution, run `python scripts/content_kit.py system` from the install. It checks tools without saving a profile. Offer the supported path from video-edit. A missing editor still leaves a script and shot list. Ask separately before any installation, model download, external transfer or render that creates files. Inspect actual exports before claiming a cut is ready. For external editors give a shot list with source, in/out, spoken text, on-screen text, sound cue and export requirement. Use the founder's actual editor terminology only when verified.
6. Ask what to keep or change in the sample. For a lasting preference use `skills/hire/references/set-up-work.md` and read back the named business and format with work_profile. An editor change updates only tools unless the founder says otherwise. A chat-only host returns the approved brief to copy. A local review request continues through `references/production.md`. Stop before sending or publishing.
7. End with the actual draft or file, anything blocked, and one way to use it again. Ask which qualified responses or buyer conversations followed. A produced asset alone earns no buyer milestone.

## Portable sample from reviewed words

For a local handoff, first draft the words in chat from cleared material. Ask which exact lines may appear in this draft. Keep private notes, examples and client details out. Feed only those lines as JSON on standard input, using the agreed business alias and format. A synthetic example follows.

    python scripts/founder_work.py orchard --job content --format video --sample
    {"cleared":true,"lines":["Who hears about a delivery delay first?","Picture a shop waiting for a van.","What happened the last time your route changed?"]}

Choose post for copy, carousel for panels or video for shots and captions. If the plan asks for a decision, resolve it first. Show the sample separately from private preferences and corrections. Review the editor and direction with the founder. An editor name is a handoff destination. The command assembles text in memory. It never opens an editor, invents source times, uploads, renders, saves or publishes anything. Until the founder clears the words, keep working in chat. The clearance flag only records the caller's assertion for this run.

## Example handoff with no editor access

For a synthetic scheduling tool, the founder wants a short research clip. No recording is supplied.

- Open on a blank calendar. Say "When the driver changes the delivery time, who updates the shop?"
- Cut to a staged timetable with invented names. Caption the two time changes. Keep the original speech intact.
- Close with "What happened the last time this changed for you?" Ask the founder to verify the wording. Source timecodes and export are pending.

A repeat request can be as short as "Make the next clip for Orchard in the same style, using this approved recording." Recheck current tools and rights on every run.

