# Handover folder format

One folder per topic: `<project>/handovers/<topic>/` with 5 files: `decisions.md`, `status.md`, `progress.log`, `live-checks.md`, `retro.md`. With automated tests, also `verify.json` + generated `verification.md` (committed; made by `/verify <topic folder>`). The coordinator owns `decisions.md`, `status.md`, `live-checks.md` and `retro.md`; agents only append to `progress.log`.

## decisions.md (append-only)

Active decisions are the topic's requirements: each states behaviour that must hold, together they must not contradict each other (or the Rules and Standing preferences), and each is verifiable (its Verify line). Before a new decision is written, the coordinator checks it against the active ones (orchestrate: Decisions update rule).

```markdown
# <Topic>: decisions

## Goal and design intent
<3–6 lines: what we are building and why, the core mechanism, what "good" looks like.>

## Rules
- R1 No writes to Home Assistant, the battery, git push or any live system without the user's explicit yes. Only the coordinator does live writes.
- R2 Any change to behaviour, thresholds, margins, timing, trade-offs or design needs a decision entry here first.
- R3 Agents never edit this file or status.md; they append to progress.log.
- R<n> <topic-specific rules: secrets handling, files that must stay in sync, backups first, etc.>

## Standing preferences (optional)
- <e.g. "No new HA backup for redeploys of the same package."> Not approvals: every live write still needs an explicit yes; the coordinator just stops proposing what a preference rules out.

## Facts (measured / verified)
<Only facts that decisions rely on: tables of measured data, signs, entity ids, constants, file paths. Mark each as measured (date, source) or assumed.>

## Decisions

### D1 — <short title>  (2026-12-03, decided by: user)
- **Decision:** <what, with the exact numbers>
- **Why:** <user's reasons + evidence/numbers>
- **Rejected:** <alternative — why not>; <alternative — why not>
- **Verify:** auto: HA tests tagged d1 (<what they prove>) · live: L2

### D4 — ...  (2026-12-05, decided by: user)
- **Decision:** ...
- **Amends:** D1 — <what changes, e.g. "in winter the floor is 15% instead of 20%">  (or `Relates to: D1` when compatible)
- **Why:** ...
- **Rejected:** ...
- **Verify:** ...

### D2 — ... (replaced by D5)
<A reversed decision is never deleted: add "(replaced by D<m>)" to its heading and write D<m> as a new entry. Its Verify line becomes `retired — replaced by D<m>`; its tests are retagged or retired in the same step.>
```

Optional link lines: `- **Amends:** D<k> — <what changes>` (narrows, extends or makes an exception; D<k> stays active) and `- **Relates to:** D<k>` (same subject, compatible). Two active decisions on the same subject without such a link, or a contradiction between them, is a conflict: resolve it with the user.
Every decision has a `- **Verify:**` line, one of: `auto: <suite> tests tagged d<N> (<what>)`, `live: L<n>`, `by inspection — <how>`, `retired — replaced by D<m>`; combine with ` · `.
Behaviour choices are `decided by: user` (or `coordinator (accepted by user at <when>)` for changes the user accepted afterwards). Never "decided by: coordinator" for behaviour: ask the user first. Implementation details are the coordinator's call and need no entry.

## Code tags, test names and live-checks.md

**Code tags** link code to decisions: `@D<n>` in a comment where the behaviour or number lives, with a few words: `# @D7 release at day_min+3`, `// @D5 @D8 next ring time`. In HA automations or scripts that may be edited in the UI (which strips comments), put the tag in the `description:` field. Tag each automation/script/function that implements a decision and each threshold, margin or time constant; leave plumbing untagged. Code is tagged when it is written or touched (no backfill), so older code may have no tags. Never leave a tag of a retired decision. `/verify` lists tag locations per decision when verify.json has `code` globs.

Decision ids in tests are leading tokens after `test_`: `test_d7_d8_s8_late_save_...` (Python), `test_d5_nextRing...` (Swift). `d0` = deliberately unlinked. Never tag a retired decision.

`live-checks.md` (coordinator-owned), one row per live or manual check. ⚠️ = open / inconclusive: it stays until resolved.

```markdown
# <Topic>: live and manual checks

| Id | Date | Decisions | Check | Result | Evidence |
|---|---|---|---|---|---|
| L1 | 2026-12-04 23:33 | D2 D3 D7 | Alarm saved 2 min ahead: late pre-heat runs at once at 21 °C | ✅ | HA: last_triggered 23:33:26, target 21.0 |
| L4 | 2026-12-04 23:43 | D8 | Timer ends exactly at the alarm time | ⚠️ | tado data not refreshed yet; not confirmed |
```
Result: ✅ pass · ❌ fail · ⚠️ open.

## status.md (rewritten in full each update, no piecemeal edits; max ~1 screen ≈ 50 lines)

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

## Verification
Matrix: verification.md (`/verify <folder>`). Open live checks ⚠️: L4 (D8), ...

## Live state
- Deployed: <what, when, md5/version> · Not deployed: <drafts path>
- Backups: <name, path, encrypted?>
- Monitoring: <what to watch, until when>
```
Step markers: ✅ done (only if every decision it touches has passing evidence, or is by inspection / retired) · 🔄 in progress · ⏳ pending · ⛔ STOP point · ❌ failed/blocked.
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

## retro.md (append-only, coordinator only; input for /review-workflow)

How the *work* went, not what was built. One line per process event, so a review after several `/clear`s still knows what happened.

```markdown
# <Topic>: retro

| Date | Step | Kind | What happened | Rule / skill |
|---|---|---|---|---|
| 2026-12-10 18:57 | 21 | correction | User: "we dont need an opslaan button"; plan had kept it | Behaviour interview |
| 2026-12-10 19:05 | — | slip | status.md patched with sed instead of rewritten | orchestrate: Keeping files current |
| 2026-12-10 19:00 | 21 | worked | Executor got it right first time; brief listed exact helper ids | Dispatching |
```
Kind: `correction` (user corrected the coordinator) · `slip` (a rule was skipped, caught later) · `sent-back` (agent report rejected, why) · `assumption` (wrong assumption found) · `inconclusive` (check could not decide) · `friction` (tool/permission/device trouble that cost time) · `worked` (something worth keeping). `Reviewed` marks a review (`/review-workflow`): `| <date> | — | reviewed | <n> lines reviewed, plugin <version> | — |`.

## Update rule (coordinator)
- Rewrite `status.md` after every finished step, agent report, ⛔ STOP, deploy, or answer that changes the state.
- Append to `decisions.md` whenever the user or the coordinator decides something about behaviour or design, including casual remarks ("ok do 55%", "skip the sweep"). When unsure whether it is a decision, ask the user in one line.
- Update `live-checks.md` when a check is done or an open ⚠️ is resolved.
- Append to `retro.md` when a process event happens (see its Kinds), at the moment it happens.
- Implementation fixes (bugs, races, queues, test code) are not decisions; mention them in status.md only.
