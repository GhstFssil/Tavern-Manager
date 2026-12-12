# Nightly sweep: docs benchmark

Tag `docs`, no branch, share: every project's docs, every night. This sweep scores the docs of all four projects against each project's own CLAUDE.md doc rules and its code, compares the projects with each other, and keeps the running scorecard in `DOCS-SCORECARD.md`. The shared rules are in `SWEEPS.md`: read it first, then this file. Together with CLAUDE.md they are the whole job.

It changes nothing in any repository except `DOCS-SCORECARD.md` (the docs scores and the sweeps' efficiency), its own efficiency questions in this repo's BACKLOG.md (SWEEPS.md, Time and efficiency) and its HISTORY.md line here: no other edits, commits or BACKLOG entries.

## The repos
Lifebrained, Poly Runner, BSH Companion and this one (Tavern Manager): the nightly run clones all four from the server's repos into `/srv/sweeps/work/<repo>` (`lifebrained`, `poly-runner`, `bsh-companion`, `tavern-manager`). Only this one is written to. In each, fetch `main` and `next`, and list `Nightly-*` branches with `git ls-remote origin 'refs/heads/Nightly-*'`. A repo that can't be reached is scored "-".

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
Never raise again anything listed under "Declined" in DOCS-SCORECARD.md, and don't fail or warn a check for it. Number every recommendation; each names the repo, the file and the exact change, marked [fact] (a plain error) or [decision] (Ricky's call, e.g. any CLAUDE.md wording).

## Sweep efficiency
Score every nightly sweep that ran tonight (SWEEPS.md, the order), the docs benchmark included, 1 to 100. Read only what each sweep wrote tonight: its HISTORY.md line on `main` (what it did; `NN min, efficiency NN`) and the BACKLOG.md entries it added or closed tonight. A sweep with no line tonight is "-" (not run, or it didn't finish), never a guess.
- **Result**, 1 to 100: what it got done for its share: items built, fixes with tests, real findings, tests written. A share with nothing left to find, checked and said so, is 60. Nothing done, or work that failed, is under 30.
- **Time**: its minutes against its own average in "Sweep efficiency" (the first night: no change). 1 point off for every 10% over the average, at most 20; none for being faster.
- **Efficiency** = 0.4 x its own score + 0.6 x the Result, less the time points, rounded.
Then update DOCS-SCORECARD.md, "Sweep efficiency": append tonight's line to "By nights", then rebuild the table from every line there. Average: the mean of all its nights. Trend: the mean of its last 7 nights less the mean of the 7 before (blank under 8 nights), as `+N` or `-N`. The All row is the mean of every sweep's score each night.

## DOCS-SCORECARD.md
Append tonight's row to "Scores" (date, each score, worst problem); never edit earlier rows. Replace "Latest night" with the checks that failed or warned (by repo, with evidence), the comparison, and the numbered recommendations. Then SWEEPS.md, Writing to main (with tonight's efficiency questions in BACKLOG.md). When Ricky answers in this session (SWEEPS.md, Answers from Ricky), add `Applied (YYYY-MM-DD): <numbers>` at the end of "Latest night", the same way. Each one he declines also gets a line under "Declined" (kept across nights, never overwritten): the date, the repo, the file and what was declined.

## The message
Name the sweep "docs benchmark". After the shared part (SWEEPS.md): one line per repo with tonight's score, the change since the last row, and its worst problem; then every failing and warning check, by repo; then the comparison; then one line of sweep efficiency: the All average and trend, and tonight's best and worst sweep with their scores. End with all the recommendations, numbered as in the scorecard, and ask Ricky which numbers to apply in this session (the efficiency improvements are not among them: they are on the Nightly Sweep Questions page). That question is the one exception to "never ask": the run is over.
