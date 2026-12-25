# Founder OS Commands Reference

The full reference for every slash command. The registry in `skills/index.md` names each command's **outcome** in one line and the natural-language phrase that triggers each one. This file tells you everything else: arguments, what runs, what changes on disk, what appears in chat, and what to run next.

FounderOS routes on natural language. Each command below leads with the natural-language phrase the founder would actually say in chat. The slash command appears alongside as a power-user shortcut. If you forget what's available, say "show me what you can do" (or run `/founder-os:menu`) and the OS returns 5 to 7 capability suggestions tailored to your current state.

Each command has seven labels.

- **Or say.** The natural-language phrase the founder would say in chat to trigger the same skill.
- **Outcome.** What appears in chat after the command finishes.
- **Args.** Required and optional arguments.
- **Writes.** Files created or updated. `Read-only` if nothing.
- **Prereqs.** What must already exist for the command to work.
- **When to run.** The signal or trigger that makes this the right next move.
- **Follow-up.** What to run after.

**On a ZIP or clone install, commands have no `founder-os:` prefix. `/founder-os:setup` is `/setup`. Or just say what you want.** The same goes for a curl install. The plain bare commands (`/today`, `/next`, `/pre-meeting`, `/capture-meeting`) work the same on every path. One exception: on a ZIP, clone or curl install, `/status` opens Claude Code's own account screen, so for the OS readiness check say "check my OS readiness".

If a command is not behaving as documented, say "audit the OS" (or run `/founder-os:audit`) to confirm the OS surface is intact, then [open an issue](https://github.com/ARCASSystems/FounderOS/issues).

---

## Setup and identity

### `/founder-os:setup`

- **Or say.** "set up Founder OS"
- **Outcome.** A guided interview across six phases ends with your full operating layer on disk. Final summary lists every file written.
- **Args.** None.
- **Writes.** `core/identity.md`, `context/priorities.md`, `context/decisions.md`, `context/clients.md`, `context/companies.md`, `cadence/daily-anchors.md`, `cadence/weekly-commitments.md`, `brain/log.md`, `brain/flags.md`. Outside your folder, each shown to you first: the auto-memory `MEMORY.md` index in `~/.claude/projects/<slug>/memory/`, and a marked Founder OS block in `~/.claude/CLAUDE.md`, which Claude Code loads in every project (an existing file is backed up first). See [install.md](install.md#what-setup-writes-outside-your-folder).
- **Prereqs.** Founder OS plugin or folder present, a paid Claude plan, Python 3.11 or newer, and you are 18 or over. Setup asks the age question first, checks Python before the interview and offers to get it if it is missing.
- **When to run.** First session, or when you want to re-do setup with fresh answers.
- **Follow-up.** `/founder-os:voice-interview`, then `/founder-os:brand-interview`. Together these complete Day 1.

### `/founder-os:voice-interview`

- **Or say.** "set up my voice profile"
- **Outcome.** A short interview (about 3 writing samples plus 8 shaping questions) plus a voice profile written to disk. The interview captures rhythm, openings, closings, contractions, idiosyncrasies, buyer language, and reading level.
- **Args.** None.
- **Writes.** `core/voice-profile.yml`.
- **Prereqs.** `/founder-os:setup` complete (so `core/` exists).
- **When to run.** Right after setup, or when your voice has shifted and the writing skills no longer sound like you.
- **Follow-up.** `/founder-os:brand-interview`. Then test it: say "write a LinkedIn post about <a small idea>" and confirm the output sounds like you.

### `/founder-os:brand-interview`

- **Or say.** "set up my brand profile"
- **Outcome.** A brand profile and an assets folder. Captures colors, fonts, logo paths, footer text, page size, margins, and any existing visual proof to review later.
- **Args.** None.
- **Writes.** `core/brand-profile.yml`, `core/brand-assets/` folder structure.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Once Day 1 is otherwise stable. Skip if you do not produce branded deliverables yet.
- **Follow-up.** Drop your logo files into `core/brand-assets/` per the paths the interview captured. Test with `your-deliverable-template`.

---

## Discovery

### `/founder-os:writing-score`

- **Or say.** "score my writing", "is my writing getting better"
- **Outcome.** The mean score of your recent writing, the change since last time, the three classes to fix first with a real sentence for each, and one thing to do.
- **Args.** None. Name a file instead and it measures that one file with every hit shown.
- **Writes.** `state/writing-scorecard.md`, `state/writing-scores.jsonl`.
- **Prereqs.** `/founder-os:setup` complete. Python 3.11+.
- **When to run.** Monthly, or after a run of writing. Before sending one document, the ship gate already runs the same count.
- **Follow-up.** Fix the top class in the named file and re-run. A banned word you have decided about belongs in `rules/banned-words-exceptions.txt`, so the gate stops raising it.

---

### `/founder-os:pitch-deck`

- **Or say.** "build my pitch deck", "investor deck", "deck for the raise"
- **Outcome.** A ten-slide spec in markdown with speaker notes, every number tagged with where it came from, and a `.pptx` rendered from it. Ends with what the deck cannot yet defend.
- **Args.** None. Name a company or a raise and it starts there.
- **Writes.** `decks/<slug>-deck.md`, `decks/<slug>-deck.pptx`.
- **Prereqs.** `/founder-os:setup` complete. The render needs `pip install python-pptx`; without it you still get the spec, which pastes into Canva, Gamma, Pitch or Google Slides.
- **When to run.** Before a raise or a big sales meeting. It challenges the story first, which is the part that gets skipped when the deck feels urgent.
- **Follow-up.** Close what the claims check flagged. Take the spec into a design tool for the visual pass.

---

### `/founder-os:where`

- **Or say.** "where is my work", "where did that go", "where did you save it", "I cannot find the supplier list"
- **Outcome.** Your recent work grouped by project, each with the folder named the way you would name it, and an explicit line per folder saying whether a second copy of it exists anywhere. Two or three sentences, not a table of paths.
- **Args.** Optional: what you are looking for.
- **Writes.** Nothing. Read-only, and it never moves, renames, or tidies what it finds.
- **Prereqs.** None. Works on a ZIP install with no version history, and says so plainly rather than implying your work is safe.
- **When to run.** The moment something feels missing - before opening a second chat to hunt for it.

### `/founder-os:menu`

- **Or say.** "show me what you can do" / "what's available"
- **Outcome.** A tailored list of 5 to 7 capabilities scored against your current state. Each row has the natural-language phrasing first, the slash command shortcut parenthetical, and a one-sentence why-now. The single entry point if you forget what's available. Output ends with: "These are tailored to your current state. Say any of the natural-language phrases above. Or ask Claude anything in plain English - most of FounderOS routes by what you say, not what you type."
- **Args.** None.
- **Writes.** Read-only.
- **Prereqs.** Founder OS plugin or repo present. Works on a brand-new install (returns the Day-1 starter set: voice-interview, brand-interview, priority-triage, today, ingest).
- **When to run.** Any time you forget what's available, or when current state changes (new flag, stale cadence, new initiative) and you want to know what to do next.
- **Follow-up.** Say any of the natural-language phrases the menu surfaces, or run the slash command shortcut alongside.

---

## Audit and health

### `/founder-os:status`

- **Or say.** "check my OS readiness". On a ZIP, clone or curl install, say it in words: `/status` there opens Claude Code's own account screen.
- **Outcome.** A weighted readiness score and the next 3 high-impact moves to run. Score breaks down across six buckets: Core, Voice and Brand, Cadence, Business Context, Brain Layer, and Queue.
- **Args.** None.
- **Writes.** Read-only.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Any time. Especially after a long break, before a big push, or when you cannot decide what to do.
- **Follow-up.** Run the top recommended move. If the score is below 60, run `/founder-os:audit` for the full diagnostic.

### `/founder-os:audit`

- **Or say.** "audit the OS"
- **Outcome.** One composite health report covering readiness, wiki state (broken links, orphans, stale entries), brain staleness, voice completeness, and quarantine state. Each section gets a pass or fail.
- **Args.** None.
- **Writes.** Read-only. Optionally writes a dated audit file under `audit-YYYY-MM-DD.md` (gitignored).
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Weekly, or whenever the OS feels stale, or before a major rebuild.
- **Follow-up.** Each failed section names the skill that fixes it (`lint`, `wiki-build`, `dream`, `voice-interview`).

### `/founder-os:housekeeping [fix]`

- **Or say.** "run housekeeping" / "clean up the OS" / "what maintenance is due"
- **Outcome.** Default: a read-only DETECT block - every piece of accumulated OS debt on one screen, each line with severity and its exact fix command. With `fix`: the reversible fixes run in dependency order, then a punch-list of judgment calls and a verify table.
- **Args.** Optional `fix`.
- **Writes.** Detect: read-only. Fix: only reversible AUTO items (anchor bump, rant processing, log archive, unambiguous pointer repoints, wiki graph, snapshot refresh).
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Weekly, alongside the weekly review. Detect mode any time you wonder what has piled up.
- **Follow-up.** Work the punch-list. `/founder-os:audit` for the composite health view.

### `/founder-os:lint`

- **Or say.** tool invocation (run `/founder-os:lint` directly)
- **Outcome.** A list of broken `[[wikilinks]]` (ambiguous slugs now name the deterministic pick the resolver would choose, not just the candidate list), orphan files (no inbound links), entries past their `Decay after:` date, entries that LACK a `Decay after:` field where the anchor date is 30+ days old (soft signal, prefixed `decay-gap`, not a defect), `brain/log.md` past its 300-line cap (reminder, prefixed `log-cap`, not a defect), provenance gaps in `raw/`, and possible contradictions across files.
- **Args.** None.
- **Writes.** Read-only.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Weekly, or after a heavy `/dream` session, or before `/founder-os:audit`.
- **Follow-up.** Fix the named files manually. Run `/founder-os:wiki-build` to refresh the graph.

### `/founder-os:wiki-build`

- **Or say.** tool invocation (run `/founder-os:wiki-build` directly)
- **Outcome.** A refreshed wiki graph extracted from every `[[wikilink]]` across markdown files in the OS. Reports new edges added and dead edges removed.
- **Args.** None.
- **Writes.** `brain/relations.yaml` (the auto section between markers, manual edges are preserved).
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** After adding cross-references in a session. Before `/founder-os:lint`.
- **Follow-up.** `/founder-os:lint` to verify integrity, then `/founder-os:query` to traverse.

### `/founder-os:observation-rollup`

- **Or say.** "roll up observations" or "compress old logs".
- **Outcome.** Weekly JSONL observation logs older than 10 days compressed into `brain/observations/_rollups/YYYY-Wnn.md`. Source files deleted only after rollup verified written. Reports counts: rolled, skipped (pending), skipped (already rolled).
- **Args.** None.
- **Writes.** `brain/observations/_rollups/YYYY-Wnn.md` per compressed week; removes source `brain/observations/*.jsonl` only after verified write.
- **Prereqs.** `FOUNDER_OS_OBSERVATIONS=1` was set at some point (no JSONL files otherwise; the command exits cleanly).
- **When to run.** When the SessionStart brief surfaces "N JSONL files older than 10 days". Safe to run anytime - idempotent.
- **Follow-up.** None. The rollup file is the durable record.

### `/founder-os:since-last-session`

- **Or say.** "what changed since last session" / "what did I miss" / "catch me up"
- **Outcome.** A 5-section delta report scoped to the gap since this command last ran: hours elapsed, `brain/log.md` entries added, flags decayed, commitments now overdue, and files modified in `context/`. The marker advances at the end so the next run scopes to the next gap. First run seeds the marker and prints a one-line note with no delta.
- **Args.** None.
- **Writes.** `brain/.last-session` only. No other file is touched.
- **Prereqs.** `/founder-os:setup` complete. Works without git (Section 5 reports the gap if the install is not a repo).
- **When to run.** At the start of a working session after a gap, before any planning work.
- **Follow-up.** `/founder-os:strategic-read` if you want a fuller orientation after the delta.

### `/founder-os:strategic-read`

- **Or say.** "give me a strategic read" / "where am I" / "what's the state of my OS"
- **Outcome.** A 5-section state-of-the-OS report: Identity anchor, Active commitments and pipeline, Open decisions, Active flags, Next 3 recommended moves. Prepends a STALE line if a cadence header is out of date.
- **Args.** Optional single section key: `identity`, `commitments`, `decisions`, `flags`, or `next-moves`. Pass one to render only that section. An unknown key prints the valid keys and stops.
- **Writes.** Read-only. Nothing is modified.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Returning after a gap and needing one orientation pass. Before a planning session. When a question spans priorities, pipeline, decisions, and flags at once.
- **Follow-up.** Ask for priority triage if the read shows overload, or run `/today` for the day view.

### `/founder-os:os-evolve [source]`

- **Or say.** "evolve the OS" / "what should the OS fix about itself" / "plan the next OS cycle"
- **Outcome.** One dated plan file: last cycle scored (shipped, partial, or dead), numbered gaps each citing its evidence, paste-ready execute prompts, an unchecked reconcile line per prompt, and a kill column naming what this cycle deliberately does not do.
- **Args.** Optional path to the audit or plan to evolve from. Empty uses the newest file in `plans/`.
- **Writes.** Exactly one file, `plans/os-evolve-<date>.md`. Never `CLAUDE.md`, never `rules/`, never a User Layer file.
- **Prereqs.** None, though it earns its place once you have a few flags or an audit behind you.
- **When to run.** After an audit, after two or three flags pile up, or when the OS fails the same way twice. Roughly fortnightly, never on a schedule.
- **Follow-up.** Run the first prompt in a separate session and let that session fill in the reconcile line. This command never executes its own prompts.

### `/founder-os:employee-review <id>`

- **Or say.** "review the follow-up watcher" / "how is that job doing"
- **Outcome.** One recurring job read back in role language (what it is for, what its verdicts say with the why-lines quoted exactly, whether its measure held), then at most three proposed changes to its definition as shown diffs.
- **Args.** The employee id from `roles/employees.yaml`. Empty lists which jobs have a review due.
- **Writes.** Nothing without your yes. On an approved diff: the reviewed row only, plus a `last_review` stamp.
- **Prereqs.** A row in `roles/employees.yaml` and at least one verdict or filed item. With no evidence it refuses rather than inventing a performance story.
- **When to run.** Monthly, or the moment three needs-work verdicts land inside thirty days.
- **Follow-up.** Proposing retirement is a valid outcome, and a retired row keeps its place with a dated why.

---

## Retrieval and recall

### `/founder-os:query <question>`

- **Or say.** "find the file about [topic]" / "search my OS for [topic]"
- **Outcome.** Top 3 to 5 OS nodes that match your question, each with a stable ID, a one-line context, and the multi-hop path that reached it.
- **Args.** One free-form question (default index mode), or `--mode timeline --anchor <slug-or-id>` for a 7-day window, or `--mode full --ids <a,b,c>` for full bodies.
- **Writes.** Read-only.
- **Prereqs.** `/founder-os:setup` complete. `brain/relations.yaml` exists (run `/founder-os:wiki-build` once).
- **When to run.** When you remember a topic but not the file. When you want surrounding entries by date. When you have a known ID and need the body.
- **Follow-up.** If too many matches, use `/founder-os:brain-pass` for synthesis. If you want the body of a specific result, re-run with `--mode full --ids <id>`.

### `/founder-os:brain-pass "<question>"`

- **Or say.** "what do I know about [topic]" / "synthesise across the brain"
- **Outcome.** A synthesised answer in four sections: Answer (2 to 4 lines), Evidence (cited entry IDs), Confidence (high / medium / low with reason), Gaps (what the brain does not know that would change the answer).
- **Args.** One quoted question.
- **Writes.** Read-only.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** A question spans multiple brain files. A keyword query returns too many matches. You want reasoning, not raw text dumps.
- **Follow-up.** Open the cited IDs with `/founder-os:query --mode full --ids <ids>` if you need the source content.

---

## Cadence and review

### `/today`

- **Or say.** "what's on for today?"
- **Outcome.** A 20-line one-screen view of today: anchor, immovable commitments, deep work window, top open decisions, active flags, last 3 log entries, next calendar event.
- **Args.** None.
- **Writes.** Read-only.
- **Prereqs.** `/founder-os:setup` complete. Today's `## Today: YYYY-MM-DD` line in `cadence/daily-anchors.md` rolled forward.
- **When to run.** First thing in the morning. After a context switch.
- **Follow-up.** If the anchor is empty, set it. Run `/next` for the single recommended action.

### `/next`

- **Or say.** "what should I focus on next?"
- **Outcome.** One recommended next action. When your identity carries a snapshot block (Founder Snapshot, or the operator's Role Snapshot), the command routes to the founder-next-move propose engine, which names the single highest-leverage move with a three-option close. Otherwise it runs the generic ranking across priorities, deals, and cadence. Not a list either way. One action with a one-line reason.
- **Args.** None.
- **Writes.** Read-only, except that when it routes to founder-next-move, the engine may save the progress card (`context/progress-card.md`) and its Must Do line, only on your yes.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Whenever you cannot decide what to do next, or after a long break.
- **Follow-up.** Run it. Or push back if the recommendation is wrong, and the model adjusts.

### `/founder-os:morning-loop`

- **Or say.** "morning loop" / "run my morning" / "what needs me today"
- **Outcome.** At most four questions drawn from what is actually waiting, each with narrow options and a recommendation first, then a report of where every answer landed and one coach line naming today's single step. A quiet morning says so instead of inventing a question.
- **Args.** None.
- **Writes.** The files your answers belong to (queue, commitments, flags, the ledgers), plus one `#morning-loop` entry in `brain/log.md` with the coach line. It also closes whatever raised each question, in the same pass.
- **Prereqs.** `/founder-os:setup` complete. It reads only the files that exist.
- **When to run.** First thing, once a day. It refuses a second run the same day.
- **Follow-up.** Do the one step. The coach line is scored by the weekly and monthly reviews.

### `/founder-os:founder-review [YYYY-MM]`

- **Or say.** "review my month" / "score my month" / "coach me through the month"
- **Outcome.** A scorecard counted from your own files (must-dos landed, log days, days since last outreach, work shipped, queue closed versus opened, flags older than 14 days, decisions made versus parked, last month's commitments), then at most five coaching questions, ending in at most three commitments with dates.
- **Args.** Optional month as `YYYY-MM`. Empty scores the month just ended.
- **Writes.** At most three items in `cadence/queue.md` titled `Review commitment: <your words>`, and one entry in `brain/log.md`. Nothing into any file another person reads.
- **Prereqs.** `/founder-os:setup` complete, plus about a month of use so the counts mean something.
- **When to run.** Monthly, first Sunday, riding the weekly review rhythm. It refuses a second run in the same month unless you ask.
- **Follow-up.** The commitments feed the daily coach line, and next month opens by scoring them.

### `/pre-meeting <subject>`

- **Or say.** "prep me for my call with [name]"
- **Outcome.** A pass-or-fail verdict on the pre-meeting gate. Pass requires a capture artifact (notes file, doc link, or transcript path) and an ask (what you want from the meeting). Fail names what is missing.
- **Args.** Subject (person, company, or meeting topic). Use a slug.
- **Writes.** On pass, an intent entry in `brain/log.md` with `#pre-meeting` tag and a stable `log-YYYY-MM-DD-NNN` ID.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** 10 to 30 minutes before any meeting that matters.
- **Follow-up.** `meeting-prep` skill if you need a brief. After the meeting, `/capture-meeting`.

### `/capture-meeting <subject>`

- **Or say.** "capture this" / "log this"
- **Outcome.** A routed summary: meeting log entry in `brain/log.md`, updated client status in `context/clients.md` if the subject matches an existing row, and any new open commitments named.
- **Args.** Subject (matches the slug used for `/pre-meeting`).
- **Writes.** `brain/log.md`, `context/clients.md`, optional `context/decisions.md` if a decision was made.
- **Prereqs.** `/founder-os:setup` complete. A transcript or brain dump pasted in chat or available at a path.
- **When to run.** Right after the meeting, while context is fresh.
- **Follow-up.** Open the named files to verify routing. Add anything the model missed.

---

## Capture and processing

### `/founder-os:capture-sweep`

- **Or say.** "sweep my meetings" / "anything new to capture" / "check my recorder"
- **Outcome.** Every new capture sorted into exactly one of four types (a conversation with a client or contact, training media, internal talk, personal), with the sorting decision printed per item, then proposed queue items and provisional-fact rows you approve in one batch.
- **Args.** None.
- **Writes.** Queue items in `cadence/queue.md`, rows in the provisional-fact ledger, and its own marker. Never a person's record, never a transcript, never personal data.
- **Prereqs.** None. With no recorder connected it sweeps `capture/inbox/` and says plainly that no recorder is bound.
- **When to run.** Mornings, or at the end of a day with meetings in it.
- **Follow-up.** `/founder-os:catch-up` files the raw words; this decides what each item is for. Personal items are skipped and counted, never filed.

### `/founder-os:catch-up`

- **Or say.** "catch up" / "process my inbox" / "I sent myself some notes"
- **Outcome.** Every away-from-laptop capture filed into the brain: `capture/inbox/` drops, pasted text, and connected meeting-notes transcripts land in `brain/rants/` with provenance and `processed: false`. Names are checked against `context/names.md`; unknowns stay marked `(sp?)` and are asked about once, in one batch. Ends by offering `/founder-os:dream`.
- **Args.** None required. Pasted capture text may follow the command.
- **Writes.** `brain/rants/<date>-<slug>.md` per capture; swept files move to `capture/inbox/.processed/`; confirmed name corrections append to `context/names.md`.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** First session back after time away from the desk, or whenever the inbox has files.
- **Follow-up.** `/founder-os:dream` to distil. Channel guide: [docs/capture-anywhere.md](capture-anywhere.md).

### `/founder-os:rant`

- **Or say.** "I want to rant" / "let me dump something"
- **Outcome.** One short qualification, then a route to a decision, draft, plan, log, or a new `brain/rants/<YYYY-MM-DD>.md` file holding your raw dump verbatim.
- **Args.** None. Pasted or dictated content follows the command.
- **Writes.** `brain/rants/<YYYY-MM-DD>.md` only when the answer is capture. Other routes use the named skill.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Mid-day, end-of-day, or whenever you need to think out loud and decide if the thought needs action now.
- **Follow-up.** If captured, `/founder-os:dream` later in the day or week to process unprocessed rants into structured entries.

### `/founder-os:dream`

- **Or say.** "process my rants" / "dream on the rants"
- **Outcome.** A 5-line digest in `brain/log.md` with stable-ID citations, plus new entries in `brain/patterns.md`, `brain/flags.md`, `brain/decisions-parked.md`, `brain/needs-input.md` as warranted. A rant that says how you want to be worked with also proposes a row in the Proposed table of `core/working-preferences.md` - proposed, never applied, because this command runs unattended. Each rant marked processed. If the opt-in observation log is enabled, today's tool calls are rolled into an OBSERVED section.
- **Args.** None.
- **Writes.** `brain/log.md`, `brain/patterns.md`, `brain/flags.md`, `brain/decisions-parked.md`, `brain/needs-input.md`, `core/working-preferences.md` (Proposed table only), `context/clients.md` if a client signal surfaces. Marks rants processed in place.
- **Prereqs.** `/founder-os:setup` complete. At least one unprocessed rant in `brain/rants/`.
- **When to run.** End of day, or when `brain/rants/` has 2+ unprocessed files.
- **Follow-up.** `/today` or `/next` to act on any new flags.

### `/founder-os:log-reply`

- **Or say.** "log this reply" / "I got a reply" / "they responded" / "log this thread"
- **Outcome.** A pasted thread (WhatsApp export, Telegram dump, email body, voice memo transcript) is turned into one structured `brain/log.md` entry per conversation, with participants, dates, key updates, commitments, action items, and mentions. Asks you to label the source format rather than guessing. Different from `/capture-meeting`, which is for a meeting you ran.
- **Args.** None. The thread body and source label follow the command, or you paste them when prompted.
- **Writes.** `brain/log.md` directly (auto-runnable). Proposes, never auto-writes, updates to `context/clients.md` and `context/leads.md`. You confirm each proposed row before it lands. Strips any `<private>` blocks before writing.
- **Prereqs.** `/founder-os:setup` complete. `brain/log.md` present.
- **When to run.** A reply or thread landed and you want it on disk and cross-referenced before the context decays.
- **Follow-up.** The new entries surface in the next `/founder-os:since-last-session` and weekly review.

---

## Brand and content

### `/founder-os:brand-voice-interview`

- **Or say.** "set up a brand voice" / "capture our brand voice" / "add a brand"
- **Outcome.** An interactive interview captures a single brand's writing voice and positioning. Different from voice-interview, which captures the OPERATOR's personal voice. Walks brand samples, shaping questions, buyer language, and anti-examples, then writes two files under `brands/<slug>/`.
- **Args.** Optional brand slug (e.g. "set up brand voice for acme"). If absent, the skill asks.
- **Writes.** `brands/<slug>/voice.yml`, `brands/<slug>/positioning.yml`.
- **Prereqs.** `/founder-os:setup` complete. At least 2 to 5 real brand samples (existing captions, product copy, customer emails) to feed the interview.
- **When to run.** Once per brand the operator runs. Re-run when the brand voice or positioning has shifted.
- **Follow-up.** Test with `/founder-os:campaign-from-theme` or `/founder-os:review-responder` and confirm the output sounds like the brand. See `skills/brand-voice-interview/SKILL.md`.

### `/founder-os:campaign-from-theme <theme>`

- **Or say.** "build a campaign" / "campaign for [topic]" / "plan a campaign" / "draft a launch campaign"
- **Outcome.** A campaign brief with sequencing rationale, then 3 to 7 content drafts in the right voice. The skill REFUSES to generate content until five funnel-gating questions are answered: speaker (operator or brand), objective (awareness / consideration / conversion / retention / advocacy), audience segment + temperature (cold / warm / customer), channel-fit logic, and success metric. Industry-standard generators skip these and produce throwaway output.
- **Args.** A theme (one phrase or sentence describing what the campaign is about).
- **Writes.** Campaign brief and drafts to a campaign folder (location chosen during the interview).
- **Prereqs.** `/founder-os:setup` complete. Voice profile filled. If a brand is the speaker, `brands/<slug>/voice.yml` and `brands/<slug>/positioning.yml` should exist (run `/founder-os:brand-voice-interview` first).
- **When to run.** Before any multi-piece campaign, launch, or sequenced content push.
- **Follow-up.** Run drafts through your usual approval flow. See `skills/campaign-from-theme/SKILL.md`.

### `/founder-os:review-responder <message>`

- **Or say.** "draft a reply to this review" / "respond to this DM" / "reply to this WhatsApp" / "respond to this customer" / "answer this Google review"
- **Outcome.** A draft reply to an incoming customer message in the right voice for the channel and brand. Works for Google reviews, Trustpilot, Instagram DMs, WhatsApp Business inquiries, customer emails, Yelp, Facebook comments, and any inbound. Asks one question first: whose voice should the reply use, operator or which brand. Then drafts the reply.
- **Args.** The incoming message (paste it, or describe it).
- **Writes.** Read-only by default. Returns the draft in chat. The operator copies and sends.
- **Prereqs.** `/founder-os:setup` complete. Voice profile filled. If responding as a brand, `brands/<slug>/voice.yml` and `brands/<slug>/positioning.yml` should exist (run `/founder-os:brand-voice-interview` first).
- **When to run.** Whenever a customer message arrives that needs a careful, on-voice reply.
- **Follow-up.** Copy the draft, edit if needed, send. See `skills/review-responder/SKILL.md`.

---

## Network and outreach

### `/founder-os:linkedin-scan <export.zip>`

- **Or say.** "scan my LinkedIn network" / "rank my LinkedIn connections" / "who in my network fits my ICP" / "build my outreach list from my connections"
- **Outcome.** A ranked outreach worklist scored locally against an ICP you set, plus two interactive pages: an anonymised demo safe to share, and a full local view with real names and links. A one-line summary tells you how many connections were read, how many qualified, how many replied before, and how many invites are pending. The raw CSVs never enter the conversation.
- **Args.** `<export.zip | export-folder>` - the path to your own LinkedIn data export. Point it straight at the .zip, no need to unzip. `--icp <file>` optional; omit it for the permissive default.
- **Writes.** Read-only on your OS folder. The scan writes its outputs (`network-scan.md`, two HTML views, `network-scan.csv`, `network-scan.json`, `inbound-invites.csv`) to an output folder you choose OUTSIDE any git repo, because they hold real names and URLs.
- **Prereqs.** Your own LinkedIn data export. Request the larger data archive (Settings -> Data privacy -> Get a copy of your data -> Download larger data archive); it bundles your Connections file and usually arrives within 24 hours. The quick select-files route is unreliable for Connections, so use the larger archive. `/founder-os:setup` is not required.
- **When to run.** When you want a manual-outreach or hiring worklist from your existing network, free and local, with no scraper and no automated actions.
- **Follow-up.** `list-pruner` to clean the resulting CSV before outreach, or `linkedin-post` to write the content. See `skills/linkedin-network-scan/SKILL.md`.

---

## Ship gate

### `/founder-os:forcing-questions <initiative>`

- **Or say.** "I'm thinking of starting [X]" / "should I do this"
- **Outcome.** Six yes/no answers (vague done state, phantom user, scope creep, false urgency, sunk-cost trap, opportunity cost) plus a verdict: start, kill, postpone, or scope down.
- **Args.** Initiative name or one-line description.
- **Writes.** Read-only during the question loop. On GREEN verdict: asks confirmation, then writes to `context/priorities.md` and `brain/log.md`. On PARK verdict: asks confirmation, then writes to `brain/decisions-parked.md`. Each write requires an explicit yes before it lands.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Before starting any new initiative, or when scope is creeping mid-task.
- **Follow-up.** If the verdict is start, document the initiative in `context/priorities.md`. If kill or postpone, log it.

### `/founder-os:devil <claim>`

- **Or say.** "challenge this" / "play devil's advocate" / "what's the counter" / "am I just agreeing with myself"
- **Outcome.** The strongest honest case against the claim or decision, the one bias most likely loading it, a confidence level, what evidence is absent, and what happens if you do nothing. A one-line read on whether the position survives.
- **Args.** The claim, recommendation, or decision to challenge. If empty, it challenges the most recent opinion in the conversation.
- **Writes.** Read-only. Runs the output bias self-check in `rules/biases.md` against the position.
- **Prereqs.** None. Works on a fresh install.
- **When to run.** Before committing to a consequential call, or any time you want the other side argued.
- **Follow-up.** Decide with the counter-case in front of you. The full guard is in `rules/biases.md`.

### `/founder-os:ship-deliverable <path>`

- **Or say.** "is this ready to send" / "ship-check this"
- **Outcome.** A composite pass-or-fail verdict across template fit (your-deliverable-template), anti-AI scan (your-voice rules), blind-spot evidence (legal, contract, data, timing, relationship, upside, walkaway), and pre-send checks (voice, source truth, personalization).
- **Args.** Path to the deliverable file.
- **Writes.** Read-only. The deliverable is not modified. The skill only reports.
- **Prereqs.** `/founder-os:setup` complete. Voice profile filled. Brand profile filled if the deliverable is branded.
- **When to run.** Final gate before any deliverable leaves your machine.
- **Follow-up.** Fix every issue named, then re-run. Loop until the verdict is pass.

---

## Legal layer

### `/founder-os:legal-setup`

- **Or say.** "set up my legal context"
- **Outcome.** A jurisdiction setup flow for `legal-compliance`. Captures jurisdiction, fiscal year end, structure, and upcoming filings or renewals.
- **Args.** None.
- **Writes.** `core/identity.md` `jurisdiction:` when approved, `context/compliance.md`, and a jurisdiction scaffold for non-UAE installs when approved.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Once before asking jurisdiction-specific legal questions, or after moving jurisdiction, structure, or fiscal year.
- **Follow-up.** Add missing primary sources with `/founder-os:legal-add-source <source>`.

### `/founder-os:legal-add-source <source>`

- **Or say.** "add this legal source"
- **Outcome.** Registers a source against the loaded jurisdiction and classifies the domains it covers.
- **Args.** URL or PDF path. Optional `-- <one-line description>`.
- **Writes.** `skills/legal-compliance/references/<jurisdiction>/sources.yml` and optional domain stubs.
- **Prereqs.** `jurisdiction:` set in `core/identity.md`, usually via `/founder-os:legal-setup`.
- **When to run.** When the legal skill says a source is missing, or when a regulator publishes a source you want tracked.
- **Follow-up.** Ask the legal question again, or run `/founder-os:legal-update` when sources need freshness checks.

### `/founder-os:legal-update`

- **Or say.** "refresh legal sources"
- **Outcome.** A source freshness audit for the loaded jurisdiction, with stale, warming, and fresh groups.
- **Args.** None.
- **Writes.** `last_checked_on:` dates, `last_full_review:`, and domain file verification dates only after confirmation.
- **Prereqs.** `jurisdiction:` set and `sources.yml` present for that jurisdiction.
- **When to run.** Quarterly, before a client-facing legal memo, or before relying on a source-heavy answer.
- **Follow-up.** Add or replace any dead source surfaced by the audit.

---

## Plugin lifecycle

### `/founder-os:self-diligence`

- **Or say.** "what would an investor ask me about this business"
- **Outcome.** A diligence read of your own venture: five scored dimensions, SWOT, critical challenges, disclosed gaps, and the questions you will be asked.
- **Args.** Optional business or venture name, if you run more than one.
- **Writes.** Nothing. Read-only unless you ask for it to be saved.
- **Prereqs.** `founder-os-setup` complete. `check-identity-ready.py` must pass.
- **When to run.** Before a funding, partnership, or acquisition conversation.

### `/founder-os:ingest <source>`

- **Or say.** "ingest this" / "save this source"
- **Outcome.** A new file in `raw/<source>.md` with provenance frontmatter (URL or path, captured date, source title), plus proposed wiki updates you approve before they land.
- **Args.** A URL, a file path, or pasted text with a name.
- **Writes.** `raw/<source>.md`. Optionally `brain/relations.yaml` if you approve wiki edges.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** Whenever you read or watch something worth preserving with provenance.
- **Follow-up.** `knowledge-capture` to distil the takeaways, or `/founder-os:wiki-build` to refresh the graph.

### `/founder-os:changes`

- **Or say.** "what did you change" / "show me this session's changes"
- **Outcome.** The per-session change manifest: every file the OS wrote this session, the action (create or modify), the change size, and a one-command restore per file. Works with or without git - on a ZIP install before "own my history" this IS the undo surface; after git it runs as a second net.
- **Args.** None.
- **Writes.** Read-only apart from the tracker's own runtime state under `state/`.
- **Prereqs.** The session-changes hooks wired (they ship in `.claude/settings.json`; setup copies them).
- **When to run.** Any time you want to see exactly what a session touched, or before trusting a session's work.
- **Follow-up.** `python scripts/session_changes.py --restore <path> --session <sid>` to put any file back (the manifest prints the exact command per file).

### `/founder-os:update`

- **Or say.** "update Founder OS" / "pull the latest". On an installer, ZIP or clone install the command is `/update`.
- **On a plugin install, do two things.** Update the plugin from `/plugin` (Installed tab, Update now), then open your Founder OS folder and run this. The first refreshes the skills. The second refreshes the scripts and hooks in your folder.
- **Outcome.** Two halves. First the System Layer files (skills, templates, commands, hooks) are staged, verified, and applied. Then the release packs in `updates/` are walked with you: what changed, filtered to the modules your `os-config.yaml` says you actually run, and every change to a file you may have edited proposed as a diff you accept per file. Subcommand `check` previews the version only. Subcommand `rollback` restores changed files and removes ones the update introduced.
- **Args.** Optional `check` or `rollback`.
- **Writes.** The System Layer: `skills/`, `scripts/`, `templates/`, `.claude/` (commands, hooks and agents, never `settings.json`), `.claude-plugin/`, `.githooks/`, `notion-package/`, `updates/`, `docs/`, `assets/`, the two Start files, `install.sh`, `uninstall.sh`, `.gitattributes`, and the root product files (`VERSION`, `README.md`, `CHANGELOG.md`, `AGENTS.md`, `GEMINI.md`, `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, `llms.txt`). Its own backups and manifests go in `state/`. Your `CLAUDE.md`, `rules/`, and `.claude/settings.json` get a proposed diff, never an overwrite. Your `.gitignore` is never changed. Personal data (`core/`, `context/`, `cadence/`, `brain/`, `stack.json`, `os-config.yaml`) is never touched.
- **Prereqs.** Internet access to GitHub, and Python 3.11 or newer (the update checks file hashes with it). On a ZIP install it downloads with curl, or PowerShell on Windows. On a git install it uses git. With no `VERSION` file the update still runs, but cannot tell which release packs you missed, so it says so and walks none.
- **When to run.** When a new release ships and you want it. Run `check` first if you only want to know whether one exists.
- **Follow-up.** Anything you deferred during the pack walk is named with how to come back to it. `os-config.yaml` is worth filling in once so future updates skip what does not apply to you.

### `/founder-os:uninstall`

- **Or say.** "uninstall Founder OS"
- **Outcome.** A confirmation list of every file and folder that will be removed. Default mode preserves your personal data and only removes the System Layer. `--purge` removes everything.
- **Args.** Optional `--purge`.
- **Writes.** Default removes only what Founder OS shipped. In `skills/`, `.claude/commands/`, `scripts/`, `.claude/hooks/` and `.githooks/` it removes the shipped files one by one, and keeps every skill, command, script and hook you wrote, plus `scripts/private-name-patterns.txt`, naming each before you say yes. It removes `templates/`, `docs/`, `updates/`, `notion-package/`, `assets/`, `.claude-plugin/`, `.claude/settings.json`, the skill and agent copies the OS generated inside `.claude/` (any you wrote yourself stay), both Start files, `.gitattributes`, and the root product files (`VERSION`, `README.md`, `CHANGELOG.md`, `AGENTS.md`, `GEMINI.md`, `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, `llms.txt`, `install.sh`, `uninstall.sh`). A skill that shipped goes whole, with anything you added inside it, so the confirmation names `skills/legal-compliance/references/`, where `/legal-setup`, `/legal-add-source` and `/legal-update` write your jurisdiction pack, sources and edits, and says to copy it out first. It turns git's hooks path off so your saves keep working, unless a hook of yours stays in `.githooks/`, and either way the save checks and the push guard stop with it. It keeps `core/`, `context/`, `cadence/`, `brain/`, `rules/`, `roles/`, your company and client folders, `CLAUDE.md`, `stack.json` and `os-config.yaml`. `--purge` also removes all of those, plus `.githooks/` and anything you wrote in those folders, `state/`, `voice/`, `connectors/`, `.env` and `.mcp.json`. It asks separately, with a typed `DELETE HISTORY`, before it deletes `.git/`, and asks per folder about any root folder it does not recognise. Neither mode touches the Founder OS block in `~/.claude/CLAUDE.md` or Claude Code's memory for this folder; both are named at the end with how to remove them by hand.
- **Prereqs.** None. Works on a plugin, ZIP, curl or clone install.
- **When to run.** When you want a clean slate, or when you are switching to a different OS.
- **Follow-up.** None. Or run `/founder-os:setup` again if you kept your data and want to rebuild the System Layer.

### `/founder-os:queue`

- **Or say.** "what's on my plate" / "add to queue: [thing]" / "start [item]" / "mark done"
- **Outcome.** Current ACTIVE items (capped at 3), or a state transition confirmation for the named item. Starting a fourth item triggers a keep/park/kill decision.
- **Args.** Optional operation: `add <item>`, `start <item>`, `done <item>`, `park <item>`.
- **Writes.** `cadence/queue.md` on state changes.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** At the start of any session. Use `add to queue` when a new item needs tracking.
- **Follow-up.** `weekly-review` rolls completed items into `brain/log.md`.

### `/founder-os:verify`

- **Or say.** "verify the OS" / "health check" / "check the substrate"
- **Outcome.** A structured health report across 9 substrate checks: plugin surface, hooks, scripts, MCPs, free-tier floor, wiki integrity, cadence freshness, auto-memory, skill reachability. Each check reports PASS / WARN / FAIL with a one-line reason. Max 30 lines of output. No emoji.
- **Args.** None.
- **Writes.** Nothing. Read-only. Never auto-fixes.
- **Prereqs.** `/founder-os:setup` complete.
- **When to run.** After install, after update, or when something feels broken.
- **Follow-up.** Fix any FAIL items and re-run. WARN items are degraded but not blocking.

---

## Notes for command authors

- Commands live in `.claude/commands/<name>.md` with YAML frontmatter (`description`, `argument-hint`, `allowed-tools`).
- Each command file should run a single SKILL.md end to end. Logic lives in the skill, not the command.
- The command file's job is argument parsing and routing. The skill file's job is the actual procedure.
- New commands must be added to this file under the right section, plus `skills/index.md`.
