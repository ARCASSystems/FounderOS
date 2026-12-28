# Founder OS

> **Start free if you are 18 or over.** [Try your first buyer conversation in a compatible chat](docs/first-month.md). No installation or ARCAS account is needed. Your AI provider may charge for access.
>
> **Working from a folder?** A compatible agent can follow the guides and use local scripts with Python 3.11 or newer. The full wizard and automatic session hooks use Claude Code with a paid Claude plan. Other agents have a manual path.
>
> **For the Claude Code wizard,** download the installer for your computer, [Windows](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS-Setup.exe) or [Mac](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.pkg), and double-click it. It puts a **Founder OS** folder in your home folder. If setup does not start by itself, open that folder in Claude Code and say **"set up Founder OS"**. The installers are not signed yet, so your computer warns you first: [the install steps](#install) show what to click. On Linux, [download the ZIP](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.zip) instead.
>
> **Stuck?** [docs/troubleshooting.md](docs/troubleshooting.md) lists what you might see and what to do.

![Doc and Install Parity](https://github.com/ARCASSystems/FounderOS/actions/workflows/doc-parity.yml/badge.svg) ![guardian](https://github.com/ARCASSystems/FounderOS/actions/workflows/guardian.yml/badge.svg) ![LinkedIn Pack Acceptance](https://github.com/ARCASSystems/FounderOS/actions/workflows/linkedin-pack.yml/badge.svg) ![Installers](https://github.com/ARCASSystems/FounderOS/actions/workflows/installers.yml/badge.svg)

Get an operating system with your first team already on it: five named digital employees with written job descriptions, a brain that keeps what you save to it in plain files you can read, and your working life - clients, pipeline, decisions, the week - modelled in files you own. Six files run your company, or the part of one you run. Claude works from them every session.

Built from markdown and Python because every AI reads both. The model is the part you will swap one day. The brain is the part you keep.

Keep your files locally. Choose which details to share with your assistant.

---

**New here? [Read the Founder OS page](https://arcassystems.com/founder-os)** on the ARCAS website. It explains what Founder OS is, its four parts, how setup goes, what the first week looks like, and the common questions.

**Download Founder OS for [Windows](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS-Setup.exe) or [Mac](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.pkg)**, double-click the file and click through the installer. It puts a **Founder OS** folder in your home folder. On Windows the last screen opens it for you. On a Mac, open the folder and double-click **Start Founder OS**. The first time, a small window asks your name and which AI tool you use, then Claude Code opens and setup starts talking. The standard route is the Claude Code terminal tool. Without it, the Start file shows the desktop app's **Code** tab route instead, and we have not watched a fresh install there. On Linux, [download the ZIP](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.zip). Or install via plugin marketplace, one-line curl, or git clone. See [Install](#install) below.

---

**What it is. What it is not.** Your personal brain. Your files, queryable by you. Not team-shared. Not always-on.

---

## Start with one useful result

[Plan your first 30 minutes and first month](docs/first-month.md). This includes a copyable interview for a compatible chat assistant without folder access. Set aside time for one real action. Full setup can take longer.

Say "Guide me with choices" or "Let me give you my background in one reply." Try "Help me find my first buyer" or "Set up my content system using my editor." Ask for one sample before choosing any recurring work. A chat without tools can give you a draft and a handoff to carry forward.

When you return, ask "What did I learn from this buyer?" or "How many buyers actually paid this business?" The optional [buyer record](skills/pipeline-start/references/buyer-evidence.md) separates receipts, refunds and repeat orders. [On-open choices](skills/routines/references/on-open.md) explain what can run automatically and how to stop it.

## Use it again tomorrow

Ask "I have ten minutes for my shop. What fits?" [Work by venture](docs/founder-work.md) keeps the original target and buyer separate from your other businesses. Rehearse a conversation, save one correction or try a different editor. Only approved choices carry forward. For a local export with a verified recovery path see [owner recovery](docs/owner-recovery.md).

## Set up one job your way

After setup, try **“Set up my content team. Show me one sample before saving anything.”** Bring an example you like and say what to avoid. Keep a choice for one business, narrow it to a format or leave it out of future work. Ask “Show my video preferences” or “Reset my video choices for this brand” at any time.

- **“Help me find my first customer.”** Start with a problem interview and see which conversation needs a follow-up. [First customer guide](skills/pipeline-start/references/first-customer.md)
- **“Cut this talk into clips.”** Check whether you can plan, cut or caption locally. Review the proposed cut first. [Content kit](updates/1.59.0-the-content-kit.md)
- **“Review this post with its image.”** Changing the caption or file requires a fresh decision. The optional review page runs on this computer only. [Review instructions](updates/1.59.0-cockpit-review.md)

If a request misses, name the skill directly. Use `hire` for job setup, `pipeline-start` for customer work and `content-start` for creative work. [Preferences and upgrade steps](updates/1.59.0-personal-work.md)

## What you get on day one

Install, answer the wizard's questions, and by the end of the first sitting:

- **An OS built around your actual work.** The wizard interviews you - what you run, who waits on you, what is stuck - and writes your six operating files from the answers, filled, not blank. The deeper layers are named waits, not surprises: quarterly targets and business-context rows arrive marked for you to fill, and voice and brand are two separate interviews you run right after.
- **Your first team, named and chartered.** A daily assistant, a next-move caller, a capture filer, an account manager, and a reviewer that audits the other four. Each has a written job description, a list of exactly what it may touch, and a track record that starts empty and fills as you grade its runs. All five start gated: they propose, you decide.
- **Notes you can check.** After setup, the capture hook can save a rant when capture is on. For other kinds of notes, Claude can suggest what to keep and ask before filing it. A name or number can stay unconfirmed until you check it.
- **Your digital infrastructure, modelled.** Clients and leads, today and the week, decisions made and parked, your network, your tool stack, and the two profile slots your voice and brand interviews fill. One folder you can read, back up, move, or delete.
- **A gate between a draft and a send.** The OS writes the client update, the follow-up, the proposal, and its skills are written to draft and stop. For the five starter roles that line is also in each role's charter and its skill's declared tool list, kept identical and audited for drift - a written contract, not a polite request in a prompt.

  The limit today: nothing technical stops a send yet. Many skills, the email and proposal drafters among them, pre-approve shell commands while they run, so not even Manual mode asks before those. And Claude Code in the terminal now starts in auto mode, where a reviewer model blocks the risky actions instead of asking you. A hard send gate that waits for your yes is coming in 2.0. Until then, read a draft before you ask for it to go out.

If you stop using it, you lose nothing: it is a folder of files you can read without us. That is the whole risk of trying it.

## The one habit that makes it compound

Tell it what happened. Say what you did, what someone said, what is stuck - typed, dictated, or pasted in from your phone. With capture on, a raw dump is saved as you give it. For anything else the session suggests what to keep and files it on your yes, so the next session starts warmer than this one. Captures land raw, and one word ("dream") distils them into patterns, flags, and parked decisions. Once a week, close the loop: the retro offers the distil pass if captures are sitting raw, rolls the week, forces a keep-or-kill on every stall, and grades the team, so the roles that perform earn more room. Everything else in here compounds off those two habits.

## Who runs this

You run the business, run a P&L inside one, or run a role inside one. Owner, agency lead, consultancy head, head of department, the employee a whole workstream lands on. If work stops with you, this fits, and the wizard reads which one you are and shapes the OS to it:

- **The founder.** Choose one step toward a paying customer. You speak to buyers and make the sale. Until you know you may take orders, use the step to learn how buyers handle the problem today.
- **The employee a workstream lands on.** You tell the wizard who you answer to and what is yours to own. The next-move caller aims at the work you own, and the account manager drafts the status update to whoever is waiting on it.
- **The career-mover, the builder, the student.** Same brain, same capture, same cadence, led by what your situation needs. The next-move engine speaks founder and operator today, and a student with an idea gets a first test from one line; for the rest it says so honestly instead of pretending.

You are sharp but your day is chopped into thirty-minute pieces. You have tried productivity templates that promised the world and quietly stopped getting opened by week three. This is not a template. It is an operating layer: it listens, routes, keeps what you save, and pushes back when you are about to ship something half-baked.

## Try it offline

Most of the claims above are checkable on your machine without trusting us:

- **The brain answers with no model at all.** `python scripts/query.py`, with your words passed as literal input (the form `skills/query/SKILL.md` shows), searches your whole brain - index mode by default, `--mode timeline` and `--mode full` for depth - pure Python, no API, no vector database. This is what "your files outlive any model" means in practice.
- **The provisional-facts rule is a ledger, not a promise.** `python scripts/unconfirmed_facts.py list` shows the provisional names and claims waiting on your confirm or cut - a ledger that refuses money figures and contact details outright.
- **Undo works before git exists.** Say "what did you change" and every file the OS edited through its editing tools this session lists with a one-command restore. A file a shell command wrote is outside that net until version history is on - the one honest gap.
- **The team's boundaries are audited, not asserted.** After setup, `python scripts/employee_verdict.py charters` reads every role's charter against the tool list its skill declares, both directions, and names any drift.
- **The capability page is generated, not written.** `python scripts/skills_sync.py --capabilities` rebuilds [docs/what-this-can-do.md](docs/what-this-can-do.md) from the skills on disk - it cannot claim a skill that is not there.
- **The install can prove its engine is whole.** `python scripts/verify.py` checks that the OS's own scripts are all in your folder, byte for byte the shipped copy, and undamaged, and checks the hook wiring and the version file. It ends by naming what it did not check, skills, commands, rules and docs among them, so a pass never reads as more than it proved. The script list is derived from the files setup copies rather than maintained by hand, so it cannot quietly go stale, and the same proof runs against this repo before every release - the product cannot ship a version that fails its own checkup.

---

## How is this different from just using Claude or ChatGPT well?

The honest version of that question is sharper than it sounds. Someone who prompts well already gets good answers. So what does a folder of markdown add?

Four things, and none of them arrive from writing a better prompt.

**Your context is a folder you own.** Everything the OS knows about your work sits in plain markdown on your disk. Not in a chat history, not in a vendor's memory feature, not in an account you can be locked out of. When a better model ships next year you point it at the same folder and keep everything it knows - the operating files carry the knowledge; only tool conveniences (Claude Code's behavioural memory, the pre-git session undo net) stay with the tool. When you want to know what it knows, you open a file.

**Nothing becomes a fact because it was said once.** A name mentioned in passing, a number from a call, a claim in a transcript. The OS marks those provisional and asks you to confirm or cut them before it repeats them anywhere. An assistant that remembers everything you said will eventually say your own work back to you slightly wrong, at the worst possible moment, with total confidence. This is the part that stops that.

**You get five named roles, and you grade them.** Not one assistant that is good at everything and accountable for nothing. Each role has a written job description, a list of exactly what it may touch, and a record that starts empty and fills as you grade its runs. When one keeps getting something wrong you change its definition once, instead of correcting it every week.

**There is a gate between a draft and a send.** The OS writes the client update, the follow-up, the proposal, and its skills are written to deliver none of them. For the five starter roles that boundary is also in each role's charter and its skill's declared tool list, kept identical and audited for drift. A written, audited contract holds on the day you are tired and moving fast; a sentence buried in a prompt does not.

What it does not do yet is stop a send by itself. Many skills pre-approve shell commands, and in auto mode, the terminal's default, a reviewer model decides instead of asking you. The hard send gate is coming in 2.0.

A good chat session is a good hour. This is the part that compounds over a year, because what it learns gets written down in files you keep.

## Founders, teams, and the people inside them

This was built for one person running a business alone, and that is still who it fits best. It also works for an employee running part of a job: you are the operator of your part, the setup wizard asks who you answer to and what is yours to own, and every seat serves that scope. One product, one track, wider door.

It works with a team too, with one thing to be clear about: each person runs their own OS. Yours holds your context, theirs holds theirs, and what passes between them is shared work items.

What deliberately never passes between two of them, in either direction: pay and commercial terms, one person's private profile landing in someone else's system, and personal data about anybody. Convenience will make an argument for it about once a month. The answer stays no.

Several people inside one live session is not something this does today. The whole category is circling that problem and nothing here pretends to have solved it.

---

## What makes this different

- **You own the operating logic, not a vendor.** Every other tool in this category asks you to make how you work legible to their platform, so their system can act on it. What you get back is behaviour inside their product; what they keep is the record of how your business actually runs. This is files on your machine. You can read them, edit them in any text editor, copy them to a USB stick, fork them, and keep every one of them the day the vendor disappears or triples the price. That difference is not a feature they forgot to build. Copying it would cost them their revenue model.
- **It tells the truth about what it produces.** Capture side: a name or a number heard once is held as unconfirmed until you confirm or cut it, and the ledger refuses to hold contact details or amounts at all. Research side: every load-bearing number in an analysis, a proposal, or a market read carries a tier - measured, sourced, or estimated - and `claims_check.py` reads the finished document back for untagged numbers, quotes with no source, universal negatives nobody can verify, and arithmetic that does not reconcile. It warns, it never blocks, and it never edits your file.
- **Stall detection built in.** The system watches for rolling items and forces keep/kill/escalate decisions. Every retro.
- **Revenue loop enforcement.** Every outreach or content action must log same-session. Catches the gap between "I'll do X" and "I did X."
- **Role as router.** COO, BD, CMO, Chief of Staff are behavioural modes, not personas. The right mode activates based on what you are actually doing.
- **Plan A defines Plan B.** This product is a derivative of an actual founder's daily use. Features graduate from personal use into the product only after surviving contact with live P&L.
- **Talk to it, from anywhere.** Built around dictation. Claude Code's built-in dictation is the primary input, and any voice-to-text tool you already use works just as well. From your phone, Claude Code's Remote Control drives a session running on your own computer, so your files stay there while it is on. Claude Code on the web (claude.ai/code) is a separate cloud option: it works on a GitHub copy of your OS, never on a folder that lives only on your computer.
- **Decay-driven keep/kill.** Set `Decay after: 14d` on a flag and the SessionStart brief surfaces it for keep/kill review when it expires. The OS does not auto-kill, you decide.
- **Invisible version control.** Full history and undo, no git command ever typed. Say "save my work", "what changed", or "undo to before this morning" and the OS wraps git for you. Local by default; nothing pushes anywhere unless you ask. Undo is fail-safe: it saves your current work first and can never lose it. Git itself is optional at install: before you turn it on, session snapshots cover you - every file the OS edits through its editing tools is snapshotted before the write and restorable per file up to 2 MB, a rolling net across the last 12 sessions (`/changes` lists those changes and one command restores any that were snapshotted; files over 2 MB stay listed without a restore, and a file a shell command writes directly is outside the net entirely until version history is on). Full history begins the moment you say yes: the OS installs and wires git itself, your data included, and from that save onward every version is permanent - nothing for you to type.

---

## What you actually get

Four layers, the same four the Founder OS Playbook draws on a napkin. Each does one job. Remove any one and the whole thing breaks.

- **The Brain** - memory and judgment, all plain markdown you own. The six operating files (identity, priorities, clients, decisions, today, the week) hold the state of the business right now. The brain layer (log, flags, patterns, parked decisions, knowledge) holds what happened, what is stuck, and what is worth reusing. A wiki layer adds `[[cross-references]]` between files plus a source archive (`raw/`) for articles and transcripts.
- **The Skills** - the abilities the brain has: draft a follow-up, prep a meeting, write a proposal, run the weekly retro. They read and write across the Brain, so the output lands like you, not like a chat window.
- **The Hands** - the tools the skills reach for: calendar, inbox, notes, transcriber, voice capture. Wired through optional MCPs; nothing hard-fails when one is missing.
- **The Heartbeat** - the rhythm that keeps it current: a daily anchor at the start of the day, a weekly retro at the end of the week, and a SessionStart brief that surfaces stalls and stale cadence.

**Six role modes.** Four switch automatically based on what you are doing: COO (default), BD, CMO, Chief of Staff. Two more are there when you need them and you invoke explicitly: CSO for the portfolio view across everything you run, CTO for your tool stack and automations. To change lens yourself, just say "switch to CMO" (or any role).

**It runs when you open it, plus hooks.** Some tools in this space monitor your work all day and act on their own. This one does not, and that is a real difference rather than a gap in the copy. It runs when you start a session, when a hook fires (session open, before a write, before compaction, on stop), and when you ask. What you trade for that is a system with no daemon, no server, no account, and nothing running against your files while you are asleep.

A **SessionStart brief** runs on every Claude Code session open and surfaces stalls, stale cadence, and items past their decay date in one screen. Background plumbing the wizard sets up. You do not need to think about it. The brief and the Stop hook run when Claude Code is open in your OS folder. That is tested in the terminal tool, and per Anthropic's docs the IDE extensions and the desktop app's Code tab read the same settings, which we have not yet tested. Do not count on them in Cowork or claude.ai chat. Claude Code on the web runs a repo's hooks only on its cloud copy of a GitHub repo, never in your folder. Details under [Substrate details](#substrate-details) below if curious. Surface-by-surface compatibility table in [docs/tools-and-mcps.md](docs/tools-and-mcps.md).

**The legal layer (as-needed, not daily).** A safety layer for hires, fires, NDAs, VAT, license renewals, and walking into a lawyer's office prepared. UAE founders get a full reference set out of the box. Founders elsewhere scaffold their jurisdiction and load their own sources. The skill never invents law and surfaces overdue compliance deadlines from `context/compliance.md` on every session. Details under [Legal layer](#legal-layer) below.

**The capture-and-cite loop.** `/rant` qualifies a raw thought dump with one question, then routes it to a decision, draft, plan, log, or capture path. `/dream` distils captured rants into patterns, flags, parked decisions, and needs. Away from the laptop, the same loop still works: drop phone dictations or pasted notes into `capture/inbox/` (or just paste the pile), say "catch up", and the OS files everything into the brain through a self-teaching names glossary - known names correct silently, unknown ones stay marked rather than guessed. Channel guide in [docs/capture-anywhere.md](docs/capture-anywhere.md). Every new brain entry gets a stable `<channel>-YYYY-MM-DD-NNN` ID stamped at write time. The dream digest cites those IDs in one line each instead of restating content. `knowledge-capture` writes distilled takeaways from books, calls, and articles into `brain/knowledge/` with the same ID convention so proposal-writer and strategic-analysis can read them back. Optional: opt in to a tool-call observation log with `FOUNDER_OS_OBSERVATIONS=1` and `/dream` rolls each day's activity into an OBSERVED section.

**It learns how you want to be worked with, in a file you can edit.** The chat app you came from has memory, so "it remembers you" is not a reason to install anything. The difference here is where the memory lands. `core/working-preferences.md` is read **before** an answer is produced, the same way your voice profile is read before anything is written - not recalled afterwards, at a model's discretion, out of a store you cannot open.

It ships empty and fills from your own corrections. Say "too long" or "you asked me that already" or "just pick one", and the OS fixes it in that reply and then asks, in one line, whether to stop doing it for good. On your yes it becomes a row with the date and your exact words next to it. Nothing lands without that yes, and anything `/dream` finds in a rant waits in a Proposed table until you say so. The bar it is built to clear: **you should never have to give the same correction twice.** If you do, that is a bug, and the file is right there to check.

**The team keeps its own record.** The five starter roles in `roles/employees.yaml` each write one line about themselves when they run: what they read, what they produced, how it ended, what they could not do. So a review can say this job ran fourteen times and you watched three, instead of reading only the runs you happened to catch. A run line never claims the output was good - that is still your one-word verdict.

**The team grows through one door, sized honestly.** Say "this keeps eating my week" and the Chief of Staff walks a six-rung ladder - an answer, a written rule, a skill, a script, a chartered seat, a team - and proposes the smallest shape that removes the job, with one line on what the bigger option would have bought. Every hire arrives with a passport before your yes: what it may touch, what it never does, what it costs, what leaves the machine, how to fire it. Seats become real, addressable agents generated from the same registry row the audit reads, so you manage a team member by editing their contract, not by learning a second system - and nothing from outside the OS is ever installed without its source shown and your yes given. Their read-list grows too: tag a knowledge note with the seat it belongs to and that seat starts each run knowing about it - a pointer to the note, never its contents, and only ever on your yes. Decline once and the note is marked reviewed, so it never gets raised at you again.

---

## What it costs

Founder OS is free under the MIT licence. No ARCAS subscription or service is required.

- **Chat.** Use the [copyable first session](docs/first-month.md) with a compatible assistant. Keep the handoff yourself.
- **Folder access.** An assistant with suitable permissions can follow the guides and work with your files. Python 3.11 or newer runs the local helpers. Check each capability before using it. Full setup on alternative agents is untested.
- **Claude Code.** The guided installation below assumes a paid Claude plan for the setup wizard, slash commands and hooks. Check your provider's terms and costs before choosing a route.

**Which model?** Any current Claude model runs the OS - Opus for judgment-heavy work, Sonnet for everyday speed, Haiku for quick mechanical tasks. It is not pinned to a model, so newer is always fine. To match the model to the task, see [docs/model-routing.md](docs/model-routing.md).

---

## Before you install

For the full Claude Code wizard, you need three things.

- **Claude Code** - included with a paid Claude plan, not free. The no-terminal way is the Claude desktop app from [claude.com/download](https://claude.com/download): open its **Code** tab, click the folder control under the prompt box, and pick your Founder OS folder. That route follows Anthropic's docs, and we have not yet watched a fresh install run it. Prefer a terminal? Install the command-line tool from [Anthropic's quickstart](https://code.claude.com/docs/en/quickstart).
- **A paid Claude plan** - Pro, Max, Team or Enterprise. Claude Code does not run on the free plan.
- **Python 3.11+** - for the runtime scripts. The Windows installer and the start file offer to get it when it is missing, and setup checks it again, so there is nothing to type. If you want to check yourself in a terminal: `python --version`, then `python3 --version`, then `py -3 --version` - the first one that answers is the one your machine uses. (Bare `python3` is unreliable on Windows.) After Python goes in, close Claude Code completely and open the folder again, because an app that was already open cannot see it.

That is it. No git. No database. No server. No Notion account required. You also need to be 18 or over, because Claude's terms say so, and setup asks before anything else.

**No paid plan yet, or only a phone?** Start from one line in an AI chat app, or on paper: [docs/one-line-idea.md](docs/one-line-idea.md). It gives you the method and a progress card without the automation, and the card carries over if you install later. Only an earlier draft has been tried, with Claude. This version, ChatGPT and Gemini have not been tested yet.

Git is deliberately not on the list. The OS runs without it: every session's file changes are snapshotted with a one-command restore - a rolling net that keeps the last 12 sessions, not a permanent timeline. Full version history begins when you say "own my history" - the OS installs git and wires it up itself, and from then on every save is a permanent point in time. You say yes once and never type a git command.

---

## How to use it - talk to Claude

Say what you need in plain words. "Draft a follow-up email to the cafe owner I met last week" and "prep me for my call tomorrow" each reach their own skill without you naming it. Read a draft before you send it. A few everyday requests work that way. For anything else, name the skill, as in "use the proposal-writer skill". Slash commands are speed shortcuts for power users, not the primary surface. If you forget what's available, say "show me what you can do" (or run `/founder-os:menu`) and the OS returns 5 to 7 capabilities scored against your current state.

### Your first session, in nine sentences

Setup ends by telling you who you have. This is what to type next. Type or paste one of these requests. For number 9, start with the writing style interview.

1. `What's on for today?`
2. `Log this: <whatever just happened>`
3. `What should I do next?`
4. `What's on my plate?`
5. `I just got off a call with <name>, here's what happened: ...`
6. `Help me decide between <A> and <B>`
7. `What would an investor ask me about this business?`
8. `Save my work`
9. `Draft a follow-up to <name> about <thing>`

If only one of these lands this week, make it number 2. Everything the OS does later is built on having something written down, and the first time it answers a question using a thing you told it three weeks ago is the moment the whole system stops feeling like a folder.

A fuller list, generated from the skills actually installed on your machine, is in [docs/what-this-can-do.md](docs/what-this-can-do.md). Scenario walkthroughs are in [docs/a-day-in-the-os.md](docs/a-day-in-the-os.md).

---

## Install

**Stuck at any step?** [docs/troubleshooting.md](docs/troubleshooting.md) lists what you might see (Python not found, a blocked Start file, an unknown command, a setup that stopped halfway) and what to do.

Four install paths, plus Cowork as a companion once one of them is in place. The one that needs no Git and no terminal comes first. Full step-by-step for each in [docs/install.md](docs/install.md).

**Not comfortable in a terminal?** Start with the installer below - download, double-click, click through - or the plugin install after it. Neither needs a terminal.

### Download the installer (no Git or terminal)

1. Download the file for your computer: **[Windows installer](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS-Setup.exe)** or **[Mac package](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.pkg)**. On Linux, take the **[ZIP](https://github.com/ARCASSystems/FounderOS/releases/latest/download/FounderOS.zip)** and follow [Path 0 in docs/install.md](docs/install.md#path-0---download-no-git-or-terminal-required).
2. Double-click it. Both files are new and not signed yet, so your computer warns you first:
   - **Windows:** your browser may say the file is not commonly downloaded. Choose **Keep**. Then Windows shows "Windows protected your PC": click **More info**, then **Run anyway**. If Windows says Smart App Control blocked it, there is no Run anyway button: take the ZIP instead and open the folder from the Claude desktop app, as [docs/install.md](docs/install.md) shows.
   - **Mac:** macOS says it cannot check the package. Open System Settings, then **Privacy & Security**, scroll down, click **Open Anyway**, and confirm with **Open**.
   - These are Microsoft's and Apple's documented steps. We have not seen these warnings on these two files ourselves, and nobody has run the Mac package on a real Mac yet.
3. Choose the missing tools you need. Windows shows the extra download before you install. Video is optional. [Check download sizes and choose update notices](docs/updates.md). It puts a folder called **Founder OS** in your home folder (on Windows, that is in `C:\Users`, inside your own user folder), and it never writes into a folder that already has files in it. On Windows, leave the last box ticked and click **Finish**: Founder OS opens, and a shortcut is on your Desktop. On a Mac, open Finder, click **Go**, then **Home** (or press Shift-Command-H), open **Founder OS** and double-click **Start Founder OS**.
4. A small window asks your name and which AI tool you use, then the launcher looks for your chosen assistant. Claude Code runs the guided wizard. Other assistants can follow the guide manually. If you only have the Claude desktop app, the Start file says so and shows the other way in: the **Code** tab, the folder control under the prompt box, pick the Founder OS folder, and say **"set up Founder OS"** (per Anthropic's docs, not yet tested by us).

That is the whole install. No git, no curl, no terminal command, no account beyond the Claude plan you already have.

**To update, open your Founder OS folder and say "update Founder OS".** The OS downloads the newest version itself, refreshes its own engine files, and never touches your data. Running a newer installer does not update you. It stops when your home folder already has a Founder OS folder, so nothing of yours is overwritten. If your Founder OS is anywhere else, the installer makes a second, empty one in your home folder, and your work stays in the old folder. Never extract a new ZIP over your folder either: that replaces your personal CLAUDE.md, rules and settings. If you already extracted a new ZIP into a new folder, setup starts fresh there and your data stays in the old folder: open the old folder and update it instead.

**Already have notes?** If you keep an Obsidian vault or a folder of markdown, setup can move the OS in next to your notes instead of starting a separate folder - your existing files are never touched. Say "set up Founder OS inside my vault". Details in [docs/adopt-existing-notes.md](docs/adopt-existing-notes.md).

**When to choose:** You want the fastest path from zero to owning the system, with nothing new installed on your machine. The folder is yours from the first second - plain markdown you can read, back up, or delete.

**The download is the door, git is the steady state.** Version history is off at first; the OS still snapshots every change each session. When you are settled in, say **"own my history"** once - the OS installs git itself and wires everything, nothing for you to type. From then on updates flow through git instead of ZIP re-downloads, history and undo go all the way back, and git keeps itself maintained. One yes, and the update problem is solved permanently.

### Plugin marketplace (no terminal, cleanest Claude Code experience)

```
/plugin marketplace add ARCASSystems/FounderOS
/plugin install founder-os@founder-os-marketplace
```

Then say "set up Founder OS" (or run `/founder-os:setup`). If setup is not recognised, run `/reload-plugins` first.

**When to choose:** You want the gentlest path. Two commands typed inside Claude Code, no terminal install step. Updates are manual by default, because Claude Code leaves auto-update off for third-party marketplaces like this one: update from `/plugin` (Installed tab, Update now), or turn auto-update on once (`/plugin`, Marketplaces tab, Enable auto-update). Needs Claude Code with a paid Claude plan. The plugin is the engine and stays out of your way under `~/.claude/plugins/`; setup builds your OS in a folder you own (default `~/founder-os/`). Engine and data are separate - your files are yours even if you remove the plugin.

### One-line curl (fastest if you live in a terminal)

```bash
curl -fsSL https://raw.githubusercontent.com/ARCASSystems/FounderOS/main/install.sh | bash
```

Clones FounderOS to `~/founder-os` (hook scripts and `settings.json` come along in the clone) and sets up in place, so your data, hooks, and commands live in one folder you own. Then prints the natural-language next step. Requires git, Python 3.11+, and bash (on Windows, install git-bash first). To update later, open the folder in Claude Code and say "update Founder OS".

**When to choose:** You are comfortable in a terminal on macOS or Linux (or git-bash on Windows) and want one command.

### Manual git clone (most reliable)

```bash
git clone --depth 1 https://github.com/ARCASSystems/FounderOS.git ~/founder-os
```

Open Claude Code in the cloned folder, then say "set up Founder OS" (or run `/setup`). Requires git and Python 3.11+. Commands use bare names on this path - no `/founder-os:` prefix.

**When to choose:** The plugin install fails, or you want full control of the local copy. Updates work the same as every path ("update Founder OS"); `git pull` also works if you prefer raw git.

### Claude Cowork (partial)

Cowork is merging into the main Claude app (Pro and Max first), and from 6 October 2026 new Cowork tasks on Pro and Max plans run in Anthropic's cloud. A cloud task reaches a folder on your computer only while the Claude desktop app is open. Anthropic's help pages disagree on scheduled tasks: one says they cannot be tied to a folder on your computer, another says a task that uses local files needs the desktop app open. So use Cowork for drafting against your OS folder with the desktop app open, and come back to Claude Code for the session brief, saves, cadence refresh, and anything on a timer. Founder OS hooks and commands are not yet tested in Cowork, so say what you want in words there.

**When to choose:** You use Cowork for day-to-day drafting and want the OS context available there alongside your Claude Code install.

---

## Setup ladder

1. **Install** - pick an [install path](#install) above. If your install uses git (curl or clone paths, or after "own my history"), setup wires the privacy guard for you; `./scripts/install-git-hooks.sh` re-wires it by hand if you ever need to. Out of the box it already blocks committed secrets (API keys, tokens, bot tokens, PEM private keys, passwords inside a link) and AI-attribution trailers - no config needed. To also block private names, open `scripts/private-name-patterns.txt` and add the names that must never enter your files (`\bClientName\b` - a client under NDA, a person you keep off the record); the name check stays off until that file has a pattern, while the secret and AI-attribution checks run regardless. Do not add your own name: once you own your history, your identity file is tracked by design, and your own name as a pattern would block every save that touches it. The file is gitignored, so the names in it never enter your history or any push. On a ZIP install this step waits until you turn on version history - there is nothing to wire before then.
2. **Say "set up Founder OS"** (or run `/setup`, or `/founder-os:setup` on a plugin install). Start with one next move in chat. You can choose what to save. Later, the first brief may show an overdue example flag dated 2024. It came with the folder.
3. **Say "set up my voice profile"** (or run `/founder-os:voice-interview`) to set your writing style.
4. **Say "set up my brand profile"** (or run `/founder-os:brand-interview`) - so every deliverable looks like you. Three interviews exist and do different jobs: voice-interview = how YOU write, brand-interview = how your documents LOOK, brand-voice-interview = how a BRAND you run writes (only if you run one)

After that, say "check my OS readiness" to audit the OS any time, "what's on for today?" for a one-screen view of today, and "what should I do next?" for one recommended action. (On a plugin install the commands are `/founder-os:status`, `/founder-os:today` and `/founder-os:next`. On a ZIP, clone or curl install they are `/today` and `/next`, and the readiness check is best asked for in words, because Claude Code's own `/status` screen takes that name.) Full first-day path in [docs/first-day.md](docs/first-day.md). Full per-command reference in [docs/commands.md](docs/commands.md). Full per-skill reference (outcome, reads, writes, voice rules, prereqs, follow-ups) in [docs/skills.md](docs/skills.md).

For the short answer to "what can this actually do", [docs/what-this-can-do.md](docs/what-this-can-do.md) lists every capability in plain language. It is generated from the skills on disk rather than maintained by hand, and on installs with version history the privacy guard refuses a skill change that leaves it stale, so it is never a wish list. Rebuild it any time with `python scripts/skills_sync.py --capabilities`.

> **ZIP, git-clone and curl installs (Paths 0, B and E in docs/install.md):** drop the `/founder-os:` prefix. Commands are bare names: `/setup`, `/voice-interview`, `/brand-interview`, `/today`, etc. The plugin namespace only activates on Path A. See [docs/install.md](docs/install.md) for the exact commands per path.

---

## What ships in this repo

### Skills (99)

Grouped by when you reach for them, not by category. Each row in [`docs/skills.md`](docs/skills.md) names the outcome, reads, writes, voice rules, prereqs, and follow-ups.

The skills are organised into **role packs**, each a function a solo founder covers alone and each opened by one front-door skill that routes you to the rest: LinkedIn (`linkedin-start`), Pipeline (`pipeline-start`), Content (`content-start`), Delivery (`delivery-start`), Money (`unit-economics`), and Decisions (`decisions-start`). You arrive for one job and the pack invites you into the others, never forces you. A pack is a naming convention plus a manifest (`skills/<pack>-pack.md`), not a folder.

One to call out is the **LinkedIn pack**: say "help me with my LinkedIn", pick an outcome (leads, a better job, a louder brand, or a healthier network), and the OS aims your own data export at it - a ranked outreach worklist, a deep network audit, dormant-contact revival, and an algorithm-aware content direction. The scoring runs on your machine, on a free LinkedIn account, within LinkedIn's terms - no scraper, no automated actions, message content never read.

### Slash commands (47)

Every command has a natural-language equivalent - slash commands are speed shortcuts for power users, not the primary surface. Full reference with outcomes, args, and follow-ups in [`docs/commands.md`](docs/commands.md).

### Templates

The setup wizard writes from `templates/`. After setup, you edit the generated files, not the templates.

### Notion package

Scaffold artifacts for users who do not run Claude Code. This path is not live until the public duplicate template ships:
- Notion duplication template (not yet shipped; community forks welcome)
- System prompt for a Claude Project
- Quickstart page

---

## Legal layer

Not a daily skill. A safety layer for the moments you do need it: a hire or a fire, a VAT or corporate tax filing, an NDA you've been asked to sign, a license renewal coming up, a meeting with a lawyer or accountant where you want to walk in informed instead of guessing.

The skill is jurisdiction-aware. It reads a `jurisdiction:` field from `core/identity.md` and loads only that jurisdiction's reference folder. UAE founders get a complete reference set out of the box - 9 domain files (company formation, employment, tax/VAT, visas, contracts, IP, data protection, dispute resolution, industry permits) plus 32 tracked primary government sources (mohre.gov.ae, tax.gov.ae, icp.gov.ae, det.gov.ae, difc.ae, adgm.com, etc.) plus document templates for NDAs, employment offers, privacy policies. Last full review 2026-05-14, with the lines this release corrected rechecked at source on 8 and 9 Oct 2026.

Founders outside the UAE run `/founder-os:legal-setup` to:
1. Name their jurisdiction (e.g., `US-Delaware-LLC`, `UK-Ltd`, `IN-Karnataka-Pvt-Ltd`)
2. Get a scaffold folder created from the `_template/` shape
3. Capture their fiscal year end, business structure, and active filings/renewals into `context/compliance.md`

Then load three priority sources via `/founder-os:legal-add-source <url-or-pdf>`:
- Your country's tax authority (IRS, HMRC, IRAS, ATO, etc.)
- Your country's business / companies law
- Your country's labour / employment law

Until at least those three load, the skill **refuses to answer** legal questions for your jurisdiction. It will not invent law. The UAE references give it the *shape* of how a complete reference set looks; your sources give it the *content* for your country.

**What you actually get when the skill is loaded:**

- Plain-language answers grounded in your loaded sources, with citation
- Escalation level on every response: confident / confirm with a lawyer / lawyer required
- Source freshness check: the skill flags the answer if a source hasn't been verified in 6+ months
- A list of right-question prompts before any meeting with a legal consultant - so you go in with the actual questions instead of the lawyer asking what you're asking about

**SessionStart surfaces deadlines automatically.** Anything in `context/compliance.md` overdue or due within 30 days appears at the top of every session. License renewal due in 14 days. VAT return due in 21 days. Visa expiring in 28 days. You don't need to remember.

**Maintenance.** Run `/founder-os:legal-update` quarterly. The command walks each loaded source, web-fetches the canonical URL, captures any material change (a new ministerial decision, an updated threshold, a fee schedule revision), and updates `last_checked_on:`. Anything older than 6 months gets surfaced first.

The skill is opt-in - the rest of Founder OS works without it. You activate it by running `/founder-os:legal-setup` when you want it.

---

## Tools and MCPs

Founder OS does not assume your stack. Most of the 99 skills work end-to-end with zero MCPs. A few (`email-drafter`, `meeting-prep`, `knowledge-capture`) produce better output with the relevant integration connected. Without a calendar MCP, `/today` shows `no scheduled event next 24h`. Without an email MCP, you paste the thread by hand. Without a Notion MCP, captures stay in `brain/log.md` as markdown. Nothing hard-fails on a missing MCP. To connect one, say "connect my calendar" (or the tool you use). How to connect, what each connector can read, and how to turn one off are in [docs/tools-and-mcps.md](docs/tools-and-mcps.md).

---

## Who this is NOT for

You want a dashboard for every task. Most work happens in Claude Code. The optional local review page covers drafts and media.

You need shared state across a team. Founder OS is single-user. The Company OS layer (not in scope; community forks may extend) is what handles team coordination.

You want push notifications, automated triggers, or anything that fires while you sleep. Founder OS is the thinking layer. n8n, Make, Zapier, or your own scripts handle offline triggers.

You want a tool you install and forget. Founder OS earns its keep the other way round: you drop a thought in when it happens, glance at the brief when you open Claude Code, and in return it stops you re-remembering the same open loops and re-deciding the same calls. The floor is low, capture takes seconds, but it is not zero. If you will not talk to it at all, it sits unused like every other system, and that part is honest.

---

## What it is not

Not a workflow engine. Not a webhook server. Not a cloud tool that stores your data on someone else's servers.

Your Notion. Your Claude. Your files on your disk if you want them there. If you want to delete it, run `/founder-os:uninstall` (`/uninstall` on a ZIP or clone install), or delete the folder. Setup also wrote two things outside the folder, and deleting the folder leaves them: a Founder OS block in `~/.claude/CLAUDE.md` (between the `FOUNDER OS START` and `FOUNDER OS END` marker lines, loaded in every Claude Code project), and Claude Code's memory folder for this project, `~/.claude/projects/<slug>/memory/`. Delete the block and that folder by hand if you want them gone. Nothing to unsubscribe from.

## Why local-first is the security story

2026's defining AI-agent security incident (135,000+ exposed instances, plaintext key files, a poisoned skills marketplace) needed three doors: a server listening on a port, a stored API key, a third-party skill registry. Founder OS has none of the three in its default text mode - nothing listens (the optional voice add-on and review queue listen on your own machine only), your subscription sign-in replaces key files, and every skill ships in this repo as markdown you can read before it runs. Your brain stays on your disk. Deleting the OS is deleting a folder, plus the two small things setup wrote outside it (see [What it is not](#what-it-is-not)). The full record with sources, plus the honest limits: [docs/why-local-first.md](docs/why-local-first.md). And the whole picture on one page - every surface that can send anything off your machine, where secrets live, the guard chain already running, and the five questions to ask before any yes - is [rules/security-baseline.md](rules/security-baseline.md).

If you need crons, webhooks, offline triggers, or anything that fires while you sleep, that is a different tool (n8n, Make, whatever you use). Founder OS holds the thinking layer. You stay in charge of the rest.

---

## Substrate details

Background plumbing the wizard sets up. You do not need to read this to use the system. The wizard handles all of it. Here for the curious.

- **Decay-aware brain layer.** Set `Decay after: 14d` on a flag and the SessionStart brief surfaces it for keep/kill review when it expires.
- **Stable entry IDs.** Every new brain entry (log, pattern, flag, parked, need, know) is stamped with a `<channel>-YYYY-MM-DD-NNN` ID at write time. Skills cite IDs in summaries instead of restating content.
- **Token-aware progressive query.** `scripts/query.py` and `/founder-os:query` operate in three modes: `index` for top hits, `timeline` for entries within a 7-day window of an anchor file or ID, `full` for the body of specific IDs. Pure markdown plus stdlib, no vector DB.
- **Opt-in observation log.** Set `FOUNDER_OS_OBSERVATIONS=1` to enable a `PostToolUse` hook that appends one line per tool call to `brain/observations/<date>.jsonl`. `/dream` rolls each day's activity into an OBSERVED section. Off by default.
- **`system/quarantine.md`** is a catch-net so failing hooks and cron jobs stop being silent.
- **Approval gate matrix** at `rules/approval-gates.md` tells the OS what to auto-run, what to ask about, and what to refuse outright.
- **`brain/relations.yaml`** is a hand-curated graph of edges between files, plus auto-extracted `[[wikilinks]]` refreshed by `/founder-os:wiki-build`.
- **Auto-memory layer.** Claude Code reads `~/.claude/projects/<slug>/memory/MEMORY.md` automatically at session start. The wizard seeds it so behavioral guards persist across sessions.

Full convention spec in `rules/entry-conventions.md` (generated by setup).

---

## Claude in chat, Cowork and on the web

The Notion Starter Kit was scoped but is not yet shipped; community forks welcome. The system prompt at [`notion-package/system-prompts/founder-os-project-prompt.md`](notion-package/system-prompts/founder-os-project-prompt.md) is available for preview and testing only. Use the Claude Code path for the full setup experience.

Founder OS hooks run in Claude Code opened in your OS folder. That is tested in the terminal tool. Anthropic's docs say the IDE extensions and the desktop app's Code tab read the same settings, which we have not yet tested. Claude Code on the web (claude.ai/code) runs in Anthropic's cloud on a GitHub copy of a repo, never on a folder that lives only on your computer. claude.ai chat loads a plugin's skills but never runs hooks. Cowork reaches a folder on your computer only while the Claude desktop app is open. Full surface-by-surface matrix in [docs/tools-and-mcps.md](docs/tools-and-mcps.md).

Safe fallback prompt for Cloud Claude:

```text
Use this repo as the Founder OS system layer. Read README.md and CLAUDE.md first.
If the founder context files are missing, stop and tell me to open the folder in
Claude Code and say "set up Founder OS". Do not invent identity, clients, priorities,
decisions, revenue, or commitments.
```

---

## Start here

Already installed? Say "what's on for today?" (`/today`) or "verify the OS" (`/founder-os:verify`). Need to install? See [Install](#install) above. Business inquiry, install help, speaking: `solutions@arcassystems.com`.

Have an idea but no business yet? That counts. Say **"I have an idea"** and describe it the way you would to a friend - the OS answers with the real next step (usually: which five people to talk to this week), not a business plan or a course.

---

## Status

Version 1.60.0. Release candidate. 99 skills, 47 commands, 1547 tests in the maintainer suite. A clean copy includes 207 tests under `.github/tests/`. Download links follow the latest published release. Every push to main runs four CI gates (doc and install parity, the privacy guardian for secrets, AI attribution and the house writing rules, the LinkedIn pack acceptance suite, which also runs the start-file tests on Linux, a Mac and Windows, and the installer check, which builds the Windows installer and the Mac package and installs each on GitHub's own Windows and Mac machines). The maintainer's private-name check runs in the local commit hook, and a weekly integrity audit runs on top. The maintainer's full test suite runs upstream before anything lands here. It is not shipped in this repo, so the badge row above is the claim you can verify.

**Local tools.** The chat interview works with a compatible assistant. The Claude Code wizard uses a paid Claude plan. The local helpers use Python. Two optional tools have extra packages. `scripts/scrape.py` (the fetch helper behind web research) asks for `httpx selectolax tenacity` and falls back to the built-in fetcher, and `scripts/pitch_deck.py` asks for `python-pptx` to render a deck to `.pptx`, where the markdown spec it renders from is the deliverable either way. The optional local voice tier asks for `faster-whisper` and Piper, and is off until you turn it on. Video clips ask for ffmpeg, and for `faster-whisper` when you want captions. Founder OS offers to get both, along with Python, from the one list in `scripts/tools.json`, and gets nothing without a yes. Every other shipped script is standard library only.

<details>
<summary>Release history (click to open). Each entry states what was true at that version, not what is true now.</summary>

v1.48.0 is the arrival release, and the thought process behind it is one sentence: we watched how people actually arrive, and the OS assumed someone they are not. It assumed a founder with a business, a terminal, and no history. Real arrivals are a student with an idea and a phone, an operator who wants a team of assistants for her own creative process, a founder with years of notes in Obsidian, someone coming back after five weeks away. Each got a door. Download-extract-double-click: `Start Founder OS` files for Windows and Mac open Claude Code in the folder and start the wizard talking - the standing front door, honest in-file about what they cannot do. "I have an idea" now reaches the propose engine, which answers with the five real people to talk to this week, never a business plan or a course. "Turn my process into assistants" builds a team the way a real operator specced it: one job per assistant, the human keeps the taste decisions, effectiveness before efficiency, seats earned then registered. Setup adopts an existing vault without touching a single file, and says honestly what old notes can and cannot do. `AGENTS.md` now tells any connected agent - an SEO engine, an outreach drafter - how to join the team under a charter instead of freelancing in your files. The brief welcomes a returner back with counts and one offer instead of a wall of flags. And people research in meeting prep carries sources inline or says "unverified - confirm on the call", with a same-name check before anything is attributed to the human across the table.

v1.47.0 is the fourth-pass patch: an independent end-to-end review ran over the pushed v1.45.0 and the confirmed findings shipped as this patch. The blockers first. The standalone uninstaller kept a preserve-list that had fallen behind the layer model and could delete an operator's registry, quarantine record, rules, and brand config - both uninstallers now delete only named system paths, so an unknown folder survives by construction, and purge finally removes everything it claims to. The natively discoverable skills never reached `.claude/skills/` on a fresh extract - setup now runs the apply step and proves it clean. And every sentence that called a role's tool list "enforced" now says what Claude Code documents: the list is pre-approval, the boundary is a written contract audited in both directions, and anything outside a grant routes through your own permission prompts. Around those: the charter audit reads every frontmatter shape and catches interpreter-wide wildcards, impossible calendar dates fail the entry guard, future-dated verdicts stop triggering reviews, a ZIP install on a machine that happens to have git now asks before turning history on, the wizard's timestamps no longer require a Unix shell, a completed review with nothing to change still clears its due flag, and this README's offer and offline proofs were corrected to what the commands and the wizard actually do.

v1.45.0 is the wider-door release, and it opens two doors, then holds the boundary behind both. A third-pass architecture review before the push closed the charter seam: every role's declared tool list now matches its written charter, the charter audit names any drift between the two, uninstall can no longer delete what update protects, and the review loop that turns gated roles into a track record now has real daily and weekly triggers. The first is for the person who will never run git: the OS already ran without it, but the words had not caught up - a rules file installed a push cadence onto machines with no git, the tour said "your repo is your memory", and one doc claimed updates need `git pull`. All of it now speaks plainly: your files are the memory and they persist the moment they are written, saves and versions replace commit language everywhere a user reads, updates work over plain download on every path, and the install doc names in one place which folders are yours, which are the OS's, and which an update proposes changes to instead of writing. The second door is for the employee a workstream lands on. The wizard already asked whether you own the business or run a role inside one, and the answer finally leads somewhere: operators get a Role Snapshot - the part of the job you run, who you answer to, what is yours to own, what is not yours to decide, and the blocker - the propose engine gained an operator path aimed at the work you own, the account manager drafts the status update to whoever you answer to, and every line of copy that read false to a non-founder was fixed in place. One product, one track, wider door.

v1.44.0 is the usability release. A group stress-tested the product and named the risk in one line: the backend is not the problem, someone who did not build it being unable to drive it is. So setup now ends by introducing five named roles and what each will give you tomorrow morning, rather than by showing you a folder. Every role is backed by a skill on your disk and every one starts gated, because a chart claiming a track record it does not have is the thing worth avoiding. Around that: an autonomy ramp with real dates you can read and overrule, a written answer to how this differs from using Claude well, a generated page listing what the install can actually do, two commit guards for the failures that stay invisible until they are expensive, and seven scripts that had been in the repo since earlier releases without ever reaching an install.

v1.43.0 is the harness release. The headline: an update no longer costs you your own edits. The update command walks each release's packs with you, works out what the release actually changed versus what you edited, and proposes that difference on top of your version - one file, one diff, one yes, never a batch. On a genuine conflict it puts your file back and applies nothing until you choose, because a refused update is a working install and a silently merged one might not be. A new `os-config.yaml` records which parts of the OS you actually run, so updates skip what you never adopted, and holds your document font and author name so the ship gate reads them instead of guessing. Around that: four doctrine files on how the OS stays maintainable as it grows (the standing rule stated plainly - it proposes, you decide), a morning loop of at most four questions whose answers land in the files that own them and close the thing that raised them, a founder review that scores you rather than your work from your own files, and four new scripts - all standard library, nothing to pip install, no key.

v1.42.1 is the clean-machine patch: what a full end-to-end install test on a pristine machine surfaced, fixed. The blocker first: setup used to offer the founder's own name as a privacy-guard pattern, then track their identity file - so the guard it had just installed blocked setup's own commit and every later save that touched their name. The guard now protects names that should never enter your files (a client under NDA), never your own, and a mangled pattern warns out loud instead of silently matching nothing. Hooks got sturdier before setup ever runs: each hook command now tries all three Python spellings, so the session brief fires on a fresh extract on macOS boxes with only python3 and Windows boxes with only the py launcher. The save-before-you-forget instruction now reaches the model through Claude Code's supported hook channel instead of a print nothing reads. And a set of smaller honesty fixes: the in-place install no longer overwrites the private-tag exclusion rules, git authorship is confirmed rather than assumed on shared machines, session tools never read a parallel session's change log, Facebook counts as a main channel, accounting software gets a real field in the stack instead of a note nothing reads, and the voice gate points at the interview that actually fills it.

v1.42.0 is the install-and-honesty patch. The headline sits under the hood: every hook now runs through one cross-platform Python dispatcher instead of a bash script paired with a PowerShell script. A Windows box with no bash, or a Linux box with no PowerShell, used to print an interpreter-not-found error on every session event - now there is no shell to be missing, and the session-close handlers run in a fixed order, so the change manifest and the revenue check always read the tree before the auto-save commits it. The install path caught up with the ZIP the README already leads with: a ZIP extract is now detected as its own install and set up in place, git identity is set before the first commit instead of after, and the Python check runs before the interview instead of twenty minutes into it. Updates stopped overwriting what you wrote: your CLAUDE.md, rules, and settings are proposed as a migration you can read and accept, not replaced wholesale, and rollback now restores the real pre-update state instead of leaving a partial mix. And a pass over the copy made the claims match the code: the revenue-loop check actually fires now (it reads the session-change record instead of a git status that was always empty on a fresh install), the undo manifest only offers a restore for files it can truly put back, the PreCompact line says what the hook really does, and the README no longer says nothing leaves your machine without the plain version - files stay on your disk, what you read into a session goes to Anthropic under your plan terms, and ARCAS receives nothing, runs no server, keeps no telemetry. The health check got stricter with it: verify now fails a data folder whose engine is missing, syntax-checks every shipped script including the new dispatcher, and checks all six hook events instead of one. Same floor as always: one Claude plan, no key, nothing to pip install - with one named exception: the optional scrape helper asks for three packages and falls back to the built-in fetcher when they are absent; every other shipped script is standard library only.

v1.41 is the proof patch on the Second Brain release. Setup now ends by running its own health check automatically and reading the result back to you, so you never leave on trust that the wiring landed - a partial install shows up in the last minute of setup instead of days later mid-task. And session one now closes with your first real proposal run in the flow: the OS reads the snapshot it just wrote and names your single next move toward a paying customer, with the plain statement of how it compounds - every session feeds the brain, so the moves sharpen because they are read from your real state, not guessed. (v1.41.1 removed a rendered HTML card that shipped hours earlier in v1.41.0: an artifact you have to open somewhere else adds friction instead of removing it, and the in-flow proposal plus the growing brain files are the real proof. It also names git as the recommended steady state: the ZIP gets you in, and one yes later the OS installs git for you - after which updates and history maintain themselves.) Same floor: one Claude plan, no key, your files stay on your disk - reading them into a session sends them to Anthropic under your plan terms, and ARCAS receives nothing, runs no server, keeps no telemetry.

v1.40.1 is the Second Brain release's second wave: memory and money. A PreCompact hook fires before the context is compacted: it asks the summary to keep every unwritten session fact and tells the assistant to write those facts into the brain files right after, so nothing load-bearing dies in a summary. The hook hands that instruction to the session through Claude Code's hook context channel; it does not write the files itself. Boot got cheaper on grown installs - the OS orients from a compact snapshot and opens the full files only when the task needs them. A housekeeping sweep keeps a months-old brain honest: one screen of accumulated debt with a fix command per line, and a supervised fix mode for the reversible half. And the OS now knows how your business makes money - a business-model axis captured at setup drives which numbers lead in every money conversation, with a plainly stated honesty rule for regulated and deep-tech operators: accounting math yes, invented domain assumptions never.

v1.40.0 is the Second Brain release. It attacks the distance between you and owning the system. Install is now three steps and nothing typed: download the ZIP, extract, say "set up Founder OS" - git is gone from the prerequisites, and when you want full version history the OS installs and wires git itself on one consent-gated yes ("own my history"). Until then a pre-git undo floor covers you: every file the OS edits through its editing tools is snapshotted before the write, and "what did you change" returns the per-session manifest with a one-command restore for each snapshotted file (files over 2 MB are listed without a restore; a file a shell command writes directly is outside the net). Capture now works away from the laptop: drop phone dictations, voice-note exports, or pasted saved-messages piles anywhere they can land as text, say "catch up", and the OS files them into the brain through a self-teaching names glossary that corrects known mis-hearings and never guesses unknown ones. The local-first security story is now written down with the 2026 record as the counterfactual (docs/why-local-first.md), and CI gained a hooks-parity gate so every hook provably ships for both bash and PowerShell.

v1.38.0 is the Ease release. It finishes the front door and the heartbeat: the skills are grouped into role packs, each opened by one front-door wedge so you arrive for one job and are invited into the rest; the OS owns git for you (say "save my work", "what changed", "undo to before this morning"); it connects a tool when you ask ("connect Telegram", "connect my calendar"); and it runs daily, weekly, and monthly routines, with a flagship that returns the three changes to make in your business now. It also completes the optional voice scaffold: on top of "add voice", you can now "add a mouth" (have answers read aloud, free and local by default), "add hands" (let it open things and save notes, with a confirm gate that stops every irreversible action for an explicit yes), and "tune" (it reads your local voice usage and proposes the next instant handler, never changing anything on its own). Voice stays optional - the OS is complete as text.

v1.37.0 does two things. It installs the OS into one folder you own (default `~/founder-os`) instead of a hidden cache dir, names the engine and your data as the separate things they are, and detects an existing install so you never end up with two copies. And it makes the role system real: it adds two role modes you can reach when you need them, CSO for the portfolio view across everything you run and CTO for your tool stack and automations, makes the BD trigger honest (you invoke it, it does not silently flip on a count nothing reads), and tells you the plain phrase to switch lens yourself ("switch to CMO").

v1.36.1 is a patch: it clears a red CI gate, stops the CMO role shipping an unfilled token, captures your timezone at setup, steers non-technical founders to the no-terminal install, and corrects the provider claim to match what actually runs (Claude Code).

v1.36 adds the output bias self-check. The OS now runs a check on its own reasoning before it gives an opinion of consequence, attaching a counter-case, a confidence level, what evidence is absent, and the do-nothing option, so advice is named-and-countered instead of confidently biased. It ships as `rules/biases.md`, a `/founder-os:devil` command to run it on demand, a boot rule plus a plain-language explanation of why the OS pushes back, and a one-line decision-prompt nudge in the capture hook.

</details>

Full release history in [CHANGELOG.md](CHANGELOG.md).

---

## Release cadence and forking

FounderOS ships in deliberate increments. Each release closes a specific gap that the previous one made visible. v1.21 added the visible queue and health check. v1.22 added the privacy tag and observation rollup. v1.23 added the natural-language capture path. v1.24 added Python preflight gates so writing and reasoning skills fail visibly when their data is not set up, rather than producing generic output silently. New releases land when there is a real gap worth closing, not on a calendar.

Community forks are encouraged. If you build something on top of FounderOS, [open an issue](https://github.com/ARCASSystems/FounderOS/issues) with a link to your fork. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for what we accept and [`docs/forking.md`](docs/forking.md) for extension points.

**The technical lane is left open on purpose, not built.** Founder OS is plain markdown a coder can fork and extend: turn an idea into a buildable spec, wire deeper automation through the hands layer, or add vector retrieval over the brain. None of that ships by default, because most founders do not write code and the OS does not pre-build for a user who is not in the room. The files are open if you are that user. The brain stays plain markdown either way, so nothing you add locks you in.

## Contributing and security

- Bugs and small fixes: open an issue or PR. See [`CONTRIBUTING.md`](CONTRIBUTING.md) for what we accept and what stays in the upstream private repo.
- Security: report vulnerabilities to `solutions@arcassystems.com`. See [`SECURITY.md`](SECURITY.md) for scope and response times.

## License

MIT. Copyright (c) 2026 ARCAS Systems. See [LICENSE](LICENSE).

---

People first. Systems second. AI where it earns the right.

Built by [ARCAS Systems](https://arcassystems.com).
