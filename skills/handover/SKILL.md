---
name: handover
description: Create a handovers/<topic>/ folder (decisions.md, status.md, progress.log) from the current conversation, or convert an existing single handover .md file into that format. Use when the user types /handover <topic> [existing-file], or asks to write or convert a handover.
argument-hint: <topic> [existing-handover.md]
---

# /handover <topic> [existing-file]

Read the format first: `FORMAT.md` in this skill's base directory. Follow it exactly.

1. **Where.** Folder = `<project root>/handovers/<topic>/`. The project root is the current working directory, unless the user named another. If the folder already exists, do not overwrite: read it and update it per the update rule instead, and tell the user.
2. **Source.**
   - No file given: use the current conversation: the goal, what the user decided and why, measured facts, the plan, and the current state.
   - File given: read it fully. Map it like this:
     - "Why / user's choices / Design" → Goal and design intent + decisions D1..Dn (one per real choice, with the numbers and the user's reasons; rejected alternatives if mentioned).
     - "Rules" → Rules (keep R1–R3 from FORMAT.md, then the file's rules).
     - "Measured" tables, "Facts you need" → Facts (keep tables, paths, entity ids, signs, constants verbatim).
     - "Steps" → status.md steps with "Done when" and ⛔ STOP; mark done steps ✅ using any "Results" section.
     - "Results" → status.md test results and live state; changes beyond the design → decision entries, decided by "coordinator (accepted by user at deploy)" unless the text says otherwise.
     - "Prompt (copy this)" → replaced by the resume line `/pickup <path>`.
   - Decision dates: use the date in the source; otherwise today.
3. **Every step needs a "Done when".** If the source has none, write a concrete one and mark it `(added)`.
4. Create `progress.log` with today's date line and `HH:MM coordinator: handover created from <source>`.
5. Do not delete or edit the source file.
6. Reply in at most 6 lines: the folder path, number of decisions, current step, open questions, and the resume line `/pickup <folder>`.
