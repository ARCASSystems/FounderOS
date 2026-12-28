# Setup - Phase 0.0 and Phase 0: Frame and Discovery

Load this when you start the wizard. It covers the adults-only question, the Python preflight, the framing contract, and the full discovery interview. Ask ONE question at a time and wait for the answer. Return to the router (`SKILL.md`) for the phase order.

---

## Fresh folder: one move before the first save

Use this route only on a fresh install. Keep the reset and resume routes in the setup skill. Start with the exact adult question in 0.A. Wait for a clear yes. Run the three Python checks in 0.P as directed. Stop if the check fails. Briefly explain that this folder is for one person and works while Claude Code is open. If the person wants to stop, stop.

**The answers from the door.** The start file can ask two things in a small window before this chat opens, and saves them to `state/onboarding.json`: `name`, and `tool` (`claude`, `codex` or `gemini`). Read that file before your first question if it exists. Use the name and never ask for it again. An empty name, or no file at all, means you do not have the name yet. Do not ask for it before the first move: the five questions below are the only ones before it. Ask the name at 0.1, when identity is drafted. The launcher also saves the date. The age question is still asked here, in chat. It is not a setup marker, so a folder that holds only this file is still a fresh install.

**First session plan.** After 0.A and preflight, add one short framing line before question two. "Set aside 30 minutes if you can. We'll find one useful action, personalize your workspace and choose what should happen next. You can pause or give your background in one reply." This is a suggested time budget. Show the short path to day 7 (review real conversations) and day 30 (check commercial outcomes) when the person asks about the plan. Never promise completion by a deadline. Use docs/first-month.md as a guide, not extra questions.

Use the host's question picker for a real choice. Give a short reason, meaningful answers and a custom or skip path where allowed. Let them type an open answer. Do not force a category or invent an answer. Ask in chat when the picker is unavailable. On request show questions 2 to 5 together and accept a single reply. Keep each permission, age check, installation and file approval separate regardless of mode. Never treat selecting an interest as consent to run it.

The age question counts as question one. By default ask the next four in order, one at a time. Use answers already given. A person can skip any of these four. Keep the answers in this chat.

2. What are you working on, in your role?
3. Who is this work for?
4. Where does that stand today?
5. What is the main thing stopping you from taking the next step?

For a venture, open `skills/founder-next-move/SKILL.md` before you write the action and read three of its sections: "Before a test takes money", "The progress card" and "Rules". Do this in the same turn, after the fifth answer. Read the sections themselves. A search for their headings is not a read. A move written without them has repeated two faults that file already fixes: an authority, a fee or a licence named from memory, and a target that counts people who say they would pay. If the file will not open, say so, and make the action a way to learn about the problem with no named authority in it.

Name an authority, a department, a fee or a kind of licence only if you read it during this session, in a file in this folder or at a source you opened, and say which one and its date. Otherwise write "the authority that licenses this where you live" and make finding its name part of the move.

Then offer one action in chat. Tie it to their blocker and say what result to look for. Before proposing a test, read any existing progress card. If a test is open, use its original target and wait for the founder's decision. Until they know they may take orders, suggest a way to learn about the problem. For an operator, stay within the work they own. For a learner, name one thing to practise. If a missing fact prevents a useful suggestion, make finding that fact the action. Do not run a writer, refresh a snapshot or record a run for this preview.

After showing the action, offer to keep its target in `context/progress-card.md` or continue setup. A stop leaves the answers in chat.

A yes to that offer does not yet allow a write. Three questions come first. Each is its own message. Ask one, stop, and wait for its answer before the next. Never put two of them in one message.

1. Run the existing setup check in 0.6 and say what it found. Say that the card will be saved in this folder, the one this session is open in, because that is where the next visit looks for it. Ask if that is all right. Stop. If they want their OS somewhere else, such as a notes vault, do not write the card there. Tell them to close this session, move the whole Founder OS folder to that place, and open it again.
2. Ask the privacy question in 0.8. Stop.
3. Name the two writes and ask "Shall I write these two?". Stop. The two are the ones `founder-next-move` names and nothing more: `context/progress-card.md`, and one line under Must Do in `cadence/weekly-commitments.md`. This save writes no setup marker, because the preview does not finish a phase.

Write only after a reply that says yes to question 3. An answer to question 1 or 2 is not that yes, even when it arrives late or sounds agreeable. If the reply does not answer the question you asked, ask it again. If the yes names only the card, write only the card. Never replace an open test. If the person closes the chat before saving, a fresh chat can only recover answers that were saved.

Use the "Want to keep going?" check in 0.0 when offering to continue after the move. Count this as consent, separate from discovery. A first work session is a time budget. Give no estimate of total setup duration. Finish phase 0 once the destination, privacy and consent are settled. During later phases, return to the original questions below **when the answer is first needed**. Keep their wording and skip rules. Do not repeat an answer or run the list as another interview.

| When | Questions to return to |
|---|---|
| Drafting identity and profile in phase 1 | 0.1 name and work, 0.2 roster if needed, 0.2.1 role, 0.2.2 profile check, 0.2.5 positioning and 0.2.6 founder or operator details. Use the four chat answers first. |
| Choosing where the files go | 0.5 knowledge store and vault follow-up, 0.6 existing setup and 0.8 privacy. Repeat the folder check if the destination changes. |
| Setting up the weekly plan or first project | 0.3 active work, 0.4 priorities and 0.5.5 time zone. |
| Choosing a tool or filling its stack entry | 0.5 email, calendar, customer tracker and main channel. Ask 0.5.2 when choosing mobile capture and 0.2.7 when the business model first matters. Ask 0.5.3 last, so the content question and the machine check close the tool questions. |
| Building the folders in phase 2 | 0.2.8 the why and the moment, so `core/story-bank.md` is written with their words in it. |
| Setting work preferences | Offer 0.7 at a later preference session. Until then leave those fields open. |
| Choosing tool-call logging | Offer 0.9 when the person wants a record of tool use. Leave logging off until they opt in. |

Leave optional fields empty or use their existing unset value. Keep outstanding questions in the setup backlog with their section numbers so the person can return to them. If setup resumes, use its marker and the saved answers. Continue at the first missing detail needed for that phase.

## Phase 0.A: Adults only (the first question, before the Python check)

Before anything else, the Python check included, ask one plain question and wait for the answer:

> "One question before we start: are you 18 or over? Founder OS runs on Claude, and Claude's terms need you to be 18 or over, or older where your country's law says so."

- **A clear yes to this question** ("yes", "I'm over 18", an adult age): continue to Phase 0.P. Do not write the answer or an age anywhere.
- **Under 18, or they say so:** stop kindly and do not run anything else. Say: "The setup needs you to be 18 or over, because Claude's terms say so. The method still works without any AI tool: `docs/one-line-idea.md` has a paper version you can use with a teacher or mentor."
- **Anything else** (no answer, "why?", unsure, or a general "let's go" that does not answer the question): say the reason in one line and ask again. A positive answer to something else is not a yes to this question. Do not start the Python check or the interview until it has a clear yes.

Never ask for a date of birth. This is the product's own floor, and it is not an organisation's eligibility check: a programme, school or employer that gives people access to Founder OS checks eligibility itself, before it invites anyone.

---

## Phase 0.P: Python preflight (runs right after Phase 0.A)

Check for Python 3.11 or newer before the interview.

Probe in this order and stop at the first one that answers with version 3.11 or higher:

1. `python --version`
2. `python3 --version`
3. `py -3 --version`

Three spellings because machines differ: bare `python3` is unreliable on Windows (it often triggers the Microsoft Store stub instead of a real interpreter), and `py` exists only on Windows. Remember WHICH spelling answered and use that same spelling for every script the wizard runs later.

- **One of the three answers with 3.11+:** say nothing about it (a passing preflight is invisible) and start the fresh-folder preview above. On a reset, continue to Phase 0.0. On a folder with a saved card where the person chose to continue setup, carry on from the table above and reuse what the card holds.
- **One answers but below 3.11:** say plainly: "Your machine has Python [found version], and Founder OS needs 3.11 or newer. I can get the current version from python.org for you, next to the one you have. Shall I?" On a yes, follow **Getting Python for them** below. On a no, say: "Install the current version from python.org/downloads. Then close Claude Code completely and open this folder again, because an app that is already open cannot see a program installed after it started. On Windows, if a Claude icon stays next to the clock, right-click it and choose Quit. Then say 'set up Founder OS' again. Everything else is ready. Stuck? The troubleshooting page that ships with Founder OS, docs/troubleshooting.md, covers the common snags." Then stop the wizard.
- **All three miss:** say plainly: "One thing to install before we start: Python, the free engine the Founder OS scripts run on. I can get it from python.org for you. Shall I?" On a yes, follow **Getting Python for them** below. On a no, say: "Download it at python.org/downloads and pick 3.11 or newer. On Windows, tick 'Add python.exe to PATH' in the installer. Then close Claude Code completely and open this folder again, because an app that is already open cannot see a program installed after it started. On Windows, if a Claude icon stays next to the clock, right-click it and choose Quit. Then say 'set up Founder OS' again and we start from here. Stuck? The troubleshooting page that ships with Founder OS, docs/troubleshooting.md, covers the common snags." Then stop the wizard. Do NOT run the interview first - check the engine first.
- **Getting Python for them (only after a yes).** On Windows run `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/get-tools.ps1 -Get python`. On a Mac run `bash scripts/get-tools.sh get python`, and tell them first that Apple's own installer opens and asks for their Mac password. On Linux name `sudo apt install python3` and let them run it. On the Plugin path the script sits in the plugin's own `scripts/` folder. Run it in the background and wait, because a download can outlast a normal command. It checks the file before it opens it and says in one line what arrived. Then say: "Python is in. Close Claude Code completely and open this folder again, because an app that is already open cannot see a program installed after it started. Then say 'set up Founder OS' and we start from here." Then stop the wizard. If it says Python did not arrive, pass on its reason and give them python.org/downloads.
- **The founder says they installed Python but the probes still miss:** the open app is almost always still holding the old program list. Repeat the close-and-reopen step in one line before anything else, then point to `docs/troubleshooting.md` (the Microsoft Store line and the Mac developer-tools pop-up are both there).

---

## Phase 0.0: Frame what you're getting (always run, right after 0.A and 0.P)

On a fresh install give the short framing before question two and ask the continuation question after the preview as described above. On other setup routes open with this in one short turn before any discovery questions. Without it, users who arrived via "help me set up my second brain" leave the wizard with a mental model the product does not deliver.

Say (verbatim, or close paraphrase matching the user's tone):

> "Founder OS is your personal second brain. Your files, on your machine, queryable by you across sessions. It captures the judgment that currently lives only in your head.
>
> What it is NOT, by design: not team-shared (your team would install their own, the files do not merge), not always-on (no background agents, no notifications while you sleep). Both could ship later. Neither ships today.
>
> Want to keep going?"

Routing:

- If the user says "yes" / "go" / "continue" / any positive signal: on a fresh install, continue from the preview using the table above. On a reset, proceed to Phase 0.1.
- If the user asks a question first: answer it briefly, then ask the framing question again. Do not start Phase 0.1 until you have a clean yes.
- If the user says at any point that they are under 18, stop as Phase 0.A says, even after a yes there.
- If the user says they wanted team-shared or always-on: name the gap honestly. "That's not what Founder OS ships today. This version is for one person. Want that, or stop here?" Respect a stop.

Do not skip this phase. Users who arrived via "set up Founder OS" benefit from the reset too - "Founder OS" is ambiguous to a first-time reader and the rest of the wizard assumes a clean expectation contract.

---

## PHASE 0: DISCOVERY

On the fresh-folder route, use these sections at the points listed above. Ask one question at a time. Hold answers in chat until the founder agrees to save them.

### 0.1 Who Are You?
Ask: "Let's set up your Founder OS. First - what's your name, and what do you do? Give me the one-sentence version of your business (or businesses if you run more than one)."

If `state/onboarding.json` gave you a name, do not ask for it. Ask only what they do.

### 0.2 Business Map
If they mentioned multiple businesses, ask for each: "For each business, tell me: name, what it does in one sentence, and who else is involved (co-founders, key team members, or just you)."

If they have one business, move to 0.2.1.

### 0.2.1 Your Role

Ask: "What best describes your role?
1. Founder - you own the business
2. Operator - you run operations for someone else's business
3. Team-of-one - solo creator, freelancer, or independent professional (no employees, no investors)

Pick the closest. The OS adapts to your role - it does not assume you are a founder."

Record the answer as `role` internally. Map to a token:

- "1" / "founder" / "own" / "my business" / "I run it" → `founder`
- "2" / "operator" / "working for" / "reporting to" / "not my company" → `operator`
- "3" / "freelancer" / "solo" / "creator" / "independent" / "team of one" → `team_of_one`
- Unclear or no answer → `founder` (safe default)

Store the role token in `core/identity.md` on the `**Role:**` line under `## Basics` (that is where the template puts it and where downstream skills read it). This value drives downstream question phrasing and the bootloader `{{role_noun}}` substitution in Phase 2.2.

### 0.2.2 Meet you where you are

Before the rest of discovery, take one read on WHO is using this OS and say it back. This is the moment the OS adapts to the person instead of assuming everyone is a founder. Keep it to one line and one question. Do not turn it into a form.

From the name, business, and role captured so far, infer a provisional variant using the `profile-router` skill's signal table (founder / career-mover / builder / student / team-internal). State the pick and the lead it implies, then ask for a yes or an adjustment.

Phrasing examples (match the user's tone):

- founder: "Sounds like you run the business and carry most of it yourself. I will lead with your pipeline, your week, and the decisions you are sitting on. That right?"
- career-mover: "Sounds like you are moving between roles. I will lead with your positioning and a record of your wins you can carry anywhere. That right?"
- builder: "Sounds like you are heads-down building something. I will lead with one-thing-at-a-time focus and a finish line. That right?"
- student: "Sounds like you are here to learn and remember. I will lead with capture and recall. That right?"
- team-internal: "Sounds like you want this for a team. Founder OS installs per person today, so I will set you up as an individual operator and note the team interest. That work?"

One override on top of the variant phrasing: when the role captured in 0.2.1 is `operator`, never read the founder line back at them. Use this instead, whatever the variant: "Sounds like you run [their part of the job] inside [company]. I will lead with what you own, who is waiting on it, and your week. That right?"

Record the provisional variant internally. Do NOT write any file yet. The priorities (0.4) and work-style (0.7) answers may refine it; you finalise and write `core/profile.md` in Phase 1.1.5. If the user corrects your read, take the correction as the variant.

This is a soft touch, not a gate. If the user does not engage, keep the provisional read and move on. Never block discovery on it.

### 0.2.5 Positioning

Ask three short positioning questions in sequence. One question, one line. Each is skip-able. Wait for the answer before moving to the next unless the user dumps all three answers at once.

Use the role captured in Phase 0.2.1 to branch the phrasing of each question:

**Q1 - "Who do you sell to?"**
- founder / team_of_one: "Who do you sell to in one sentence? You can say skip."
- operator: "Who does your company sell to in one sentence? You can say skip."

**Q2 - "What do you sell?"**
- founder / team_of_one: "What do you sell in one sentence? You can say skip."
- operator: "What does your company sell in one sentence? You can say skip."

**Q3 - "What pain does your buyer feel?"**
- founder / team_of_one: "What visible pain does your buyer feel before they come to you? You can say skip."
- operator: "What pain does your company's typical buyer feel before they come to you? You can say skip."

These answers populate `core/identity.md` under `## Positioning`, which `linkedin-post`, `proposal-writer`, `client-update`, and `business-context-loader` read before drafting. If the user says "skip", write `[NOT SET]` for that line and continue.

**Backward compatibility (parse-everything-at-once path).** If the founder answers with all three in one reply ("I sell to UAE SMEs, I sell brand and web projects, they feel embarrassed by a website that no longer matches the business"), parse all three, mark the section answered, and skip the remaining prompts in this phase. Confirm what was captured in one line. Do not re-ask.

### 0.2.6 The Snapshot - Founder Snapshot, or its operator twin the Role Snapshot

This is the part the OS proposes from. A few fields make the brain "functional enough to propose", and the OS proposes off them even when they are thin, sharpening as the brain fills. Capturing them here is what lets the OS name a real first move instead of returning generic advice. Which block you capture depends on the role from 0.2.1:

- **`founder` and `team_of_one` roles:** the Founder Snapshot below - venture, customer, stage, blocker.
- **`operator` role:** the Role Snapshot - skip the founder questions entirely and run the operator flow at the end of this step: scope, who they answer to, what is theirs to own, what is not theirs to decide, blocker. An employee running part of a job is the operator of that part, and the OS proposes for the part they run.
- **Skip the whole step** only for a learning-only reader: the provisional variant read in 0.2.2 is `student` or `career-mover`, the role is not `operator`, AND they have described no venture and no idea they want to build - these are working-journey fields and do not fit that situation. An `operator` always gets the Role Snapshot, whatever the variant. Phase 1.1.5 backfills the snapshot if a venture or idea appears later. A student who describes an idea or a venture is a founder for this step: run the Founder Snapshot. The variant changes what the OS leads with, never whether the founder engine can run. Role and variant are different axes: role (founder / operator / team_of_one) is the identity-layer field from 0.2.1, variant (founder / career-mover / builder / student / team-internal) is the profile-layer read from 0.2.2. Do not mix the two vocabularies. Log the skip and move on.

**The founder flow (`founder` / `team_of_one`).** Two of the four are usually already answered. Do NOT re-ask. Reuse and confirm:

- **Venture (one line):** reuse the one-sentence business from 0.1. If it is already a clean one-liner, confirm it in one line: "So the venture in one line is: [their words]. That right?" Only ask fresh if 0.1 was vague or covered several businesses: "If you had to put the main venture in one line, what is it?"
- **Customer:** reuse 0.2.5 question 1 ("who do you sell to"). If they answered it, confirm in the same breath as the venture. If they skipped it, ask gently in founder language: "Who is your first customer - who are you trying to win first? You can say skip."

Then ask the two new fields, one at a time. One question, one line. Both skip-able.

**Q1 - Where are you now?** "Where are you on the journey right now? Pick the closest: just had the idea / testing if people want it / building it / chasing the first paying customer / already have paying customers / growing steady revenue. You can say skip."

Map the answer to a `stage` token (this SEEDS the stage - the propose engine re-infers it from the log on every run, so it is a starting read, never a fixed label):

- "just had the idea" / "still an idea" / "thinking about it" -> `pre-idea`
- "testing if people want it" / "validating" / "talking to people" / "no product yet" -> `idea-validation`
- "building it" / "making the product" / "pre-launch" / "heads down building" -> `building`
- "chasing the first paying customer" / "trying to sell" / "no revenue yet" / "launched, no customers" -> `first-customer`
- "have paying customers" / "made some sales" / "early revenue" -> `revenue`
- "growing steady revenue" / "recurring revenue" / "scaling" / "MRR" -> `mrr-scale`
- unclear or skipped -> `[NOT SET]` (do not guess a stage). One exception: when the answer is vague ("I dunno, growth I guess?") but facts already established in this interview prove a stage (steady revenue named, recurring contracts, a team on payroll), infer the token from those facts and read it back in one line for confirmation instead of writing `[NOT SET]`. An inference from their own stated facts is not a guess; inventing a stage from nothing is.

Keep the founder's own words too. The stage seed is written as `<token> - <their words>` so the propose engine has both the lens and the texture.

**Q2 - Biggest blocker.** "What is the single biggest thing standing between you and your next paying customer right now? One line. You can say skip."

Record the answer verbatim as `biggest_blocker`. If they skip, record `[NOT SET]`. Do not invent a blocker.

These four fields write to `core/identity.md` under `## Founder Snapshot` in Phase 1.1. The propose engine reads that block before it names a move, so a skipped field shows as `[NOT SET]` rather than a guess.

**Backward compatibility (parse-everything-at-once path).** If the founder already gave you the venture, customer, stage, and blocker across earlier answers ("I'm building a pomegranate import business, supply is sorted from Afghanistan, I just need to crack the UAE market"), parse all of it - venture, customer, an inferred stage, and the blocker - mark the section answered, and skip the prompts. Confirm what was captured in one line. Do not re-ask.

**The operator flow - the Role Snapshot.** For the `operator` role, capture these five fields instead of the four above. Same manners: one question, one line, every one skip-able, `[NOT SET]` on skip, never invent an answer.

- **Scope:** reuse the one-sentence answer from 0.1. Confirm it in one line: "So the part of the job you run, in one line: [their words]. That right?" Only ask fresh if 0.1 was vague: "If you had to put the part of the job you run in one line, what is it?"
- **Q1 - Who do you answer to?** "Who is waiting on your work - who do you answer to for this part of the job? A name or a role both work. You can say skip." Record as `answers_to`.
- **Q2 - Yours versus not yours.** "What do you own end to end, and what is not yours to decide? One line each. You can say skip." Record as `owns` and `not_yours`. If they answer only one half, keep it and write `[NOT SET]` for the other. Do not press.
- **Q3 - Biggest blocker.** "What is the single biggest thing between you and the work you own being on track? One line. You can say skip." Record verbatim as `role_blocker`.

These five write to `core/identity.md` under `## Role Snapshot` in Phase 1.1. The propose engine reads that block before it names a move for an operator, so a skipped field shows as `[NOT SET]` rather than a guess. The same parse-everything-at-once rule applies: if earlier answers already carried the scope, the manager, or the blocker, parse them, confirm in one line, and do not re-ask.

### 0.2.7 Business model (the third axis)

Role (0.2.1) says who the operator is; stage (0.2.6) says where they are. This captures HOW the business makes money, because the money math differs by model: a service founder lives on utilization and day rate, an ecommerce founder on contribution margin and inventory turns, a SaaS founder on MRR and churn. One deterministic answer here makes every later number conversation start in the right frame.

**Run for the `founder`, `team_of_one`, and `operator` roles.** Skip when the provisional variant read in 0.2.2 is `student` or `career-mover` and no venture or idea was described (no business to model; record `null`) - those two are variants, not roles. A student with an idea gets this step, the same as in 0.2.6.

Usually you already know. Infer it from 0.1/0.2.5 first ("you sell brand projects to SMEs - that is a service business, right?") and confirm in one line instead of asking cold. Ask fresh only when the answers so far do not settle it:

"How does the business make money? Pick the closest: selling services or projects / selling physical products / software subscriptions / a marketplace connecting buyers and sellers / content and audience / something regulated or deep-tech (biotech, medical, legal, hardware R&D) / something else."

Map to the `business_model` token in `stack.json`: `service` / `ecommerce` / `saas_software` / `marketplace` / `content_creator` / `regulated_deep_tech` / `other`. Unclear or skipped -> `null`, never a guess. A hybrid ("products AND a service arm") -> pick what pays most of the bills today, note the other in the backlog.

**If the answer is `regulated_deep_tech` or `other`, say the honesty line once, plainly:** "One thing worth saying now: I can carry your capture, decisions, cadence, memory, and the accounting-level math for any business. What I will not do is generate the domain expertise - compliance, science, clinical or legal judgment stays with you and your experts, and I will route those questions to you rather than improvise them. Everything else works the same."

That sentence is the contract. Never let a later skill quietly break it by producing confident domain guidance for a field the OS cannot validate.

### 0.2.8 The why and the moment

Two questions, one at a time. Both skip-able. These are the only story questions in setup. The `story-interview` skill asks the rest later, when the founder first wants content.

1. "Why this work, and not something easier? Say it the way you would to a friend. You can say skip."
2. "What was the moment it started? A day, a conversation, something you saw. You can say skip."

Keep their words as said. Trim filler and nothing else. Do not tidy an answer into a slogan and do not add a reason they did not give. If earlier answers already carried either one (people often say why in 0.1, or in the five opening questions), read it back in one line and ask "Is that the why?" in place of the question.

Record them as `story_why` and `story_moment`. A skip records `[NOT SET]`. They are written into `core/story-bank.md` in Phase 2.2, under `## Why`. Every content skill reads that file before it drafts, which is why two short answers here are worth more than a longer interview they never get to.

Skip the step for the `operator` role when the work is not theirs to speak for in public. Ask instead, once: "Do you make content in your own name, or only for the company?" Their own name gets the two questions. Company only records `[NOT SET]` for both and logs "story bank: company voice, not personal" to the backlog.

### 0.3 Active Workstreams
For EACH business: "What are you actively working on right now in [business name]? Examples: website, email campaigns, lead generation, content, product development, client delivery, hiring."

Each workstream becomes a potential project folder.

### 0.4 Immediate Priorities
Ask: "Of everything you just listed, what are the top 3 things you need Claude helping with THIS WEEK? Be specific."

These get built first. Everything else is structure for later.

### 0.5 Tool Stack

Ask four short multi-choice prompts in sequence. One question, one line of options. No preamble between them. Wait for the answer before moving to the next.

1. "Where do you store written knowledge? Notion / Obsidian / Google Drive / local files only / other / skip."
2. "What email do you use for work? Gmail / Outlook / Apple Mail / other / none / skip."
3. "What calendar do you use? Google Calendar / Outlook / Apple Calendar / other / none / skip."
4. "Where do you track customers, subscribers, or your pipeline? Notion DB / HubSpot / Airtable / subscriber list (Mailchimp, Klaviyo, ConvertKit) / spreadsheet / nothing yet / skip."

5. "What's your main channel for reaching customers or your audience? LinkedIn / Instagram / YouTube / Facebook / email newsletter / other / skip."

Map each answer to the exact lowercase token from `stack.json`'s `_allowed_values`:

- Knowledge base -> `knowledge_base` (notion / obsidian / google_drive / local). "other" or unrecognised tool -> `null` and log the actual name in the backlog.
- Email -> `email_platform` (gmail / outlook / apple_mail). "none" or "other" -> `null`.
- Calendar -> `calendar` (google_calendar / outlook_calendar). Apple Calendar / "other" / "none" -> `null` and log to backlog.
- CRM or pipeline -> `crm` (notion_db / hubspot / airtable / none). "spreadsheet" -> `null` with a backlog note. "nothing yet" -> `none`. "subscriber list" or any email marketing platform (Mailchimp, Klaviyo, ConvertKit) -> `crm: null` and log to backlog: "Subscriber platform: <tool_name>. B2C audience tool - not a sales CRM."
- Accounting software named anywhere in the interview (QuickBooks, Xero, Wave, "the books are in a spreadsheet") -> `accounting` (quickbooks / xero / wave / spreadsheet / none). It is not asked as its own prompt, but when a founder volunteers it - and service founders whose top pain is invoices almost always do - it is the system of record for their money and belongs in a real field, not a backlog prose note.
- Primary channel (Q5) -> `primary_channel` (linkedin / instagram / youtube / facebook / email_newsletter). "other" -> `null` and log the actual platform name in the backlog. "skip" -> `null`.
- Content formats -> `content_formats` (writing / writing_and_video / none). It has its own prompt in 0.5.3.

"skip" on any prompt records `null` for that field and continues. No "are you sure?" follow-up. No re-ask later in the wizard.

**Adopt follow-up (only when Q1 was Obsidian or local files).** Almost nobody arrives with zero notes, and the person with years of markdown has the most to gain. Ask ONE question: "Do you want Founder OS set up inside that existing notes folder, so your notes and the OS live side by side - or in its own fresh folder? Either way your existing files are never touched." Record the answer as `adopt_vault` (yes -> also capture the folder path; no / unsure -> fresh folder, the default). If the user already said it in their opening ask ("set up inside my vault"), do not re-ask - record it and confirm in one line. The adopt mechanics live in Phase 2.1 and 2.2 (`references/root-structure.md`); nothing else in discovery changes.

The other eight unprompted `stack.json` fields (`automation_platform`, `file_storage`, `meeting_notes`, `voice_input`, `server`, `prospecting_db`, `video_tool`, `booking`) stay `null` by default. If the founder dumps additional tool names in any earlier or later phase ("I use n8n and Granola"), parse them into the matching fields. They are not asked individually because they are not load-bearing for first-run output skills.

**Backward compatibility (parse-everything-at-once path).** If the founder replies to the first prompt with multiple tools in one shot ("Notion, Gmail, Google Calendar, no CRM"), parse all of it, populate every matching field, and skip the remaining prompts in this phase. Confirm what was captured in one line. Do not re-ask.

These fields populate `stack.json`, which sop-writer, meeting-prep, email-drafter, and other skills read at runtime to tailor output to the founder's actual stack. The full write happens in Phase 5.0.

### 0.5.2 Capture away from the laptop

Ask one question after the tool stack: "Last one on tools: how will you capture thoughts when you are NOT at this laptop? A voice-notes app / dictation into a synced folder / email to yourself / saved messages (Telegram, WhatsApp to self) / I won't, I remember things / skip."

Handle the answer:

- A named voice-notes or meeting-notes tool -> record it in `meeting_notes` in `stack.json` if it maps to an allowed value, else log the tool name to the backlog. Mention that connecting it later ("connect my notes tool") lets the OS pull transcripts itself.
- Any other channel (synced folder, email to self, saved messages) -> one sentence of confirmation naming the loop: "Good - dump it there, and when you are back just say 'catch up'. The OS files everything into your brain and checks the names." No configuration is needed for these.
- "I won't" or "skip" -> accept without pushback, and plant the seed in one line: "If that changes, the inbox is `capture/inbox/` and the word is 'catch up'."

Do not demo the flow here. The point of the question is that the founder leaves setup knowing capture-away-from-the-desk exists and costs nothing to use. Full channel guide: `docs/capture-anywhere.md`.

### 0.5.3 Content, and what this machine can do

One question, after the tool stack: "Do you make content for this work? Writing only / writing and video / not now / skip."

Map the answer to `content_formats` in `stack.json`: `writing` / `writing_and_video` / `none`. A skip records `null`. If the main channel from 0.5 was YouTube or Instagram and they answer "writing only", accept it. Do not argue for video.

- **`none` or a skip:** move on.
- **`writing` or `writing_and_video`:** offer a first sample now or later using `skills/content-start/references/first-sample.md`. Reuse the buyer question and tool choices already given. If they prefer their own editor or just want a handoff, skip the local kit check. A writing sample needs no extra tool.
- **`writing_and_video` with a local kit check requested:** check the machine now, so the founder leaves setup knowing what it can do. Run the Python spelling that answered in 0.P against the kit, from `scripts/content_kit.py` if that file exists, otherwise from `templates/scripts/content_kit.py`:

  `python scripts/content_kit.py system`

  The check installs nothing. Only with separate approval to save `state/content-kit.json` add `--write`. Read its output and say the level in plain words, once:

  | Level it reports | Say |
  |---|---|
  | 2, cut and caption | "Your laptop can already turn a recording of you talking into captioned clips. When you have one, say 'edit this video'." |
  | 1, cut | "Your laptop can cut and level video today. One free tool is missing for captions that follow your words." Then name the install line the script printed. |
  | 0, words | "Your laptop cannot cut video yet. One free tool, ffmpeg, changes that. Until then I can still write your scripts, captions and shot lists." Then name the install line the script printed. |

  Then ask one question when something is missing: "Shall I get it now, or leave it for later?" Say how big the download is, from the line the script printed. Get a tool only on a yes. The command is the one the script named, `python scripts/get_tools.py get ffmpeg` or `get words`, and both can go in one line. Run it in the background and wait, because a download can outlast a normal command. It checks each file before using it, puts it in `~/.founder-os/tools`, and the video kit sees it at once, so nothing needs closing. If it says a tool did not arrive, pass on its reason in one sentence. On a no or a later, log the missing tool and its install line to the backlog and move on. Never make setup wait on it.

  If the script prints a note (HDR, low disk space, captions that cannot be drawn), pass it on in one sentence. If the script itself fails to run, say so, log "video check did not run" to the backlog with the error's first line, and move on. Do not guess a level.

Do not ask about cameras, microphones or a graphics card. Accept any editor preference. The check reads what matters and the founder should not need to know what any of it is called.

### 0.5.5 Time Zone

Ask: "What time zone are you in? A city or a UTC offset both work (e.g. Dubai, London, GST, UTC+4). You can say skip."

Record the answer as `timezone` internally. Keep whatever the founder gives, city name or offset. If the user says "skip", record `null`; the identity write then leaves the field as `[NOT SET]`.

This populates `**Time zone:**` in `core/identity.md`, which `meeting-prep` reads to get call and scheduling times right.

**Jurisdiction note.** Do not ask for legal jurisdiction here. The legal layer is opt-in, so `core/identity.md` ships `**Jurisdiction:** [NOT SET - run /founder-os:legal-setup]` and `legal-setup` collects the jurisdiction the first time the founder runs it. The unset field is intentional, not a gap.

### 0.6 Existing Setup Audit
Before proceeding, scan the filesystem silently:
- Read `~/.claude/CLAUDE.md` if it exists
- Read `~/.claude/settings.json` if it exists
- Check common project folder locations for existing CLAUDE.md files

Report what you found. This prevents duplication.

### 0.7 How You Work

Ask four short multi-choice prompts in sequence. One question, one line of options. No preamble between them. Wait for the answer before moving to the next.

1. "When do you do your best deep work? Morning / afternoon / evening / variable / skip."
2. "How do you usually make decisions? Gut / data / dialogue with someone / mixed / skip."
3. "How do you prefer Claude to communicate with you? Direct and short / detailed and explanatory / skip."
4. "What overwhelms you most? Too many open loops / unclear next step / context switching / decision fatigue / other / skip."

"skip" on any prompt records `null` for that field and continues. No "are you sure?" follow-up.

**Backward compatibility (parse-everything-at-once path).** If the founder dumps all four answers in one reply ("morning, gut, direct, too many open loops"), parse them, mark all four as answered, and skip the remaining prompts in this phase. Confirm what was captured in one line.

These answers personalize the operating rules and identity file.

**Encoding (mandatory).** Map the answers to these structured tokens. Skills downstream read the tokens, not the prose. "skip" on any prompt records `null` for that field.

Deep work time:

- "morning" -> `morning`
- "afternoon" -> `afternoon`
- "evening" -> `evening`
- "variable" / unclear -> `variable`

Decision style:

- "gut" / "gut feel" / "instinct" / "feel" -> `gut`
- "data" / "spreadsheets" / "numbers" / "math first" -> `data`
- "dialogue" / "talk it through" / "out loud" / "sounding board" -> `dialogue`
- "mixed" / unclear -> `mixed`

Communication style:

- "direct" / "short" / "lead with the answer" / "no filler" -> `direct`
- "detailed" / "thorough" / "context first" / "build up" / "explanatory" -> `detailed`

What overwhelms you:

- "too many open loops" -> `open_loops`
- "unclear next step" -> `unclear_next`
- "context switching" -> `context_switching`
- "decision fatigue" -> `decision_fatigue`
- "other" -> capture the prose verbatim

When you write `core/identity.md` in Phase 1.1, populate `**Decision style:**` with the token. When you write `rules/operating-rules.md` in Phase 2.2, populate `**Communication style:**` with the token. Use the prose answer (or the `other` capture) for the descriptive paragraph that follows. Deep work time and overwhelm token go into `core/identity.md` under their respective sections.

### 0.8 Privacy Layers
Ask: "One question about privacy. Some information is private to you, some you'd share with a co-founder or team member. Any businesses where someone else might see the project files? And anything that should ONLY live in your private global config?"

### 0.9 Observation Logging (opt-in)

Ask: "Optional: do you want Claude Code to log every tool call into a daily JSONL? Useful if you want a forensic record of what was touched in each session. Off by default. (yes / no / later)"

This is the `FOUNDER_OS_OBSERVATIONS` opt-in. The PostToolUse hook ships disabled. It only writes when the env var is set to `1`.

- If `no` or `later`: log to backlog as "Observation logging not enabled. Set `FOUNDER_OS_OBSERVATIONS=1` if you want it later." Move on.
- If `yes`:
  1. Create the `brain/observations/` folder at the Founder OS root.
  2. Copy `templates/brain/observations/README.md` to `brain/observations/README.md`. Do not edit the contents.
  3. Tell the user how to set the env var in their shell. Do NOT modify their shell config without explicit approval. Suggested copy:

     > "Add this to your shell config so the hook fires in new sessions:
     > - Bash / Zsh: `export FOUNDER_OS_OBSERVATIONS=1` in `~/.bashrc` or `~/.zshrc`
     > - PowerShell: `$env:FOUNDER_OS_OBSERVATIONS = '1'` in `$PROFILE`
     > - Windows (system-wide): run `setx FOUNDER_OS_OBSERVATIONS 1` once
     >
     > Restart your shell after editing. The hook stays silent until the variable is set."

  4. Append a one-line note to `core/setup-backlog.md` reminding them to set the env var. If the file does not exist, create it with the heading `## Setup Backlog` followed by the note. Example note: `- [ ] Set FOUNDER_OS_OBSERVATIONS=1 in shell env to enable observation logging.`
