---
name: linkedin-post
description: >
  Write a LinkedIn post in the founder's voice. Trigger on "write a LinkedIn post", "draft a post", "post about this", "make this a LinkedIn post", "turn this into a post", "I want to share this on LinkedIn", or any mention of "LinkedIn" in the context of creating content. Also fires when the user shares an idea, insight, or experience and wants it shaped into a post. Covers founder stories, leadership insights, hiring perspectives, AI commentary, systems thinking, and business-related content. Reads `core/voice-profile.yml` and `core/story-bank.md`.
why: "Produces posts that sound like you wrote them rather than like a content tool did - it starts from something that happened to you and writes it the way your own samples read."
enhance: "Fill `core/story-bank.md` (say 'build my story bank') and brain/log.md. The story bank gives a post something real to stand on, and a full log stops it repeating last week."
allowed-tools: ["Read", "Write", "Edit", "Bash"]
mcp_requirements: []
---

# LinkedIn Post

Runs on: reasoning - reads your files and reasons; any capable agent can run this.

Read the founder's files, then write the best post you can as that person, about something that really happened to them. `references/post-craft.md` beside this file says what to write from and what protects them. Read it in the same step as the voice profile and the story bank. The rest of this page is for the cases it names: a brand, a saved brand direction, or a founder with no idea what to post.

## Voice routing (operator or brand?)

Decide whose voice this is before drafting. The full rules are in `skills/your-voice/SKILL.md` "Voice routing - operator or brand?".

- A personal LinkedIn post (the default here) uses operator voice from `core/voice-profile.yml`.
- A post for a brand they named uses `brands/<slug>/voice.yml` and `brands/<slug>/positioning.yml`.

With no `brands/` folder, use operator voice.

## Read before the first line

1. **The voice.** For operator voice run `python scripts/check-voice-ready.py`. For brand voice run `python scripts/check-brand-voice-ready.py --brand <slug>`. When it is ready, read the profile, and read the samples in it twice. They show how this person writes better than any setting does.

   If exit code is 1, the voice is not filled in yet. Do not claim the post is in their voice. Stop only when they asked for the voice itself ("in my voice", "sound like me") and there is nothing to copy it from: offer `voice-interview` and wait. For any other ask, write the draft in plain words from what they told you, and say after it, in one line, that it does not use a voice profile and that "set up my voice profile" fixes that.
2. **The stories.** Read `core/story-bank.md` if it exists. Use a story only when it is marked `yes`, or `names changed` with the names changed. Never use one marked `no`. Never invent a story, a customer or a result. When the bank is empty, use what they gave you and say once that `story-interview` would give the next post something of theirs to stand on.
3. **The buyer.** Read `## Positioning` in `core/identity.md`, and `buyer_language` in the voice profile when it is there. Write to that buyer, in the words that buyer uses.
4. **This week.** Read `brain/.snapshot.md`. If it is missing, or its `date:` line is more than 3 days old, run `python scripts/brain-snapshot.py --write` first and read the fresh one, because an old snapshot presents last week as today. If the script or Python is missing, carry on without it. Open flags and recent decisions often hold the post. Leave the rest of the snapshot out of the draft.

If they have given you the event in this message, steps 2 and 4 are a quick check and not a search. Their message is the source.

## When they have no idea what to post

Run `python scripts/check-log-has-history.py`. On exit code 1, skip this and offer two stories from the bank. On exit code 0, invoke `brain-pass` (`skills/brain-pass/SKILL.md`) with:

> What has the user posted on LinkedIn recently? What themes are stale? What recent decisions or knowledge entries would make a fresh post?

Offer two or three angles from it, name any theme they used recently, and give the entry each angle came from in a note to them, outside the post. If the skill is missing, use `python scripts/query.py "linkedin"`.

## Algorithm-aware input (additive - does not replace anything above)

If both inputs are absent, this section does nothing.

1. **Brand direction.** Read `~/.founder-os/linkedin-pack-state.json` when it exists and follow its `brand_direction` path. A `brand-direction.json` path from the user overrides the pointer. Validate it against `skills/linkedin-brand-direction/brand-direction.schema.json`, then use every field:
   - `goal` keeps the post aimed at clients, hiring, or category recognition.
   - `topic_lane` is the subject to stay inside.
   - `positioning_angle` is what the argument is built from.
   - `format_mix` picks the asset.
   - `cadence` comes back as a publishing note.
   - `first_three_posts` are used when the user has no idea of their own.
   - `evidence` supports factual lines. Cut any claim it cannot support.

2. **Algorithm reference.** Read `skills/linkedin-pack-references/linkedin-algorithm.md` if present. If it is missing, say "algorithm reference not found, using conservative defaults" and use the format basics only. When present:
   - The mobile opening is roughly 140 characters.
   - Use documents or carousels for explainers, images for reliable engagement, and text when the writing carries the idea. Do not assume video ranks second.
   - Match length to the idea. Current studies disagree on one ideal length.
   - Quote no fixed link penalty. Current evidence supports caution with external video links only.
   - Suggest 2 to 4 posts a week and replying in the first hour as a note to them, outside the post.

If you state an algorithm fact, carry the reference's own limitation line with it. These facts are reverse-engineered and dated.

## Draft

Write the post from their files and `references/post-craft.md`, with a free hand. The checks below come after the draft and only take things out. When a `brand-direction.json` is in hand, its format and lane come before a general pick.

After producing a draft and before returning it, run the anti-examples filter:

1. Read the `anti_examples.pairs` block in `core/voice-profile.yml`.
2. For each line in your draft, scan for matches against any `bad:` pattern (literal substrings, structural markers like negation-contrast, or rule-of-three lists).
3. If a line matches, rewrite it using the `good:` pattern as the model and the `rule:` line as the constraint.
4. Also reject any line that uses an `aesthetic_crimes` phrase or a `red_flags` pattern.
5. Return the cleaned draft.

Do not surface this filter to the user as a separate step. The user sees only the cleaned draft.

## Before you return it

1. **Fact check.** Every number, name, place and feeling comes from their files or this conversation. Nothing is quoted or taken from a voice sample.
2. **"See More" check.** Read only the first two lines. Do they make sense with nothing before them?
3. **Negation-contrast check.** Any "It's not X, it's Y" or "Not just X, but Y"? Say the positive claim directly.
4. **Word check.** Banned words and dashes, from `rules/writing-style.md` and their own profile. If the post says "three things", count them.
5. **Link check (additive).** If there is an external link in the body, say that the clearest evidence is about external video links and let them decide.
6. **Lane check (additive).** With a `brand-direction.json`, does the draft stay in its `topic_lane`?

If a check takes something out, read the post once more as a stranger. A post that passes every check and has gone flat needs the line back in better words.

Return the post first, ready to copy. Notes come after it and stay short.
