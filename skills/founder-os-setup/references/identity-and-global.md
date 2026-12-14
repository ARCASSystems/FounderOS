# Setup - Phase 1: Identity and Global Layer

Load this when discovery is done and you are ready to write files. It opens with how to find and read the templates (needed by every file-writing phase), then walks Phase 1. Return to the router (`SKILL.md`) for the phase order.

---

## Before writing any file: read the templates

Read the templates directory that comes with this plugin. These templates define the structure of every file you'll create. Read each template before generating the personalized version.

Templates location by install method:
- **Plugin install** (Claude Code marketplace): `templates/` inside the plugin's installed folder. Confirm by checking for `.claude-plugin/marketplace.json` in the same parent.
- **Git clone** (`git clone https://github.com/ARCASSystems/FounderOS`): `templates/` at the repo root.
- **Curl install**: `templates/` at the install root (the folder named in the curl recipe).

If the exact path is uncertain, run a Glob for `**/templates/identity.md` and use the parent directory. The templates folder always contains: `identity.md`, `profile.md`, `avatar.md`, `bootloader-claude-md.md`, `global-claude-md.md`, `company-claude-md.md`, `project-claude-md.md`, `business-context.template.md`, `prospect-context.template.md`, `culture.md`, `workflow-map.md`, `operator.gitignore`, `story-bank.md`, `voice-profile.yml.template`, `brand-profile.yml.template`, `brand-voice.yml.template`, `brand-positioning.yml.template`, `brand-visual.yml.template`, and the subfolders `brain/`, `cadence/`, `capture/`, `context/`, `roles/`, `rules/`, `scripts/`, `network/`, `memory/`, `raw/`, `system/`. Use that file list to verify you found the right folder before reading.

If the user passed "reset": make sure the backup in `SKILL.md` ("Already set up? Check this before anything else") has run and been seen, then scan for an existing Founder OS folder, confirm they want to reconfigure, then re-run discovery.

---

## PHASE 1: IDENTITY + GLOBAL LAYER

### 1.1 Identity File

For a fresh install, use the answers from the chat first. Ask the original questions in discovery 0.1 through 0.2.6 only for missing identity and profile details. Apply the role and learning-only branches there. Leave deferred preferences unset. Name the files before asking to save them.
Using discovery answers, draft `core/identity.md`. Read the template from `templates/identity.md` for structure. Personalize with their actual background, positioning, work style, decision style, communication preferences, and overwhelm triggers.

The `## Positioning` section is load-bearing. Populate:

- `**Sells to:**` from 0.2.5 question 1
- `**Sells:**` from 0.2.5 question 2
- `**Buyer pain:**` from 0.2.5 question 3

If any positioning answer was skipped, write `[NOT SET]` for that line. Do not invent a buyer, offer, or pain.

The `## Basics` line `**Role:**` takes the role token from Phase 0.2.1 (`founder` / `operator` / `team_of_one`), plus any additional roles the user named, in plain words after the token. Downstream skills gate on the token, so it must be present exactly.

The snapshot block is what the OS reads before it proposes a next move, and each install carries exactly ONE of the two: `## Founder Snapshot` for the `founder` and `team_of_one` roles, `## Role Snapshot` for the `operator` role. Omit the other section entirely - never ship both, and never ship either when Phase 0.2.6 was skipped for a `student` or `career-mover` variant. When the founder flow of 0.2.6 ran, populate the four Founder Snapshot fields from it:

- `**Venture:**` from the 0.2.6 venture one-liner (the confirmed one-line version of 0.1).
- `**Customer:**` from the 0.2.6 customer answer. This is the same source as `## Positioning` `**Sells to:**` for a founder; write it in both places so each block stands alone.
- `**Stage (seed):**` as `<token> - <the founder's own words>`, where the token is the `stage` value mapped in 0.2.6 (pre-idea / idea-validation / building / first-customer / revenue / mrr-scale). Keep the line that says the OS re-infers stage each run - it tells the propose engine this is a seed, not a fixed field.
- `**Biggest blocker:**` from the 0.2.6 `biggest_blocker`, verbatim.

If any of the four was skipped, write `[NOT SET]` for that line. Do not invent a venture, customer, stage, or blocker - a thin-but-honest snapshot is what the propose engine is built to handle.

When the operator flow of 0.2.6 ran instead, populate the five `## Role Snapshot` fields:

- `**Scope:**` from the confirmed one-line scope (the 0.1 answer, confirmed in 0.2.6).
- `**Answers to:**` from `answers_to`, verbatim.
- `**Yours to own:**` from `owns` and `**Not yours to decide:**` from `not_yours`.
- `**Biggest blocker:**` from `role_blocker`, verbatim.

Same honesty rule: `[NOT SET]` for anything skipped. Do not invent a manager, a scope, or a blocker.

The `## Basics` section also takes a discovery answer: populate `**Time zone:**` from the Phase 0.5.5 timezone answer. If it was skipped, write `[NOT SET]`. Leave `**Jurisdiction:**` as the shipped `[NOT SET - run /founder-os:legal-setup]` default - `legal-setup` fills it on first run.

Show the draft. Get approval. Don't write yet.

### 1.1.5 Profile (what the OS leads with)

Finalise the variant you read provisionally in Phase 0.2.2, now that you also have their priorities (0.4), tool stack (0.5), and work style (0.7). Re-check against the `profile-router` skill's signal table. If the fuller picture changes the read, say so in one line and confirm.

**Backfill the snapshot when the read changes.** Settle the role (0.2.1) and the variant (the profile-router read) separately: they are different axes. If Phase 0.2.6 was skipped for a learning-only reader, and the confirmed variant is now `founder` or `builder`, or the person has described a venture or an idea since, run the snapshot branch that matches the role now, before you write `core/identity.md`:

- `founder` or `team_of_one`: the Founder Snapshot questions from 0.2.6, then the business model from 0.2.7.
- `operator`: the Role Snapshot questions from 0.2.6. An operator exploring a side venture keeps the Role Snapshot. Each install carries exactly one snapshot block, and the role picks it.

Reuse what they already said and ask only what is missing. Then show the revised `core/identity.md` draft and get a yes again, because the backfill changes a draft they already approved. Nothing later backfills a skipped snapshot, and without it the next-move engine does not run for them. A learning-only reader with no venture and no idea keeps no snapshot.

Draft `core/profile.md` from `templates/profile.md`, filled from the `profile-router` variant map:

- `variant` - the confirmed variant (founder / career-mover / builder / student / team-internal)
- `detected on` - today's date
- `confidence` - high / medium / low, by how clear the signals were
- `signals` - the words, goal, and comfort that pointed here, in one line
- `lead surfaces`, `frame`, `technical comfort` - copied from the variant's row in `profile-router`. Override `technical comfort` when the interview showed otherwise: a founder who says "my nephew put this on here" or reaches for a paper notebook is `low` no matter what the variant row says, and a founder who mentions their own scripts is `high`. The variant row is the default, not the evidence.

If the variant is `team-internal`, set them up as the closest individual variant (founder if they own the company) and append the team-interest note to `core/setup-backlog.md` per the router. Do not block - the individual install is the working product today.

This file is the "meet the human" layer. Every reasoning and writing skill reads it alongside `core/identity.md`, so the OS opens with what this operator's situation needs instead of a generic surface. It locks nothing - every skill stays available to every variant; the variant only changes what leads.

Show the draft. Get approval. Don't write yet - it lands with the rest of `core/` in Phase 2.2.

### 1.2 Global CLAUDE.md
This file lives OUTSIDE the Founder OS folder, at `~/.claude/CLAUDE.md` (Windows: `%USERPROFILE%\.claude\CLAUDE.md`), and Claude Code loads it in every project the founder opens, not only this one. A founder who uses Claude Code for other work will see it there too. Treat it with that weight.

Read `templates/global-claude-md.md` for structure. Keep the Founder OS part under 80 lines.

The Founder OS part should:
- Name the founder and list their businesses
- Set behavioral rules (direct communication, no filler, lead with answers)
- Set context isolation rules (each project loads only its own context)
- Include their communication preferences from 0.7

Steps, in order:

1. **Back up an existing file first.** If `~/.claude/CLAUDE.md` exists, copy it to `~/.claude/CLAUDE.md.backup-{timestamp}` where timestamp is `YYYYMMDD-HHMMSS`, the same way step 1.4 backs up `settings.json`. Confirm the backup exists on disk before going on. If the copy did not land, stop this step, say so, and log it to the backlog.
2. **Write a marked block, never the whole file.** The Founder OS part goes between two marker lines, exactly these:

   ```
   <!-- FOUNDER OS START - written by Founder OS setup. Edit or delete this block freely. -->
   (the Founder OS part)
   <!-- FOUNDER OS END -->
   ```

   - The file does not exist: create it holding only the block.
   - The file exists without the markers: leave every existing line exactly as it is and add the block at the end.
   - The markers are already there (a re-run): replace only what sits between them.
3. **Show the draft and the target path. Get approval.** If the founder says no, skip this step and log it to the backlog. Nothing else in setup depends on this file.
4. **Write it, then tell the founder in one plain sentence** what happened, for example: "I added a short Founder OS section to `~/.claude/CLAUDE.md`, your personal Claude Code instructions file. It applies to all your Claude Code projects, not only this folder, and it sits between two marker lines so you can find it or delete it later." If step 1 made a backup, add where it is.

### 1.3 Auto-memory layer (cross-session behavioral memory)

Claude Code reads a per-project `MEMORY.md` automatically at every session start. This is the layer that remembers behavioral corrections across sessions. Without it, the same corrections need to be repeated every new session.

Steps:

1. Resolve the auto-memory path for the founder's working directory.
   - **First, check what already exists.** List the entries under `~/.claude/projects/` (macOS / Linux) or `%USERPROFILE%\.claude\projects\` (Windows). Since this wizard is running inside Claude Code, the slug for the founder's current working directory is already there. Pick the entry that matches the absolute path of the install location (most recently modified is usually it).
   - **If no matching entry exists** (rare - means Claude Code has not registered the project yet), fall back to the computed slug rule:
     - macOS / Linux: take the absolute path, replace `/` with `-`, drop the leading `-` if any. e.g. `/Users/jane/founder-os` -> `Users-jane-founder-os`.
     - Windows: prefix with `c--` (the colon becomes `--`), replace `\` with `-`, lowercase the drive letter. e.g. `C:\Users\Jane\founder-os` -> `c--Users-Jane-founder-os`.
     - On every platform, also replace `_` and `.` with `-` - Claude Code normalizes those in its slugs too (e.g. `my_biz.dev` -> `my-biz-dev`). A slug computed without this writes MEMORY.md to a path Claude Code never reads.
   - Target file: `<claude_projects_dir>/<slug>/memory/MEMORY.md` where `<claude_projects_dir>` is `~/.claude/projects/` on macOS / Linux and `%USERPROFILE%\.claude\projects\` on Windows.
   - **Confirm the path with the user** before writing. Show: "I will write your auto-memory template to: `<full path>`. Proceed? (yes / no / I'll set it up later)" - this catches a wrong slug before the file lands in the wrong place.

2. If the target file already exists, read it. If it has any real content (not just template scaffolding), do not overwrite. Add a note to the setup backlog: "Auto-memory file already exists at <path>. Skipped templating to preserve existing entries."

3. If the target file does not exist or only contains placeholders, copy `templates/memory/MEMORY.md` verbatim to the target path. Create parent directories as needed. Before persisting anything to a file, scan the source text for `<private>...</private>` blocks (case-insensitive). Remove every matched block (including the tags) from the text before writing. If the entire input is wrapped in `<private>`, write nothing and report "skipped - content was tagged private."

4. Confirm to the user: "Wrote auto-memory template to `<path>`. Add behavioral guards as Claude needs corrections - they persist across every future session in this folder."

This step is optional. If the user opts out (no), log to backlog and continue. Skills do not depend on auto-memory existing; this is a continuity layer, not a hard dependency.

### 1.4 Global Settings (opt-in)

This phase is OPT-IN. Never silently modify the user's global settings file.

First, ASK: "Founder OS works best when project-scoped MCPs are not duplicated globally. I can move duplicates from your global `~/.claude/settings.json` to project-scoped settings. This affects MCP behavior in OTHER Claude Code projects you have. Move them? (yes / no / skip)"

- If the user says "no" or "skip", skip this phase entirely. Move to Phase 2. Log the skip in the backlog.
- If the user says "yes", proceed with the next steps.

Safety backup (required before any edit):
1. Read `~/.claude/settings.json`.
2. Copy it to `~/.claude/settings.json.backup-{timestamp}` where timestamp is `YYYYMMDD-HHMMSS`. Confirm the backup exists on disk before proceeding.
3. Tell the user: "Backup saved to `~/.claude/settings.json.backup-{timestamp}`. You can restore manually if anything breaks."

Then review `~/.claude/settings.json`. Only GitHub should stay global. Propose moving everything else to per-project `.mcp.json` files. Show the exact diff (what moves where). Get approval before writing.
