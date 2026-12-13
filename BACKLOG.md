# Backlog
Either of us adds items here (bugs, ideas, questions). Newest at the top of each section. Delete an item when it's done (HISTORY.md records the change).
Format: `- [ ] (XYYMMDD) short description; where/how to reproduce`, X = who (C Claude, R Ricky), e.g. `(C261206)`.

## Server: on or after 2026-12-20
Left over from Task: Tavern server (Parts A and C and B1-B3 done 2026-12-11; HISTORY.md). Ricky pushed these to 2026-12-20 or later: don't start them before then. On or after 2026-12-20, any session that reads this section tells Ricky first thing that the GitHub sunset (B5) is due. They run in sessions Ricky starts (no scheduled sessions: they can't get the repos attached). `SERVER.md` still calls them B4 and B5.
- [ ] (R261211) B4 backups, layer 1: nightly snapshot to the box's 64 GB eMMC (`mmcblk1`) of the bare repos (`/srv/git`) and Supabase dumps (Tavern project). Done when a restore from it is tested.
- [ ] (R261211) B4 backups, layer 2 (off-site): nightly copy of the same to Ricky's Google Drive via rclone, limited to one app folder (Ricky, 2026-12-11); the Drive token stays on the server only. Done when a restore from it is tested.
- [ ] (R261211) B4 backups, layer 3, parked (Ricky, 2026-12-11): weekly copy to the Old Beast (14-year-old desktop, 1 TB; unreliable, never the only copy). If revived: it pulls over SSH when on; a missed week is logged, not fatal.
- [ ] (R261211) B5 GitHub sunset, step 1 (after about a week side by side; first, the landing must serve the latest SQL files, see Ideas, since GitHub is where Ricky gets them until then): delete each repo's `release.yml` (and Poly Runner's `pages.yml`), turn Pages off, then archive the four GitHub repos (read-only, not deleted).
- [ ] (R261211) B5 GitHub sunset, step 2: take the mirror off the server: `post-receive`'s forward, `sync-from-github`, `git-sync.timer`, the token in `~/.git-credentials`, the working copies' `github` remote; delete `SERVER.md`'s "Mirror until B5" section and the "until B5" notes (SERVER.md, `tools/server/`, HANDOFF Gotchas).
- [ ] (C261211) B5 GitHub sunset, step 3: remove the `githubPage` fallbacks from `config.js` and `doorUrl()` (old github.io addresses; a landing release), and the CLAUDE.md test rule that names them (Ricky approves).
- [ ] (R261211) B5 GitHub sunset, step 4: update every repo's docs for a GitHub-free setup (ARCHITECTURE.md, SWEEPS.md, CLAUDE.md with Ricky's approval).
- [ ] (R261211) B5 GitHub sunset, step 5: decide whether `/srv/releases` gets a public page (GitHub's Releases page is the only list today).

## Bugs

## Ideas
- [ ] (R261212) Review what data the trends page collects and builds from. Should include overall number of open questions and to-do items night-over-night for each backlog. I want to be able to see overall backlog sizes trending toward a goal size.
- [ ] (R261212) Add a readout to the trends page that just gives hard numbers for: Average number of to-do items completed each night over the tracked period; Average number of questions answered each night over the tracked period; Number of to-do items completed last night; and Number of questions answered last night. Give me that readout for all repos total as well as for each repo individually.
- [ ] (R261212) My goal is for nightly sweeps is to use a total of about 85% of my usage each week. Can you write a script for the nightly package to run when it starts and ends, that records my before and after weekly usage percent? If not, maybe I can log it manually.
- [ ] (R261212) An "Auto-Suite Efficiency Health" HUD in trends, that tracks: whether nightly usage is trending toward 12%; whether the number of open tasks is trending toward the number of tasks completed each night; and whether the number of open questions is trending toward the number of open tasks each night.
  This way I can know at a glance whether I need to turn the dial on focus toward efficiency gains or number of tasks/questions addressed in order to keep the ball rolling steadily as efficiency gradually improves.
- [ ] (R261212) A control panel for each repo that gives me dials to easily adjust the following parameters on its sweeps (probably translates to live edits to the rules docs):
  1. Approximate number of session efficiency suggestions to make.
  2. Number of backlog tasks to complete.
  3. Number of questions to ask in the questions page.
  4. Number of routine edits to make for non-backlog sweeps.
- [ ] (R261212) A trend/readout for total number of contributions made by nightly sweeps (last session and average) - contributions include completed backlog tasks, backlog tasks added, questions asked, questions answered but not added to the backlog, and additions or edits to the code the session made on its own that were never on the backlog.
  Addendum to the efficiency health tracker after that's in: checks that the total number of contributions is trending up.
  And I want to know how many just non-backlog contributions each sweep is making as a regular part of its routine, as well.
- [ ] (R261212) Change the backlog sweep rules so they work through the categories in this order: Bugs, Ideas, Answered Questions; and they start with the oldest items of each list first.

## Built on Nightly-backlog (not yet published)

## Nightly Sweep Questions
- [ ] (C261212) backlog: Email sign-in fails, username works (R261208); Q: which app did it fail in? The landing and Poly Runner send an email with a period as typed, but Bloodsoup Hell's sign-in box looks every entry up as a username, so an email can never work there; Rec: Bloodsoup Hell; a BSH session gives its sign-in the landing's email path (70%); bsh-companion backend.js signIn(); asked 2026-12-12 run 2
  - A (Ricky, 2026-12-12): Bloodsoup Hell
- [ ] (C261212) backlog: Security sweep across server, repos and sites (R261211); Q: a new read-only nightly sweep, or a review session you start by hand?; Rec: a session you start about monthly that writes findings to BACKLOG.md and fixes nothing on its own (60%); SWEEPS.md; asked 2026-12-12, 2026-12-12 run 2
  - A (Ricky, 2026-12-12): Read-only weekly sweep.
- [ ] (C261212) perf-etc: Efficiency: keep the landing measurement script (requests, bytes, sign-in time on the mock) in tools/ so slice 1 nights reuse it; Q: make it?; Rec: yes (70%); SWEEP-PERF-ETC.md, slices 1 to 3
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: Efficiency: a script `tools/docs-checks.sh` that prints the mechanical checks for all four repos at once (CLAUDE.md rule count and named files, HANDOFF lines, sections and Last updated, BACKLOG entry form and duplicates, non-merge commits without a HISTORY.md line, perf-etc slice counts), so each night reads only its output plus the docs to judge; Q: make it?; Rec: yes (80%); SWEEP-DOCS.md, The checks
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: Efficiency: say in SWEEP-DOCS.md, The checks, HISTORY.md, that Ricky's own web edits ("Update BACKLOG.md", "Update SWEEPS.md") need no line and aren't listed, so each night stops re-checking and re-listing them; Q: make it?; Rec: yes (75%); SWEEP-DOCS.md, The checks
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) perf-etc: Editor redraws the whole list on every edit (151 ms a move on Poly Runner's backlog, 6.5 s at 10x its length); Q: redraw only the sections an edit touches?; Rec: yes, guarded by the backlog page test (60%); backlog.js render()
  - A (Ricky, 2026-12-12): yes, guarded by the backlog page test
- [ ] (C261212) perf-etc: Sign-in and service helpers (token, api, stop, dev check, repo order) are copied in three page scripts; Q: share them from backlog.js instead?; Rec: yes (65%); backlog.js, questions.js, docs.js page parts
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) perf-etc: Efficiency: move the mocked Supabase and backlog service setup the page tests copy into one tests/ helper, so measurement nights reuse it; Q: make it?; Rec: yes (70%); tests/questions-page-smoke.js, tests/backlog-page-smoke.js setup()
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: [fact] HANDOFF.md In progress says the installed `/srv/sweeps/nightly` still lacks `SWEEP_START`; it is identical to `tools/server/nightly` now: drop "(Ricky installs to `/srv/sweeps/nightly`; the installed copy still lacks it, so the Sweeps tab works run minutes out from start and end times)"; Q: make it?; Rec: yes (85%); HANDOFF.md, In progress
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: [fact] BACKLOG.md B5 step 1 still waits on SQL files the landing serves since v9: "(after about a week side by side; first, the landing must serve the latest SQL files, see Ideas, since GitHub is where Ricky gets them until then)" -> "(after about a week side by side; the landing serves the SQL files since v9)"; Q: make it?; Rec: yes (85%); BACKLOG.md, Server: on or after 2026-12-20
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: [fact] HISTORY.md has no line for four 2026-12-11 commits: append "- YYYY-MM-DD HH:MM | main (docs) | (correction) lines missing for 22e4611, e599fbd, 2af8bd8 (HANDOFF trims, part count) and e232d08 (claude-remote.service runs without approval prompts)"; Q: make it?; Rec: yes (80%); HISTORY.md
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: [fact] SWEEPS.md says the same thing twice: delete "- A sweep that changes only `.md` files tests nothing." (the test budget's "No code changed (only `.md` files, or nothing): no tests." already says it); Q: make it?; Rec: yes (85%); SWEEPS.md, Testing rules
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: Efficiency: in SWEEPS.md, The nightly run, have the prompt show SWEEPS.md and the sweep file in two commands, so the pair (about 30 KB) isn't cut off, saved to a file and read a second time; Q: make it?; Rec: yes (70%); SWEEPS.md, The nightly run (and `tools/server/nightly`)
  - A (Ricky, 2026-12-12): yes
- [ ] (C261213) docs: [fact] ARCHITECTURE.md still says three apps: "The home server hosts this page and the three apps" -> "The home server hosts this page and the four apps"; Q: make it?; Rec: yes (90%); ARCHITECTURE.md, Deploy
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) docs: [fact] SWEEPS.md still checks three doors: "all three doors present" -> "all four doors present" (CLAUDE.md, Testing says four); Q: make it?; Rec: yes (90%); SWEEPS.md, Testing rules
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) docs: [fact] HANDOFF.md predates v13: In progress "Live (landing v12)" -> "Live (landing v13)"; Next step 1 "(publish them: v13; then delete SWEEP-DOCS.md's "below 13" sentence)" -> "(published as v13, 2026-12-12 22:04)"; Done, add "2026-12-12 22:04: v13 published with the Publish button"; update "Last updated"; Q: make it?; Rec: yes (85%); HANDOFF.md, Done, In progress, Next steps
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) docs: [fact] SWEEP-DOCS.md still waits for v13, which is live: delete "While `APP_VERSION` in `app.js` on `main` is below 13, run the server's installed copy instead, ... until v13 ships the new one)." and, in step 6, "Until the script on `main` has these commands (landing v13), skip this step and say so in one line."; Q: make it?; Rec: yes (90%); SWEEP-DOCS.md, Sweep efficiency
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) docs: [decision] The Docs page's Publish button writes no HANDOFF.md, so after its 2026-12-12 22:04 publishes three HANDOFFs fell over a day behind: have it also add a Done line ("YYYY-MM-DD HH:MM: version N published with the Publish button: <branches merged>") and set "Last updated" in the repo's HANDOFF.md; Q: make it?; Rec: yes (65%); tools/backlog-service (Publish), each repo's CLAUDE.md, Shipping
  - A (Ricky, 2026-12-13): yes
- [ ] (C261213) docs: Efficiency: in tools/sweep-stats.py, read the own score from "NN min, efficiency NN" first: OWN_RE took last run's "efficiency questions ... 12" as an own score of 12, so the benchmark had to find and correct the row by hand; Q: make it?; Rec: yes (85%); tools/sweep-stats.py, OWN_RE and own_score()
  - A (Ricky, 2026-12-13): yes

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) Balancing/development/analysis app for Portent.
- [ ] (R261205) An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
