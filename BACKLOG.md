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
- [ ] (R261212) A fourth door, "Portent Companion", to https://portent-companion.theunassumingtavern.dev: only once Portent Companion version 1 is live (its HANDOFF.md says so). Ricky approved it 2026-12-12, including changing CLAUDE.md's three doors and fixed button names to four (keep the rule count).

## Nightly Sweep Questions
- [ ] (C261212) backlog: Email sign-in fails, username works (R261208); Q: does the email you typed match the one on your account in Supabase (Authentication, Users)? The landing's email path looks right; Rec: check that first; if it matches, a session you start traces it in the landing, BSH and Poly Runner (60%); app.js acctSignIn(); asked 2026-12-12
  - A (Ricky, 2026-12-12): It does, but it contains a period.
- [ ] (C261212) backlog: Security sweep across server, repos and sites (R261211); Q: a new read-only nightly sweep, or a review session you start by hand?; Rec: a session you start about monthly that writes findings to BACKLOG.md and fixes nothing on its own (60%); SWEEPS.md; asked 2026-12-12
- [ ] (C261212) backlog: Efficiency: a small reusable overflow check in tests/ (renders a page with long text at 390px and 1280px and reports anything wider than its box), so wrap and overflow items are confirmed in one command instead of a throwaway probe; Q: make it?; Rec: yes (55%); tests/, SWEEP-BACKLOG.md The work; asked 2026-12-12
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) perf-etc: Load the Supabase library (220 KB, 76% of the landing's bytes) only for visitors with a saved session or who press Sign in; Q: make it?; Rec: yes, with a test guarding the session-key check, since a library update could rename the key (65%); app.js, initAccount()
  - A (Ricky, 2026-12-12): yes, with a test guarding the session-key check, since a library update could rename the key
- [ ] (C261212) perf-etc: Efficiency: keep the landing measurement script (requests, bytes, sign-in time on the mock) in tools/ so slice 1 nights reuse it; Q: make it?; Rec: yes (70%); SWEEP-PERF-ETC.md, slices 1 to 3
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: Efficiency: a script `tools/docs-checks.sh` that prints the mechanical checks for all four repos at once (CLAUDE.md rule count and named files, HANDOFF lines, sections and Last updated, BACKLOG entry form and duplicates, non-merge commits without a HISTORY.md line, perf-etc slice counts), so each night reads only its output plus the docs to judge; Q: make it?; Rec: yes (80%); SWEEP-DOCS.md, The checks
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) docs: Efficiency: say in SWEEP-DOCS.md, The checks, HISTORY.md, that Ricky's own web edits ("Update BACKLOG.md", "Update SWEEPS.md") need no line and aren't listed, so each night stops re-checking and re-listing them; Q: make it?; Rec: yes (75%); SWEEP-DOCS.md, The checks
  - A (Ricky, 2026-12-12): yes

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) Balancing/development/analysis app for Portent.
- [ ] (R261205) An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
