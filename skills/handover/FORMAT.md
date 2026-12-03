# Handover folder format

One folder per topic: `<project>/handovers/<topic>/` with 3 files. The coordinator owns `decisions.md` and `status.md`; agents only append to `progress.log`.

## decisions.md (append-only)

```markdown
# <Topic>: decisions

## Goal and design intent
<3–6 lines: what we are building and why, the core mechanism, what "good" looks like.>

## Rules
- R1 No writes to Home Assistant, the battery, git push or any live system without the user's explicit yes. Only the coordinator does live writes.
- R2 Any change to behaviour, thresholds, margins, timing, trade-offs or design needs a decision entry here first.
- R3 Agents never edit this file or status.md; they append to progress.log.
- R<n> <topic-specific rules: secrets handling, files that must stay in sync, backups first, etc.>

## Facts (measured / verified)
<Only facts that decisions rely on: tables of measured data, signs, entity ids, constants, file paths. Mark each as measured (date, source) or assumed.>

## Decisions

### D1 — <short title>  (2026-12-03, decided by: user | coordinator)
- **Decision:** <what, with the exact numbers>
- **Why:** <user's reasons + evidence/numbers>
- **Rejected:** <alternative — why not>; <alternative — why not>

### D2 — ... (replaced by D5)
<A reversed decision is never deleted: add "(replaced by D<m>)" to its heading and write D<m> as a new entry.>
```

## status.md (rewritten each update, max ~1 screen ≈ 50 lines)

```markdown
# <Topic>: status (updated 2026-12-03 21:10)

**Resume:** `/pickup <project>/handovers/<topic>`

## Where we are
Done: 1–3 · In progress: 4 (executor) · Next: 5

## Steps
1. ✅ <title> — Done when: <check>. Result: <one line>
2. ✅ ...
4. 🔄 <title> — Done when: <concrete, checkable condition>
   ⛔ STOP: report pass/fail per scenario, wait for user.
5. ⏳ <title> — Done when: ...
   ⛔ STOP: wait for explicit "deploy".

## Open questions
- <question> (for user | for coordinator)

## Test results
<one line per suite: N passed, M failed (pre-existing: x, new: y), date>

## Live state
- Deployed: <what, when, md5/version> · Not deployed: <drafts path>
- Backups: <name, path, encrypted?>
- Monitoring: <what to watch, until when>
```
Step markers: ✅ done · 🔄 in progress · ⏳ pending · ⛔ STOP point · ❌ failed/blocked.
Each step names exact paths, commands and entity ids, so an executor on Sonnet can carry it out without asking.

## progress.log (append-only, one line per event)

```
2026-12-03
20:41 coordinator: dispatched step 4 to executor
20:43 executor step 4: started, drafts copied to config/
20:52 executor step 4: 123 passed, 2 failed; DESIGN QUESTION hysteresis
20:55 coordinator: D7 added (release at day_min+3), step 4 re-dispatched
```
Write a date line when the day changes. Lines are short (≤ ~15 words after the prefix).

## Update rule (coordinator)
- Rewrite `status.md` after every finished step, agent report, ⛔ STOP, deploy, or answer that changes the state.
- Append to `decisions.md` whenever the user or the coordinator decides something about behaviour or design, including casual remarks ("ok do 55%", "skip the sweep"). When unsure whether it is a decision, ask the user in one line.
- Implementation fixes (bugs, races, queues, test code) are not decisions; mention them in status.md only.
