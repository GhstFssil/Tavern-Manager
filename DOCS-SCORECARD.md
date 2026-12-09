# Docs scorecard (all four projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky's answers go in through that night's session. It scores each project's docs against that project's CLAUDE.md doc rules and its code.

## Scores
One row per night, appended (never edit earlier rows). A score is checks passed / checks scored; "-" means not reached.

| Night | Lifebrained | Poly Runner | BSH Companion | Tavern | Worst problem tonight |
|---|---|---|---|---|---|
| 2026-12-06 | 3/7 | 2/8 | 4/8 | 4/8 | Poly Runner CLAUDE.md has 33 rules against its ~25 limit |
| 2026-12-07 | 3/7 | 3/8 | 7/8 | 7/8 | Poly Runner HANDOFF.md last updated 2026-12-05, misses the 12-06 docs work |
| 2026-12-08 | 6/7 | 7/8 | 7/8 | 7/8 | BSH Companion HANDOFF.md last updated 2026-12-06 18:55, misses the 12-07 CLAUDE.md changes |
| 2026-12-09 | 5/7 | 3/8 | 5/8 | 6/8 | BSH Companion BACKLOG.md still lists 8 items as "not yet published" that shipped in 6.1 |

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-09.** Checks scored: 8 per project, 7 for Lifebrained (no sweeps). Change since 2026-12-08: Lifebrained -1, Poly Runner -4, BSH Companion -2, Tavern -1. A busy day: Tavern server Part A shipped everywhere (landing v6, Lifebrained v7, BSH 7, Poly Runner v218), PROJECT-TASKS.md and the task lock were removed, and a new "check a capability first" rule went into all four CLAUDE.md files. Most of tonight's problems are docs that didn't keep up with that. Every CLAUDE.md is still inside 25 +/- 3 (Lifebrained 26, Poly 27, BSH 26, Tavern 24), and every path each one names exists.

### Failing and warning checks
**Lifebrained (5/7)**
- ARCHITECTURE.md, warn: the app.js "Order:" list leaves out the "Pattern View" (app.js:1363) and "Pattern View data" (app.js:1508) sections. Backend says the old project is kept "as the rollback for a week", but HANDOFF says "until Ricky retires it". `lifebrained-kept-copy` isn't listed under the other keys.
- README.md, warn: the intro says "no build step, no backend", but the app syncs through the Tavern project. "Accounts and sync" doesn't mention the Tavern account or that sign-up now asks for a username and display name. The setup steps don't say Lifebrained must be listed under Redirect URLs on the shared project; without that, reset emails open BSH's site (HANDOFF Gotchas).

**Poly Runner (3/8)**
- Sweep docs, fail: the SWEEPS.md table (line 12) says backlog builds "up to two BACKLOG.md items". SWEEP-BACKLOG.md line 3 has said "up to four" since 2026-12-08 19:56.
- HANDOFF.md, warn: "In progress" still lists "v218 published 2026-12-08" (done). Done still says "Sweeps paused by Ricky during the lock" and "PROJECT-TASKS.md and the task lock added", while Decisions records both removed.
- BACKLOG.md, warn: "(C261204) tests: No test: Sidestep ... deleted" is done: `tests/core/sidestep.py` has been back on `main` since 2026-12-06, and the (C261206) entry says so.
- HISTORY.md, warn: Ricky's GitHub-web "Update SWEEPS.md" of 2026-12-08 19:50 (removed the "Known leftovers" section, 37107ab) has no line.
- ARCHITECTURE.md, warn: "Branches and versions" lists five `Nightly-*` branches, not `Nightly-backlog` (ls-remote shows six). The Files lists leave out the manifest parts `characters/lock-heading.js` and `ui/dash-line.js`. `ui/tavern-account.js` appears only in the vendor bullet, and its test `tests/ui/tavern_account.py` isn't mentioned.

**BSH Companion (5/8)**
- BACKLOG.md, fail: "Built on Nightly-backlog (not yet published)" still holds the 8 entries C261205 to C261208, which shipped in 6.1 (b3e5f1c is in `main`; `isDead`/`diedFromHp` are live in engine.js). ARCHITECTURE Deploy says to delete them at the merge. The two C261209 entries are still unmerged and correct.
- ARCHITECTURE.md, warn: Files still says only "`config.js`: Supabase URL + publishable key". Since v7 that is the shared Tavern project (README "Tavern account (version 7)", HANDOFF Done).
- Sweep docs, warn: SWEEPS.md:82 gives backlog's time as 0:23, but on 12-06 through 12-09 its first commit lands at about 2:37 Chicago. The real schedule can't be seen from here.

**Tavern (6/8)**
- HANDOFF.md, warn: Goal still says "Now: Task: Tavern server, Part A", but Part A is done and B2 is in progress (Done, In progress).
- ARCHITECTURE.md, warn: Files says `app.js` is "~60 lines"; it is 201 since the A5 sign-in.

All passed: every file, path and command named in each CLAUDE.md exists. Versions agree (Lifebrained 7 / `lifebrained-v7`, BSH 7 / `bloodsoup-v64`, Poly v218, Tavern 6). Hosting addresses and branches agree in HANDOFF, ARCHITECTURE and README everywhere. Every "Last updated" is within a day of its newest `next` commit. HANDOFF.md and BACKLOG.md match on `main` and `next` everywhere. No HISTORY.md lost a line this week, and every other commit of the last 7 days has its line. The only remaining PROJECT-TASKS mentions are Decisions lines recording its removal (and Poly's two stale Done lines above). BSH's README and USER_GUIDE cover v7 and the 0.3.1 rules (death at 0 HP, crits before AC). Poly's GLOSSARY has "Breath" and "Tavern Account".

### Comparison of the shared rules
- Session economy: the new "Before saying you can do something..." rule is word for word the same in all four. Same.
- Session economy, "Ambiguous requirements": BSH and Poly add "Unattended: write the question in the report...". Intended (code sweeps).
- Docs: the task-lock bullet is gone from all four (PROJECT-TASKS.md removed 2026-12-08). The HANDOFF bullets are the same; the ARCHITECTURE line names its contents in BSH and Poly; Poly adds GLOSSARY.md; BSH and Poly add the sweep BACKLOG form; HISTORY start dates and sweep-line wording differ. Intended.
- Testing: different per project. Intended.
- Project: Tavern's line now names the Tavern sign-in as its only backend. Intended.
- Shipping, shared branches: BSH and Poly add `Nightly-*` and the unattended conflict rule. Intended.
- Shipping, publishing: same shape in all four, with project extras (BSH README/SQL note, Tavern Pages note, Poly `--no-ff` and "his request is the go-ahead"). Intended.
- Shipping, docs-only and end-of-session pushes: two bullets in Lifebrained, BSH and Tavern, one combined bullet in Poly. Drift (harmless, and splitting would put Poly at 28).
- Shipping, bumps: `APP_VERSION` + `CACHE` (Lifebrained, BSH), `APP_VERSION` only (Tavern), the version label (Poly). Intended.
- Rules maintenance: the same in all four.

### Best example of each doc
- CLAUDE.md: Tavern. 24 rules, and everything it names exists.
- HANDOFF.md: Lifebrained. Updated to the minute of its newest commit, every section current, both Next steps open.
- BACKLOG.md: Lifebrained. Three entries, all coded, none done, nothing stale.
- HISTORY.md: Tavern. Every commit of the week has a line, including the 18 Tavern server commits of 2026-12-08, with catch-ups for web edits.
- ARCHITECTURE.md: Tavern. Every file it names exists, including the new SQL, tools, docs and tests. One small stale count.
- README.md: BSH Companion. A section per version, and it already covers v7 and the 0.3.1 rules.
- Sweep docs: Tavern. One sweep; table, time and prompt agree.

### Recommendations
1. [fact] BSH Companion, BACKLOG.md: delete the 8 entries C261205 to C261208 under "Built on Nightly-backlog" (published in 6.1); keep the two C261209 entries.
2. [fact] Poly Runner, SWEEPS.md line 12: "up to two BACKLOG.md items built" -> "up to four BACKLOG.md items built".
3. [fact] Lifebrained, README.md: intro "no build step, no backend" -> "no build step; optional sync through the Tavern account". "Accounts and sync": say people sign in with a Tavern account (the same account as the other Tavern apps; sign-up also asks a display name and a username). Supabase setup: add that on the Tavern project, https://lifebrained.theunassumingtavern.dev must be listed under Authentication > URL Configuration > Redirect URLs (Site URL stays BSH's), and mark step 3 as for a fresh project only.
4. [fact] Poly Runner, HANDOFF.md: move "v218 published 2026-12-08" from In progress to Done. Drop "Sweeps paused by Ricky during the lock" and "PROJECT-TASKS.md and the task lock added" from Done (Decisions already records the removal). Update "Last updated".
5. [fact] Poly Runner, BACKLOG.md: delete "(C261204) tests: No test: Sidestep ..." (the test is back on `main`). Delete the (C261206) Sidestep note too, unless Ricky wants to keep it.
6. [fact] Poly Runner, ARCHITECTURE.md: add `Nightly-backlog` to the branch list in Branches and versions. Add `lock-heading.js` to the `src/characters/` list, and `dash-line.js` and `tavern-account.js` (Tavern Account sign-in; test `tests/ui/tavern_account.py`) to the `src/ui/` list.
7. [fact] Poly Runner, HISTORY.md: one catch-up line for Ricky's GitHub-web SWEEPS.md edit of 2026-12-08 19:50 (removed the "Known leftovers" section).
8. [fact] BSH Companion, ARCHITECTURE.md Files: "`config.js`: Supabase URL + publishable key" -> "...of the shared Tavern project (since version 7: one Tavern account for BSH, Lifebrained, Poly Runner and the landing page)".
9. [fact] Tavern, HANDOFF.md Goal: "Now: Task: Tavern server, Part A (...)" -> "Now: Task: Tavern server, Part B (home server; Part A, the Tavern account, done 2026-12-08)".
10. [fact] Tavern, ARCHITECTURE.md Files: `app.js` "(~60 lines)" -> "(~200 lines)".
11. [fact] Lifebrained, ARCHITECTURE.md: add "Pattern View" and "Pattern View data" to the app.js "Order:" list. Add `lifebrained-kept-copy` to the other localStorage keys.
12. [decision] Lifebrained, ARCHITECTURE.md Backend: "kept untouched as the rollback for a week" -> "until Ricky retires it", to match HANDOFF (Ricky: which is right?).
13. [decision] BSH Companion, SWEEPS.md:82: check the backlog task's real start time in the scheduled tasks and fix "0:23" if it's wrong (commits suggest about 2:30).
14. [decision] BSH Companion and Poly Runner, CLAUDE.md publish rule: add "delete the BACKLOG.md entries parked under Built on Nightly-backlog" to the Nightly-merge steps, so a merge can't skip it again (BSH missed it in 6.1).

Applied (2026-12-09): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12 (Ricky: "until I retire it"), 13 (Ricky: the backlog task starts at midnight, so SWEEPS.md says 0:00), 14 (added to the existing bump rule in each CLAUDE.md; rule counts unchanged).
