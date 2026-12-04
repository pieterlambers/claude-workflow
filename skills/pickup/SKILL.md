---
name: pickup
description: Resume work on a topic from its handovers/<topic>/ folder after /clear or in a new session. Reads decisions.md, status.md and the tail of progress.log, summarizes in 5 lines, then continues as /orchestrate. Use when the user types /pickup <topic folder>.
argument-hint: <topic folder, e.g. handovers/marstek-winterbuffer>
---

# /pickup <topic folder>

1. Read `<folder>/decisions.md` and `<folder>/status.md` in full, `tail -15 <folder>/progress.log`, and `<folder>/live-checks.md` and `<folder>/verification.md` if present (note ⚠️ open checks and ⚠️/❌ decisions).
2. Check for agents still running from before (if any are listed). Do not re-dispatch a step marked 🔄 until you have checked whether its work landed (look at the files/diff, and the last progress.log lines). If it did not land, mark it ⏳ again.
3. Summarize in exactly 5 lines:
   1. Goal (one line).
   2. Done so far.
   3. Current / next step and its "Done when".
   4. Open questions (incl. ⚠️ open live checks) or the ⛔ STOP we are waiting at.
   5. Live state (what is deployed, what is monitored).
4. Then continue as **/orchestrate** for this folder: read and follow `../orchestrate/SKILL.md` relative to this skill's base directory (skip its "Start" summary; you just gave it). If the next step needs no user input, dispatch it now.
