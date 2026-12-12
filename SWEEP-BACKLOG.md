# Nightly sweep: the backlog

Tag `backlog`, branch `Nightly-backlog` (a branch sweep), share: up to two BACKLOG.md items built a night; on a night when there is nothing to build, one test area reviewed instead. Every night this sweep works down BACKLOG.md, builds what it can without a decision from Ricky, removes what is already done, and turns the rest into questions. The shared rules are in `SWEEPS.md`: read it first, then this file. Together with CLAUDE.md they are the whole job. This file is Ricky asking the sweep to act on BACKLOG.md entries (CLAUDE.md, Docs).

It changes only this repository. The sibling clones (`/srv/sweeps/work/bsh-companion`, `poly-runner`, `lifebrained`) are read-only: read them when an item leans on them, and turn the part that would change them into a question.

## State
`sweep-reports/STATE-backlog.md` holds `Next test area: landing` (the starting value) and "Tests added by nights". Test areas, in order (SWEEPS.md, Testing rules): landing, backlog page, backlog service, SQL; after SQL comes landing.

## The work
Read BACKLOG.md as it is on `main` (after step 1 the branch has the same copy). Go through the items in this order: questions in "## Questions for Ricky" that Ricky has answered, then "## Bugs", then "## Ideas", each top to bottom. Skip entries marked "Parked by Ricky", the "Built on Nightly-backlog" section, open questions, "## Watch (untested)", "## Future Projects" (not this repo's work), and every "## Server" section (they run in sessions Ricky starts, on the dates they give). An entry that lists several separate points counts as one item per point.

For each item, in order:
1. **Already done** (the page, the backlog service or the SQL already do it): remove it from BACKLOG.md and say what you checked in the report.
2. **Needs a decision** (two readings are possible; it changes how something looks or feels beyond what the item says; it needs an address, a key, a secret or a new place on the server; it touches security, sign-in rules or who counts as a dev; it needs a change in another repo or on the server itself; or it is too vague to build): don't build it. Move it to "## Questions for Ricky" (SWEEPS.md, For Ricky), with one question per entry, and go on to the next item. A part that is only this repo's (the landing side of a bug across the apps) may be built if it stands alone, with the rest as a question.
3. **Too big for one night** (it would touch more than about two test areas, needs a database change and new screens together, or more than about 200 changed lines): split it. Rewrite the entry in BACKLOG.md as smaller entries in the same place, keeping its `(who, date)` and adding `split <night>`, each a part that works and ships on its own, in build order. Then take the first part as this item. A part that is still too big is split again.
4. **Build it** (SWEEPS.md, Testing rules): tests for the new behaviour in the area's test file (or a new one beside it), and the docs it changes on the branch (ARCHITECTURE.md, README.md, `tools/backlog-service/README.md`, `SERVER.md` where the server's side changes). A change to the backlog service or a `tools/server/` copy says in the report and the message that Ricky must install it. Commit it with its own HISTORY.md line. Then park it in BACKLOG.md on `main` under "## Built on Nightly-backlog (not yet published)" (create it just above "## Questions for Ricky"), as `- [x] (CYYMMDD) backlog: the item; tests/<file>`. That entry is deleted when the work reaches `main` (SWEEPS.md, Merging).
5. After two failed attempts at the same build, undo it and move the item to "## Questions for Ricky" with what went wrong.

Stop when two items are built, or every item has been looked at. A part taken from a split counts as one item. An answered question is built from its answer, and its question entry is removed when it is built.

## When there is nothing to build: the test review
If the backlog pass built nothing tonight (every item was already done, skipped, an open question, or moved to Questions), review the test area named by "Next test area" instead, then move it on by one. On a night that built anything, skip this section and stop. It changes only `tests/`, never the page, the service, the SQL or the server: a problem there goes to "For Ricky" as a bug.

**Nightly cap: 3 tests.** Each test added, edited (a fix, an update, a rename, a speed-up) or deleted counts as one (a check added to an existing file counts as one), in this order: stale updates and flaky fixes, then missing tests, then unclear and slow ones. Work past the cap goes in the report only.
1. **Run the area**, every test in it, one at a time, three times each; keep the times.
2. **Failing, flaky and stale** (SWEEPS.md, Testing rules): a regression (fails only on the new build) is never touched and goes first in the report, the message and "For Ricky" as a bug. A flaky test, or a stale one with no change of behaviour: one fix attempt (wait for the page state, not a fixed sleep); if that fails, leave it and write it up. Stale because behaviour changed on purpose (HISTORY.md says so: grep it for the feature, don't read it whole): update it.
3. **Missing tests**: list the area's features (ARCHITECTURE.md's description of its files, and the code's sections) that no check covers, and write checks for as many as the cap leaves room for, each passing 3 runs out of 3. A check that would need a change outside `tests/`, the real Supabase or the live server, or that can't pass 3 out of 3 in one attempt, is not written. The rest go in the report as `Missing test: <feature>, what it would check`.
4. **Unclear and slow**: the file's first lines say what it proves and how to run it; checks have readable messages; no unexplained numbers, plain sleeps or writes outside /tmp. Speed one up only if every check still runs with the same values.

After any change, run the whole area again, and each test you changed 3 times: commit only when all pass. A new test file goes in ARCHITECTURE.md's "Run and test" and the state file.

## BACKLOG.md on `main`
All of tonight's BACKLOG.md changes go in the "For Ricky" commit (SWEEPS.md, Writing to main): removals of done items, splits, moves to Questions, entries in "Built on Nightly-backlog", and bugs a test review found (under "## Bugs", as `- [ ] (CYYMMDD) backlog: what fails; tests/<file>`). The branch never edits BACKLOG.md.

## The message
Name the sweep "backlog". After the shared part (SWEEPS.md), on a test-review night say so, with the area, the pass / flaky / failing counts before and after, and the tests changed. End with up to five open questions from "## Questions for Ricky", numbered, oldest first, each with the item it unblocks, and ask Ricky to answer by number in this session. These questions are the one exception to "never ask": the run is over, and the answers are recorded as SWEEPS.md, "Answers from Ricky" says. If there are no open questions, say so.
