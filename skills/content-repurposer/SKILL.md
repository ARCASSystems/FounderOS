---
name: content-repurposer
description: >
  Reformat one piece of content across many channels. Trigger on "repurpose this", "turn this into", "adapt this for", "convert this to", "make versions of this for", or any variation. Also fires when the user shares content and wants it reformatted for different platforms. Works across LinkedIn, YouTube, Instagram, email newsletters, website copy, Twitter/X, and internal docs. Reads `core/voice-profile.yml` and applies the founder's voice.
why: "Multiplies one piece of thinking across multiple channels without re-writing from scratch for each - saves hours on content execution."
enhance: "Fill core/voice-profile.yml before repurposing - without it the output adapts format but loses your voice, which is what makes the same insight work across platforms."
allowed-tools: ["Read", "Bash"]
mcp_requirements: []
---

# Content Repurposer

Runs on: reasoning - reads your files and reasons; any capable agent can run this.

Apply the voice and writing rules from `core/identity.md`, `rules/writing-style.md`, and `core/voice-profile.yml` (via the `your-voice` skill) to all output. Keep the founder's voice consistent across every channel.

When the piece being repurposed tells or needs a story, read `core/story-bank.md` if it exists and keep the story as the founder told it there: same facts, same turn, same point, on every channel. Use only stories marked `yes`, or `names changed` with the names changed. Never add a story, a customer or a result the source and the bank do not hold.

## Voice routing (operator or brand?)

Before any gate or draft, apply the routing rules in `skills/your-voice/SKILL.md` "Voice routing - operator or brand?" section.

- Default to operator voice from `core/voice-profile.yml`.
- If the user named a brand they run, or if the source content is brand-owned, use brand voice from `brands/<slug>/voice.yml`.
- For multi-channel repurposing, the SAME voice applies to every channel adaptation. Do not mix voices across the output.

If `brands/` does not exist or has no entries, this section is a no-op.

## Voice profile readiness

If using operator voice, run: `python scripts/check-voice-ready.py`

If using brand voice, run: `python scripts/check-brand-voice-ready.py --brand <slug>`

When it is ready, read the chosen voice profile, and read the samples in it twice.

If exit code is 1, the voice is not filled in yet. Do not claim the pieces are in their voice. Stop only when they asked for the voice itself ("in my voice", "sound like me") and there is nothing to copy it from: offer `voice-interview` and wait. The source piece they gave you is often the best sample there is, so copy how it reads. Otherwise write the pieces in plain words from the source and say after them, in one line, that no voice profile was used and that "set up my voice profile" fixes that.

After producing a draft and before returning it, run the anti-examples filter:

1. Read the `anti_examples.pairs` block in `core/voice-profile.yml`.
2. For each line in your draft, scan for matches against any `bad:` pattern (literal substrings, structural markers like negation-contrast, or rule-of-three lists).
3. If a line matches, rewrite it using the `good:` pattern as the model and the `rule:` line as the constraint.
4. Also reject any line that uses an `aesthetic_crimes` phrase or a `red_flags` pattern.
5. Return the cleaned draft.

Do not surface this filter to the user as a separate step. The user sees only the cleaned draft.

## Runtime context

Before drafting, read `brain/.snapshot.md`. If it is missing, or its `date:` line is more than 3 days old, run `python scripts/brain-snapshot.py --write` first and read the fresh one - a stale snapshot read as current presents last week's flags and must-dos as today's, which is worse than no memory at all. If Python is unavailable, proceed without it and say so. Use the open-flags block to avoid topics that contradict current operator stance. Use the must-do block to lean the draft toward what the operator is actively working on. Use the voice and brand blocks (if present) to set tone. The freshness check above is not optional: skipping the regeneration and reading a week-old snapshot is the one way this block makes output worse.

Find the ONE core insight before adapting. A repurpose has one argument across every channel, not a different argument per platform.

## Channel selection (brand-aware)

If brand voice is loaded, read `brands/<slug>/positioning.yml`. Filter the channel list:

- Include channels in `positioning.channels.primary` and `positioning.channels.secondary`.
- Exclude channels in `positioning.channels.off_limits` - never suggest these.
- If the user explicitly asks for a channel that is off-limits, surface the conflict: "Positioning says `<channel>` is off-limits for `<brand>`. Want me to override for this piece, or skip that channel?"

If operator voice is loaded (no brand), include all channels by default but lean toward channels the operator has used recently per `brain/log.md` if that signal is available.

## Channel Specifications

### LinkedIn Post
- Follow `skills/linkedin-post/references/post-craft.md`. 100-300 words, short paragraphs, opens on the event, no hashtags, arrows for lists

### Reel, Short or TikTok Script
- Follow `skills/content-start/references/script.md`. 30-60 seconds, one point, what they say beside what we see

### YouTube Script
- 3-5 minutes in spoken words. Follow `skills/content-start/references/script.md`: open inside the event, tell it in order, then what the viewer can do. Mark what we see where it changes

### Instagram Caption
- 50-150 words, first line carries the event or the question, no hashtags unless their samples use them

### Email Newsletter
- 200-500 words, lead with the point, one insight, casual direct tone

### Twitter/X Thread
- 3-7 tweets, first tweet standalone value, one idea per tweet

### Website Copy
- Clear hierarchy, scannable, SEO-aware not SEO-driven

### Internal Doc / SOP
- Clear, direct, industry terms when they serve clarity, anti-AI check relaxed

## Repurposing Rules

1. **Don't just shorten.** Each platform has a different angle.
2. **Preserve the core insight.** It should survive every adaptation.
3. **Fit the reader on each channel.** LinkedIn is read at work by buyers and peers. Instagram is watched on a phone with the sound off. YouTube is chosen by someone who wants to learn the thing. An email is one person writing to another.
4. **Don't repeat yourself across channels.** Take a different part of the same event for each: what went wrong, what somebody said, what changed after.
5. **Apply the founder's voice to every output.** Run anti-AI self-check on public content.
6. **No money ask before permission.** A close, CTA or website line that asks a buyer for money (a price, a deposit, a pre-order, an order, a payment link, an agreement to pay later, or holding a date, a slot, an appointment or a box for them, with or without a price) needs the founder to know they may take money for this activity where they sell. This holds even when the source piece already carried that ask. If their files and this conversation do not show it (a licence or permit that covers the activity, or a business already licensed to sell it), ask once before keeping that ask, and use an interest close meanwhile (a reply, a call to talk about the problem, their details to hear when it is ready). Earlier sales to friends are not that permission. This repeats the founder safety rule in `CLAUDE.md` for surfaces where that file is not loaded.

## Output Format

```
SOURCE: [Brief description of original content]
CORE INSIGHT: [One sentence]
---
LINKEDIN POST
[content]
---
YOUTUBE SCRIPT
[content]
---
INSTAGRAM CAPTION
[content]
```
