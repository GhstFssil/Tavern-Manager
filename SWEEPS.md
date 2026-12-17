# Nightly sweeps: shared rules

Each sweep takes a small, fixed share of the work every night, unattended. Each scheduled session reads this file and its own sweep file, as they are on `main`, before doing anything else (a branch may carry older copies: ignore them). It reads no other sweep file, except where its sweep file says so (a backlog night with nothing to build reads `SWEEP-TESTS.md`).

| Sweep | Tag | Branch | Its file | Each night |
|---|---|---|---|---|
| The backlog | `backlog` | `Nightly-backlog` | `SWEEP-BACKLOG.md` | up to the `backlog` dial of BACKLOG.md items built; nothing to build: a test sweep night |
| Performance & etc. | `perf-etc` | `Nightly-perf-etc` | `SWEEP-PERF-ETC.md` | one slice (7): the code measured for wasted work, or the files no other sweep reads; economy throughout |
| The test suite | `tests` | `Nightly-tests` | `SWEEP-TESTS.md` | not scheduled: a backlog night with nothing to build becomes one; one test area, at most the `edits:tests` dial of tests changed |
| Docs benchmark (all five projects) | `docs` | none: `main`, `DOCS-SCORECARD.md`, and its questions in each repo's BACKLOG.md | `SWEEP-DOCS.md` | every project's docs scored |

Two kinds of sweep. A **no-branch sweep** (Branch "none") changes no code and keeps no branch: it writes only the files its sweep file names, straight to `main` ("Writing to main"). A **branch sweep** works on its own long-lived `Nightly-<tag>` branch (CLAUDE.md, Shipping) and writes to `main` only its BACKLOG.md changes and appended `.md` notes ("Writing to main"). Sections below marked with one kind apply only to it.

## Dials
`SWEEP-DIALS.md` holds the night's numbers (Ricky sets them on the Tavern landing's Sweeps/Trends page, Dials tab): read it from `main` with this file. Where these rules or a sweep file say "the `<name>` dial", use its value there. If the file or a value is missing, say so in the report and use the starting value in brackets.
- `backlog` (2): BACKLOG.md items a backlog night builds, at most.
- `efficiency` (2): efficiency improvements each sweep proposes a night, at most (Time and efficiency).
- `questions` (5): about how many questions for Ricky each sweep writes a night. A guide, not a limit (Ricky, 2026-12-12): under it, turn into questions more of the items you would otherwise skip or leave unclear, where his answer would move them on; over it is fine when each one is needed. Never invent one to reach the number.
- `edits:<tag>` (the sweep file's own cap; `any` if it has none): changes a non-backlog sweep makes a night, at most. Each fix, speed-up, test or doc change counts as one; `any` means no cap. Work past it goes in the report only, and comes round again.
- `interval` (45; this repo's SWEEP-DIALS.md only): minutes between the sweep cycle's slots (The sweep cycle). No sweep reads it; the cycle does, at every slot.
- `credits` (0; this repo's SWEEP-DIALS.md only): dollars of usage credits the sweeps may spend a week (The sweep cycle). No sweep reads it.

## Unattended rules
- Nobody is watching: never ask. Decide, or leave the thing alone and write the question for Ricky (in BACKLOG.md, never in the message: branch sweeps, "For Ricky"; the docs benchmark, SWEEP-DOCS.md, The recommendations).
- CLAUDE.md applies (it loads when the repo is registered; don't read it again), except: the session-start summary, naming files before a big read, proposing a plan and waiting for a go-ahead, asking before a broad sweep (this file is Ricky asking), and the closing reply style.
- Git identity: the helper sets it (The sweep helper). Never use or write Ricky's email. Commit messages end with the attribution lines this session was given; if none were given, `Co-Authored-By: Claude <noreply@anthropic.com>`.
- Never: edit CLAUDE.md (except an efficiency change Ricky approved: SWEEP-BACKLOG.md, Efficiency answers); put or change an address in `config.js` (CLAUDE.md, Project); change the button names, assets, looks or design beyond what an item asks; bump `APP_VERSION` (it comes when Ricky merges); send a zip or publish anything; force-push, rebase or rewrite a branch; push tags.
- Never touch the server itself: nothing under `/srv` except this clone and the sibling clones (running `/srv/sweeps/sweep` is allowed), no `sudo` (except the SQL tests' throwaway database, "Testing rules"), no systemd, Caddy, tunnel or service changes, no installs. (The performance & etc. sweep may read, never write, the live files its sweep file names.) `tools/server/` holds copies of the server's files: a sweep may change a copy only as an item asks, and says in the report and the message that Ricky must install it.
- Other repositories a sweep reads are read-only to it, unless its sweep file says otherwise.
- Never build from a `## Task:` section of BACKLOG.md.

## Names
- Tonight: today's date in America/Chicago, `YYYY-MM-DD`. `<night>` is `YYYY-MM-DD-<tag>`, for example `2026-12-12-backlog`. Under the sweep cycle a sweep can run more than once a day, so the prompt gives each run its label, `YYYY-MM-DD HH:MM`: "tonight" and "the night" then mean that run, and `<night>` is `YYYY-MM-DD-HHMM-<tag>` (BACKLOG.md entry codes keep the date). A prompt with no label (a run by hand) means no time in any file name: never make one up. A BACKLOG.md entry starts `(CYYMMDD) <tag>: `, tonight's date as YYMMDD, for example `(C261212) backlog: `.
- Branch sweeps: state `sweep-reports/STATE-<tag>.md`, report `sweep-reports/<night>.md`, screenshots and other files `sweep-reports/<night>/`, all on the branch.

## State (branch sweeps)
`sweep-reports/STATE-<tag>.md` lives on the sweep's branch (and reaches `main` when Ricky merges it):
```
(any fields the sweep file asks for)

## Tests added by nights
- tests/<file>, what it checks (<night>)

## Time and efficiency by nights
- <night>: NN min, efficiency NN
```
If the branch has none yet, start with the sweep file's starting values and an empty list.

## The sweep helper
`/srv/sweeps/sweep` does a night's routine git work (Tavern-Manager's `tools/server/sweep`; run it, don't read it). Run it from your clone and don't do its steps by hand.
- `sweep open <tag>`: the git identity, the branch `Nightly-<tag>` with `main` and the other `Nightly-*` branches merged in (never `next`), and the start time. The nightly run has already run it for your sweep, and the prompt says what it did. Run it yourself only when a backlog night becomes a test sweep: `/srv/sweeps/sweep open tests`.
- `/srv/sweeps/sweep notes`: a worktree of `main` at `/tmp/sweep-main`. Make every change meant for `main` there; don't commit it.
- `/srv/sweeps/sweep recs` (the backlog sweep): SWEEP-BACKLOG.md, Asked questions.
- `/srv/sweeps/sweep usage`: the minutes so far and the usage line.
- `/srv/sweeps/sweep close <tag> --line "..." --trailer "<attribution line>"` (`--trailer` once for each attribution line this session was given): writes the HISTORY.md line, finishes and pushes the branch, commits `/tmp/sweep-main` to `main`, merges `main` into `next` and prints the usage line ("Writing to main").
  - **`sweep close` is the last command of the session.** After it succeeds (or exits 2), send the message and run nothing else: no edits, commits, pushes or score changes. Settle the minutes and efficiency score before running it; a mistake noticed later stays. The docs benchmark closes once per repo, so this applies after its last close.

If it stops, it says why: fix that and run the same command again. If you can't, say so in the message. Never resolve a conflict.

## What a night does (no-branch sweeps)
1. **Get the repos.** This one is the working directory (the prompt). The other repositories the sweep file names are fresh clones beside it, `/srv/sweeps/work/<repo>`, made by the nightly run. If one is missing, carry on without it and say so in the message. Fetch what the sweep file asks for.
2. **Do the work** in the sweep's own file.
3. **Close the night.** Write its files in the notes worktree and close ("Writing to main"), then the message.
4. **If a usage limit stops you**, write what you have, say in the file and the message which step you reached, and close.

## What a night does (branch sweeps)
1. **The branch is ready** (The sweep helper): you are on `Nightly-<tag>` with the shared branches merged in. If the prompt names one as NOT MERGED, carry on without it and say so at the top of the report and the message.
2. **Take tonight's share.** Read the state file, then pick the work as the sweep file says.
3. **Read it.** Read the code the share touches. A share is a starting point, not a fence: if it leans on code elsewhere (`doorUrl()`, the sign-in, the backlog service, the SQL), read that too.
4. **Do the work** in the sweep's own file, with the testing rules below.
5. **Close the night.** Update the state file and add any test you wrote. Write the report and commit your work. Make the notes for `main` ("For Ricky"), then `/srv/sweeps/sweep close <tag>` ("Writing to main"), then the message.
6. **If a usage limit stops you**, write the step you reached in the report, update the state file, keep only finished commits, and run `/srv/sweeps/sweep close <tag>`.

## Your own entries first
Every sweep but the backlog sweep (Ricky, 2026-12-14); the test sweep night a backlog night turns into counts as a `tests` sweep. This is Ricky asking the sweep to act on these BACKLOG.md entries.
- **Tag everything.** Every question and entry you add to a BACKLOG.md names your sweep type (your tag) right after the date code: `- [ ] (CYYMMDD) <tag>: ...`. A split or rewritten entry keeps its tag.
- **Search first.** Before looking for or doing any work of your own (tonight's share included), search BACKLOG.md on `main` (in every repo you write to) for the entries you added or that are assigned to you; Ricky or a session assigns one with the same tag, e.g. `(R261214) <tag>: ...`: `git show origin/main:BACKLOG.md | grep -nE '\([CR][0-9]{6}[^)]*\) <tag>:'`.
- **Complete them**, oldest first, then go on to the night's own work: every one that needs no decision, and every question with an answer under it (the answer is what to do). Leave open questions, entries parked or marked `Needs a session`, ticked `[x]` entries, those under a parked, future or Watch section or dated later than tonight, and any that needs a file your sweep file or "Unattended rules" keep you from changing (add `  - Left for backlog (YYYY-MM-DD): why` under it, and say so in the report; the backlog sweep takes it). An answer of no: tick the entry, add `; declined YYYY-MM-DD` and leave it, unless your sweep file says otherwise.
- **Limits.** Each one completed counts toward your `edits:<tag>` dial, under the same testing rules as your other changes.
- **Closing them** (in the commit on `main` that carries your BACKLOG.md changes): already done: remove it and say what you checked. Built on your branch: move it to "## Built on Nightly-backlog (not yet published)" (create it just above "## Nightly Sweep Questions") as `- [x] (CYYMMDD) <tag>: the item; on Nightly-<tag>`, deleted when that branch reaches `main`. Made straight on `main` (a no-branch sweep): remove it.

## Testing rules
- **No tests, but a `Tests:` line** (Ricky, 2026-12-16; the test watcher runs them: "The test watcher", below). A sweep other than the tests sweep (a backlog night that became a test sweep counts as one) runs no test of any kind: no test file or area, no quick browser check, no run on the previous build, and no waiting on one. This overrides CLAUDE.md's Testing and every rule in a sweep file or below that asks it to run, re-run or pass a test. It still writes the tests a change needs, makes the builds it needs, and ends every commit that changes code with the `Tests:` line. The rest of this section is the tests sweep's, and shows which tests cover which code, to name in `Tests:`.
- **Test budget** (Ricky, 2026-12-12), the tests sweep only: it runs only as much as proves its change; its own file decides the rest.
- After any other change: CLAUDE.md's quick check (headless Chromium at 390px and 1280px, no console errors, all four doors present; after touching `config.js` or `doorUrl()`, the resolved links too), then the tests for the area touched that cover the change, plus any test in the state file's "Tests added by nights" that covers it. Areas and their tests (ARCHITECTURE.md, Run and test), run one at a time from the repo root:
  - landing (`index.html`, `app.js`, `style.css`, `config.js`, `assets/`): `node tests/account-smoke.js .`
  - backlog pages (`backlog.html`, `backlog.js`, `backlog.css`, and the Nightly Sweep Questions page `questions.html`, `questions.js`): `node tests/backlog-page-smoke.js .` and `node tests/questions-page-smoke.js .`
  - backlog service (`tools/backlog-service/`): `python3 tests/backlog-service-smoke.py .`
  - sweep stats (`tools/sweep-stats.py`): `python3 tests/sweep-stats-smoke.py .`
  - SQL (`supabase/`): `sudo sh tests/tavern-sql.sh` (a throwaway database in the local Postgres: if `pg_lsclusters` shows it down, `sudo pg_ctlcluster 17 main start` first and `sudo pg_ctlcluster 17 main stop` after; it needs `../BSH-Companion` and `../Lifebrained`, which the nightly run links to the sibling clones). A database change must say in the report and the message which SQL file Ricky has to run in the Supabase SQL editor when this is published.
  - the sweep helper (`tools/server/sweep`): `python3 tests/sweep-helper-smoke.py .` (throwaway repos). The other `tools/server/` files: no tests; never run or install them.
- A failing test that covers the change: re-run it alone once. If it fails again, run it on the previous build: `git fetch --depth=1 origin tag v<N>` (N = `main`'s `APP_VERSION`), `git worktree add /tmp/prev v<N>`, and run the same test from the current tree against it (`node tests/<file> /tmp/prev`). Fails only on the new build: a regression; fix the code, not the test. Fails on both: a stale test; if behaviour changed on purpose, update it in the same commit. Never loosen a check or change the code to make a test pass.
- The tests sweep commits only when all of those pass; if a change makes anything worse, it undoes it, and after two failed attempts at the same fix it undoes it and writes it up in the report. Every other sweep commits each finished change: its tests are the watcher's.

## The test watcher (Ricky, 2026-12-16)
`/srv/sweeps/test-watcher` (Tavern-Manager's `tools/server/test-watcher`; run it, don't read it) runs the tests the sweeps no longer run. `nightly` starts it each time a sweep session ends. It holds the sweep lock for one test at a time, so no sweep runs beside it, and starts nothing near the 13:30 reboot. It looks only at commits on `Nightly-*` branches that are on neither `main` nor `next`: what sweeps built, never what a session Ricky starts did.
- **The `Tests:` line.** A commit that changes code ends its message with `Tests: <names>`, separated by spaces (`Tests: account-smoke.js backlog-service-smoke.py`): test files under `tests/`, that cover the change, including any you wrote in it. Or `Tests: none` for a change no test covers (say why in the commit's body). Names only, never commands. A commit with no line gets the smoke tests: `account-smoke.js`. A commit that changes only `.md` files needs none.
- **Bug fixes.** A fix to a bug that a test shows also ends with `Fixes-test: <name>`: the watcher runs that test on the commit before the fix (with the new `tests/`) and on the fix. The fix is unproven until it fails before and passes after.
- **Page changes.** A change to a page the browser loads gets the quick browser check (390px light and dark, 1280px, no console errors; the Tavern landing: all four doors), without a line.
- **Failures.** A test that fails twice in a row, runs over 10 minutes or is cut off becomes a `(CYYMMDD) tests: ...` entry under Bugs in BACKLOG.md on `main` (the backlog sweep takes it; Your own entries first). Results are in `/srv/sweeps/tests-state.json` (the Docs page's Publish preview warns while tests wait, run or fail; it never blocks) and the output in `/srv/sweeps/test-logs/`.
- A test the watcher finds failing is not a reason to stop: nothing waits for it. Keep to the night's share.

## HISTORY.md
Every night, one line, on `main` (branch sweeps: on the branch too). `sweep close` writes it, with the date, branch and tag; you give only its text, as `--line`: `what you built or reviewed, or "nothing built"; report sweep-reports/<night>.md; NN min, efficiency NN`. No-branch sweeps give `what tonight did, in a few words; NN min, efficiency NN`. Each built item also gets its own line in its commit.

## For Ricky (branch sweeps)
Anything that needs a decision is not changed. Write each one in the report and in BACKLOG.md on `main`, under "## Nightly Sweep Questions" (create it just above "## Watch (untested)" if missing), as `- [ ] (CYYMMDD) <tag>: the item, short; Q: the question, in plain words; Rec: <answer> (NN%); where in the code`, one entry per question. That section is what the Tavern landing's Nightly Sweep Questions page (dev accounts only) shows, one card per open entry with a field for Ricky's answer ("Answers from Ricky"): keep each entry to its one line (plus any answer lines under it). Every question, wherever a sweep writes it (BACKLOG.md, the report), gives the answer you recommend and how sure you are of it, 0 to 100%: `Rec: <answer> (NN%)`. A backlog session also notes on the entry each night it was open (`; asked YYYY-MM-DD`; SWEEP-BACKLOG.md, Asked questions). Don't repeat a question that is already there, or one already a task under "## Planned" or "## Built on Nightly-backlog". The sweep file says what else it changes in BACKLOG.md. If another doc on `main` needs a note, append it the same way, in the same commit. The branch never edits BACKLOG.md (so it never conflicts with `main`). All of it goes to `main` in one commit, "Nightly <night>: notes for Ricky" ("Writing to main"). If nothing in BACKLOG.md changes, close all the same: the HISTORY line still goes to `main`.

## Writing to main
1. `/srv/sweeps/sweep notes`, then write the night's files for `main` in `/tmp/sweep-main`: the files the sweep file names (branch sweeps: BACKLOG.md as allowed and any appended `.md` note). No HISTORY.md line, and don't commit there.
2. `/srv/sweeps/sweep close <tag> --line "..." --trailer "<attribution line>"`. For a branch sweep it first adds the HISTORY.md line to the branch, commits `sweep-reports/` with it and pushes the branch (it stops if anything else is uncommitted). Then it commits the notes ("Nightly <night>: notes for Ricky"; a no-branch sweep: "Nightly <night>", or `--subject`), pushes `main` (retrying once if `main` moved) and merges it into `next`. If that merge fails it leaves `next` alone and says so: repeat that in the message.

The docs benchmark, writing into another repo: run both from that repo's clone, one repo at a time.

## Answers from Ricky
Every sweep's questions, the docs benchmark's recommendations included (`docs:` entries in the BACKLOG.md of the repo each is about; SWEEP-DOCS.md, The recommendations), are answered on the Nightly Sweep Questions page, and each answered one is carried out by the sweep whose type it carries (Your own entries first; the docs benchmark: SWEEP-DOCS.md, Ricky's answers).
- No-branch sweeps: if Ricky replies in the night's session anyway, do only what he names, following each repo's own CLAUDE.md (docs-only pushes to `main`, then merge `main` into `next`); his answer is his approval for any CLAUDE.md change he names, and the question it answers is removed in the same commit.
- Branch sweeps: Ricky answers on the Tavern landing's Nightly Sweep Questions page (dev accounts only), which writes `  - A (Ricky, YYYY-MM-DD): the answer` under the question in BACKLOG.md on `main`; a plain "yes" takes the Rec. The sweep whose type the entry carries acts on the answer (Your own entries first; the backlog sweep: SWEEP-BACKLOG.md). An answered `docs:` entry (the docs benchmark's) whose change touches only `.md` files is not the backlog sweep's: the docs benchmark applies it on its next run (Tavern-Manager's SWEEP-DOCS.md, Ricky's answers); the backlog sweep builds the other answered `docs:` entries. An answered question no sweep can carry out (it changes another repo, the server or its installed files, or the nightly run's prompt, Tavern-Manager's `tools/server/nightly`) gets one line under its answer, `  - Needs a session (YYYY-MM-DD): why, in a few words`, and stays where it is: the Nightly Sweep Questions page marks it and counts it at the top, and Ricky does it in a session he starts. Sweeps leave an entry with that line alone (Ricky, 2026-12-13). No session asks for them. If Ricky replies in a night's session anyway, record each answer the same way, with one HISTORY.md line, as in "For Ricky" (worktree, push `main`, merge into `next`); build nothing in that reply unless he asks, and reply with one line saying what was recorded. The backlog sweep turns each answered question into an open task and moves it from the questions section to the task list (SWEEP-BACKLOG.md, Answered questions become tasks).

## Time and efficiency
- **How long.** `/srv/sweeps/sweep usage` prints the minutes: take them when the report is written (the report, the state file and the HISTORY.md line give them); the message gives the ones `sweep close` prints.
- **Efficiency score**, 1 to 100: how much of the night's work (reads, commands, test runs, waits) went into its result. Points off for a file or range read twice, a read larger than it needed, a command or test re-run with nothing changed, a failed attempt, a long wait, and a step these docs asked for that gave nothing tonight. 90 or more: almost nothing wasted. Give it with one line on the biggest waste. Branch sweeps: the state file keeps one line a night under "## Time and efficiency by nights": `- <night>: NN min, efficiency NN`.
- **Improvements**, up to the `efficiency` dial a night (Dials): the changes that would most cut that waste on later nights, in the sweep file or this one, CLAUDE.md, another doc, or the files the sweep checks (a slow test, a file too long to search). Each is a question in this repo's BACKLOG.md on `main` (branch sweeps: "For Ricky"; the docs benchmark: in its "Writing to main" commit): `- [ ] (CYYMMDD) <tag>: Efficiency: the change, short; Q: make it?; Rec: yes (NN%); the file and section`. Never one already in "## Nightly Sweep Questions" (open or declined), "## Planned" or "## Built on Nightly-backlog". None worth making: say so in the report.

## The report and the message
- The report (branch sweeps, `sweep-reports/<night>.md`): the share, what you looked at, what you built (with its tests), what you removed or moved in BACKLOG.md and why, what you left for Ricky, any limit you hit, and any setup oddity (a merge that was skipped, a clone that was already there).
- The message: your final message, and the same text through SendUserMessage if this session has it. Plain language for Ricky, no code or jargon, about 15 lines at most plus the questions: which sweep, the date (and branch), what it did or built (one line each, and whether a SQL file must be run or a server file installed when published), what it removed or moved and why, anything it could not finish, merge or push. Then how long the night took, its efficiency score with the biggest waste, and the improvements it proposed ("Time and efficiency"); a branch sweep's message asks Ricky nothing. The sweep file says what else goes in it and how it ends.
- **Usage** (Ricky, 2026-12-15): the report and the message each give both readings of what this session has used so far (the weekly limit's rise, and the five-hour window's rise with that divided by 12), on the line before Counts. Copy the `Usage:` line exactly: from `sweep usage` for the report, from `sweep close` for the message.
- **Counts** (Ricky, 2026-12-12; the docs benchmark reads them for the Trends page): the report and the message each end with one line, exactly `Counts: built N, added N, asked N, resolved N, own N` (0 where none). built: BACKLOG.md items built tonight (a part of a split counts as one). added: new BACKLOG.md entries that are not questions (a split adds its parts minus the entry it replaced). asked: new questions for Ricky in BACKLOG.md. resolved: entries closed with neither a build nor Ricky's answer: already done, a duplicate or out of date (the report says why), or a question the sweep settled itself and never added (a Rec taken as the answer after two asks is built, so it counts under built). own: changes made on the sweep's own that were never a BACKLOG.md entry (a test added or fixed, a speed-up, a doc fix), one per change the report lists.

## Merging (branch sweeps; Ricky, or a session he asks)
- A branch collects nights. Interactive sessions merge every `Nightly-*` branch into their working branch at the start (and so into `next`, shipping with the next whole version); Ricky may also merge them straight to `main` (one decimal). The sweep carries on on the same branch, taking in `main` and the other `Nightly-*` branches at the start of each night.
- What a branch holds that `next` doesn't: `git log --oneline origin/next..origin/Nightly-<tag>`; its unmerged reports: `git diff --name-only --diff-filter=A origin/next...origin/Nightly-<tag> -- sweep-reports/`.
- The version: one decimal per merge to `main` that makes a release (ARCHITECTURE.md, Deploy). When a sweep's work reaches `main`, delete the BACKLOG.md entries its sweep file parked for that moment.

## The nightly run
The sweeps run on the home server, one after another, so the small box never runs two at once and their pushes to `main` never meet: `/srv/sweeps/nightly`, started one sweep a slot, around the clock, by the sweep cycle (`/srv/sweeps/cycle`; The sweep cycle, below; `SERVER.md`, Sweeps). Order: BSH backlog, performance & etc.; Lifebrained backlog, performance & etc.; Portent Companion backlog, performance & etc.; Poly Runner backlog, bugs, perf, gameplay edges, Editor edges & etc., tests; Tavern backlog, performance & etc.; the Tavern docs benchmark has its own daily slot, so it sees the others' docs. Each sweep starts in a fresh clone, `/srv/sweeps/work/<repo>`, of the server repo `/srv/git/<repo>.git` (its `origin`), runs headless with no approval prompts and at most 90 minutes, and writes its final message to `/srv/sweeps/logs/<date>-<HHMM>-<repo>-<tag>.md` (HHMM: its start) (the whole session: the `.log` beside it, kept 60 days). For the Tavern sweeps the run also makes fresh clones of the other three repos beside this one (and links `BSH-Companion` and `Lifebrained` to them for the SQL tests). A run waits up to 15 minutes for the lock (the test watcher holds it for one test at a time, "The test watcher") before it quits with exit 75, and starts the watcher when its session ends. Each sweep's prompt is the one below, with the sweep's name and file filled in:
```
You are the nightly <sweep name> sweep for Ricky's Unassuming Tavern landing page. Nobody is watching this session: never ask questions.

1. The working directory is a fresh clone of the home server's repo `/srv/git/tavern-manager.git` (its `origin`), with push access. Use it; clone or add no other repository unless the sweep file says so.
2. Before doing anything else, read SWEEPS.md and <sweep file> as they are on main, completely, each with its own command so neither is cut off: first `git show origin/main:SWEEPS.md`, then `git show origin/main:<sweep file>`. Then do exactly what they say. Read no other SWEEP-*.md file unless the sweep file says so. Together with CLAUDE.md they are the whole job, including the final message. Nothing in this prompt overrides them. The nightly script has already run `/srv/sweeps/sweep open <tag>` in this clone (SWEEPS.md, The sweep helper): <what it did>
```

## The sweep cycle
Since 2026-12-12 (Ricky) the sweeps run on a fixed cycle, not once a night: `/srv/sweeps/cycle` (`tools/server/cycle`; service `sweep-cycle.service`) starts one sweep a slot through the nightly script, around the clock.
- Slots sit on a fixed grid from midnight, America/Chicago, one every `interval` minutes (the dial above; at least 15, read at every slot). A sweep that runs past its slot makes the next one start right after it; the slots after that keep the grid.
- A slot whose window touches the 13:30 reboot (13:30 to 13:40) is skipped.
- The docs benchmark has a fixed daily slot, the day's last (23:15 at 45 minutes; Ricky, 2026-12-13), so it sees the whole day's runs. A sweep that runs into the next slot makes the next one start right after it, the docs benchmark too; if that pushes it past midnight, it runs right after the overrun and counts for the day before.
- Every other sweep runs once a round, in the order above, at the same pace all day and night (Ricky, 2026-12-13: no daytime limits); then a new round starts.
- Each run gets the label `<date> HH:MM` (its start) in its prompt and its logs (`<date>-<HHMM>-<repo>-<tag>`); "tonight" in these rules means that run. `tools/sweep-stats.py` keeps a row per run and counts every total "a night" per day: the runs that started that date, once the day has passed.
- Usage credits (Ricky, 2026-12-16): while the latest run was on credits and that limit has not reset, the cycle starts a sweep only if this week's sweep spend is under the `credits` dial ($0: never). `tools/server/nightly` stops a cycle run that starts on credits over the cap (it stays in the round) and puts a run's cost at the top of its log message. Spend is each session's own estimate, sweeps only (`sweep-stats.py`, `credits`); it can pass the cap by one run.
- Pause (Ricky, 2026-12-16): the Sweeps tab's button writes or removes `/srv/sweeps/paused`; while it is there the cycle starts no sweep (one already running finishes). The file may give an `until` time, after which it no longer counts. `nightly` by hand ignores it.
- The Sweeps/Trends page's Sweeps tab shows the next slot, the interval and the round so far; `/srv/sweeps/cycle --plan` prints the next 24 hours' slots and runs nothing.
