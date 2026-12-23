---
description: Find work you cannot find. Say "where is my work", "where did that go", "where did you save it", or run /founder-os:where. Answers with the project and folder in your own words instead of a list of paths, says plainly whether a second copy exists anywhere, and names any folder that would be gone tomorrow if this laptop died. Read-only - it opens nothing and moves nothing.
argument-hint: "[what you are looking for]"
---

Run the `where` skill.

Looking for: $ARGUMENTS

Use the input rules in `skills/where/SKILL.md`. Run `python scripts/where.py --days 14` and match names locally, or pass an approved UTF-8 file using `--query-file state/search.txt`. Never interpolate search terms or paths into a shell command. Widen the window if needed. Mention any unprotected work. Offer to open the matching folder on confirmation using the skill's safe path procedure.

Never explain the folder architecture to someone who has just told you they cannot find their work.
