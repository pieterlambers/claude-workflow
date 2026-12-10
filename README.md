# Coordinator workflow

One long session on **Opus** is the coordinator. It owns the design with you. Cheap agents do the work in the background, and the handover files stay current automatically.

## Commands
| Command | What it does |
|---|---|
| `/handover <topic> [file.md]` | Creates `handovers/<topic>/` (decisions.md, status.md, progress.log, live-checks.md) from this conversation, or converts an old single handover file into it. The original file is left alone. |
| `/orchestrate <folder>` | Makes this session the coordinator: it reads the two files, sends steps to agents in the background, reviews their reports, decides design with you, handles ⛔ STOPs and does live writes after your yes. |
| `/pickup <folder>` | Resumes after `/clear` or in a new session: a 5-line summary, then it continues as /orchestrate. |
| `/verify <folder>` | Runs the tests and generates `verification.md`: per decision, test results and live checks. Test suites are listed in the topic's `verify.json`; without one it uses decisions and live checks only. |
| `/review-workflow <folder>` | Reviews how the work went (not the product): reads `retro.md`, `progress.log`, git history and, where needed, saved transcripts, across `/clear`s; proposes plugin edits and applies them after your yes. |
| `status?` | Ask this to the coordinator at any time. Answer: done / running / next / waiting on you. |

## What's new in 1.3.0
- **Code traceability:** code carries `@D<n>` tags (in a comment, or in `description:` for HA automations edited in the UI) where a decision's behaviour or numbers live. The executor tags code it writes or touches; older untagged code is tagged when it is next changed (no backfill).
- **Impact list:** before code changes for a replaced or amended decision, the scout lists every location: tagged code, `d<n>` tests, and untagged older code found by the decision's subject. You see it before the work starts; the step is ✅ only when no tag of the retired decision remains.
- **`/verify`** shows a Code column when verify.json has `code` globs, and warns about tags of retired or unknown decisions.

## What's new in 1.2.1
- **Decisions are requirements:** active decisions must stay consistent. Before writing a new D<n>, the coordinator checks it against the active decisions, rules and preferences on the same subject. A full reversal gets "replaced by"; a partial change gets `Amends: D<k>` and a one-line confirmation from you; an unintended contradiction is not recorded until you say which holds.
- **`/pickup`** flags clashing or unlinked overlapping decisions as open questions.

## What's new in 1.2.0
- **`retro.md`** per topic: the coordinator logs process events as they happen (your corrections, skipped rules, reports sent back, wrong assumptions, friction, what worked), so they survive `/clear`. It is brought up to date before every `/clear` advice.
- **`/review-workflow <folder>`**: retro of a working session across `/clear`s, with concrete plugin edits; marks the review in retro.md so the next one starts there.

## What's new in 1.1.2
- **Pickup tidies a stale status.md** (too long, two "Next:", answered open questions, outdated Live state) before the 5-line summary; the summary has no sub-bullets.
- **Small state changes** (one live check, an install) follow a fixed checklist: live-checks row → `/verify --no-run` → status.md rewritten in full → memory pointer → closing line.
- **Memory pointer** is updated on every Live state change, not only at deploy / done.

## What's new in 1.1.1
- **Clean-moment advice:** after every ✅ step, if context is above ~120k and nothing is running, the coordinator updates the files and advises `/clear` + `/pickup <folder>` in one line (was: only at ~150k). Advice only, no automation.

## What's new in 1.1.0
- **Traceability:** every decision has a `Verify:` line; `live-checks.md` (L1, L2, ... with ⚠️ for open); test names carry decision ids (`test_d7_...`); `/verify` generates `verification.md`. A step is ✅ only when every decision it touches has evidence.
- **Behaviour interview:** the coordinator asks you the edge cases (start, stop, restart, midnight/DST, cloud lag, ...) in one round; behaviour is never "decided by: coordinator".
- **Standing preferences** in decisions.md (not approvals; live writes still need your yes).
- **Long device/account commands** (builds, signing, installs): coordinator runs them in the background after your yes.
- **Briefs** start with a prerequisite check, name the matching skill, UI steps need a screenshot, cloud checks wait for a refresh.
- **Memory pointer:** /handover adds a line to the session's MEMORY.md; plan mode approval leads to /handover.
- status.md is rewritten in full and has a Verification line; the executor report has `Decisions covered`.

## Agents (in this plugin: `agents/`)
- **executor** (Sonnet): does exactly one step and runs its "Done when" check. It may fix implementation bugs itself (at most 2 tries). It never touches HA, the battery or git push. It ends with **DONE**, **BLOCKED** or **DESIGN QUESTION**.
- **scout** (Haiku): read-only. It searches, reads HA history and runs tests, and reports only failures, numbers and file:line hits. It marks each failure *pre-existing* or *new* against a baseline.
- Both append to `progress.log` only. Neither ever edits decisions.md or status.md.

## The rule: implementation vs design
- **Implementation** (the executor fixes it): bugs, races, queues, test code, paths.
- **Design** (the coordinator decides it with you, and it gets a D<n> entry): anything that changes behaviour, thresholds, margins, timing or trade-offs. When unsure, it's design.

## Files (`<project>/handovers/<topic>/`; full spec in `skills/handover/FORMAT.md`)
- **decisions.md** is append-only. It holds the goal and design intent, the rules (R1: no live writes without your yes), the measured facts, then entries `D<n> — title (date, decided by)` with Decision / Why / Rejected / Verify, and optionally Amends / Relates to. The active decisions are the topic's requirements: consistent, each verifiable. A reversed decision is marked "(replaced by D<m>)" and never deleted.
- **status.md** is rewritten after each change and is at most ~1 screen. It holds a resume line, where we are, the steps (✅ 🔄 ⏳ ❌) with "Done when" and ⛔ STOP, open questions, test results, and the live state (deployed, backups, monitoring).
- **progress.log** is append-only, one line per event: `HH:MM executor step 4: 123 passed, 2 failed`.
- The coordinator also records casual decisions ("ok do 55%"). A turn that changed the state ends with `status.md updated` / `decision D<n> added`.

## When to use what
- **Keep going in the same session** for anything about the topic: questions, decisions, "status?", new steps.
- **`/clear` + `/pickup <folder>`** when the coordinator advises it, or when you switch to another topic in the same project. Nothing is lost: the files are the memory. The coordinator advises it after a finished step when context is above ~120k and nothing is running, in one copyable line. It cannot run /clear itself, so you type the two commands.
- **A plain new chat** for unrelated side questions (a translation, a quick fact) and for unrelated projects. Don't fork.

## A typical day
1. Morning: `/pickup handovers/marstek-winterbuffer`. You get 5 lines: what was done, the next step, what's waiting on you.
2. The coordinator sends step 4 to the executor and has the scout check yesterday's HA history. Meanwhile you ask questions, and it answers.
3. The executor reports a DESIGN QUESTION (the hysteresis is too tight). The coordinator gives you options A/B with their impact, you say "take B, +3%", and D8 is added.
4. ⛔ STOP before the deploy: the coordinator reviews the full diff against decisions.md and shows a summary. You say "deploy". It makes a backup and deploys, and status.md shows the live state.
5. After step 5 is ✅ the coordinator says: "Step 5 done, context ~125k, files are current. Good moment: /clear, then /pickup ...". You type both, and continue with a clean context.
6. Evening: "status?". Tomorrow: `/pickup ...`.

## Install (plugin)
This repo is both the plugin `coordinator` and a marketplace `claude-workflow`.
- Local: `claude plugin marketplace add ~/repos/claude-workflow`, then `claude plugin install coordinator@claude-workflow --scope user`. Start a new session.
- Team: `claude plugin marketplace add pieterlambers/claude-workflow`, then the same install.
- **After editing, local install**: the plugin is read straight from this folder (a `directory` marketplace), so there is no copy to update. Edits take effect at the next session start or after `/reload-plugins`. No version bump or update command is needed; `claude plugin update` just says "nothing to update".
- **After editing, team install** (from GitHub): that install is a copy. Bump `version` in `.claude-plugin/plugin.json` and push. Each user then runs `claude plugin marketplace update claude-workflow` and `claude plugin update coordinator@claude-workflow`, and starts a new session.
- **`claude: command not found`**: the desktop app does not put the CLI on your PATH. Install the Claude Code CLI, or alias the binary bundled with the app.
