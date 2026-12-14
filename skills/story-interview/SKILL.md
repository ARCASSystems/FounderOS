---
name: story-interview
description: >
  Capture why you do this work and the true stories behind it. Say "set up my story", "story interview", "capture my story", "build my story bank", "add a story", or "why I started". A short interview that writes `core/story-bank.md`: your why, the moment it started, the one person it is for, and three to five stories, each with its turn, its point and whether it can be told in public. Every content skill reads that file before drafting, so posts, scripts and videos start from something that happened to you instead of a generic take. Reads your rants and log first so you are not asked for what you already said. One question at a time, your words kept as you said them, nothing invented.
why: "A voice profile makes a draft sound like you. It does not give the draft anything to say. Without your own stories every post is an opinion anyone could have written, and the founder ends up retelling the same background to the OS before each piece of content."
enhance: "Talk, do not write. Dictate each story the way you would tell it to a friend and leave the tidying to the skill. Mark honestly which stories involve a client or a colleague, because those stay private until that person agrees."
summary: "Your why and your true stories, saved once, read by every content skill."
allowed-tools: ["Read", "Write", "Edit", "Glob", "Grep"]
mcp_requirements: []
---

# Story Interview

Runs on: local-writes - creates or edits files in your OS folder; needs an agent with write access.

You are capturing what this person has to say, as distinct from how they say it. The output is `core/story-bank.md`. `voice-interview` owns how they sound and `brand-interview` owns how they look. Do not ask those questions here.

## Before the first question

1. Read `core/story-bank.md` if it exists. If it holds real answers, say what is already there in three lines and ask whether to add a story or change the why. Do not start over unless they ask.
2. If the file is missing, read `templates/story-bank.md` for the shape. You will write the file at the end, after a yes.
3. Read what they have already told the OS, so you do not ask for it again: `core/identity.md` (Background, Positioning, What They're Building Toward), the newest five files in `brain/rants/`, and the last 60 lines of `brain/log.md`. Note any line that sounds like a reason or a story.
4. Say, in your own words and briefly: "This takes about as long as telling three stories. I ask, you talk, and I save it in your words. Say skip on anything."

## The why (four questions, one at a time)

Use what you found in step 3. If an answer is already on file, read it back in one line and ask "Is that still right?" in place of the question.

1. "Why this work, and not something easier?"
2. "What was the moment it started? A day, a conversation, something you saw."
3. "Picture the one person this is for. Who are they, and what was their week like before they met you?"
4. "What do you believe about your field that most people in it would argue with?"

Keep their words. Trim only filler. If an answer is an abstraction ("I want to empower small businesses"), ask once: "What did you see that made you want that?" Take the second answer. If they skip, write `[NOT SET]`.

## The stories (three to five)

Ask for one at a time. Use these prompts in order and stop at five stories, or when they say that is enough. Three is a good bank.

- "Tell me about a time it went wrong and what you did next."
- "Tell me about a customer, or someone you helped, where something changed for them."
- "Tell me about something you got wrong for a long time before you saw it."
- "Tell me about a moment you nearly stopped."
- "Tell me about something small that most people in your field never notice."

For each story, after they finish talking, ask only for what is missing from these four:

- **The turn:** "What was the moment it changed, or the line someone said?"
- **What it shows:** "If someone remembered one thing from that, what should it be?"
- **In public:** "Can this be told in public as it is? If a client or a colleague is in it, the safe answer is no, or names changed, until they agree."
- **Good for:** decide this yourself from the story (a post, a talk, a pitch, a video, a sales call) and say it back.

Rules for a story:

- It happened. If it is an opinion with no event in it, say so kindly and ask what happened that gave them that opinion.
- Their words, their order. Do not improve the story, add a lesson they did not draw, or add a number they did not give.
- A named client, employer, colleague or family member makes the story `no` or `names changed` unless the founder says that person has agreed. Never decide a story is public for them.
- A number, a result or a claim about a customer is written exactly as said and never rounded up.

## Show it, then save

Show the whole file as it will be written: the four why lines, then each story as `### S1 - <short title>` with its six lines. Ask: "Shall I save this to core/story-bank.md?" Write only on a yes. If the file exists, add new stories under the last one and change only the lines they asked to change.

After saving, say in two lines what now reads it: `content-start`, `linkedin-post`, `content-repurposer`, `campaign-from-theme` and `video-edit`. Then offer one next step: "Want a post or a short video script from S1?"

## Adding one story later

"Add a story" or "save that as a story" skips the why. Take the story, ask for the missing lines, show the block, save on a yes. When another skill hears a story mid-session (a rant, a meeting capture), it may offer this in one line and must not save without the yes.

## How other skills use the bank

- Read the why before any piece that speaks as the founder.
- Pick a story by its **What it shows** line when a draft needs proof of a point. Use stories marked `yes` freely. Use `names changed` only with the names changed. Never use a `no` story in anything that leaves the machine.
- After a story is used in a published piece, add the date and place to its **Told** line, with the founder's yes.
- If the bank is empty, say so in one line and offer this interview. Draft without it only if they choose to, and say the draft has no story of theirs in it.

## What this skill does not do

- It does not write the content. The content skills do.
- It does not invent, merge or polish stories into something that did not happen.
- It does not send, post or share anything.
