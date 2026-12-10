---
name: review-workflow
description: Review how a coordinator working session went (process, not product) for a topic in handovers/<topic>/, across one or more /clear cycles, and propose concrete changes to the coordinator plugin's skills and agents. Use when the user types /review-workflow <topic folder>, or asks to review/retro how the coordinator, executor or scout workflow went.
argument-hint: <topic folder> [since: date or "last review"]
---

# /review-workflow <topic folder> [since]

Goal: find where the workflow (coordinator, executor, scout, handover files) cost time or went wrong, and turn that into small, concrete edits to this plugin. Not a review of the product code.

## 1. Gather (period = since the last `reviewed` row in retro.md, or the `since` argument, or today)
1. `<folder>/retro.md`: all rows in the period. Primary source. If missing, say so and rely on the rest.
2. `<folder>/progress.log` in the period: look for sent-back reports, re-dispatches, BLOCKED, DESIGN QUESTION, long gaps, repeated steps.
3. `git log --since=<start> --stat -- <folder>` in the project: how often status.md was rewritten vs patched, decisions added, steps reopened.
4. `<folder>/status.md` and `live-checks.md` now: rule checks (≤ ~1 screen, one "Next:", no answered open questions, ⚠️ checks that stayed open).
5. **Transcripts, only when a retro/progress line needs context** (they survive /clear): `~/.claude/projects/*/*.jsonl` modified in the period that contain the topic folder path (`grep -l`). Never read a whole file: `grep -n` for the event's words or time and read a few lines around it (large files: `jq -c 'select(.type=="user")'` piped to `grep`). Quote at most a short phrase. Never copy secrets/tokens found there.

## 2. Analyse
For each event: what happened → which rule/skill was involved (`skills/<name>/SKILL.md`, `agents/<name>.md`, `FORMAT.md`) → cause: rule missing, rule unclear, rule present but not followed (and why: too long, buried, conflicts with another rule or with the host app's own instructions) → does it recur?
Also note what worked and should stay. Read the plugin files you blame before proposing a change.

## 3. Report (≤ ~25 lines)
- Period, sources used (retro rows n, progress lines n, transcripts opened n).
- Findings, most costly first: event(s) · cause · proposed edit (file + one-line wording). Mark "followed fine" items briefly.
- Things that are project-side, not plugin-side (e.g. a project still on its own scripts): list separately.
- Ask the user which edits to apply. Apply only after their yes; then bump the patch/minor version in `.claude-plugin/plugin.json`, add a "What's new" entry in README.md, commit. Push only after a separate explicit yes.

## 4. Close
Append to `<folder>/retro.md`: `| <date> | — | reviewed | <n> lines reviewed, plugin <version after edits> | review-workflow |` so the next review starts from here.
