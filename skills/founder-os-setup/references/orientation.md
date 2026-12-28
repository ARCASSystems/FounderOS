# Setup - Phase 6: Validate and Orient

Load this last. It commits the build, detects the command prefix, opens with the operator's profile, walks the natural-language orientation, and saves the backlog. The personalization principle that governs the whole wizard sits at the end. Return to the router (`SKILL.md`) for the phase order.

---

## PHASE 6: VALIDATE + ORIENT

### Short tour by default

Run the setup checks in order. In the conversation, use the short version unless the founder requests the full tour. For 6.2.0 and 6.2, summarize the detailed scripts below in one screen. Reflect the approved profile, show the actual file holding the first useful result, note which options are still off and give one next action tied to their blocker. Offer the longer menu only on request. Postpone voice, brand and story interviews unless chosen. Never announce successful setup before 6.2.9 passes. Keep all approvals separate. An interrupted session resumes at the unfinished step.

### 6.1 Final Commit
Commit all company and project folders: "Add company folders and first project setup."

If version history is off (no git on the machine - Phase 2.3 already said so), skip the commit silently. The tour below makes the one graduation offer; do not nag about git anywhere else.

### 6.2.0 Post-setup tour (show them what they now own)

Setup just created a few dozen files silently. A non-technical founder will not go looking for them and will not trust a system they cannot see. Before the longer orientation, run a short tour that makes the new OS visible and proves the brain captured something real. Keep it warm and concrete. Do not list all forty files - list the handful they will actually touch.

**1. Reflect the snapshot back.** If Phase 0.2.6 ran, read the fields you just wrote to `core/identity.md` and say them back in plain language. This is the moment they see their own brain on the page. For the `founder` and `team_of_one` roles, the `## Founder Snapshot`:

> "Here is what your OS now knows about you and your venture:
> - Venture: [venture one-liner]
> - Customer: [customer]
> - Where you are: [stage in plain words]
> - Biggest blocker: [biggest blocker]
>
> That is enough for the OS to start proposing real moves. It gets sharper every time you use it."

For the `operator` role, the `## Role Snapshot`, same shape:

> "Here is what your OS now knows about you and the part of the job you run:
> - Your scope: [scope one-liner]
> - You answer to: [answers to]
> - Yours to own: [owns] - and not yours to decide: [not yours]
> - Biggest blocker: [biggest blocker]
>
> That is enough for the OS to start proposing real moves. It gets sharper every time you use it."

If any field is `[NOT SET]`, say so honestly and offer the one-line fix: "Your biggest blocker is still blank - tell me in one line any time and I will add it." Do not paper over a blank with a guess. If no snapshot block exists (a learning-only student or a career-mover, with no venture or idea described), skip this point.

**1.5 Run the first real proposal, in the flow.** Do not hand them an artifact to open somewhere else - the value is in the flow they are already in. Run the `founder-next-move` skill now: it reads the snapshot you just wrote and names the single highest-leverage move - toward a paying customer on the founder path, toward the work they own on the operator path - closing with one big and two small steps. This is their first taste of the actual product - their own brain producing a decision, thirty seconds after it was born. Then say one line about how it compounds, because compounding IS the product:

> "That move came from a handful of lines your brain holds right now. Every session adds to it - what you did, what stalled, what you decided - and the moves get sharper because they are read from your real state, not guessed. Six months from now this same question reads a brain that knows your whole working world."

If the snapshot is too thin for a real move (no customer set on the founder path, nobody named to answer to on the operator path), the skill already handles that by asking for the missing field - that ask is the move. If the proposal names a test, the skill offers to save it as the progress card - let that offer stand, because the card is how the next session picks up the result. If no snapshot block exists (a learning-only student or a career-mover), skip this point.

**2. Show the six files they now own.** Name them with a one-line, plain-English purpose each. These are the files a founder actually opens, not the engine files:

> "Six files run your day. They are plain text on your machine - yours to read, edit, back up, or move:
> - `core/identity.md` - who you are and your venture snapshot
> - `context/priorities.md` - what matters right now
> - `cadence/weekly-commitments.md` - this week's plan
> - `brain/log.md` - your running journal, the OS's memory
> - `context/clients.md` - your customers and pipeline
> - `brain/flags.md` - open loops and things to come back to
>
> You never have to edit these by hand. Just talk to the OS and it keeps them current. But they are there, in the open, whenever you want to look."

If they have named a recurring job, offer one relevant example after the first move, such as "Set up my content team around a sample I like." Follow the hire skill only if requested. Do not add another required interview.

**2.5 Own your history (only when version history is off).** If the machine has no git (Phase 2.3 skipped init), make the graduation offer exactly once, here, in the tour - warm, consent-gated, zero pressure:

> "One optional thing, whenever you are ready: full version history. Right now every change the OS makes is snapshotted per session, so undo works. If you also want a permanent timeline - 'undo to before this morning', a full history of every save - just say 'own my history'. I will install the version tool quietly and set it all up myself. One yes, nothing for you to type, and the whole history lives in this folder on your disk - version history sends nothing anywhere. No rush; the OS is complete either way."

If they say yes on the spot, run the `own-your-history` skill now and return to the tour when it finishes. If they say nothing or move on, drop it - the offer stays available as a plain sentence forever.

**2.6 Meet the five roles (do not skip - this is the point of the tour).** The founder has just been shown a folder of markdown. On its own that is the thing they will not come back to. What they actually have is five jobs the OS knows how to do, and a person understands five jobs faster than they understand forty files. Read `roles/employees.yaml` (Phase 2.2 copied it) and introduce the roles it holds, by title, in plain language.

Say what each one gives them, not what it reads. One line each. Do not paste the yaml, do not name the skill that backs a role, and do not use the word "employee" out loud - it is the file's word, not a word a founder wants for something that has done nothing yet:

> "One more thing, and this is the part worth two minutes.
>
> Your OS is not one assistant. It is five jobs, each with a name, a written job description, and a list of exactly what it is allowed to touch. Here is who you have:
>
> - **The assistant** - runs your morning. It asks you at most four questions pulled from what is actually waiting, and every answer you give lands in the file that owns it, so you are never asked the same thing twice.
> - **The one who names your next move** - reads where you actually are and tells you the single thing that moves you closest to your next paying customer - or, if you run a role inside a company, the single thing that keeps the work you own moving. One big step, two small ones.
> - **The note-taker** - whatever you captured away from your desk goes into `capture/inbox/`, and this files each one into your brain with the date and the source kept.
> - **The account manager** - writes the update or the progress report for a client, or for whoever you answer to, in your voice, from what your files actually record. It writes the draft. Sending stays yours.
> - **The reviewer** - reviews the other four. Reads what you said about their work and proposes changes to how they are defined. It never changes anything on its own.
>
> All five are defined and idle. Nothing has run yet, and the chart says so honestly rather than pretending you have a team with a track record. Tomorrow morning, say 'run my morning' and the first one goes to work. The account manager is the one with a prerequisite: it writes in your voice, so it waits for the voice step right after this tour."

Then two sentences on how it grows, because this is the part that answers "so what":

> "As you use them you tell each one how it did, in one line. Those lines are what the reviewer reads later, and they are the only honest record of what your OS is actually good at. When a job of your own keeps recurring and you keep correcting it, that is the sixth role, and you add it the same way."

**2.7 Say the first week will be quiet, before they notice it and think it is broken.** Phase 2.2 wrote `cadence/first-30-days.md` with real dates in it. Tell them it exists and what it does, in three sentences, and do not walk them through the stages:

> "One last thing so nothing surprises you. For the first week your OS mostly watches: it files what you tell it and asks you one question a day, because anything it proposed this week would be guessing off the handful of answers you gave me an hour ago. From day 8 it starts proposing work, and from day 22 it acts on what you have approved. The dates are written in `cadence/first-30-days.md` - change them, or say 'skip the ramp' any time and it goes straight to full speed."

If they say skip it now, write `Ended [today's date] - going straight to stage 3` at the top of the file and confirm in one line. Do not argue for the ramp and do not sell it. A founder who wants their OS at full speed on day one is allowed to have that, and the file was built to be overruled.

**Rules for this point, all of them load-bearing:**

- **Never say a role has done anything.** Every row ships `status: gated`, which means defined and approved with nothing run yet. Saying "your assistant has been tracking" on day one is the exact lie the org chart doctrine exists to prevent, and it is the first thing a founder will catch you in.
- **Read the actual file.** If the founder edited or removed a row, introduce what is there. Never recite this list from memory.
- **Five, not more.** Do not offer to design a sixth role during setup. The test for a new one is a job that has recurred three times and that they corrected twice, which cannot be true on day one.
- **Take an opt-out in the moment.** Setup does not ask about the org chart anywhere earlier, on purpose: one more question in discovery buys nothing, and this reads better as an introduction than as a menu item. If the founder says here that they do not want it, say "fine, it stays on disk doing nothing" in one line, move on, and set `modules.employees: no` in Phase 5.0b. Do not delete the file and do not argue for it.
- **If `roles/employees.yaml` is missing**, say so in one line rather than describing roles that are not on their disk: "The role chart did not copy. Say 'set up my team' any time and I will put it in." Log it to the backlog. Do not narrate five roles the founder does not have.
- **For `student` / `career-mover` variants (no snapshot block),** introduce the next-move seat with its honest limit in the same breath: without a snapshot, "what should I do next" runs the generic ranking rather than the propose engine, and that is still a real answer. Do not promise those users a proposal engine their identity file cannot feed.

**3. The three things to say next (full tour only).** Give the founder exactly three next moves, in natural language, so they leave with something to do instead of a blank screen:

> "Three things to try right now:
> 1. Ask 'what should I focus on next?' (or run `/next`) - that is the one who names your next move, and you get a single recommended step: toward your next paying customer, or toward the work you own if you run a role inside a company.
> 2. Ask 'what's on for today?' (or run `/today`) - that is your assistant, giving you a one-screen view of your day.
> 3. Say 'set up my voice' - a short interview, so every post, email, and proposal the OS writes sounds like you, not like a robot. (The exact command is in the next message.)"

Keep the three to three. More than three next steps is the overwhelm this OS exists to remove. The voice step is also covered in 6.2 Step 1 with the path-correct command, so here it stays natural-language only and does not need the prefix.

### 6.2 Orient the User

Use the following long orientation only for a requested full tour after verification. For everyone else, use the short tour and proceed to 6.2.7.
Show the user what they have AND the next two profile steps. The wizard creates the operating layer, but the writing skills are gated on the voice and brand profiles - tell them this directly.

**Detect the command prefix first.** Path A (plugin install) uses the `/founder-os:` namespace. Path B (manual git clone) uses bare command names because the plugin namespace is not active. The orientation must show the right form for the path the user actually used:

- Check whether `.claude-plugin/marketplace.json` exists at the user's current working directory.
- If it exists, treat this as Path B and set `<prefix>` to a single forward slash `/`. The orientation below uses `<prefix>voice-interview`, which substitutes to `/voice-interview` (a real command on Path B).
- If it does not exist, treat this as Path A and set `<prefix>` to `/founder-os:`. The orientation below uses `<prefix>voice-interview`, which substitutes to `/founder-os:voice-interview`.
- A small set of commands are always bare on both paths and never take the prefix: `/today`, `/next`, `/pre-meeting`, `/capture-meeting`. Render those as written.
- If the heuristic is ambiguous (both signals present, or neither), default to Path A and add a one-line note in the orientation: "If a command is not recognised, drop the `/founder-os:` prefix - you are on the manual-clone path."

When you render the orientation block below, substitute every `<prefix>` literally with the detected value before showing it to the user. Do not show the placeholder text. Verify the rendered output before sending: every backtick-wrapped command must start with a `/` and must match a real file in `.claude/commands/` (Path B) or a namespaced plugin command (Path A).

**Voice and pattern in the orientation: lead with natural language.** Real users will not memorize a 20-command surface. The orientation tells the founder how to talk to Claude in plain English. Slash commands appear in parentheses as optional shortcuts for power users. Do not invert this. Anti-pattern: "Run `<prefix>voice-interview` to set up your voice." Pattern: "Say 'set up my voice' (or run `<prefix>voice-interview` if you prefer slash commands)."

**Open with their profile.** Read `core/profile.md` (written in Phase 1.1.5). Open the orientation with the operator's `frame` in one line, then point them at their `lead surfaces` first - the files and skills their variant needs - before the generic walkthrough below. A career-mover should hear about their positioning and proof-of-value record before they hear about pipeline cadence; a student should hear about capture and recall first. The generic block below still applies to everyone; the profile only decides what leads. Say once that the variant changes nothing about what is available - every skill works for them - and that they can change it any time by saying "update my profile".

"Your Founder OS is set up. The operating layer is live. Three more short steps activate the writing and content skills:

**Step 1 - Voice profile.** Say "set up my voice profile" (or run `<prefix>voice-interview`). The interview captures how you write. After this, linkedin-post, client-update, proposal-writer, email-drafter, content-repurposer, sop-writer, and your-voice all write as you instead of as Claude.

**Step 2 - Brand profile.** Say "set up my brand profile" (or run `<prefix>brand-interview`). Captures your visual brand (colors, fonts, logo). After this, your-deliverable-template, branded proposals, and branded client updates render in your visual identity.

**Step 3 - Your story.** Say "set up my story". Setup saved your why in `core/story-bank.md`. This adds three to five true stories, in your words. After this, your posts, scripts and videos start from something that happened to you. If setup found that this laptop can cut video, the next thing to try is a recording of you telling one of them: say "edit this video".

**Step 4 - Check readiness.** Say "check my OS readiness" (or run `<prefix>status`). Returns a 0-100% score across Core, Voice and Brand, Cadence, Business Context, and Brain Layer. Names the next 3 high-impact moves.

**Optional - Legal compliance.** If your business has regulatory, tax, or employment compliance requirements, say "set up legal compliance" (or run `<prefix>legal-setup`). This activates jurisdiction-aware legal guidance and deadline tracking in the SessionStart brief.

Then start using it. You do not need to memorize commands - just talk to Claude.

**Your words map to OS files. Use whichever you prefer.**

- "my journal", "diary", "notes to self" → `brain/log.md` (the brain log)
- "my schedule", "this week's plan", "what I'm working on this week" → `cadence/weekly-commitments.md` (the weekly sprint)
- "my goals", "what matters this quarter" → `context/priorities.md`
- "my customers", "prospects", "leads" → `context/clients.md`
- "rants", "dumps", "vents" → `brain/rants/`
- "ideas to follow up on" → `brain/flags.md` (the open-loop flag channel)

You never need to use the OS terms. Say what feels natural.

**Daily:** Open Claude Code in your Founder OS folder. Ask "what's on for today?" (or run `/today`) for a one-screen view, or ask "what should I focus on next?" (or run `/next`) for one recommended action.

**Weekly:** Say "run my weekly review." Claude rolls the sprint, does the retro, and sets the next week.

**When overwhelmed:** Say "I'm overwhelmed" or "what should I focus on" - Claude triages your priorities.

**When you learn something:** Say "capture this" or "log this" - goes into your brain system.

**When you've been dumping rants:** Say "process my rants" (or run `<prefix>dream`). The OS distils your rants into patterns, flags, parked decisions, and one recommended action. The SessionStart brief will also nudge you when 3 or more rants pile up.

**Before meetings:** Say "prep me for my call with [name]" - Claude builds a brief.

**When you have a post / email / proposal to write:** Just ask. After the voice profile is filled, every output is in your voice.

**When making decisions:** Say "help me decide" - Claude walks you through a structured framework.

**When the OS gives you an opinion:** It comes with a counter-case and a confidence level on purpose. The OS argues the other side of your own plan so you decide with the counter in front of you, the way a good advisor disagrees with you sometimes. That is the OS working, not the OS being difficult. To turn that lens on any claim or decision yourself, say "play devil's advocate" (or run `<prefix>devil`).

**End of every session:** your files are your memory. Everything the session wrote is already on disk, and the next session opens on it. With version history on, the session is also recorded as one saved version.

**To audit anytime:** Say "audit the OS" (or run `<prefix>audit`) for the composite health report across readiness, lint, wiki, brain staleness, and voice.

**To remove cleanly:** Say "uninstall Founder OS" (or run `<prefix>uninstall`). Default preserves your data; add --purge to wipe everything.

**Your folder structure:**
- Open `[founder-os-root]/` for strategic work
- Open `[company]/[project]/` for execution work
- Claude loads the right context based on where you are."

### 6.2.7 Choose what should happen next time

If they want to configure a recurring choice, use docs/founder-work.md for a trial of one bundled job in the chosen venture. Verify its prerequisites, ask separately before enabling it and read back the result. No selection is needed to finish.

Offer the optional choices in `skills/routines/references/on-open.md`. Give the why, show the precise effect and let the founder skip. This is separate from existing hooks. No approved tool means no automatic claim. Do not run a scheduler during the tour.

### 6.2.8 Install the native skill copies and generate the capability page

Check for existing custom copies in `.claude/skills/` before syncing. If an existing directory with a matching skill name differs from its source, preserve it and report the conflict instead of applying or retrying. Otherwise run these commands in order to install the discoverable skills.

```
python scripts/skills_sync.py --apply
python scripts/skills_sync.py --check
python scripts/skills_sync.py --capabilities
```

`--apply` copies the manifest's discoverable skills into `.claude/skills/`. `--check` must come back clean; if it reports drift, say so plainly and re-run `--apply` rather than moving on. `--capabilities` writes `docs/what-this-can-do.md` from the skills actually on disk. Do not hand-write that file and do not read it out. Name it in one line as part of the tour and move on: "There is a full list of what your OS can do in `docs/what-this-can-do.md`. It is generated from what is installed, so it is never a wish list."

If the command fails (no `scripts/skills_sync.py`, or a plugin install with no reachable engine), say so in one line and put it in the backlog. Do not describe capabilities from memory instead.

### 6.2.9 Prove it worked (automatic health check - do not skip)

Setup just built a few dozen files, copied the Python hook dispatcher and its helper scripts, and wired all six hook events through it. A non-technical founder cannot see whether any of that actually landed, and the hooks fail silently by design - so a half-copied script or a missing Python would stay invisible until a skill breaks days later mid-task. Do not let the founder leave on trust. Run the `verify` skill now, automatically, before the finish line. This is the product living its own rule: no "you are ready" without a check that says so.

Run `verify` and show the founder its one-screen report (the nine substrate checks, each `[PASS]` / `[WARN]` / `[FAIL]`). Then read the result out loud in one plain line:

- **All PASS (or PASS with benign WARNs like no MCPs configured or the opt-in observation hook off):** "Checked it end to end - your OS is wired correctly and working." Then go to 6.3.
- **Any FAIL:** name it plainly and fix it before declaring the finish line. A `[FAIL] Scripts present` usually means a script did not copy (re-run the Phase 2 hook/script copy) or Python is not installed (none of `python --version`, `python3 --version`, `py -3 --version` answers - offer to get it the way Phase 0.P does, or point them at [python.org/downloads](https://www.python.org/downloads/), 3.11+, then re-run `verify`). A `[FAIL] Hooks installed` means the settings/hook copy did not complete. Do not paper over a FAIL with reassurance - a silent partial install is the one failure this whole OS exists to prevent.

Keep it to the report plus one or two lines of plain reading. Do not turn a clean result into a lecture.

### 6.3 Backlog and finish line

For any discovery question still open, keep its section number and the task that needs it. Include 0.7 for a later work preference session and 0.9 for optional tool logging if deferred. When the person returns to one of those tasks, use the original question in that section.
Show any skipped or deferred items from the setup. Save them to `core/setup-backlog.md` as a simple markdown list under the heading `## Setup Backlog`. Create the file if it does not exist. Do not scatter deferred items across other files.

Echo the backlog back in the session, split so the founder knows what actually blocks them versus what can wait:

> "A few things we skipped, saved to `core/setup-backlog.md`:
> - **Worth doing before your first proposal or post:** [any `[NOT SET]` positioning, voice, or brand items]
> - **Whenever you like:** [observation logging, the private-name guard, other optional items]"

If nothing was skipped, say so in one line and move on. Do not invent backlog items to fill the list.

Refer to `docs/first-month.md` briefly. Show the first action, original target if agreed, any saved work and one phrase to resume. For a founder, offer the day 7 evidence review and the day 30 outcome check without scheduling either. Keep the current role for non-founders. On a host without hooks or verify, explain the manual route and leave completion unclaimed.

**Then close with an explicit finish line.** A non-technical founder needs to be told they are done, or they wait for a next step that never comes:

> "That is setup, and it checked out - the health check above confirms the OS is wired correctly. Your Founder OS is live. Next time you open Claude Code in this folder, the SessionStart brief surfaces your week in one screen. You are ready to work - ask 'what should I focus on next?' whenever you are."

---

## Personalization Approach

Templates are structural guides, not copy-paste sources. When you read a template, understand its structure and sections, then generate a personalized version using the founder's discovery answers.

Adapt phrasing to match the founder's communication style from 0.7. Skip sections that don't apply (e.g., if they have no team, skip team-related sections in operating rules). Add context-specific content where the template has placeholders.

## Optional update notices

After the first useful result, offer one choice, with the question picker if available. "Check GitHub on open up to once a day for changes to main and new downloads, so you can review sizes before updating? This saves your choice and last check in state/release-notices.json. Nothing installs automatically." Offer manual checks first. Only on an explicit yes run `python scripts/release_check.py enable` if available. Otherwise leave it off. Show `docs/updates.md` for manual checks and how to turn it off.
