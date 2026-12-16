# Backlog
Either of us adds items here (bugs, ideas, questions). Newest at the top of each section. Delete an item when it's done (HISTORY.md records the change).
Format: `- [ ] (XYYMMDD) short description; where/how to reproduce`, X = who (C Claude, R Ricky), e.g. `(C261206)`.

## Server: on or after 2026-12-20
Left over from Task: Tavern server (Parts A and C and B1-B3 done 2026-12-11; HISTORY.md). Ricky pushed these to 2026-12-20 or later: don't start them before then. On or after 2026-12-20, any session that reads this section tells Ricky first thing that the GitHub sunset (B5) is due. They run in sessions Ricky starts (no scheduled sessions: they can't get the repos attached). `SERVER.md` still calls them B4 and B5.
- [ ] (R261211) backlog: B4 backups, layer 1: nightly snapshot to the box's 64 GB eMMC (`mmcblk1`) of the bare repos (`/srv/git`) and Supabase dumps (Tavern project). Done when a restore from it is tested.
- [ ] (R261211) backlog: B4 backups, layer 2 (off-site): nightly copy of the same to Ricky's Google Drive via rclone, limited to one app folder (Ricky, 2026-12-11); the Drive token stays on the server only. Done when a restore from it is tested.
- [ ] (R261211) backlog: B4 backups, layer 3, parked (Ricky, 2026-12-11): weekly copy to the Old Beast (14-year-old desktop, 1 TB; unreliable, never the only copy). If revived: it pulls over SSH when on; a missed week is logged, not fatal.
- [ ] (R261211) backlog: B5 GitHub sunset, step 1 (after about a week side by side; the landing serves the SQL files since v9): delete each repo's `release.yml` (and Poly Runner's `pages.yml`), turn Pages off, then archive the four GitHub repos (read-only, not deleted).
- [ ] (R261211) backlog: B5 GitHub sunset, step 2: take the mirror off the server: `post-receive`'s forward, `sync-from-github`, `git-sync.timer`, the token in `~/.git-credentials`, the working copies' `github` remote; delete `SERVER.md`'s "Mirror until B5" section and the "until B5" notes (SERVER.md, `tools/server/`, HANDOFF Gotchas).
- [ ] (C261211) backlog: B5 GitHub sunset, step 3: remove the `githubPage` fallbacks from `config.js` and `doorUrl()` (old github.io addresses; a landing release), and the CLAUDE.md test rule that names them (Ricky approves).
- [ ] (R261211) backlog: B5 GitHub sunset, step 4: update every repo's docs for a GitHub-free setup (ARCHITECTURE.md, SWEEPS.md, CLAUDE.md with Ricky's approval).
- [ ] (R261211) backlog: B5 GitHub sunset, step 5: decide whether `/srv/releases` gets a public page (GitHub's Releases page is the only list today).

## Parked: bring up on or after Friday 2026-12-18
Ricky parked these on 2026-12-13. On or after 2026-12-18, any session that reads this section brings them up with Ricky first thing. Before listing them, amend this list with any newer BACKLOG.md entries, in any repo, that follow from them.
- Here: building the watchdog plan (its section below; the two-command sweep prompt changes the same script as step 1), the weekly security sweep, the two-command sweep prompt, the Publish button writing HANDOFF.md (each marked in its entry).
- Here: the Server section, B4 and B5. Parking does not move its date: none starts before 2026-12-20.
- Here: the interval map's skip, move and change controls, if they need a session. The map itself is not parked.
- Poly Runner: the One Surface phases and questions (with the auto-slab, 360-degree slopes and the two Surface Run items) and Level progression with its questions.

## Watchdog plan: sessions Ricky starts (sweeps leave this section)
Plain programs take over the sweeps' routine work (planned with Ricky, 2026-12-15). Build in this order. Every step changes the server's scripts or sweep rules.
- [ ] (C261215) backlog: 1, helpers first (Ricky). Sweep open: `tools/server/nightly` switches to the branch, merges the shared branches, sets the git identity and records the start before the session begins. Sweep close: one command writes the HISTORY line, pushes to `main`, merges into `next` and prints the usage line; also script the `asked` dates and taking a Rec after two asks. Cut the replaced steps from all five repos' SWEEPS.md and backlog sweep files. Reports, merge conflicts and anything unusual stay with the session.
- [ ] (C261215) backlog: 2, test watcher: a plain program on a timer. Ricky (2026-12-15): sweeps run no tests at all (read as every sweep but the test sweep, whose work is running tests), and Publish warns while tests are waiting, running or failed (it doesn't block). Each commit lists its tests in a `Tests:` line in its message (not a per-repo doc). The watcher runs them on new commits on `next` and `Nightly-*`, only while no sweep runs, pausing around the 13:30 reboot. A test failing twice, an overrun or a cut-off test becomes a `tests:` entry under Bugs in that repo's BACKLOG.md (the backlog sweep takes it). The quick browser check goes to the watcher too; a bugs sweep fix's test runs before and after the fix, and the fix is unproven until both are in. Until the watcher runs, sweeps test as now. Changes every SWEEPS.md Testing rules, the Publish button and `tools/server/`.
- [ ] (C261215) backlog: 3, scripted checks: one command for all the docs benchmark's table updates (it still judges Impact); the five repos' shared-rules comparison in `tools/docs-checks.sh`; a daily script for the slice checks that need no judgement (server copies match the live files, `floor.png` regenerates identically, Poly Runner's byte-identical builds).
- [ ] (C261215) backlog: 4, optional health check (not in the original ask; confirm with Ricky before building): flag a failed sweep, a stopped cycle, a refused GitHub forward, low disk or the GitHub token nearing expiry (2027-03-11).

## Bugs

## Ideas

## Planned

## Built on Nightly-backlog (not yet published)
- [x] (R261215) backlog: Forecast tab in Sweeps/Trends, the next week of trends and weekly usage (split 2026-12-16-0615, part 1); tests/docs-page-smoke.js
- [x] (R261215) backlog: Forecast suggests the interval dial that meets the 12% a day usage goal (split 2026-12-16-0615, part 2); tests/docs-page-smoke.js
- [x] (C261214) docs: Efficiency: `tools/sweep-stats.py new` prints each row's HISTORY.md lines under the table; tests/sweep-stats-smoke.py
- [x] (C261215) docs: Efficiency: `tools/docs-checks.sh` lists only the last 7 days' commits without a HISTORY.md line and each live version; run on the five clones
- [x] (C261214) perf-etc: delete the spent Lifebrained move tools (inventory, export, check queries, the move test) and their mentions; tools/supabase-inventory.sql, tools/lifebrained-export.sql, tools/lifebrained-check.sql, tests/tavern-migrate.sh, ARCHITECTURE.md, SWEEPS.md, SWEEP-PERF-ETC.md; on Nightly-perf-etc
- [x] (C261214) perf-etc: Efficiency: in the SQL slice, skip the tests and timing when no SQL file (here or the two it loads) changed since the last SQL night, noting that commit in the state file; SWEEP-PERF-ETC.md, The work: slices 4 to 7, item 4; on Nightly-perf-etc

## Nightly Sweep Questions
- [ ] (C261212) backlog: Security sweep across server, repos and sites (R261211); Q: a new read-only nightly sweep, or a review session you start by hand?; Rec: a session you start about monthly that writes findings to BACKLOG.md and fixes nothing on its own (60%); SWEEPS.md; asked 2026-12-12, 2026-12-12 run 2
  - A (Ricky, 2026-12-12): Read-only weekly sweep.
  - Needs a session (2026-12-13): a new sweep goes in the nightly run's list and the cycle on the server
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261212) docs: Efficiency: in SWEEPS.md, The nightly run, have the prompt show SWEEPS.md and the sweep file in two commands, so the pair (about 30 KB) isn't cut off, saved to a file and read a second time; Q: make it?; Rec: yes (70%); SWEEPS.md, The nightly run (and `tools/server/nightly`)
  - A (Ricky, 2026-12-12): yes
  - Needs a session (2026-12-13): it changes the nightly run's prompt
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261214) backlog: Interval map controls (R261213): skip, move or swap one of today's runs from the map (the map itself is built); Q: add them, as a small overrides file the server's cycle script reads and the service writes?; Rec: yes, skip and change-sweep only, in a session you start (60%); tools/server/cycle, tools/backlog-service, docs.js dayMap(); asked 2026-12-14
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
  - A (Ricky, 2026-12-14): yes, skip and change-sweep only, in a session you start
  - Needs a session (2026-12-16): your answer asks for it in a session you start; it changes the server's cycle script and the service
- [ ] (C261215) docs: [fact] HANDOFF.md misses the 2026-12-15 publish: in the 2026-12-14 14:21 Done bullet "the code is on `next`, not yet on `main`" -> "on `main` since the 2026-12-15 11:35 Publish (`next`, `Nightly-backlog`, `Nightly-perf-etc`; no release, still 14.2)"; update "Last updated"; Q: make it?; Rec: yes (90%); HANDOFF.md, Done
  - A (Ricky, 2026-12-15): yes
- [ ] (C261216) backlog: Sweeps Weekly Digest (R261215): a weekly sweep summarizing all sweeps' work, read in a Sweeps/Trends tab; Q: build the sweep and tab together in a session you start (the server's run list and cycle need a weekly slot)?; Rec: yes, weekly, no code changes, writing one report file on main that the tab shows (70%); tools/server/nightly, tools/server/cycle, docs.js; asked 2026-12-16
  - A (Ricky, 2026-12-16): yes, weekly, no code changes, writing one report file on main that the tab shows
- [ ] (C261216) backlog: Forecast's dial suggestions (R261215): only the interval is suggested, for the 12% a day usage goal; Q: should it also suggest each repo's backlog and questions dials, from the health checks (open items about a night's work, open questions about the open items)?; Rec: yes, from those two checks (60%); trends.js forecast(); asked 2026-12-16
  - A (Ricky, 2026-12-16): yes, from those two checks
- [ ] (C261216) perf-etc: The art slice can't check the floor picture: the server lacks the two Python libraries that draw it (numpy, Pillow); Q: install them there, in a session you start?; Rec: yes (65%); tools/make_floor.py, SWEEP-PERF-ETC.md slice 5

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) backlog: Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) backlog: Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) backlog: "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) backlog: A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) backlog: Balancing/development/analysis app for Portent.
- [ ] (R261205) backlog: An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
