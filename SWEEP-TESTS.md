# Nightly sweep: the test suite

Tag `tests`, branch `Nightly-tests` (a branch sweep), one test area per night, at most the `edits:tests` dial of tests changed. It is not scheduled on its own: a backlog night that finds nothing left to build becomes a test sweep night (SWEEP-BACKLOG.md, "When there is nothing to build"). Every such night this sweep checks one area's tests for failing, flaky, stale and unclear ones, makes slow ones faster with the same checks, and writes tests for features in that area with no test. It changes only `tests/`, never the page, the backlog service, the SQL or the server. The shared rules are in `SWEEPS.md`: read it first, then this file (its "Take tonight's share" step: the state file's "Next area"). Together with CLAUDE.md they are the whole job.

Never change features, looks, sign-in rules or design: anything like that goes to Ricky (SWEEPS.md, For Ricky).

## State
`sweep-reports/STATE-tests.md` holds `Next area: landing` (the starting value) and "Tests added by nights". Areas, in order, and their tests (SWEEPS.md, Testing rules): landing (`tests/account-smoke.js`), backlog pages (`tests/backlog-page-smoke.js`, `tests/questions-page-smoke.js`), backlog service (`tests/backlog-service-smoke.py`), SQL (`tests/tavern-sql.sh`, `tests/tavern-migrate.sh`, `tests/supabase-stub.sql`); after SQL comes landing.

**Nightly cap: the `edits:tests` dial (SWEEPS.md, Dials).** Each test added, edited (a fix, an update, a rename, a speed-up) or deleted counts as one (a check added to an existing file counts as one), in this order: stale updates and flaky fixes, then missing tests, then unclear and slow ones. Work past the cap goes in the report only; the area comes round again in four test nights. A regression is never touched, so it never counts.

## The work
1. **Run the area**, every test in it, one at a time, three times each; keep the times.
2. **Failing, flaky and stale** (SWEEPS.md, Testing rules: re-run alone twice, then on the previous build):
   - Fails only on the current build: a regression. Leave the code and the test alone; it goes first in the report, the message and "For Ricky".
   - Flaky, or stale with no change of behaviour: one fix attempt (wait for the page state, not a fixed sleep). If that fails, leave it, and add `- [ ] (CYYMMDD) tests: Flaky test: <file>, <check>` to "## Bugs" in BACKLOG.md ("For Ricky").
   - Stale because behaviour changed on purpose (HISTORY.md says so: grep it for the feature, don't read it whole): update it.
3. **Unclear tests**: the file's first lines missing or not saying what it proves and how to run it, checks without a readable message, unexplained numbers, a plain sleep, writing outside /tmp, a real Supabase address or the live server's paths. Fix them (`git mv` for a rename, and fix ARCHITECTURE.md's "Run and test").
4. **Slow tests** (the slowest test in the area, and any over 2 minutes): fixed waits, repeated page loads that could be shared. Speed one up only if every check still runs with the same values; record before and after times (3 runs each). Never loosen, drop or merge away a check.
5. **Missing tests**: list the area's features (ARCHITECTURE.md's description of its files, the code's sections, `tools/backlog-service/README.md`) that no check covers, and write checks for as many as the cap leaves room for, each passing 3 runs out of 3. A check that would need a change outside `tests/`, the real Supabase or the live server, or that can't pass 3 out of 3 in one attempt, is not written. One that would show a sign-in or dev-only rule letting the wrong person in is a possible bug: don't commit it; it goes first in the report and to "For Ricky" as a question. The rest go in the report as `Missing test: <feature>, what it would check`.

After any change, run each test you changed 3 times (a combine: the new test; a deletion: nothing). Don't run the area or the whole suite again: commit when those pass. A new test file goes in ARCHITECTURE.md's "Run and test" on the branch.

## Economy
Read the area for economy as much as for failures: each test's run time, and the tokens a night spends reading it, are a cost. Economy changes come after the slow ones in the nightly cap.
- **Combine**: two tests that check the same code and usually run together (the same area, the same setup) become one when that saves time (one boot, page load or build instead of two) and keeps every check, with the same values and thresholds. Record before and after times (3 runs each). A combine counts as one test changed.
- **Stale**: a test, fixture or helper nothing runs or names (grep the tests, the runner, the docs and the state files) is deleted (one test changed); one you are not sure of goes in the report.
- **Wording**: a check message, comment or first line that would say the same in fewer, plainer words gets them. Never change what a check checks.
- **Docs**: two docs that point back and forth for the same thing, or a doc line that would be simpler with the same result, are not edited here (docs other than the tests' own README belong to `main`): write each as a question for Ricky with a Rec (combine into which file, or the simpler text).

## BACKLOG.md on `main`
Only in the "For Ricky" commit (SWEEPS.md): questions, regressions and flaky tests it could not fix, under "## Bugs" or "## Nightly Sweep Questions". The branch never edits BACKLOG.md.

## The message
Name the sweep "the test suite", and give the area, the pass / flaky / failing counts before and after, the total time before and after (and what economy saved), and the tests changed (one line each).
