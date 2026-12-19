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
- Here: building the watchdog plan (its section below), the weekly security sweep, the Publish button writing HANDOFF.md (each marked in its entry).
- Here: the Server section, B4 and B5. Parking does not move its date: none starts before 2026-12-20.
- Here: the interval map's skip, move and change controls, if they need a session. The map itself is not parked.
- Poly Runner: the One Surface phases and questions (with the auto-slab, 360-degree slopes and the two Surface Run items) and Level progression with its questions.
- [ ] (R261216) Another idea for this section, but it will be best to wait until after collecting at least a few days of data after the friday reset.
  Consider restructuring the test sweeps by removing the ones that run on individual repos and creating a unified one that runs on all.
  Instead of running on a set schedule, set up the test watchdog function to trigger another helper function when one or more tests fail, bumping each regular sweep back one interval and adding a run of the new test sweep to the next available slot to fix the error.
  It would be best to make these new test sessions purely troubleshooters, and offload the current test bookkeeping/benchmarking/improvement functions to other sweeps.
  Goal: to improve test sweep usage efficiency and close gaps in the new process at the same time.
  Possible further efficiency improvement: Balance the number of sweeps per repo better and stagger them by blocks (e.g. the backlog block runs the backlog sweeps for all repos), slotting a test troubleshooter in only at the end of a block; that way, the troubleshooter is running as little as possible and more likely to make a worthwhile number of fixes per session, without introducing any risk of a failure in one project escaping into its next sweep.

## Watchdog plan: sessions Ricky starts (sweeps leave this section)
Plain programs take over the sweeps' routine work (planned with Ricky, 2026-12-15). Build in this order. Every step changes the server's scripts or sweep rules.
- [ ] (C261216) backlog: 5, cost check of the test watcher (Ricky, 2026-12-16): after the first full sweep cycle under the new rules (sweeps resume 2026-12-18 09:10; 15 sweeps), compare each sweep's own cost estimate with the old ones. Method: read the `result` lines of `/srv/sweeps/logs/*.log` (`total_cost_usd`, else the sum of `costUSD` in `model_usage_since_last_result`), with the minutes and `Counts: built` from the `.md` beside it; per sweep type and per item built. Baseline (2026-12-13 to 15, tests run by the sweeps): backlog sweeps $0.30 to $3.00 each, Poly Runner $1.63 to $3.00 for 4 to 8 items in 16 to 17 min; the first run under the new rules (Poly Runner backlog, 2026-12-16 20:30) $0.35, 3 items, 1 min. The $205 a week Ricky quotes is about $2 a point of the weekly limit in the old reports (rounded). Also count: `tests:` entries the watcher added, and how many were real regressions; what the test sweeps cost; whether the widened backlog rule (other sweeps' tasks up to the dial) raised a night's cost. Report in one short table; delete this entry afterwards.

## Bugs

## Ideas

## Planned

## Built on Nightly-backlog (not yet published)

## Nightly Sweep Questions
- [ ] (C261219) perf-etc: docs/tavern-account.md still reads as a draft "for Ricky's approval" with open points and a "needs OK on the landing's no-backend rule" line, though the landing sign-in and roles are built; Q: mark it Status: done and drop the Open points section (or delete the file)?; Rec: mark done, drop Open points (70%); docs/tavern-account.md lines 2, 33, 36-38
- [ ] (C261212) backlog: Security sweep across server, repos and sites (R261211); Q: a new read-only nightly sweep, or a review session you start by hand?; Rec: a session you start about monthly that writes findings to BACKLOG.md and fixes nothing on its own (60%); SWEEPS.md; asked 2026-12-12, 2026-12-12 run 2
  - A (Ricky, 2026-12-12): Read-only weekly sweep.
  - Needs a session (2026-12-13): a new sweep goes in the nightly run's list and the cycle on the server
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
- [ ] (C261214) backlog: Interval map controls (R261213): skip, move or swap one of today's runs from the map (the map itself is built); Q: add them, as a small overrides file the server's cycle script reads and the service writes?; Rec: yes, skip and change-sweep only, in a session you start (60%); tools/server/cycle, tools/backlog-service, docs.js dayMap(); asked 2026-12-14
  - Parked by Ricky (2026-12-13): bring up again on or after Friday 2026-12-18.
  - A (Ricky, 2026-12-14): yes, skip and change-sweep only, in a session you start
  - Needs a session (2026-12-16): your answer asks for it in a session you start; it changes the server's cycle script and the service
- [ ] (C261216) backlog: Sweeps Weekly Digest (R261215): a weekly sweep summarizing all sweeps' work, read in a Sweeps/Trends tab; Q: build the sweep and tab together in a session you start (the server's run list and cycle need a weekly slot)?; Rec: yes, weekly, no code changes, writing one report file on main that the tab shows (70%); tools/server/nightly, tools/server/cycle, docs.js; asked 2026-12-16
  - A (Ricky, 2026-12-16): yes, weekly, no code changes, writing one report file on main that the tab shows
  - Needs a session (2026-12-16): your answer asks for it in a session you start; it needs a weekly slot in the server's run list and cycle
- [ ] (C261216) perf-etc: The art slice can't check the floor picture: the server lacks the two Python libraries that draw it (numpy, Pillow); Q: install them there, in a session you start?; Rec: yes (65%); tools/make_floor.py, SWEEP-PERF-ETC.md slice 5; asked 2026-12-16
  - A (Ricky, 2026-12-16): yes
  - Needs a session (2026-12-17): installing Python libraries is a change to the server itself
- [ ] (C261216) backlog: Efficiency: the page tests print only failures and the final count (all lines with VERBOSE=1); Q: make it?; Rec: yes (70%); tests/page-mock.js ok(); asked 2026-12-16
  - A (Ricky, 2026-12-16): Clarify what the ask here is.
- [ ] (C261218) docs: Poly Runner's BACKLOG.md has 14 `**Q:**` questions under "## Planned" (One Surface Q1-Q6, Progression Q1-Q8) and several `Efficiency:`/`Q:` entries in "## Nightly sweep suggestions" that never show on the Nightly Sweep Questions page; Q: move them into its questions section in the usual `Q: ...; Rec: ... (NN%); where` form and drop the `**Q:**` notation (Poly Runner BACKLOG.md line 9, SWEEPS.md), in a session you start (it changes another repo)?; Rec: yes (75%); Poly Runner BACKLOG.md, SWEEPS.md; asked 2026-12-18 17:36
  - A (Ricky, 2026-12-18): yes
  - Needs a session (2026-12-18): it changes another repo / is a session Ricky starts
- [ ] (R261217) docs: a docs cleanup session needing Ricky: tighten the muddy CLAUDE.md rules (plan vs go-ahead; where docs-only changes go; a docs-only push's HISTORY.md line; the long no-other-session check) and find why the docs benchmark misses what isn't kept clean (HANDOFF.md was 42 lines over its 40 limit); Q: start that session?; Rec: yes, after the two open docs entries above are answered (70%); SWEEP-DOCS.md, CLAUDE.md in all five repos; asked 2026-12-18 17:36
  - A (Ricky, 2026-12-18): yes, after the two open docs entries above are answered
  - Needs a session (2026-12-18): it changes another repo / is a session Ricky starts
- [ ] (C261218) docs: [decision] HANDOFF.md Next step 2 (Friday 2026-12-18: run one sweep by hand and check the report name, `sweep close` and the test watcher) looks done, since the cycle has run every slot today; Q: drop it, or is the check still open?; Rec: drop it (65%); HANDOFF.md, Next steps; asked 2026-12-19
- [ ] (C261218) docs: Efficiency: `tools/docs-checks.sh` lists sweep report and state commits as having no HISTORY.md line, though `sweep close` writes theirs under another subject, so the benchmark re-judges the same 5 to 17 commits a night per repo; Q: make it skip commits whose subject starts `Nightly` or ends `report`/`report and state`?; Rec: yes (75%); tools/docs-checks.sh, HISTORY check; asked 2026-12-19

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) backlog: Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) backlog: Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) backlog: "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) backlog: A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) backlog: Balancing/development/analysis app for Portent.
- [ ] (R261205) backlog: An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
