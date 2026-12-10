---
name: pickup
description: Resume work on a topic from its handovers/<topic>/ folder after /clear or in a new session. Reads decisions.md, status.md and the tail of progress.log, summarizes in 5 lines, then continues as /orchestrate. Use when the user types /pickup <topic folder>.
argument-hint: <topic folder, e.g. handovers/marstek-winterbuffer>
---

# /pickup <topic folder>

1. Read `<folder>/decisions.md` and `<folder>/status.md` in full, `tail -15 <folder>/progress.log`, and `<folder>/live-checks.md` and `<folder>/verification.md` if present (note ⚠️ open checks and ⚠️/❌ decisions).
2. Check for agents still running from before (if any are listed). Do not re-dispatch a step marked 🔄 until you have checked whether its work landed (look at the files/diff, and the last progress.log lines). If it did not land, mark it ⏳ again.
3. **Stale status check.** Rewrite status.md in full (orchestrate rules) before summarizing if any of these holds: it is longer than ~40 lines; it has more than one "Next:"; an open question is already answered by a ✅ row in live-checks.md or a decision; Live state describes something the newer files contradict (e.g. an install or deploy logged later). Append `HH:MM coordinator: status.md rewritten at pickup (stale)` to progress.log.
4. **Decision conflict check.** Scan the active decisions (not "replaced by") for pairs that touch the same subject (entity, threshold, timing, trigger, mode) and contradict each other, or overlap without an `Amends:` / `Relates to:` link. Do not fix them yourself: put each as an open question for the user in status.md ("D3 vs D9: <how they clash>") and mention it in summary line 4.
5. Summarize in exactly 5 lines, one line each, no sub-bullets or nested lists (detail stays in status.md):
   1. Goal (one line).
   2. Done so far.
   3. Current / next step and its "Done when".
   4. Open questions (incl. ⚠️ open live checks) or the ⛔ STOP we are waiting at.
   5. Live state (what is deployed, what is monitored).
6. Then continue as **/orchestrate** for this folder: read and follow `../orchestrate/SKILL.md` relative to this skill's base directory (skip its "Start" summary; you just gave it). If the next step needs no user input, dispatch it now.
