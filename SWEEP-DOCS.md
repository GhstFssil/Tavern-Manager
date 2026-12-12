# Nightly sweep: docs benchmark

Tag `docs`, no branch, share: every project's docs, every night. This sweep scores the docs of all four projects against each project's own CLAUDE.md doc rules and its code, compares the projects with each other, and keeps the running scorecard in `DOCS-SCORECARD.md`. The shared rules are in `SWEEPS.md`: read it first, then this file. Together with CLAUDE.md they are the whole job.

It changes nothing in any repository except `DOCS-SCORECARD.md` (the docs scores and the sweeps' efficiency), its own efficiency questions in this repo's BACKLOG.md (SWEEPS.md, Time and efficiency), its recommendations as questions in the BACKLOG.md of the repo each is about ("The recommendations"), and one HISTORY.md line in each repo it wrote to: no other edits, commits or BACKLOG entries.

## The repos
Lifebrained, Poly Runner, BSH Companion and this one (Tavern Manager): the nightly run clones all four from the server's repos into `/srv/sweeps/work/<repo>` (`lifebrained`, `poly-runner`, `bsh-companion`, `tavern-manager`). Only this one is written to. In each, fetch `main` and `next`, and list `Nightly-*` branches with `git ls-remote origin 'refs/heads/Nightly-*'`. A repo that can't be reached is scored "-". This one gets the scorecard; any of the four may get recommendation questions.

## What to read
In each repo, on `main`: CLAUDE.md, HANDOFF.md, BACKLOG.md, ARCHITECTURE.md, README.md and the other top-level `.md` docs (Poly-Runner: GLOSSARY.md, SWEEPS.md, SWEEP-*.md; BSH-Companion: USER_GUIDE.md, SWEEPS.md, SWEEP-*.md; Lifebrained: SWEEPS.md, SWEEP-*.md; here: SWEEPS.md, SWEEP-*.md, and only the last row, "Sweep efficiency" and "Latest night" of DOCS-SCORECARD.md), plus HANDOFF.md and BACKLOG.md on `next`. Don't read HISTORY.md whole: check its last lines and grep it against `git log`. Don't read audit-notes.md, sweep-reports/ or poly-runner.html. Read code only to check what a doc claims (grep and short line ranges).

## The checks
Score each pass / warn / fail, with one line of evidence:
- CLAUDE.md: 25 +/- 3 rules (22 to 28); every file, path, script and command it names exists.
- HANDOFF.md: under 40 lines; has Goal, Done, In progress, Decisions, Next steps, Gotchas; "Last updated" no more than a day older than the newest commit on `next`; "Next steps" not already done.
- BACKLOG.md: entries match `- [ ] (XYYMMDD) text`, X = C (Claude) or R (Ricky) (sweeps: `(CYYMMDD) <tag>: text`; every repo's "Built on Nightly-backlog" entries and declined `Efficiency:` entries in "Nightly Sweep Questions" use `- [x]`); none already done in the code; no duplicates.
- HISTORY.md: every non-merge commit on `main` and `next` in the last 7 days has a matching line in the right format; `git log -p` on HISTORY.md shows only additions.
- ARCHITECTURE.md: every path and file it names exists; versions and cache names match `APP_VERSION` / `CACHE` (Poly-Runner: the `<div class="ver">` label); the structure it describes matches the code.
- README.md (and USER_GUIDE.md): current features (no version check; Poly-Runner: no features check, Ricky 2026-12-07); no instructions that no longer work.
- Sweep docs (every repo with a SWEEPS.md): its table, times and prompt match its SWEEP-*.md files. Poly-Runner: GLOSSARY terms used as spelled.
- Economy: no two docs point back and forth for the same fact (each fact lives in one doc; the other links to it), no doc says in many words what fewer, plainer ones would (name the longest few, with the shorter text), and no doc is stale or unread (nothing links to it and no rule names it).
- Cross-doc: HANDOFF and ARCHITECTURE agree on version; HANDOFF, ARCHITECTURE and README agree on hosting address and branches.
Each repo's score is passes / checks scored.

## The comparison
Compare the four repos' copies of the shared rules (Session economy, Docs, Testing, Shipping, Rules maintenance) and list each wording difference, saying whether it looks intended (a real project difference) or like drift. For each doc type, name the repo with the best example and why, in one line.

## The recommendations
Up to ten a night, the most important first. Each names the repo, the file and the exact change, marked [fact] (a plain error) or [decision] (Ricky's call, e.g. any CLAUDE.md wording). They go nowhere but the questions: not in the scorecard, not in the message.
- **As questions.** Each is a question in the BACKLOG.md, on `main`, of the repo it is about, under "## Nightly Sweep Questions" (SWEEPS.md, For Ricky, for the form and placement): `- [ ] (CYYMMDD) docs: [fact] the change, short; Q: make it?; Rec: yes (NN%); the file and section`. The Nightly Sweep Questions page shows it in that repo's tab, and that repo's backlog sweep builds it once answered (a "yes" to a [decision] is Ricky's approval for that change, CLAUDE.md included). A [decision] gets a Rec of 75% at most, so the backlog sweeps never take it after two asks.
- **Not twice.** Don't raise one already open there (note the night instead: `; asked YYYY-MM-DD`), and never raise again anything under "Declined" in DOCS-SCORECARD.md, nor fail or warn a check for it. Before raising, look in each repo's BACKLOG.md history on `main` since the last night for `docs:` entries removed with an answer of no (`git log -p --since=<last night> origin/main -- BACKLOG.md`, the removed `docs:` lines and the `A (Ricky, ...)` line under each); add each to "Declined".
- **Writing them.** In each repo that gets one, work as in SWEEPS.md, Writing to main (a worktree from a fresh `main`, BACKLOG.md and one HISTORY.md line, `Nightly <night>: docs questions`, push, then merge `main` into `next`; a conflict: leave that merge undone and say so). In this repo they go in the same commit as the scorecard.

## Sweep efficiency
Measure the sweeps, don't only take their word: `tools/sweep-stats.py` (its header has the columns and the stat score formula).
1. **New rows.** `python3 tools/sweep-stats.py new` prints a row for every finished sweep the table doesn't have yet (tonight's, and last night's docs benchmark, which was still running then): how it ended, its own score, minutes, turns, tokens, cost, and its commits, files and lines changed. A "-" is left as it is, never guessed (an own score the script couldn't read may be taken from the sweep's HISTORY.md line, `efficiency NN`).
2. **Impact**, the one judged column, 0 to 3, for each new row: 0 nothing done, or work that failed; 1 its share checked with nothing to show (or only notes and questions), and it said so; 2 solid: an item built, a fix with tests, a real finding, tests that guard something; 3 major: several items, an important bug, a measured gain. Judge from what the sweep wrote that night: its HISTORY.md line, the BACKLOG.md entries it added or closed, and its commits' subjects (`git log --oneline` over the row's time); no deeper reads.
3. **Write.** Append the rows, with Impact filled in, to DOCS-SCORECARD.md, "Stats by nights". Then replace the "Sweep efficiency" table with `python3 tools/sweep-stats.py trends`: each stat's average and trend per sweep, the stat score and its gap to the sweep's own score.
4. **Backlogs.** Append `python3 tools/sweep-stats.py backlog` to "Backlog by nights" (each repo's open questions and items at the end of a finished night's run, and how many of each it added and removed), then replace the "Backlog trends" table with `python3 tools/sweep-stats.py backlog-trends`. All of it is also on the Tavern landing's Docs page, Trends tab.

## DOCS-SCORECARD.md
Append tonight's row to "Scores" (date, each score, worst problem); never edit earlier rows. Replace "Latest night" with the checks that failed or warned (by repo, with evidence) and the comparison, and one line: how many recommendation questions went to each repo. Then SWEEPS.md, Writing to main (with tonight's efficiency and recommendation questions in BACKLOG.md). "Declined" (kept across nights, never overwritten) gets a line for each recommendation answered no ("The recommendations"): the date, the repo, the file and what was declined.

## The message
Name the sweep "docs benchmark". After the shared part (SWEEPS.md): one line per repo with tonight's score, the change since the last row, and its worst problem; then every failing and warning check, by repo; then the comparison; then two lines of sweep efficiency: tonight's total cost and minutes against their trend, tonight's best and worst sweep by stat score, and the widest gap between a sweep's own score and its stat score. Then one line on the backlogs: questions and items added and removed by last night's run, all repos together. End with how many recommendation questions went to each repo, on the Nightly Sweep Questions page. It asks Ricky nothing.
