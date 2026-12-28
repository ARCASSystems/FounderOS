# Setup - Phase 2: Founder OS Root

Load this when identity and the global layer are done. It builds the full folder structure, copies the hooks and scripts byte-for-byte, runs every placeholder substitution, seeds the brain layer, initialises git, and sets the first weekly sprint. This is the heaviest phase. Return to the router (`SKILL.md`) for the phase order.

---

## PHASE 2: FOUNDER OS ROOT

### 2.1 Choose Location

If this conversation ran the fresh-folder preview and the person agreed a destination in it, use that one. If it changes, check the new folder and its privacy needs before writing there. On a resume or a reset nothing has been agreed in this conversation, so follow the detection below and get the confirmation it asks for before any file is written.

The founder must end up with ONE folder they think of as "my OS." Where it lands depends on how setup was reached. Detect which case you are in before asking anything:

- **Setup is running inside the cloned repo** (the curl or git-clone paths - the current working directory contains both `.claude-plugin/` and `.git/`): set up IN PLACE, right here. This folder becomes the single folder the founder owns - their data, the hooks, and the commands all live together. Do NOT ask for a different location and do NOT create a second folder. Confirm in plain language: "Setting up your OS in this folder: [cwd]. This is yours - a normal git repo you can back up, move, or fork. Nothing phones home." Then build the structure below into the current folder.

- **Setup is running inside a ZIP extract or an installed folder** (the download path: the Windows installer, the Mac package or the ZIP all lay down the same folder - the current working directory contains `.claude-plugin/`, `templates/`, `skills/`, and `.claude/commands/` but NO `.git/`): set up IN PLACE, exactly like the clone case above. The extracted folder IS the founder's OS folder - their data, the engine files, and the commands all live together, just without git history yet. Do NOT treat this as a plugin install and do NOT create a second folder at ~/founder-os/ - that split leaves the founder's data in a fresh folder with no skills or commands next to it. Confirm in plain language: "Setting up your OS in this folder: [cwd]. This is yours - plain markdown you can back up, move, or delete. Nothing phones home. Version history is off for now; you can turn it on later with one yes." Then build the structure below into the current folder.

- **Setup is running from the installed plugin** (none of the above - the current folder has no `.claude-plugin/`, and the engine is installed under `~/.claude/plugins/founder-os/`, a tool-managed path that is wiped on plugin update and is NOT where data should live): create the OS folder fresh. Ask: "Where do you want your Founder OS folder? This is your headquarters - priorities, decisions, brain log, weekly planning all live here. Default: ~/founder-os/" Build the tree there. The plugin stays the invisible engine; this new folder is the one the founder owns and opens every day.

- **The founder chose the adopt path** (`adopt_vault` was recorded yes in discovery, or they asked to set up inside an existing notes folder): the target is THEIR folder - an Obsidian vault or any markdown folder with history in it. Build the structure below into that folder under the adopt rules in 2.2: create only what is missing, ask before entering any folder whose name already exists, and never write over an existing file. Confirm in plain language before touching anything: "Setting up Founder OS inside [path]. Your existing notes stay exactly as they are - the OS only adds its own folders next to them. Anything that would collide, I ask first." If the vault is an Obsidian vault, its `.obsidian/` config folder is theirs - never write into it, and add it to the gitignore if history is turned on later.

In every case the outcome is the same single owned folder. Never leave the founder with their data in one folder and the hooks wired to another. The plugin (if present) is just the Claude engine that operates on this folder; the folder itself is plain markdown the founder keeps even if they remove the plugin.

### 2.2 Create Structure
Create the full folder structure. Read each template before generating the personalized version:

```
[founder-os-root]/
├── CLAUDE.md                    # Bootloader (from templates/bootloader-claude-md.md)
├── core/
│   ├── identity.md              # From Phase 1.1
│   ├── profile.md               # From Phase 1.1.5 (what the OS leads with; read alongside identity by every skill)
│   ├── working-preferences.md   # Copied from templates/working-preferences.md VERBATIM - the behaviour layer, read before output. It ships with EMPTY tables and must stay empty: it fills from the founder's own corrections, and a seeded row is a guess about a person you met twenty minutes ago.
│   ├── avatar.md                # From templates/avatar.md (replace {{FOUNDER_NAME}}, leave prompts intact)
│   ├── voice-profile.yml        # Copied from templates/voice-profile.yml.template (placeholders intact - filled later by voice-interview)
│   ├── brand-profile.yml        # Copied from templates/brand-profile.yml.template (placeholders intact - filled later by brand-interview)
│   └── story-bank.md            # From templates/story-bank.md (the why and the moment from Phase 0.2.8 in the founder's own words; stories added later by story-interview; read by every content skill)
├── brain/
│   ├── index.md                 # From templates/brain/index.md
│   ├── log.md                   # From templates/brain/log.md
│   ├── patterns.md              # From templates/brain/patterns.md
│   ├── flags.md                 # From templates/brain/flags.md
│   ├── decisions-parked.md      # From templates/brain/decisions-parked.md
│   ├── needs-input.md           # From templates/brain/needs-input.md
│   ├── needs-attention.md       # From templates/brain/needs-attention.md (open asks the OS has raised for you - the morning loop's first read and the assistant seat's first input)
│   ├── knowledge/
│   │   └── README.md            # From templates/brain/knowledge/README.md
│   ├── rants/
│   │   └── README.md            # From templates/brain/rants/README.md (kept by /rant + /dream)
│   └── relations.yaml           # From templates/brain/relations.yaml (replace {{TODAY}} with current date)
├── system/
│   └── quarantine.md            # From templates/system/quarantine.md (catch-net for silent hook/task failures)
├── brain/archive/               # Empty dir. /dream and weekly-review move month-old brain entries here.
├── companies/                   # Empty dir. business-context-loader writes per-company files here.
├── scripts/
│   ├── hooks/
│   │   └── dispatch.py         # From <plugin-root>/scripts/hooks/dispatch.py (cross-platform hook dispatcher wired by .claude/settings.json; pure stdlib Python, no shell)
│   ├── _common.py              # From templates/scripts/_common.py (shared helpers; wiki-build.py + query.py import from it - copy first or they hard-error)
│   ├── wiki-build.py            # From templates/scripts/wiki-build.py (extracts [[wikilinks]] into brain/relations.yaml)
│   ├── query.py                 # From templates/scripts/query.py (plain-file graph query)
│   ├── brain-snapshot.py        # From templates/scripts/brain-snapshot.py (writes brain/.snapshot.md - runtime context for output skills)
│   ├── brain-pass-log.py        # From templates/scripts/brain-pass-log.py (opt-in JSONL telemetry for /founder-os:brain-pass)
│   ├── memory-diff.py           # From templates/scripts/memory-diff.py (SessionStart helper - flags clients/ folders without an auto-memory entry)
│   ├── menu.py                  # From templates/scripts/menu.py (context-aware action surface for /founder-os:menu)
│   ├── observation-rollup.py    # From templates/scripts/observation-rollup.py (daily observation compaction for /founder-os:observation-rollup)
│   ├── check-voice-ready.py     # From templates/scripts/check-voice-ready.py (preflight gate for 5 voice-coupled writing skills)
│   ├── check-brand-voice-ready.py # From templates/scripts/check-brand-voice-ready.py (preflight gate for brand-voice path)
│   ├── check-identity-ready.py  # From templates/scripts/check-identity-ready.py (preflight gate for 4 reasoning skills)
│   ├── check-log-has-history.py # From templates/scripts/check-log-has-history.py (preflight gate for brain-pass + linkedin-post)
│   ├── list-brands.py           # From templates/scripts/list-brands.py (lists brand slugs under brands/)
│   ├── caveman_git.py           # From templates/scripts/caveman_git.py (invisible version control: the save, history, restore, backup verbs)
│   ├── connect.py               # From templates/scripts/connect.py (connector helper: gitignored-only secret writer + Telegram reachability check, for the connect skill)
│   ├── what-to-change.py        # From templates/scripts/what-to-change.py (deterministic candidate gatherer for the what-to-change flagship routine: parked filter + dated gate + resolvable citations)
│   ├── log-archive.py           # From templates/scripts/log-archive.py (ages brain/log.md past its cap into brain/archive/log-YYYY-MM.md - the running-log half of the context discipline)
│   ├── where.py                # From templates/scripts/where.py (answers "where is my work" by project, and names folders that exist only on this computer)
│   ├── open_folder.py          # From templates/scripts/open_folder.py (safe folder opener for the where skill: no shell, OS-folder paths only)
│   ├── verify.py               # From templates/scripts/verify.py (deterministic install verifier: every shipped script present + parsing, dispatcher, hook wiring, VERSION)
│   ├── session_changes.py       # From templates/scripts/session_changes.py (session-changes tracker: snapshot-before-write, per-session manifest, /changes, one-command restore)
│   ├── user-prompt-capture.py   # From templates/scripts/user-prompt-capture.py (capture suggestions; after setup, saves long first-person prompts to brain/rants/ unless FOUNDER_OS_RANT_CAPTURE=0)
│   ├── check-private-names.py   # From templates/scripts/check-private-names.py (pre-commit guard: private names, dashes, AI attribution, secrets)
│   ├── content_kit.py           # From templates/scripts/content_kit.py (the video kit behind video-edit: what this machine can do, words with times, the cut, captions, loudness and the measured check)
│   ├── founder_work.py          # From templates/scripts/founder_work.py (venture plans)
│   ├── owner_archive.py         # From templates/scripts/owner_archive.py (local recovery)
│   ├── buyer_journey.py         # From templates/scripts/buyer_journey.py (buyer evidence)
│   ├── work_profile.py          # From templates/scripts/work_profile.py (local preferences)
│   ├── cockpit_review.py        # From templates/scripts/cockpit_review.py (local queue and draft capture)
│   ├── artifact_review.py       # From templates/scripts/artifact_review.py (revision checks and file previews)
│   ├── review_page.py           # From templates/scripts/review_page.py (review and decision controls)
│   ├── skill_health.py          # From templates/scripts/skill_health.py (skill-health detectors for housekeeping: desc bloat + dead pointers)
│   ├── flat_yaml.py             # From templates/scripts/flat_yaml.py (the one stdlib reader for the OS's flat registry files; employee_verdict.py + skills_sync.py import it)
│   ├── employee_verdict.py      # From templates/scripts/employee_verdict.py (verdict ledger, org-chart render, and charter audit for roles/employees.yaml; without it the org chart is a file nothing reads)
│   ├── agent_runs.py            # From templates/scripts/agent_runs.py (the run log each job writes about itself into brain/agent-runs.jsonl; without it the only record of a run is one the founder happened to watch)
│   ├── agents_sync.py           # From templates/scripts/agents_sync.py (generates .claude/agents/<seat>.md from roles/employees.yaml so each seat is an addressable agent; one source, and the hire skill runs it after every hire)
│   ├── unconfirmed_facts.py     # From templates/scripts/unconfirmed_facts.py (the provisional-fact ledger the morning loop calls by name)
│   ├── deliverable_gate.py      # From templates/scripts/deliverable_gate.py (the deterministic scan behind ship-deliverable Link 0)
│   ├── register_census.py      # From templates/scripts/register_census.py (counts the writing classes in rules/writing-style.md; behind pre-send-check Check 3 and ship-deliverable Link 0)
│   ├── writing_scorecard.py    # From templates/scripts/writing_scorecard.py (the register census over recent writing, behind the writing-score skill)
│   ├── selfdoc_check.py         # From templates/scripts/selfdoc_check.py (why-marker + script-contract checker behind lint Check 6)
│   ├── skills_sync.py           # From templates/scripts/skills_sync.py (skill reachability, the generated capability page, and native-discovery sync)
│   ├── claims_check.py          # From templates/scripts/claims_check.py (the research-integrity second pass: untagged numbers, unsourced quotes, unbounded negatives, arithmetic that does not reconcile)
│   ├── entity_check.py          # From templates/scripts/entity_check.py (entity promotion candidates, overdue identity reviews, folder-shape drift)
│   ├── unit_math.py             # From templates/scripts/unit_math.py (the unit-economics arithmetic: batch costing, price for a margin, break-even, CAC, payback, default alive)
│   ├── scrape.py                # From templates/scripts/scrape.py (the fetch-and-extract engine behind web-fetch-extract)
│   └── pitch_deck.py            # From templates/scripts/pitch_deck.py (renders a deck spec to .pptx; needs pip install python-pptx, fails closed without it)
├── docs/
│   └── what-this-can-do.md      # GENERATED in Phase 6.2.8 by `python scripts/skills_sync.py --capabilities`. Never hand-written: it is built from the skills on disk, so it cannot claim a capability that is not installed.
├── cadence/
│   ├── daily-anchors.md         # From templates/cadence/daily-anchors.md
│   ├── weekly-commitments.md    # Personalized with their current priorities
│   ├── quarterly-sprints.md     # Shipped with [NOT SET] placeholders - founder fills in during first quarterly review
│   ├── annual-targets.md        # Shipped with [NOT SET] placeholders - founder fills in during first annual planning session
│   ├── queue.md                 # Copied from templates/cadence/queue.md (no personalization needed)
│   └── first-30-days.md         # From templates/cadence/first-30-days.md - the autonomy ramp. Substitute the five date tokens (see below); the morning loop reads this to know what it is allowed to do this week.
├── context/
│   ├── priorities.md            # Personalized from 0.4
│   ├── decisions.md             # From templates/context/decisions.md
│   ├── companies.md             # Personalized from 0.1/0.2
│   ├── clients.md               # From templates/context/clients.md
│   ├── names.md                 # From templates/context/names.md (names glossary - replace {{FOUNDER_NAME}} and {{COMPANY_NAME}}; capture passes read it before writing any name)
│   └── entities/
│       └── README.md            # From templates/context/entities/README.md (people, ventures and topics that are not clients or leads; the promote-to-folder convention entity_check.py reads)
├── capture/
│   └── inbox/
│       └── README.md            # From templates/capture/inbox/README.md (drop zone for away-from-laptop captures; swept by catch-up)
├── roles/
│   ├── index.md                 # From templates/roles/index.md
│   ├── coo.md                   # From templates/roles/coo.md
│   ├── cmo.md
│   ├── chief-of-staff.md
│   ├── bd.md
│   ├── cso.md                   # Reference-until-invoked (portfolio strategy lens)
│   ├── cto.md                   # Reference-until-invoked (tool-stack + automation lens)
│   └── employees.yaml           # From templates/roles/employees.yaml VERBATIM - the org chart, five gated starter roles. Copy it byte-for-byte, comments and all: the header is what explains the file six months from now, and step 2.6 of the post-setup tour (Phase 6.2.0) introduces these five by name. No substitution, no trimming, no re-ordering.
├── rules/
│   ├── operating-rules.md       # Personalized from 0.7
│   ├── writing-style.md         # From templates/rules/writing-style.md
│   ├── commit-naming.md         # From templates/rules/commit-naming.md (plain-language commit subjects, no version-only/AI-attribution; read by github-ops)
│   ├── biases.md                # From templates/rules/biases.md (verbatim - the output bias self-check the OS runs on its own opinions)
│   ├── entry-conventions.md     # From templates/rules/entry-conventions.md (bi-temporal + decay convention for flags/patterns/decisions)
│   ├── approval-gates.md        # From templates/rules/approval-gates.md (what auto-runs vs requires explicit yes)
│   ├── digital-employees.md     # From templates/rules/digital-employees.md (the org-chart doctrine roles/employees.yaml points at; the charter-is-the-grant rule lives here)
│   ├── os-as-harness.md         # From templates/rules/os-as-harness.md (the four properties that keep an OS maintainable; self-observing, never self-modifying)
│   ├── context-discipline.md    # From templates/rules/context-discipline.md (where tokens go in a long session, and the 30% rule)
│   ├── hands-resilience.md      # From templates/rules/hands-resilience.md (the fallback ladder for when a tool you depend on stops working)
│   ├── research-integrity.md    # From templates/rules/research-integrity.md (the three claim tiers and the second pass on anything the OS researches; scripts/claims_check.py enforces it warn-first)
│   ├── entity-folders.md        # From templates/rules/entity-folders.md (how one entity file becomes a folder, and the identity review that keeps a profile from fossilising; scripts/entity_check.py reads it)
│   ├── security-baseline.md     # From templates/rules/security-baseline.md (verbatim - what leaves the machine per surface, where secrets live, the guard chain, the five questions before any yes)
│   └── banned-words-exceptions.txt # From templates/rules/banned-words-exceptions.txt (ships empty - your own settled judgment on banned words, so the gate stops re-raising it)
├── network/
│   ├── inner-circle.md          # Personalized from 0.2 (key people mentioned)
│   ├── mentors.md               # Stub
│   └── team.md                  # Personalized from 0.2 (team members mentioned)
└── .claude/
    ├── settings.json            # Copied from <plugin-root>/.claude/settings.json (wires all six hook events to scripts/hooks/dispatch.py: PreToolUse, SessionStart, UserPromptSubmit, PreCompact, Stop, PostToolUse; the shipped three-spelling interpreter fallback in each command is replaced with one clean call using the interpreter Phase 0 discovered)
    └── hooks/
        └── session_start_brief.py           # Copied from <plugin-root>/.claude/hooks/session_start_brief.py (the SessionStart brief renderer the dispatcher runs)
```

Show the full list of files that will be created. Get approval. Then create them all.

**Adopt rules (only on the adopt path from 2.1).** The target folder has the founder's real history in it, so the creation pass above runs under four extra rules, in force for every phase that writes:

1. **Create only what is missing.** A folder from the tree that already exists is entered, not recreated; a file that already exists is NEVER written over, personalized, or "upgraded" - not even CLAUDE.md. If the vault already has a `CLAUDE.md`, show the bootloader as a proposed diff and let the founder merge or decline, exactly the way updates treat that file.
2. **Ask per collision, once each.** If a folder from the tree already exists with the founder's own content in it (their own `brain/` or `context/`, say), name the collision and ask: keep their folder untouched and skip the OS seeds for it, or add only the missing seed files alongside their content. Never resolve a collision silently.
3. **Name back what was left alone.** After the pass, list their untouched top-level folders in one line ("Your `People/`, `Projects/`, and `Journal/` are exactly as they were") so the founder sees the boundary held.
4. **Say the wiring honestly, once.** "Claude can read any note in this folder when you point at it or ask about it, and your Obsidian links keep working - the OS speaks the same `[[wikilink]]` syntax. The OS's structured search - timeline, ID lookup, the brain pass - covers the OS's own folders. When an old note starts mattering, say 'capture this' and its takeaways get filed where structured search reads. Adopt as you go; nothing needs migrating up front." Do not promise that existing folders are inside structured search - they are not, and a founder who discovers that after trusting it stops trusting the rest.

**Start files on the plugin path.** The repo root ships `Start Founder OS.bat` (Windows) and `Start Founder OS.command` (Mac) - the double-click door. On the ZIP, clone, and curl paths they are already in the folder. On the Plugin path (fresh OS folder), copy both from the plugin root into the OS root and copy `scripts/start-form.ps1`, `scripts/get-tools.ps1`, `scripts/get-tools.sh`, `scripts/get_tools.py` and `scripts/tools.json` into the new folder's `scripts/` directory so every install shape ends double-clickable and can offer the free tools that are missing, and mention it once in the tour: "Next time, you can just double-click Start Founder OS in your folder."

**Hook copy step (mandatory).** All six hook events (PreToolUse, SessionStart, UserPromptSubmit, PreCompact, Stop, PostToolUse) route through ONE cross-platform Python dispatcher - `scripts/hooks/dispatch.py` - wired by `.claude/settings.json`. Each shipped command tries the three interpreter spellings in order (`python ... || python3 ... || py -3 ...`, with the braced `${CLAUDE_PROJECT_DIR}` form so the path resolves under bash and cmd alike), so the hooks fire before setup ever runs - on a macOS box that only has `python3` and on a Windows box that only has the `py` launcher. Python is a hard prerequisite (Phase 0 preflight checks it first), so there is no shell hook and nothing can be missing on a bash-less Windows box or a PowerShell-less Linux box. For the hooks to fire in the founder's working directory, resolve the plugin source path the same way Phase 2.2 already does (Plugin, Git clone, Curl, or ZIP), then copy these three files, byte-for-byte:

- `scripts/hooks/dispatch.py` from the plugin's `scripts/hooks/` to the founder's `scripts/hooks/` (the dispatcher itself; pure stdlib Python).
- `.claude/hooks/session_start_brief.py` from the plugin's `.claude/hooks/` (the SessionStart brief renderer the dispatcher runs).
- `.claude/settings.json` from the plugin's `.claude/`.

The dispatcher delegates the record, manifest, capture, and autosave work to Python helpers the Scripts copy step already places (`session_changes.py`, `user-prompt-capture.py`, `caveman_git.py`, `memory-diff.py`), so no `.sh` or `.ps1` hook file ships. If any of the three above are missing from the founder's install, the SessionStart brief, capture hook, snapshot tracker, or Stop hooks fail silently.

**Interpreter token in settings.json (mandatory).** The shipped `settings.json` tries all three interpreter spellings per command as a pre-setup safety net. When writing the founder's `settings.json`, replace each fallback chain with ONE clean call using the interpreter Phase 0 preflight actually discovered - `python`, `python3`, or `py -3` - e.g. `python3 "${CLAUDE_PROJECT_DIR}/scripts/hooks/dispatch.py" <Event>`. One interpreter, deterministic, no dead fallback noise in the founder's debug log. Bare `python3` is unreliable on Windows; `py -3` is the Windows fallback. Do NOT modify anything else in the file. In particular, keep the top-level `"env": {"PYTHONUTF8": "1"}` block exactly as shipped: it makes every hook and helper write UTF-8, and without it a Windows machine crashes the first time a name or note holds a character outside its old codepage (an Arabic name, an arrow), so the brief, the change list and the Stop hook fail on exactly the founder whose data is not plain English. If a `.claude/settings.json` already exists (a prior install), merge by ensuring the `env` block carries `"PYTHONUTF8": "1"` (add it beside any env keys already there, never replace them) and all six events (PreToolUse - the undo floor, SessionStart, UserPromptSubmit, PreCompact - the memory flush, Stop, PostToolUse) point at the dispatcher with the discovered interpreter; omitting PreToolUse or PreCompact silently disables the undo floor and save-before-forget. Do not overwrite the user's other hook customisations. The PostToolUse observation stays silent until `FOUNDER_OS_OBSERVATIONS=1` is set in the shell env.

**Scripts copy step (mandatory).** Copy every Python helper in `templates/scripts/` (plus the private-name patterns template) to the founder's `scripts/`, byte-for-byte. Do not count them against a number written here: a hardcoded count goes stale the next time a helper ships, which is what happened when `where.py` landed in v1.53.0 and this line still said thirty-two. Copy the whole folder rather than the list: `templates/scripts/*.py` is the source of truth, this list is the explanation. Every one of them resolves its own root from its own location, so they work from the founder's `scripts/` with nothing to configure. A helper that is in the folder but not on this list still gets copied, and a helper on this list that is missing from the folder is a packaging bug worth stopping for.

- `templates/scripts/_common.py` → `scripts/_common.py` (shared helper module - `wiki-build.py` and `query.py` both `import` from it; if it is missing, `/founder-os:wiki-build` and `/founder-os:query` hard-error with `ModuleNotFoundError` on first run)
- `templates/scripts/wiki-build.py` → `scripts/wiki-build.py` (used by `/founder-os:wiki-build`)
- `templates/scripts/query.py` → `scripts/query.py` (used by `/founder-os:query`)
- `templates/scripts/brain-snapshot.py` → `scripts/brain-snapshot.py` (writes `brain/.snapshot.md` for skills that use current operating context)
- `templates/scripts/brain-pass-log.py` → `scripts/brain-pass-log.py` (opt-in JSONL telemetry for `/founder-os:brain-pass`)
- `templates/scripts/memory-diff.py` → `scripts/memory-diff.py` (SessionStart helper that flags `clients/<slug>/` folders without an auto-memory entry)
- `templates/scripts/menu.py` → `scripts/menu.py` (used by `/founder-os:menu` to surface context-aware actions)
- `templates/scripts/observation-rollup.py` → `scripts/observation-rollup.py` (used by `/founder-os:observation-rollup` to compact daily observations)
- `templates/scripts/check-voice-ready.py` → `scripts/check-voice-ready.py` (preflight gate for voice-coupled writing skills: linkedin-post, email-drafter, client-update, content-repurposer, proposal-writer)
- `templates/scripts/check-brand-voice-ready.py` → `scripts/check-brand-voice-ready.py` (preflight gate when brand voice is selected)
- `templates/scripts/check-identity-ready.py` → `scripts/check-identity-ready.py` (preflight gate for reasoning skills: meeting-prep, decision-framework, strategic-analysis, weekly-review)
- `templates/scripts/check-log-has-history.py` → `scripts/check-log-has-history.py` (preflight gate for brain-pass and linkedin-post when prior context is required)
- `templates/scripts/list-brands.py` → `scripts/list-brands.py` (lists brand slugs under `brands/`, used by your-voice, campaign-from-theme, review-responder)
- `templates/scripts/user-prompt-capture.py` → `scripts/user-prompt-capture.py` (the UserPromptSubmit capture hook. It suggests captures, and once setup has written `core/identity.md` it saves any long first-person prompt (800 characters or more, not a question) word for word to `brain/rants/<date>.md` so a brain dump is never lost. Before setup it writes nothing. `FOUNDER_OS_RANT_CAPTURE=0` in the environment turns the write off; the hook then only suggests `/rant`)
- `templates/scripts/check-private-names.py` → `scripts/check-private-names.py` (called by `.githooks/pre-commit` and `.githooks/commit-msg` to block leaked private names, AI-attribution trailers, and committed secrets. The em and en dash rule applies in the product repo only, never to the founder's own saves)
- `templates/scripts/caveman_git.py` → `scripts/caveman_git.py` (the invisible version-control engine behind the save, history, restore, and backup verbs; also used by the session-close-autosave hook)
- `templates/scripts/connect.py` → `scripts/connect.py` (connector helper behind the `connect` skill: the gitignored-only secret writer and the Telegram reachability check; without it `connect` cannot store a key or run its test send)
- `templates/scripts/what-to-change.py` → `scripts/what-to-change.py` (deterministic candidate gatherer behind the `what-to-change` flagship routine: it excludes parked items, gates on dated signal, and returns resolvable citations; without it the routine cannot filter false urgency mechanically)
- `templates/scripts/log-archive.py` → `scripts/log-archive.py` (the engine behind the `log-archive` skill: ages `brain/log.md` past its 300-line cap into `brain/archive/log-YYYY-MM.md` and leaves a pointer, so the running log every skill reads stays small as the install ages)
- `templates/scripts/where.py` → `scripts/where.py` (the read-only scan behind `/founder-os:where`: recent work grouped by project, with an explicit not-backed-up line per folder. Without it the OS can only answer "where is my work" by reasoning over paths, which is how a real founder got an unreadable answer)
- `templates/scripts/open_folder.py` → `scripts/open_folder.py` (the safe folder opener the `where` skill closes with: the path travels as one argument with no shell in between, and anything outside the OS folder is refused. Without it the skill falls back to printing the path for the founder to paste - it must never interpolate a scanned path into a shell command)
- `templates/scripts/verify.py` → `scripts/verify.py` (the deterministic install verifier behind `/founder-os:verify`: derives the required-script list from `templates/scripts/` and proves every one is present and parses, the hook dispatcher exists, the hook events are wired, and VERSION is readable. CI runs the same derivation against the repo before every ship. Without it a deleted or damaged engine file is invisible to every health check - a model reading globs cannot notice what is absent from disk)
- `templates/scripts/session_changes.py` → `scripts/session_changes.py` (the session-changes tracker behind the PreToolUse snapshot hook, the session-close manifest, and the `/changes` command; the pre-git undo floor on ZIP installs and a second net everywhere else)
- `templates/scripts/content_kit.py` → `scripts/content_kit.py` (the video kit behind the `video-edit` skill and the machine check in Phase 0.5.3: it reports what this machine can do for video, reads words with their times, cuts on those words, burns in captions, sets the loudness and measures the result. Standard library only. ffmpeg and faster-whisper are found when present and never bundled, so without them it still runs and says what is missing)
- `templates/scripts/release_check.py` → `scripts/release_check.py` (download sizes and optional notices, off until requested)
- `templates/scripts/get_tools.py` → `scripts/get_tools.py` and `templates/scripts/tools.json` → `scripts/tools.json` (what fetches ffmpeg and faster-whisper after a yes, and the one list of addresses, versions, sizes and checksums it works from. The video kit names its command when a tool is missing. The two files travel together: without the list the script cannot run)
- `templates/scripts/founder_work.py` → `scripts/founder_work.py` (one venture at a time)
- `templates/scripts/owner_archive.py` → `scripts/owner_archive.py` (preview and verify private recovery)
- `templates/scripts/buyer_journey.py` → `scripts/buyer_journey.py` (buyer evidence and corrections)
- `templates/scripts/work_profile.py` → `scripts/work_profile.py` (preview and save preferences for one business and format at a time)
- `templates/scripts/cockpit_review.py` → `scripts/cockpit_review.py` (optional local queue)
- `templates/scripts/artifact_review.py` → `scripts/artifact_review.py` (review revisions)
- `templates/scripts/review_page.py` → `scripts/review_page.py` (review screen)
- `templates/scripts/skill_health.py` → `scripts/skill_health.py` (read-only skill-health detectors behind housekeeping: description bloat + dead skill pointers)
- `templates/scripts/flat_yaml.py` → `scripts/flat_yaml.py` (the one standard-library reader for the OS's flat registry files; `employee_verdict.py` and `skills_sync.py` both import it by path and hard-error without it)
- `templates/scripts/employee_verdict.py` → `scripts/employee_verdict.py` (the verdict ledger, org-chart render, and charter audit behind `roles/employees.yaml` and the `employee-review` skill; without it the five roles the post-setup tour introduces cannot be graded and `employee-review` fails on its first command)
- `templates/scripts/agent_runs.py` → `scripts/agent_runs.py` (the run log each digital employee writes about itself as its closing act: what it read, what it produced, how it ended. `employee_verdict.py render` and `drift` both read it, so without it the org chart can only show the runs the founder was watching and a seat marked active can never be checked against having actually run)
- `templates/scripts/agents_sync.py` → `scripts/agents_sync.py` (generates one `.claude/agents/<seat>.md` per non-retired roles/employees.yaml row, carrying the charter, the read-list, and the run-record closing act. The registry stays the single source: `check` reports drift, `apply` writes, and a hand-written agent file is named and never touched. The `hire` skill runs `apply` after every hire; without this script a hired seat has a row but no addressable agent. It also folds the read-list's growing half: a note in `brain/knowledge/` carrying a `seats:` line puts a pointer to itself - id, topic, path, never the body - into that seat's file on the next `apply`. Nothing is tagged without the founder's yes, and an install with no tagged notes renders exactly the same files)
- `templates/scripts/unconfirmed_facts.py` → `scripts/unconfirmed_facts.py` (the provisional-fact ledger: a name or claim heard once stays marked until confirmed. The morning loop runs this by name in its answer-writeback step, so without it the confirm-or-cut half of the loop errors out)
- `templates/scripts/deliverable_gate.py` → `scripts/deliverable_gate.py` (the deterministic scan behind `ship-deliverable` Link 0: leftover `[FILL]`, a stale date, a tool credited as author. Without it the ship gate silently loses its only mechanical check and becomes reading passes alone)
- `templates/scripts/register_census.py` → `scripts/register_census.py` (counts the eighteen writing classes named in `rules/writing-style.md`, and reads the banned-word list off that page so there is one list, not two. Behind `pre-send-check` Check 3, the `register` verb of `deliverable_gate.py`, and the `writing-score` skill. Standard library, no key, no network)
- `templates/scripts/writing_scorecard.py` → `scripts/writing_scorecard.py` (runs the census across recent writing and writes `state/writing-scorecard.md` with the change since the last run. It imports `register_census.py`, so copying one without the other leaves the `writing-score` skill broken)
- `templates/scripts/selfdoc_check.py` → `scripts/selfdoc_check.py` (the why-marker and script-contract checker behind `/founder-os:lint` Check 6, and the command `templates/rules/entry-conventions.md` tells the founder to run)
- `templates/scripts/skills_sync.py` → `scripts/skills_sync.py` (skill reachability, the generated capability page, and the `.claude/skills/` native-discovery sync; `/founder-os:verify` and `/founder-os:audit` both call it)
- `templates/scripts/claims_check.py` → `scripts/claims_check.py` (the second pass behind `rules/research-integrity.md`: scans a finished research document for untagged numbers, verbatim quotes with no source, unbounded universal negatives, and arithmetic that does not reconcile. Warn-first, never blocks, never edits the document. Named by `strategic-analysis`, `unit-economics`, `proposal-writer`, `self-diligence`, and `ship-deliverable`)
- `templates/scripts/unit_math.py` → `scripts/unit_math.py` (the arithmetic behind `unit-economics`: batch costing with waste and whole boxes, the price for a target margin rounded up, break-even with its zero cases, CAC, payback, contribution LTV and the default alive test. Standard library, no key, no network. Without it the skill falls back to arithmetic in prose, which the 8 Oct 2026 test runs showed getting a per-box cost wrong)
- `templates/scripts/entity_check.py` → `scripts/entity_check.py` (the detector behind `rules/entity-folders.md`: proposes promoting a single-file entity to a folder, surfaces identity reviews 60+ days stale with real touches since, and reports folder-shape drift. Read-only; `weekly-review` calls it)
- `templates/scripts/pitch_deck.py` → `scripts/pitch_deck.py` (renders the markdown deck spec behind the `pitch-deck` skill into a `.pptx`. THE SECOND OF TWO EXCEPTIONS to the standard-library floor: it needs `pip install python-pptx`. Copied anyway because it fails closed the way `scrape.py` does - without the package it exits 1 with the exact command and says the markdown spec is still the deliverable, so the skill degrades instead of breaking, and `--check` parses with no package at all. Do NOT tell the founder to install anything during setup, and do not describe this one as standard library.)
- `templates/scripts/scrape.py` → `scripts/scrape.py` (the fetch-and-extract engine behind the `web-fetch-extract` skill. ONE OF TWO EXCEPTIONS to the standard-library floor (the other is pitch_deck.py): it needs `pip install httpx selectolax tenacity`, and `--render` additionally needs playwright. It is copied anyway because it fails closed and says so - without the packages it exits 1 with the exact pip command and names the WebFetch fallback, so the skill degrades rather than breaking. Do NOT tell the founder to install anything during setup, and do not describe this one as standard library.)

Also copy `templates/scripts/private-name-patterns.txt.template` → `scripts/private-name-patterns.txt` (NOTE: drop the `.template` suffix on the destination filename). The pre-commit hook and `install-git-hooks.sh` both look for `scripts/private-name-patterns.txt` exactly. The `.template` suffix marks the source-of-truth example, not the runtime file.

Do NOT write the founder's own name as a pattern. Their name lives in `core/identity.md`, the names glossary, and the company key-people files - all tracked by design once they own their history - so their own name as a blocked pattern makes every identity-touching commit fail, including setup's own first commit. What protects them from publishing their data is the remote-safety guard (the pre-commit hook refuses any commit while tracked personal data can push to the public repo), not a block on their own name. Offer the pattern file for names that must never enter their files at all - a client under NDA, a person they capture notes about off-system - and default to leaving it empty: "There is a privacy guard that can block specific names from ever entering your version history - useful for client names under NDA. Want any names in it now? Most people skip this."

If a pattern IS written: write `\b` as a literal two-character backslash-b, not an escape. A shell `printf`/`echo -e` path turns `\b` into a backspace byte (0x08) and ships a dead privacy guard that looks installed but matches nothing. Use `printf '%s\n' '\b<NAME>\b'` or a single-quoted heredoc. Do not try to prove the guard here - there is no git repository yet at this point in setup; Phase 2.3 Step 5 proves the block with a throwaway commit once git exists. On Windows or PowerShell, write the pattern with the file-write tool or `Set-Content` (PowerShell has no `echo -e`, so the backspace trap does not arise there) - never a shell echo. The guard itself validates patterns at load time and warns on control characters, so a mangled pattern is named instead of silently dead.

These are not personalized templates. Copy contents exactly. Do not edit. Before continuing, verify the founder's `scripts/` holds one copy of every `.py` file in `templates/scripts/` plus `scripts/private-name-patterns.txt`. Compare the two sets, never a remembered count. If `templates/scripts/` ever holds a `.py` helper not named above, copy it too - the founder's `scripts/` set must equal the `templates/scripts/` set, since helpers import each other. If any are missing, the brain-snapshot, brain-pass, wiki-build, query, menu, observation-rollup, preflight-gate, observation-capture, or private-name guard helpers will fail silently or hard-error.

**Generate the agent files (mandatory, right after the registry and scripts are in place).** The five starter roles in `roles/employees.yaml` are only addressable once their agent files exist, and nothing generates them implicitly. Run `python scripts/agents_sync.py apply`, then `python scripts/agents_sync.py check`. If either exits nonzero, STOP setup and show the output - a fresh install whose advertised team cannot be dispatched by name is a broken install, not a cosmetic gap. (On the adopt path this still runs: apply only ever writes files carrying its own marker, so the founder's existing `.claude/agents/` files are named and left alone.)

**{{role_noun}} substitution.** The `templates/bootloader-claude-md.md` file contains `{{role_noun}}` placeholders in two places. When writing the bootloader CLAUDE.md, substitute based on the role captured in Phase 0.2.1:

- `founder` → replace `{{role_noun}}` with `founder`
- `operator` → replace `{{role_noun}}` with `operator`
- `team_of_one` → replace `{{role_noun}}` with `operator` (operator is the generic term for non-owners)

If role was not captured or defaulted, use `founder`.

**{{FOUNDER_NAME}} substitution.** Before the universal placeholder pass below runs, substitute `{{FOUNDER_NAME}}` with the founder name captured in Phase 0.1 in every template that contains it. At minimum:

- `templates/bootloader-claude-md.md` → bootloader CLAUDE.md (lines 1 and 5 must end up with the founder's actual name, NOT `[NOT SET]`).
- `templates/global-claude-md.md` → the marked Founder OS block inside `~/.claude/CLAUDE.md`, between the `<!-- FOUNDER OS START ... -->` and `<!-- FOUNDER OS END -->` lines. Only after the founder said yes to the global step in `identity-and-global.md` step 1.2. On a no, skip this file entirely: it is outside the OS folder. On a yes, back up an existing file first and never replace it: the founder's own instructions in that file stay exactly as they were (step 1.2 has the full procedure).
- `templates/identity.md` → `core/identity.md`.
- `templates/avatar.md` → `core/avatar.md` (already covered above; do not double-substitute).
- `templates/business-context.template.md` → `companies/<slug>-business.md` (substitutes `{{COMPANY_NAME}}` with the company name from Phase 0.1).
- `templates/context/names.md` → `context/names.md` (substitutes both `{{FOUNDER_NAME}}` and `{{COMPANY_NAME}}` - the glossary's first two seed rows).

If no founder name was captured, fall through to the universal pass and write `[NOT SET]`. Do NOT leave literal `{{FOUNDER_NAME}}` on disk.

**{{CONTENT_CHANNELS}} and {{CONTENT_CADENCE}} substitution (roles/cmo.md).** `templates/roles/cmo.md` carries two tokens the rest of the role tree does not feed. Substitute them like every other token, before the universal pass, so they never reach the founder's disk as literal `{{...}}`:

- `{{CONTENT_CHANNELS}}` - if the founder named a primary channel in Phase 0.5 Q5 (`primary_channel` in `stack.json`), seed it here, e.g. `LinkedIn (add any other channels you use)`. If `primary_channel` is `null` or was skipped, substitute the graceful default `your main channels (fill these in)`.
- `{{CONTENT_CADENCE}}` - no discovery question captures posting cadence this phase, so substitute the graceful default `your posting rhythm (fill this in)`.

Do NOT write `[NOT SET]` for these two, and do NOT hardcode the default into `cmo.md` itself. Keeping the tokens in the template and the value in this substitution layer means a future wizard pass can personalize them the moment a real content-channels question exists. A natural-language default reads better to a founder than `[NOT SET]` for a section they are meant to fill in themselves.

**{{FOUNDER_COMMUNICATION_STYLE}}, {{DEFAULT_FONT}}, and {{VOICE_CALIBRATION_NOTES}} substitution (rules/writing-style.md).** `templates/rules/writing-style.md` carries three tokens no other step feeds. Substitute them before the universal pass so the founder's live style rules never read `[NOT SET]`:

- `{{FOUNDER_COMMUNICATION_STYLE}}` - the communication-style read from Phase 0.7, in one line (e.g. `Direct, no filler - tell it straight`).
- `{{DEFAULT_FONT}}` - `not set yet (brand-interview captures your font)`.
- `{{VOICE_CALIBRATION_NOTES}}` - `none yet - voice-interview fills this section`.

**{{STORY_WHY}} and {{STORY_MOMENT}} substitution (core/story-bank.md).** `templates/story-bank.md` carries two tokens, fed by Phase 0.2.8. Write the founder's own words, as said. A skipped answer becomes `[NOT SET]`. Never write a why they did not give: an empty story bank is honest and a guessed one puts words in their mouth in every post that follows. Leave the rest of the file as shipped.

**Universal placeholder pass (always run last).** After every template copy completes in Phase 2.2 (and any later phase that copies a template), grep the destination file for any remaining `{{...}}` placeholder. Replace every match with `[NOT SET]`. This is the same rule already applied to `cadence/weekly-commitments.md`. It must apply universally: `rules/operating-rules.md`, `rules/writing-style.md`, `roles/*.md`, `global-claude-md.md`, `context/priorities.md`, and any future template all go through this pass, with EXACTLY two exemptions: `core/voice-profile.yml` and `core/brand-profile.yml` keep their `{{...}}` placeholders intact - the voice and brand interviews fill those, and their readiness gates detect the literal markers. The named substitutions above MUST run before the universal pass so they don't get overwritten with `[NOT SET]`.

**{{TODAY}} substitution.** The `templates/brain/relations.yaml` file contains the literal placeholder `{{TODAY}}`. When copying to `brain/relations.yaml`, replace every occurrence of `{{TODAY}}` with today's date in `YYYY-MM-DD` format. Get it with `python -c "import datetime;print(datetime.date.today())"` - Python is a stated prerequisite on every install, while `date -u` needs a Unix shell a no-git Windows machine may not have.

**The four ramp dates (cadence/first-30-days.md).** `templates/cadence/first-30-days.md` carries `{{TODAY}}`, `{{TODAY_PLUS_6}}`, `{{TODAY_PLUS_7}}`, `{{TODAY_PLUS_20}}` and `{{TODAY_PLUS_21}}`. Compute all five and substitute them before the universal pass. Do not do this arithmetic in your head - one wrong date silently puts a founder in the wrong stage for a fortnight. Get all five in one command:

```
python -c "import datetime as d;t=d.date.today();print('\n'.join(str(t+d.timedelta(days=n)) for n in (0,6,7,20,21)))"
```

The five lines map in order to `{{TODAY}}`, `{{TODAY_PLUS_6}}`, `{{TODAY_PLUS_7}}`, `{{TODAY_PLUS_20}}`, `{{TODAY_PLUS_21}}`. After substituting, read the destination file back and confirm no `{{` remains in it. A `[NOT SET]` reaching a date line here is worse than a wrong date, because the morning loop cannot compare against it at all and silently falls through to stage 3.

**{{DATE}} substitution.** The `templates/cadence/daily-anchors.md` file contains the literal placeholder `{{DATE}}` on the `## Today: {{DATE}}` heading. When copying to `cadence/daily-anchors.md`, replace `{{DATE}}` with today's date in `YYYY-MM-DD` format (same source as `{{TODAY}}` above). The SessionStart brief and `/today` command both grep this heading - leaving the placeholder in place would make the very first session report STALE before the founder has done anything.

**Keep a saved first move.** Before copying cadence or context templates, check for `context/progress-card.md` and `cadence/weekly-commitments.md`. Keep the card. If a weekly file already exists, retain its Must Do entries and merge only the missing template sections. Ask before editing that file.

**{{WEEK_START_DATE}} substitution.** The `templates/cadence/weekly-commitments.md` file contains the literal placeholder `{{WEEK_START_DATE}}` on the `## Week of {{WEEK_START_DATE}}` heading. When copying to `cadence/weekly-commitments.md`, replace `{{WEEK_START_DATE}}` with today's date in `YYYY-MM-DD` format (same source as `{{TODAY}}` and `{{DATE}}` above). The SessionStart brief greps this heading to compute weekly staleness, and `/founder-os:verify` Check 7 will fail if the placeholder is left in place. Replace every remaining `{{...}}` placeholder in the file with `[NOT SET]` so the wizard never ships a half-substituted template - Phase 2.4 walks the founder through filling MUST/SHOULD/COULD entries, but the file must be valid on disk before Phase 2.4 even runs.

**Queue template copy.** Copy `templates/cadence/queue.md` to `cadence/queue.md`. No substitutions needed - the template has no placeholders. If `cadence/queue.md` already exists at setup time, do not overwrite it. Log: "queue.md already present, leaving untouched."

**Avatar template copy.** Copy `templates/avatar.md` to `core/avatar.md` and replace `{{FOUNDER_NAME}}` with the founder name captured in Phase 0.1. Do not auto-populate the bracketed sections. The wizard asks the seed questions, then the founder fills or revises those prompts in their first review session.

**Profile file write.** Write `core/profile.md` from the Phase 1.1.5 draft - the confirmed variant, signals, lead surfaces, frame, and technical comfort, all real values. Do not copy `templates/profile.md` verbatim; the template ships `[NOT SET]` defaults and Phase 1.1.5 already resolved them. The universal placeholder pass leaves the resolved file alone because it has no `{{...}}` tokens left.

**Seed brain content (so the first brief is not a blank screen).** The brain templates ship one worked example each so a brand-new install has something to look at on day one. Empty states kill the first run. Date-stamp the seeds to the install so they read as current, not as two-year-old samples:

- `brain/flags.md` ships one example flag dated `2024-01-01`. Replace that date with a date about 20 days before today, so it surfaces as Review Due on the first SessionStart brief - that surfacing is the demo. Give it a real ID per `rules/entry-conventions.md` (channel `flag`).
- `brain/patterns.md` ships one example pattern with `First observed:` and `Last seen:` dated `2024-01-01`. Replace both with a date about 100 days before today, so it passes the 90d default decay and surfaces as Review Due on the first SessionStart brief - that surfacing is the demo. Give it a real ID per `rules/entry-conventions.md` (channel `pattern`).
- `brain/decisions-parked.md` ships one example parked decision dated `2024-01-01`. Replace `Date parked:` with today's date and give it a real `parked-` ID.
- `brain/log.md` ships its worked examples inside an HTML comment. Plant ONE live worked entry dated today so the brief's "last 3 log entries" is not empty. Use a neutral entry: `### [<today>] #context Installed Founder OS and ran setup. First real entry. (log-<today>-001)`. Leave the commented examples in place as a format reference.

Keep all three generic. Do not invent business facts. And make each seed SAY it is a seed: every seeded title ends with `(example entry - keeping or killing it is how reviews work)`. The first brief will surface these as Review Due by design; a founder who was never told they are demos experiences that as the OS inventing work. The label is what turns the same moment into the demo it was meant to be.

### 2.3 Initialize Git

First check whether git exists at all: run `git --version`.

**If git is NOT installed (the normal state of a ZIP-download install):** do not error, do not send the founder to a download page, and do not make setup wait on it. Say plainly: "Version history is off for now - git is not on this machine, and you do not need it today. Every file the OS touches is still snapshotted each session with a one-command restore. Turning on the full timeline is one yes, later - the tour at the end shows you how." (The trigger phrase itself is pitched exactly once, in the tour - do not pitch it here too.) Skip the rest of 2.3 (including the privacy-guard wiring - it is a git hook and has nothing to attach to yet; the own-your-history skill wires it before the first commit). Continue to 2.4.

**If git IS installed,** run these six steps in this exact order. The order is the point: author identity before any commit is attempted, the push path made safe BEFORE the founder's data becomes trackable, the guard wired and proven BEFORE the first commit exists, the first commit last. A first commit that lands before the guard is active is exactly the leak this sequence prevents.

**Step 1 - repository.** Check if a `.git/` directory already exists in the Founder OS root.

- If `.git/` exists (the common case, because the install folder is already a git clone), no init needed. Log: "Folder is already a git repository."
- If `.git/` does not exist (ZIP or manual-copy install on a machine that happens to have git), ASK before creating one - the promise everywhere else is that version history starts on the founder's yes, and a machine having git installed is not that yes: "Git is on this machine, so I can turn on full version history now - every save becomes a permanent point in time, all local. Or leave it off and say 'own my history' whenever you want it; session snapshots cover you either way. Turn it on now?" On a yes, run `git init` - and do NOT create the first commit yet; that happens in Step 5, after the guard is proven live. On a no or a skip, skip the rest of 2.3 exactly like the no-git path and continue to 2.4.

**Step 2 - author identity.** Check `git config user.name` and `git config user.email`. If either is empty, every commit on this machine fails with "Please tell me who you are" - a wall a non-technical founder should never hit mid-setup. Ask: "One-time setup so version history records you as the author: what name and email should it use? It is saved on every version, so it goes wherever you later back up your history." If BOTH are set, do not silently accept them - a family or work machine often carries someone else's identity. Confirm in one line: "Version history on this machine will record you as <name> <email> - is that you?" If not, set the right values. Either way, write with `git config user.name "<name>"` and `git config user.email "<email>"` locally in this repo. Local config only - never touch their global git config.

**Step 3 - own the data (remote safety, then the operator gitignore).** The shipped `.gitignore` is the developer one: it protects the public repo by ignoring the founder's own files (identity, priorities, decisions, brain log). Left in place, "full version history" silently records only the engine and none of their data. Flip ownership now, in this order - the push path must be safe BEFORE any personal file becomes trackable:

1. Remote safety first. Run `git remote -v`. For each remote whose push destination (pushurl if set, otherwise url) points at `github.com/ARCASSystems` - the normal state of a clone install, where that remote is called `origin` - rename it and disable push:
   - `git remote rename origin founderos-upstream`
   - `git remote set-url --push founderos-upstream DISABLED`
   Updates still flow IN from `founderos-upstream`; nothing can flow OUT. Without this, tracking `core/identity.md` leaves the founder one `git push` from publishing their identity on the public repo. Say it in one line: "Updates still arrive from the public repo; pushing anything back to it is now impossible." If there are no remotes (a ZIP extract that just ran `git init`), there is nothing to rename - continue.
2. Then copy `templates/operator.gitignore` over `.gitignore` (byte-for-byte, overwrite). On the Plugin path the OS folder has no `templates/`, so resolve the source from the plugin root the same way Phase 2.2 already does. From this moment the founder's data is tracked by every save; only secrets (`.env*`), the private-name patterns file, runtime state (`state/`, `brain/.snapshot.md`), connector and voice runtime, and per-machine settings stay out.

The pre-commit guard backstops this order: it refuses any commit while personal data is tracked and a push destination still points at the public repo.

**Step 4 - wire the privacy guard (so it is active, not just installed).** The private-name guard only fires if `git config core.hooksPath` points at `.githooks`. A fresh `git clone` does not inherit that setting, so without this step the guard is copied but dormant.

1. Make sure `.githooks/pre-commit`, `.githooks/commit-msg`, `.githooks/pre-push`, and `scripts/install-git-hooks.sh` exist in the founder's OS root. If the install method scaffolded into a fresh directory (Plugin or Curl paths) rather than a clone or ZIP extract, copy these four from the plugin source resolved in Phase 2.2.
2. Activate the guard. On Linux/Mac (or Windows with Bash): run `bash scripts/install-git-hooks.sh` - it also makes all three hooks executable, and git silently skips a hook that is not. On Windows without Bash: run `git config core.hooksPath .githooks` (Windows has no executable bit to set). Either way the pre-commit and commit-msg hooks now fire on every commit, and the pre-push hook fires on every push: while `core/identity.md` is tracked, it refuses any push to a remote that is not named in `git config founderos.privateRemote` at the address in `git config founderos.privateRemoteUrl` - both must match. Nothing sets either value during setup. The backup skill sets both only after `gh repo view --json isPrivate` returns true for the repository it created, so a push of the founder's data can only ever reach a repository someone checked is private.

**Step 5 - prove the guard blocks (mandatory, never skip).** Write a throwaway file at the OS root (for example `guard-test.tmp`) containing the words `guard test`, stage it, and attempt a commit whose message carries an AI-attribution line: `git commit -m "guard test" -m "Co-Authored-By: Claude <guard-test@example.com>"`. The commit MUST be blocked - the block is the pass. An AI-attribution line is refused in every install, so it proves the guard; an em dash no longer does, because a founder's own saves never refuse one. Then delete the throwaway file and unstage it. If the commit goes THROUGH, the guard is dormant: undo the commit (`git reset --soft HEAD~1` if the repo had prior commits, `git update-ref -d HEAD` if it was the very first), re-run Step 4, and do not continue until the block happens. A guard that looks installed but blocks nothing is worse than no guard, because the founder trusts it.

**Step 6 - first commit.** Only now, and only on the fresh `git init` path from Step 1, create the initial commit: "Founder OS initialized." On the clone path, record the ownership flip from Step 3 instead: stage exactly `.gitignore` and commit "Your data now has version history." The repo already has engine history; this commit is where the founder's own files start being tracked.

Then confirm with the founder that the guard is live. Out of the box it already blocks committed secrets (API keys, tokens, bot tokens, PEM private keys, passwords inside a link) and AI-attribution trailers. It never refuses a save for the product's own writing rules, so a pasted email with a long dash saves fine. The NAME check stays inactive until `scripts/private-name-patterns.txt` has at least one pattern - patterns are for names that must never enter their files (a client under NDA), NEVER the founder's own name, which is tracked in their identity file by design. The file is gitignored, so the names in it never enter your history or any push.

### 2.4 First Weekly Sprint
If the work, priorities or time zone are still missing, use the original questions in discovery 0.3, 0.4 and 0.5.5 here.

Ask: "Let's set your first weekly sprint. You mentioned these priorities: [list from 0.4]. Which of these are MUST DO this week (max 3), which are SHOULD DO, and which can wait?"

Write the answers into `cadence/weekly-commitments.md`. Keep any Must Do line already saved with the first progress card.
