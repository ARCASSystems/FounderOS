---
name: content-start
description: >
  Set up my content system, change my content editor, help me with content, turn an idea into a week of posts, plan a film, edit a recording, design a carousel, review a draft, or open my review queue. Use my approved voice and stories. Route to the appropriate writing skill, video-edit or a local review with no publishing.
why: "A founder doing their own marketing has the idea but not the patience to learn six content skills. This is the one entry that turns one idea into the format they actually need and makes sure it sounds like them, not like generic AI."
enhance: "Set your voice profile first (say 'set up my voice profile'). With it, every draft sounds like you wrote it; without it, the writing falls back to safe anti-AI defaults that read clean but generic."
summary: "Bring one idea; the OS makes it sound like you and aims it at the channel you want."
allowed-tools: ["Read", "Bash"]
mcp_requirements: []
---

# Content Start

Runs on: reasoning - this skill reads whether the OS knows your voice and routes you to the writing skill that produces the content. It does not write the content itself and it never publishes. On a read-only or cloud surface, it explains the same route without claiming a draft was saved.

This is the front door to content. You have one idea: a lesson, a story, an opinion, a customer message that needs answering. Underneath that one idea sit several outcomes: a single post, that idea stretched across LinkedIn, Instagram, YouTube and email, a full campaign, or a reply to something a customer sent you. This skill makes sure the OS knows your voice, then aims the idea at the outcome you want.

The principle: do more for you than you asked, and never publish a word in a voice that is not yours. If the OS does not yet hold your voice, it still drafts from what you told it, in plain words, and says after the draft that capturing your voice would make the next one read like you.

## Choose the right starting point

For "install my content engine", "set up my content system", switching editors or trying the first sample, start with `references/first-sample.md`. Produce the sample through the relevant skill. The founder can choose an external editor even when the local kit is available. A missing voice profile need not block a clearly marked trial draft.

For a team or a lasting style, use hire and its set-up-work guide. For a visual brief, video, carousel or review, follow `references/production.md` beside this file. For a review request go directly to review. Skip the writing interview and the routing question below when the outcome is known.

## The outcomes behind one idea

| You want | What it means | Where it routes |
| --- | --- | --- |
| **One post** | a single strong post in your voice | `linkedin-post` |
| **A week of it** | the same idea adapted across your channels | `content-repurposer` |
| **A campaign** | a sequenced, funnel-aware run of posts toward one goal | `campaign-from-theme` |
| **A reply** | answer an incoming review, DM, or message in the right voice | `review-responder` |
| **A script** | what you say on camera, beside what the viewer sees | `references/script.md` beside this file |
| **A video** | clips cut from a recording of you talking, captioned | `video-edit` |

Not sure which? Say "just make the post" and the OS runs `linkedin-post` first (the cheapest, most immediately useful), then names what repurposing and a full campaign would add, so you choose with a real draft in front of you.

## Read the state before routing

The route is only as good as what it knows. Before choosing, read `brain/.snapshot.md`. If it is missing, or its `date:` line is more than 3 days old, run `python scripts/brain-snapshot.py --write` first and read the fresh one. The open-flags block tells you what is stuck, the must-do block tells you what this week is actually about, and the patterns block tells you what keeps happening - a front door that routes without them is a cold start at the exact moment the user is deciding whether this OS knows them. If Python is unavailable, route from the files you can read and say so.

## The flow

### 1. Check the voice first

Before drafting anything, check whether the OS holds your voice:

- Does `core/voice-profile.yml` exist with real values, not template placeholders? Are you writing for yourself or for a brand you run (is there a `brands/<slug>/voice.yml`)?
- **No voice profile**: draft anyway from what they gave you, in plain words. After the draft, say in one line that no voice profile was used and offer `voice-interview`. When they asked for their own voice by name and there is nothing to copy it from, offer the interview first.
- **Brand content**: if the idea is for one of their brands rather than their personal voice, route the voice through `brand-voice-interview` output instead.

Branch on what you actually find. Do not assume the voice is set.

Then check what they have to say. Read `core/story-bank.md`:

- **It holds a why and at least one story:** use them. Pick the story whose "What it shows" line fits this idea and offer it in one line: "You told me about S2. It makes this point. Use it?" Only stories marked `yes` or `names changed` may go into anything that leaves the machine, and `names changed` means the names are changed.
- **It holds the why and no stories:** carry on, and say once that three stories would give every draft something of theirs to stand on (`story-interview`).
- **It is missing or all `[NOT SET]`:** say so in one line and offer `story-interview`. If they want the draft now, write it and say it has no story of theirs in it.

Never invent a story, a customer or a result to fill the gap.

### 2. One honest disclaimer

Before routing, say one true thing and only one:

> I can draft this in your voice and aim it at any channel, but I do not publish it for you, and without your voice profile it will read clean but generic. Tell me the outcome you want, one post, a week of content, a full campaign, or a reply, and I will draft it. Publishing stays your hand on the button.

Never imply the OS posts on your behalf or already knows your voice when it does not.

### 3. Route to the outcome

- **One post** -> `linkedin-post`, which writes algorithm-aware in your voice and reads recent themes from your brain layer. For an Instagram or Facebook caption, follow `skills/linkedin-post/references/post-craft.md` and write it here.
- **A week of it** -> `content-repurposer`, which takes one piece and adapts it across LinkedIn, Instagram, YouTube, email, and more, each in the right shape for the channel.
- **A campaign** -> `campaign-from-theme`, which gates on five funnel questions (speaker, objective, audience, channels, success metric) before drafting a sequenced run. It will not draft until those are answered, by design.
- **A reply** -> `review-responder`, which asks whose voice (yours or a brand's) and drafts the reply with the right channel and posture.
- **A script** -> `references/script.md` beside this file. A reel, a short, or anything they will say on camera. Follow it and write the script here.
- **A video** -> `video-edit`, which checks what this machine can do, reads every word of a recording with its time, shows the clips as a table for a yes, then cuts, captions and measures them. It needs a recording of them talking. If they have none yet, write the script first and tell them to come back with the recording.

Follow the skill you route to for the actual run. Apart from a script or a caption, this skill hands off and does not write the content itself. Every writing skill calls `your-voice` internally to hold the line on tone, so you do not invoke it separately.

### 4. Deliver the path, not a file dump

When the routed skill finishes, frame the result as the path from one idea to a week of presence: here is the post, here is the same idea on your other channels, here is the next one. Do not just hand over a draft and stop.

### 5. Offer more than they asked

After delivering, name the outcomes they did not pick, in one line each. "You came for one post. The same idea is a week of content across your channels, and a campaign if you want it to build to something. Want either?" Invite, never gate. If they say no, stop cleanly.

### 6. No voice in a vacuum

This is a rule, not a preference: never claim a draft is in their voice when it is not. If the voice profile is missing or template-filled, the draft still gets written, and the line after it says no voice profile was used. A founder's content is their reputation, so they need to know what they are reading before they post it.

## Honest positioning (say this, do not oversell)

Lead with the defensible truth: the content is drafted in your voice from your own ideas, with no extra service or key, and you publish it yourself so nothing goes out that you did not approve. The voice profile is what makes it yours rather than generic.

Be honest about the limits: the OS drafts, it does not schedule or auto-post, it does not run analytics on what performed, and it does not invent engagement numbers. It turns your idea into channel-ready drafts. The publishing, the timing, and the reading of results stay with you.

## When NOT to use

- When the user already named the format ("write me a LinkedIn post", "repurpose this for Instagram", "reply to this review") - route straight to that skill; the front door is for the open-ended "I have an idea, help me post it".
- To auto-publish or schedule. The OS drafts; it does not post.

## Files this skill routes to

- `skills/linkedin-post/SKILL.md` - a single algorithm-aware post in your voice.
- `skills/content-repurposer/SKILL.md` - one piece adapted across every channel.
- `skills/campaign-from-theme/SKILL.md` - a sequenced, funnel-gated campaign.
- `skills/review-responder/SKILL.md` - replies to incoming reviews, DMs, and messages.
- `skills/content-start/references/script.md` - what to say on camera, for a reel, a short or a longer video.
- `skills/video-edit/SKILL.md` - captioned clips cut from a recording of you talking, on your own laptop.
- `skills/story-interview/SKILL.md` - capture your why and your true stories into `core/story-bank.md`.
- `skills/voice-interview/SKILL.md` - capture your personal writing voice into `core/voice-profile.yml`.
- `skills/brand-voice-interview/SKILL.md` - capture a brand's voice for brand content.
- `skills/your-voice/SKILL.md` - the voice rules every writing skill applies internally.
- `skills/content-pack.md` - the pack manifest, with the full member map.
