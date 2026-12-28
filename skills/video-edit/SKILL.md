---
name: video-edit
description: >
  Turn one recording of you talking into captioned clips you can post, on your own laptop, with no editing app and no paid service. Say "edit this video", "cut this recording into clips", "make shorts from this", "make a reel from this talk", "caption this video", "clip my talk", or "what can my laptop do for video". It checks what your machine can do, reads every word you said with its time, proposes the clips as a short table for your yes, then cuts on your words, burns in captions in your brand colours, sets the loudness and measures the result. Only words you said can be kept, the recording itself is never changed, and nothing is posted. Talking clips only: no graphics, no music and no stock footage yet, and it says so.
why: "A founder records ten minutes on a phone and nothing happens, because the next step is an editing app, a subscription or a person to pay. Everything between the recording and a clip that can be posted is a cut, a caption and a volume level, and a laptop does all three for free once something knows which words to keep."
enhance: "Record in one go, say each point as a full sentence, and pause before you start again after a mistake. Fill `core/story-bank.md` and `core/brand-profile.yml` first: the story bank tells the cut what the clip is for, and the brand profile gives the captions your colours and font."
summary: "One recording in, captioned clips out, cut on your own words."
allowed-tools: ["Read", "Write", "Edit", "Bash", "Glob"]
mcp_requirements: []
---

# Video Edit

Runs on: local-exec - runs `scripts/content_kit.py` against files on your machine. A surface that cannot run a script (claude.ai chat, a browser LLM) can still do the paper edit below from a transcript you paste, and says that no clip was made.

One script does the work: `scripts/content_kit.py`. This skill decides what to keep and why. The script cuts, captions, levels and measures. Use the Python spelling setup found (`python`, `python3` or `py -3`).

## 1. Check the machine first, and say the level

Run `python scripts/content_kit.py system --write` before anything else, every time. It reports one of three levels and saves the result to `state/content-kit.json`. Say the level in one line before you plan any work.

| Level | What is installed | What you can do for the founder |
|---|---|---|
| 0, words | no ffmpeg | The paper edit only: read a transcript they paste, choose the lines, write the script, the captions as text and a shot list. No clip is made. Say so. |
| 1, cut | ffmpeg | Trim, join and reshape by time, level the sound, run the checks. No words with times, so the founder gives the in and out seconds, and captions are not made. |
| 2, cut and caption | ffmpeg and faster-whisper | The whole path below. |

When a tool is missing, the script prints the one command that brings it, `python scripts/get_tools.py get ffmpeg` or `get words`. Offer it, say that it is free, what it adds and how big the download is, and wait for a yes before running it. Run it in the background and wait, because a download can outlast a normal command. It checks each file before using it and puts it in `~/.founder-os/tools`, where this kit sees it at once. If a tool does not arrive, pass on the reason it gives. Never describe work at a level the machine is not at.

Reading the words uses a speech model that faster-whisper downloads once, the first time it runs. Say this before the first transcribe. It is the only time this skill uses the network, and the recording itself never leaves the machine.

## 2. Send the request to the right place

| The founder wants | Goes to |
|---|---|
| A script or an outline to record from | `skills/content-start/references/script.md`, then come back with the recording |
| A caption or a post to go with the clip | `content-repurposer` after the clip is made |
| Clips from a recording of them talking | this skill |
| Graphics, animation, music, stock footage, several cameras, screen recordings stitched in | not built here. Say so plainly. The clip this skill makes is a clean base an editor or an editing app can finish. For a full outside video tool, read `rules/outside-capability.md`. |
| Posting or scheduling | nobody. The founder posts. |

## 3. The reason, before any cut

Read the active business's `user/preferences/<business>/general.json` and `video.json` when present. Use the video overrides for pacing, caption style, sound and exclusions. Show how the proposed cut follows them. Keep unsupported effects in the edit notes. For a trailer, product demonstration, event or testimonial, use `skills/content-start/references/production.md` for the shot and sound plan before choosing a tool. After export, offer the local review route there. A request for feedback never authorizes publishing.

Ask one question if the answer is not already in the conversation: "What is this clip for, and who should it reach?" Then read `core/story-bank.md` (the why, and any story this recording tells) and `core/identity.md` positioning. A clip with no reason is a pile of sentences. If the story bank is empty, say so in one line, offer `story-interview` for later, and carry on.

## 4. Read the recording

```
python scripts/content_kit.py probe "<recording>"
python scripts/content_kit.py transcribe "<recording>" --out content/video/<slug>/words.json
python scripts/content_kit.py lines content/video/<slug>/words.json
```

`<slug>` is a short name for this recording. The recording stays where the founder keeps it. Read the numbered lines. If `probe` says there is no sound track, stop and say so.

Read the lines as an editor would:

- Find the restarts and the false starts ("let me say that again", a sentence begun twice). They are never kept. The `lines` command ends with a list of words said twice close together. Each one is a place to check, because a person also repeats a line on purpose.
- Find the strongest single line. It usually opens the clip, even when it was said late.
- Check names, numbers and product words against `context/names.md` and the founder's files. A word the transcriber heard wrong is fixed in the plan's `fixes`, never by changing what was said.

## 5. The paper edit: show it, get a yes

Propose one to three clips. For each, show a short table in chat and nothing else: the clip's name, its length, and the lines in the order they will play, in the founder's own words. Say in one sentence why this clip serves the reason from step 3.

Rules for choosing:

- One point to a clip. If it makes two points, it is two clips.
- Open on the line a stranger would stop for. Do not open on a greeting or on their name.
- Keep whole sentences. A line cut in the middle of a thought reads as a mistake.
- End on a line that lands. Cut the trailing "so yeah".
- You may reorder lines. You may never join words from two places to make a sentence they did not say.
- Keep every limit they put on a claim. If they said "up to", "about", "last year" or "in two of the shops", that word stays in the cut and in any text on screen. A cut that drops it makes a bigger claim than they made.
- When they say the same line twice, listen to both. The later one is usually cleaner. The earlier one sometimes has the energy.
- Aim for 20 to 60 seconds for a tall clip unless they ask otherwise.

Wait for a yes on the table. This is the first of two approvals. A changed line means a changed table and a new yes.

## 6. Write the plan and cut

Write `content/video/<slug>/plan.json`:

```json
{
  "source": "<path to the recording>",
  "words": "words.json",
  "shape": "9x16",
  "look": {"font": "", "text": "#FFFFFF", "edge": "#000000"},
  "fixes": {"wrong": "right"},
  "clips": [
    {"name": "short-name", "keep": ["12", "3-5", "9"]}
  ]
}
```

- `keep` holds line numbers from step 4, in playing order. A run is `"3-5"`. For a cut inside a line use `{"from_word": 40, "to_word": 52}` with word numbers from `words.json`.
- `shape` is `9x16` (tall, for reels and shorts), `16x9`, `1x1`, `4x5` or `source`. A wide recording cut to tall is cropped from the middle. If they stand off-centre, set `"crop_x"` on the clip from 0 (left) to 1 (right).
- `look` comes from `core/brand-profile.yml` when it has real values: `fonts.primary.family` for `font` when that font is installed on this machine, a light brand colour for `text`, a dark one for `edge`. With no brand profile, leave the defaults and say the captions are plain white.
- At level 1 there is no transcript. Leave `words` out of the plan and give each keep item as seconds, `{"s": 12.0, "e": 31.5}`. The clip is cut as given, with no captions.
- Long pauses inside a kept line are cut by default. Set `"tighten": false` on a clip where the pause is the point.

Then:

```
python scripts/content_kit.py cut content/video/<slug>/plan.json
```

Each clip lands in `content/video/<slug>/out/` with its captions as an `.srt` file beside it, a record of the cut, and the result of the check. The cut prints the words each clip says. Read them against the table the founder approved. A difference is a fault to fix before they see it.

## 7. Check, look, then hand over

The cut runs the check itself. To run it again: `python scripts/content_kit.py check "<clip>"`.

- A FAIL is fixed before the founder sees the clip. Change the plan and cut again.
- A WARN is read and either fixed or said to the founder in one line.
- Then make the frame sheet and look at it yourself: `python scripts/content_kit.py sheet "<clip>"`, and open the picture. Look for a caption across a face, a head cut off by the crop, and a caption that runs off the edge. Move the captions with `"caption_at"` in `look` (0 is the top, 1 is the bottom) or fix `crop_x`, and cut again.

Then hand over, in this order: where the clip is, what it says, what the check measured, and what nobody has judged. The check cannot watch or listen. Say plainly: "I have measured this clip and looked at twelve frames. I have not watched it or heard it. Play it on your phone with the sound on before you post it." That is the second approval, and it is theirs.

Two rounds of notes at most on one clip. If a third is needed, the paper edit was wrong: go back to step 5.

## Three passes, one skill

Planning, cutting and checking are kept apart on purpose, as `rules/outside-capability.md` describes. Step 5 only proposes. Step 6 cuts only what was approved. Step 7 changes nothing and reports. When clips become a weekly job, say "hire an editor" and the `hire` skill turns this into a seat with its own charter.

## What stays private

- The recording, the transcript and the clips stay in this folder. Nothing is uploaded.
- Recordings and clips are large. On an install with version history they are kept out of it by the gitignore, and the plan, the transcript and the check results are kept in.
- Anyone else who appears or is named in a recording has not agreed to be posted. Ask before a clip with another person in it is made.

## What this skill does not do

- No graphics, titles, music, sound effects, stock footage or colour work. It makes clean talking clips.
- It does not find a face. A tall crop is taken from the middle unless you set `crop_x`.
- It does not judge delivery, light or sound quality beyond what the check measures.
- It does not post, schedule or send.
- It has been run by us on one Windows laptop, with the words read on the processor. It has not yet been run by us on a Mac, on Linux, or with the words read on a graphics card. If a step fails, say what failed and show the output.
