# Nightly sweep: performance & etc.

Tag `perf-etc`, branch `Nightly-perf-etc` (a branch sweep), 7 slices, one a night (modeled on Poly Runner's performance sweep). Slices 1 to 3 measure the page, the backlog editor and the backlog service for wasted work and make them lighter only where the output is provably the same; slices 4 to 7 ("etc.") read the files no other sweep reads. Every slice is read for economy as much as for speed. The shared rules are in `SWEEPS.md`: read it first, then this file. Together with CLAUDE.md they are the whole job.

Never change features, sign-in or dev-only rules, addresses in `config.js`, the button names, looks or design: anything like that goes to Ricky (SWEEPS.md, For Ricky).

## State
`sweep-reports/STATE-perf-etc.md` holds `Next slice: 1` (the starting value) and "Tests added by nights". Close the night by moving it on by one; after 7 comes 1.

## Slices
- 1. The landing: `index.html`, `app.js`, `style.css`, `config.js` (read only).
- 2. The backlog editor and the Nightly Sweep Questions page: `backlog.html`, `backlog.js`, `backlog.css`, `questions.html`, `questions.js`.
- 3. The backlog service: `tools/backlog-service/`.
- 4. etc., SQL: `supabase/tavern-account.sql`.
- 5. etc., art: `tools/make_floor.py`, `assets/` (floor, fonts and their licenses), `favicon.svg`.
- 6. etc., the server copies: `tools/server/` and what `SERVER.md` says about them.
- 7. etc., the rest: `docs/`, `vendor/` (read only: note versions), `.github/workflows/` (until B5 retires them: read only).

## The work: slices 1 to 3 (performance)
Measure what headless runs can: the landing's load time, requests and bytes at load (fonts, the floor, the Supabase library only when configured), time to sign in and draw against the mocked project (`tests/account-smoke.js`'s setup); the editor's time to load a tab, redraws per edit (whole list redrawn for one change), payload sizes on save, work repeated after a 409; the service's time per request on the sandbox repos of `tests/backlog-service-smoke.py`, git commands per request, files read twice, and anything that scales badly with a long BACKLOG.md.

Make a change only if (a) it saves a measurable amount, (b) the output is provably the same (the same page at 390px and 1280px, the same saved text and commits, plus the related tests, named in `Tests:`) and (c) it is small and local. Record before and after numbers in the report. A change to the service needs installing on the server: say so (SWEEPS.md, Unattended rules). A bigger idea goes to "For Ricky" with the estimated gain and the risk, never into the code. Never trade away behaviour, safety or looks for speed.

**Nothing worth measuring**: say "nothing to measure" in the report and the message, and go on to economy.

## The work: slices 4 to 7 (etc.)
- 4, SQL: first hash the SQL the test loads (`cat supabase/tavern-account.sql ../BSH-Companion/supabase/{schema,campaigns,username-login}.sql ../Lifebrained/supabase-setup.sql | git hash-object --stdin`). If it equals the state file's `SQL checked:` value, skip the tests and timing and say so. Otherwise note the new value on that line, run the SQL tests (SWEEPS.md, Testing rules) and read the file for edges (re-running it, an empty table, a user with no profile) and work that grows with the tables (`EXPLAIN` on a filled throwaway database). Never change the SQL here: findings go to Ricky (he runs it in Supabase).
- 5, art: `python3 tools/make_floor.py` in a copy (`git worktree add /tmp/etc HEAD`) must make a `floor.png` identical to the committed one (it is seeded); font files are the ones the CSS loads, each with its license; nothing in `assets/` is unused. `/srv/sweeps/logs/daily-checks.txt` (the daily checks, `tools/server/daily-checks`) already has the `floor.png` and server-copy results; read it instead of redoing them (a `skip` or a `FAIL` is yours to look into; a missing or day-old file: do them yourself).
- 6, the server copies: `sh -n` each shell script and check each copy against the live file `tools/server/README.md` says it is (`diff`, reading only: this is the one thing under `/srv` and `~/.config` this sweep may read, and it never writes there). A copy that differs, a step that would fail, or a claim in `SERVER.md` that isn't so goes to Ricky with a Rec; the sweep never changes a copy here. The server-copy results are in the daily checks' file too (slice 5); do the `sh -n` and the step-would-fail reading yourself.
- 7, the rest: `docs/` against the code and `SERVER.md` (stale pages, facts held in two places); `vendor/` is the version ARCHITECTURE.md says.

## Economy (every slice)
Look for wasted work (a step done twice, a file read twice, a value worked out on every call that never changes), a file, rule or function nothing uses (grep the code, tests, tools and docs), code or wording that would say the same more simply, and two docs (or a doc and a comment) that point back and forth for the same thing. Fix only what is small, local and provably the same output, with the tests above. Removing a file, and any doc change on `main`, goes to Ricky with a Rec (which to delete, which doc should hold the fact, the simpler text).

## The message
Name the sweep "performance & etc.", say which slice, and give the before and after numbers for anything changed.
