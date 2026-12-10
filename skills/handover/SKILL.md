---
name: handover
description: Create a handovers/<topic>/ folder (decisions.md, status.md, progress.log, live-checks.md, retro.md) from the current conversation, or convert an existing single handover .md file into that format. Use when the user types /handover <topic> [existing-file], or asks to write or convert a handover.
argument-hint: <topic> [existing-handover.md]
---

# /handover <topic> [existing-file]

Read the format first: `FORMAT.md` in this skill's base directory. Follow it exactly.

1. **Where.** Folder = `<project root>/handovers/<topic>/`. The project root is the current working directory, unless the user named another. If the folder already exists, do not overwrite: read it and update it per the update rule instead, and tell the user.
2. **Source.**
   - No file given: use the current conversation: the goal, what the user decided and why, measured facts, the plan, and the current state. If the plan came from plan mode (approved via ExitPlanMode), use it as the source.
   - File given: read it fully. Map it like this:
     - "Why / user's choices / Design" → Goal and design intent + decisions D1..Dn (one per real choice, with the numbers and the user's reasons; rejected alternatives if mentioned).
     - "Rules" → Rules (keep R1–R3 from FORMAT.md, then the file's rules).
     - "Measured" tables, "Facts you need" → Facts (keep tables, paths, entity ids, signs, constants verbatim).
     - "Steps" → status.md steps with "Done when" and ⛔ STOP; mark done steps ✅ using any "Results" section.
     - "Results" → status.md test results and live state; changes beyond the design → decision entries, decided by "coordinator (accepted by user at deploy)" unless the text says otherwise. Behaviour choices are never recorded as "decided by: coordinator".
     - "Prompt (copy this)" → replaced by the resume line `/pickup <path>`.
   - Decision dates: use the date in the source; otherwise today.
   - Every decision gets a `- **Verify:**` line (see FORMAT.md); if unknown yet, write the intended one (`auto: ... tagged d<N>`, `live: L<n>`, `by inspection — <how>`).
   - **Behaviour interview:** if the source leaves behaviour unsettled, interview the user in one round before finalising, using the edge-case checklist in `../orchestrate/SKILL.md` (Behaviour interview). Record the answers as decisions, decided by user.
3. **Every step needs a "Done when".** If the source has none, write a concrete one and mark it `(added)`.
4. Create `progress.log` with today's date line and `HH:MM coordinator: handover created from <source>`. Create `live-checks.md` (header + empty table, or rows from the source's live results). Create `retro.md` (header + empty table, or rows for corrections/slips visible in the source conversation). If the topic has automated tests, note in status.md that `/verify <folder>` makes `verification.md`.
5. Do not delete or edit the source file.
6. **Memory pointer.** If this session has an auto-memory directory, write a small memory file (per that system's rules) and add one line to its `MEMORY.md` index: topic, folder path, resume command `/pickup <folder>`, one-line state. Update that line whenever status.md → Live state changes (deploy, install, live check, values left behind) and when the topic is done (see /orchestrate).
7. Reply in at most 6 lines: the folder path, number of decisions, current step, open questions, and the resume line `/pickup <folder>`.
