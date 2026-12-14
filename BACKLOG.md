# Backlog
Either of us adds items here (bugs, ideas, questions). Newest at the top of each section. Delete an item when it's done (HISTORY.md records the change).
Format: `- [ ] (XYYMMDD) short description; where/how to reproduce`, X = who (C Claude, R Ricky), e.g. `(C261206)`.

## Server: on or after 2026-12-20
Left over from Task: Tavern server (Parts A and C and B1-B3 done 2026-12-11; HISTORY.md). Ricky pushed these to 2026-12-20 or later: don't start them before then. On or after 2026-12-20, any session that reads this section tells Ricky first thing that the GitHub sunset (B5) is due. They run in sessions Ricky starts (no scheduled sessions: they can't get the repos attached). `SERVER.md` still calls them B4 and B5.
- [ ] (R261211) B4 backups, layer 1: nightly snapshot to the box's 64 GB eMMC (`mmcblk1`) of the bare repos (`/srv/git`) and Supabase dumps (Tavern project). Done when a restore from it is tested.
- [ ] (R261211) B4 backups, layer 2 (off-site): nightly copy of the same to Ricky's Google Drive via rclone, limited to one app folder (Ricky, 2026-12-11); the Drive token stays on the server only. Done when a restore from it is tested.
- [ ] (R261211) B4 backups, layer 3, parked (Ricky, 2026-12-11): weekly copy to the Old Beast (14-year-old desktop, 1 TB; unreliable, never the only copy). If revived: it pulls over SSH when on; a missed week is logged, not fatal.
- [ ] (R261211) B5 GitHub sunset, step 1 (after about a week side by side; the landing serves the SQL files since v9): delete each repo's `release.yml` (and Poly Runner's `pages.yml`), turn Pages off, then archive the four GitHub repos (read-only, not deleted).
- [ ] (R261211) B5 GitHub sunset, step 2: take the mirror off the server: `post-receive`'s forward, `sync-from-github`, `git-sync.timer`, the token in `~/.git-credentials`, the working copies' `github` remote; delete `SERVER.md`'s "Mirror until B5" section and the "until B5" notes (SERVER.md, `tools/server/`, HANDOFF Gotchas).
- [ ] (C261211) B5 GitHub sunset, step 3: remove the `githubPage` fallbacks from `config.js` and `doorUrl()` (old github.io addresses; a landing release), and the CLAUDE.md test rule that names them (Ricky approves).
- [ ] (R261211) B5 GitHub sunset, step 4: update every repo's docs for a GitHub-free setup (ARCHITECTURE.md, SWEEPS.md, CLAUDE.md with Ricky's approval).
- [ ] (R261211) B5 GitHub sunset, step 5: decide whether `/srv/releases` gets a public page (GitHub's Releases page is the only list today).

## Parked: bring up on or after Friday 2026-12-18
Ricky parked these on 2026-12-13. On or after 2026-12-18, any session that reads this section brings them up with Ricky first thing. Before listing them, amend this list with any newer BACKLOG.md entries, in any repo, that follow from them.
- Here: the watchdog plan, the weekly security sweep, the two-command sweep prompt, the Publish button writing HANDOFF.md (each marked in its entry).
- Here: the Server section, B4 and B5. Parking does not move its date: none starts before 2026-12-20.
- Here: the interval map's skip, move and change controls, if they need a session. The map itself is not parked.
- Bloodsoup Hell: install Node 22 and the Python `markdown` module on the server.
- Poly Runner: the One Surface phases and questions (with the auto-slab, 360-degree slopes and the two Surface Run items) and Level progression with its questions.

## Bugs

## Ideas

## Built on Nightly-backlog (not yet published)
- [x] (C261214) backlog: interval map on the Sweeps tab: today's runs so far, the one going and the slots to come (the backlog service needs reinstalling); tests/docs-page-smoke.js, tests/backlog-service-smoke.py
- [x] (C261214) backlog: the backlog editor redraws only the sections an edit touches; tests/backlog-page-smoke.js
- [x] (C261214) backlog: the dev pages share one sign-in and service helper; tests/backlog-page-smoke.js, tests/questions-page-smoke.js, tests/docs-page-smoke.js
- [x] (C261214) backlog: the page tests share their mocked sign-in and service setup (tests/page-mock.js); tests/*-page-smoke.js

## Nightly Sweep Questions
- [ ] (C261213) backlog: Watchdog plan: review the sweeps for regular tasks a plain script could serve them (R261213); Q: a sweep may read only its own sweep file, so it can't review them all: draft the plan in a session you start?; Rec: yes, a session that reads every sweep file and the server's nightly and cycle scripts and writes the plan to BACKLOG.md (80%); SWEEP-*.md, tools/server/nightly, tools/server/cycle; asked 2026-12-13
  - A (Ricky, 2026-12-13): yes, a session that reads every sweep file and the server's nightly and cycle scripts and writes the plan to BACKLOG.md
  - Needs a session (2026-12-13): the plan needs every sweep file and the server scripts
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261213) backlog: Efficiency: have the docs benchmark run `sh tools/docs-checks.sh` first and judge only from its output plus the docs (built tonight on Nightly-backlog); Q: make it?; Rec: yes (80%); SWEEP-DOCS.md, The checks; asked 2026-12-13
  - A (Ricky, 2026-12-13): yes
- [ ] (C261212) backlog: Security sweep across server, repos and sites (R261211); Q: a new read-only nightly sweep, or a review session you start by hand?; Rec: a session you start about monthly that writes findings to BACKLOG.md and fixes nothing on its own (60%); SWEEPS.md; asked 2026-12-12, 2026-12-12 run 2
  - A (Ricky, 2026-12-12): Read-only weekly sweep.
  - Needs a session (2026-12-13): a new sweep goes in the nightly run's list and the cycle on the server
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261212) docs: Efficiency: in SWEEPS.md, The nightly run, have the prompt show SWEEPS.md and the sweep file in two commands, so the pair (about 30 KB) isn't cut off, saved to a file and read a second time; Q: make it?; Rec: yes (70%); SWEEPS.md, The nightly run (and `tools/server/nightly`)
  - A (Ricky, 2026-12-12): yes
  - Needs a session (2026-12-13): it changes the nightly run's prompt
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261213) docs: [decision] The Docs page's Publish button writes no HANDOFF.md, so after its 2026-12-12 22:04 publishes three HANDOFFs fell over a day behind: have it also add a Done line ("YYYY-MM-DD HH:MM: version N published with the Publish button: <branches merged>") and set "Last updated" in the repo's HANDOFF.md; Q: make it?; Rec: yes (65%); tools/backlog-service (Publish), each repo's CLAUDE.md, Shipping
  - A (Ricky, 2026-12-13): yes
  - Needs a session (2026-12-13): the CLAUDE.md change spans every repo
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261213) docs: Efficiency: in tools/sweep-stats.py, read the own score from "NN min, efficiency NN" first: OWN_RE took last run's "efficiency questions ... 12" as an own score of 12, so the benchmark had to find and correct the row by hand; Q: make it?; Rec: yes (85%); tools/sweep-stats.py, OWN_RE and own_score()
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) perf-etc: A compiled Python file is committed by mistake (tools/backlog-service/__pycache__/, already in .gitignore; every test run rewrites it); Q: delete it from the repo?; Rec: yes (90%); tools/backlog-service/__pycache__/backlog_service.cpython-313.pyc
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) perf-etc: Efficiency: keep the backlog service measuring script (git calls and time per request on a sandbox repo) as tools/measure-service.py, like tools/measure-landing.js, so slice 3 nights reuse it; Q: make it?; Rec: yes (70%); SWEEP-PERF-ETC.md, The work: slices 1 to 3
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) docs: [fact] HANDOFF.md misses v14.1: Done, add "2026-12-13 16:24: v14.1 published with the Publish button: the Sweeps/Trends page (`sweeps.html`), `tools/docs-checks.sh`, `tools/measure-landing.js`."; In progress "Live (landing v14)" -> "Live (landing v14.1)"; Next step 1 "ran at 23:15" -> "ran in the day's last slot"; update "Last updated"; Q: make it?; Rec: yes (90%); HANDOFF.md, Done, In progress, Next steps; asked 2026-12-14
- [ ] (C261213) docs: [fact] README.md says the only backend is the Tavern sign-in: "Its only backend is the Tavern account sign-in" -> "Its backends are the Tavern account sign-in and, for dev accounts, the backlog service behind the Backlog, Nightly Sweep Questions, Docs and Sweeps/Trends pages"; Q: make it?; Rec: yes (85%); README.md, intro; asked 2026-12-14
- [ ] (C261213) docs: [fact] The sweep tabs moved from the Docs page to Sweeps/Trends (v14.1): "Docs page, Dials tab" -> "Sweeps/Trends page, Dials tab" (SWEEPS.md, Dials; SWEEP-DIALS.md, intro), "The Docs page's Sweeps tab" -> "The Sweeps/Trends page's Sweeps tab" (SWEEPS.md, The sweep cycle), "Docs page, Trends tab" -> "Sweeps/Trends page, Trends tab" (SWEEP-DOCS.md, Backlogs); Q: make it?; Rec: yes (90%); SWEEPS.md, SWEEP-DIALS.md, SWEEP-DOCS.md; asked 2026-12-14
- [ ] (C261213) docs: [fact] SWEEP-DOCS.md still treats Portent Companion as having no code and no sweeps (both changed 2026-12-13): delete "**Portent Companion before its code** ..." under The checks and the "first night that scores Portent Companion adds a column" exception under DOCS-SCORECARD.md; Q: make it?; Rec: yes (85%); SWEEP-DOCS.md, The checks and DOCS-SCORECARD.md; asked 2026-12-14
- [ ] (C261213) docs: Efficiency: name `tools/docs-checks.sh` in SWEEP-DOCS.md, The checks, and have it read each repo's `origin/main` instead of the clone's working files (tonight they were behind after the answers commits), so the benchmark runs it instead of checking by hand; Q: make it?; Rec: yes (80%); SWEEP-DOCS.md, The checks; tools/docs-checks.sh; asked 2026-12-14
- [ ] (C261214) backlog: Interval map controls (R261213): skip, move or swap one of today's runs from the map (the map itself is built); Q: add them, as a small overrides file the server's cycle script reads and the service writes?; Rec: yes, skip and change-sweep only, in a session you start (60%); tools/server/cycle, tools/backlog-service, docs.js dayMap(); asked 2026-12-14
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261214) backlog: Offload testing from the non-test sweeps (R261213): each session logs the sections (or tests) it touched in a per-repo doc, one watcher runs them on each new non-main commit, queues overruns, logs failures to a doc on main for the test sweep, warns on a big overrun or cut-off tests and pauses near the reboot; Q: plan it together with the watchdog plan instead of a sweep building it?; Rec: yes, in that planning session, with sessions listing the tests to run (70%); SWEEPS.md, Testing rules; tools/server/; asked 2026-12-14
- [ ] (C261214) backlog: Efficiency: split ARCHITECTURE.md's docs.html bullet (one paragraph of several thousand characters) into a short bullet per tab, so a sweep reads and edits only the tab it touches; Q: make it?; Rec: yes (65%); ARCHITECTURE.md, the docs.html bullet; asked 2026-12-14
- [ ] (C261214) perf-etc: The Lifebrained move is done, so its one-off tools (inventory, export, check queries and the move test) are spent; Q: delete them (git history keeps them; rolling back to the old project doesn't need them)?; Rec: yes (65%); tools/supabase-inventory.sql, tools/lifebrained-export.sql, tools/lifebrained-check.sql, tests/tavern-migrate.sh, and their mentions in ARCHITECTURE.md, SWEEPS.md, SWEEP-PERF-ETC.md
- [ ] (C261214) perf-etc: Efficiency: in the SQL slice, skip the tests and timing when no SQL file (here or the two it loads) changed since the last SQL night, noting that commit in the state file; Q: make it?; Rec: yes (70%); SWEEP-PERF-ETC.md, The work: slices 4 to 7, item 4

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) Balancing/development/analysis app for Portent.
- [ ] (R261205) An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
