---
name: verify
description: Run a topic's test suites and regenerate handovers/<topic>/verification.md, tracing every decision (D<n>) to its tests and live checks. Use when the user types /verify <topic folder>, or after a step that changed tests or behaviour.
argument-hint: <topic folder>
---

# /verify <topic folder>

Run `python3 -I <skill base>/verify.py <topic folder>` (`<skill base>` = this skill's directory).

- Reads `<folder>/decisions.md`, `<folder>/live-checks.md` (optional) and `<folder>/verify.json`.
- Runs every suite from verify.json (never stops on a failing suite), parses the results, writes `<folder>/verification.md`.
- `--no-run`: do not run the suites, only regenerate from the existing result files.
- `--strict`: exit 1 if any decision is ❌ (default exit 0).
- `--config <path>`, `--out <path>`: other verify.json / output file (for tests).
- Slow suites: run it with `run_in_background` and wait for the notification.

## Summary line
`D: n ✅ · n ❌ · n ⚠️ · n inspection · n retired · n no evidence · warnings n`
Show it to the user. Read the Warnings section of verification.md when warnings > 0 or any ❌ / ❗.

## Statuses
- retired: heading says `(replaced by D<m>)` or Verify starts with "retired".
- ❌: a linked test or live check failed.
- inspection: Verify says "by inspection" and no tests are linked.
- ⚠️ open: a live check is open, or Verify says `auto:` but no automated result was found.
- ✅: at least one passing test or live check, nothing failing or open.
- ❗ no evidence: no tests, no live checks, no inspection.

Code links to decisions by `@D<n>` tags (FORMAT.md). With `code` globs in verify.json (relative to project_root, `**` allowed), verification.md gets a Code column (file:line per decision), a count of active decisions without a tag (older code is tagged when touched, so this is information, not a warning), and warnings for tags of retired or unknown decisions. Without `code`, no code is scanned.

Tests link to decisions by name: `d<N>` tokens right after `test_` (`test_d2_d3_...`, case-insensitive). `d0` = deliberately unlinked.

## Files
`verification.md` is generated and committed (do not edit). Raw results (logs, xcresult bundles) are not committed.

## No verify.json
- Topic with automated tests: create `<folder>/verify.json`, copy `verify.example.json` (next to this file) and adapt. `project_root` is relative to the topic folder; suite `cwd`, result `path` and meta `json` are relative to project_root; `~` and `${VAR}` are expanded. Result types: `ha-autotest`, `pytest` (`-rA`), `junit` (XML), `xcresult`.
- Topic with live checks only: no verification.md needed. Running /verify anyway still generates one from decisions.md + live-checks.md, with a note.
