# Nightly sweep: the backlog

Tag `backlog`, branch `Nightly-backlog` (a branch sweep), share: up to two BACKLOG.md items built a night; on a night with nothing left to build, the session becomes a test sweep (SWEEP-TESTS.md). Every night this sweep works down BACKLOG.md, builds what it can without a decision from Ricky, removes what is already done, and turns the rest into questions. The shared rules are in `SWEEPS.md`: read it first, then this file. Together with CLAUDE.md they are the whole job. This file is Ricky asking the sweep to act on BACKLOG.md entries (CLAUDE.md, Docs).

It changes only this repository. The sibling clones (`/srv/sweeps/work/bsh-companion`, `poly-runner`, `lifebrained`) are read-only: read them when an item leans on them, and turn the part that would change them into a question.

## State
`sweep-reports/STATE-backlog.md` holds only "Tests added by nights" (nothing to start with). The test areas are SWEEPS.md's (Testing rules).

## The work
Read BACKLOG.md as it is on `main` (after step 1 the branch has the same copy). Go through the items in this order: questions in "## Questions for Ricky" that Ricky has answered, then "## Bugs", then "## Ideas", each top to bottom. Skip entries marked "Parked by Ricky", the "Built on Nightly-backlog" section, open questions, "## Watch (untested)", "## Future Projects" (not this repo's work), and every "## Server" section (they run in sessions Ricky starts, on the dates they give). An entry that lists several separate points counts as one item per point.

For each item, in order:
1. **Already done** (the page, the backlog service or the SQL already do it): remove it from BACKLOG.md and say what you checked in the report.
2. **Needs a decision** (two readings are possible; it changes how something looks or feels beyond what the item says; it needs an address, a key, a secret or a new place on the server; it touches security, sign-in rules or who counts as a dev; it needs a change in another repo or on the server itself; or it is too vague to build): don't build it. Move it to "## Questions for Ricky" (SWEEPS.md, For Ricky), with one question per entry, and go on to the next item. A part that is only this repo's (the landing side of a bug across the apps) may be built if it stands alone, with the rest as a question.
3. **Too big for one night** (it would touch more than about two test areas, needs a database change and new screens together, or more than about 200 changed lines): split it. Rewrite the entry in BACKLOG.md as smaller entries in the same place, keeping its `(who, date)` and adding `split <night>`, each a part that works and ships on its own, in build order. Then take the first part as this item. A part that is still too big is split again.
4. **Build it** (SWEEPS.md, Testing rules): tests for the new behaviour in the area's test file (or a new one beside it), and the docs it changes on the branch (ARCHITECTURE.md, README.md, `tools/backlog-service/README.md`, `SERVER.md` where the server's side changes). A change to the backlog service or a `tools/server/` copy says in the report and the message that Ricky must install it. Commit it with its own HISTORY.md line. Then park it in BACKLOG.md on `main` under "## Built on Nightly-backlog (not yet published)" (create it just above "## Questions for Ricky"), as `- [x] (CYYMMDD) backlog: the item; tests/<file>`. That entry is deleted when the work reaches `main` (SWEEPS.md, Merging).
5. After two failed attempts at the same build, undo it and move the item to "## Questions for Ricky" with what went wrong.

Stop when two items are built, or every item has been looked at. A part taken from a split counts as one item. An answered question is built from its answer, and its question entry is removed when it is built.

## When there is nothing to build: the test sweep
If the backlog pass built nothing tonight because no item was left to complete (every one was already done, parked, skipped, an open question, or moved to Questions), close the backlog night first: report, push and "For Ricky", but not the message yet. Then this session becomes a test sweep session: read `SWEEP-TESTS.md` as it is on `main` (`git show origin/main:SWEEP-TESTS.md`, completely: the one other sweep file this session reads) and run a whole night of it as SWEEPS.md says, tag `tests`, from "What a night does" step 1 (its own branch `Nightly-tests`, its state file, report, HISTORY.md lines and "For Ricky" commit; first `git worktree remove --force /tmp/pr-main`). If a usage limit is near, skip it and say so in the message. On a night that built anything, stop after the backlog night and report.

## Asked questions
Every open question in "## Questions for Ricky" carries a recommended answer with a confidence and the dates it was asked (SWEEPS.md, For Ricky): `Rec: <answer> (NN%)` and `; asked YYYY-MM-DD, YYYY-MM-DD`.
- At the start of the pass, an open question already asked twice with a Rec of 80% or more is not asked again: its recommended answer becomes its answer. Record it under the question as `  - A (recommended, NN%, unanswered after two asks, YYYY-MM-DD): the answer`; it is then an answered question, built tonight like the others. The report and the message say plainly which items were built from a recommended answer, so Ricky can overrule one before it is merged.
- A question asked twice with a Rec under 80% is still asked.
- The questions the message asks (below) are chosen before the session's last "For Ricky" commit, and that commit appends tonight's date to each one's `asked` note (starting it if missing). An open question with no Rec (written before this rule) gets one then.

## BACKLOG.md on `main`
All of tonight's BACKLOG.md changes go in the "For Ricky" commit (SWEEPS.md, Writing to main): removals of done items, splits, moves to Questions, entries in "Built on Nightly-backlog". The branch never edits BACKLOG.md.

## The message
Name the sweep "backlog". After the shared part (SWEEPS.md), on a night that became a test sweep, the test sweep's part (SWEEP-TESTS.md, The message) in the same message. End with up to five open questions from "## Questions for Ricky", numbered, oldest first, each with the item it unblocks and its recommended answer and confidence ("Rec: ... (NN%)"), and ask Ricky to answer by number in this session (a plain "yes" takes the Rec). These questions are the one exception to "never ask": the run is over, and the answers are recorded as SWEEPS.md, "Answers from Ricky" says. If there are no open questions, say so.
