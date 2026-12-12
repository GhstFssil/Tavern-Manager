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
- [ ] (R261208) Tavern sign-in with email fails, username works (seen after the A6 publish; field says "Username or email"). Landing, BSH and Poly all branch on '@' and send the trimmed, lowercased email to signInWithPassword, so check first whether the email typed matches the one on the account (the username lookup returns the stored one), then the email path in each app.

## Ideas
- [ ] (R261211) Tavern landing, dev accounts only: a sweeps manager beside the backlog editor and the SQL downloads: see each nightly sweep (repo, tag, last run, how it ended, its message), and its `Nightly-*` branch and what it holds that `next` doesn't; maybe run one by hand or turn one off. Overlaps the sweep-logs idea below.
- [ ] (R261211) An easy, at least read-only window into every document in all four repos (the `.md` docs on `main` and `next`, maybe sweep reports on the `Nightly-*` branches), to review them by hand. Could live on the landing beside the backlog editor (dev accounts only?), served by the backlog service.
- [ ] (R261211) Regular security sweep across the whole setup (server, repos, sites), and a third-party check of any sensitive files added later. Context: Claude on the server has full sudo and no approval prompts (Ricky's choice, 2026-12-11).
- [ ] (R261211) See if there's a way to run terminal commands on the server from Ricky's phone, ideally through the Tavern landing page.
- [ ] (R261211) Tavern landing, dev accounts only: download the most recent SQL files from the server's releases (BSH `campaigns.sql`, Lifebrained `supabase-setup.sql`, from `/srv/releases/<repo>/<latest tag>/`), with the release they came from and whether it changed since the one before, so a release that needs a re-run in Supabase doesn't need a session to send the file. Could be another job for the backlog service (dev sign-in already checked there). Sooner rather than later (Ricky, 2026-12-11): until it exists Ricky gets SQL files from GitHub, so it must be live before B5 step 1.
- [ ] (R261211) Tavern landing, dev accounts only: read the nightly sweep logs (`/srv/sweeps/logs/<date>-<repo>-<tag>.md`, one per sweep per night) on the page, newest first.

## Nightly Sweep Questions

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) Balancing/development/analysis app for Portent.
- [ ] (R261205) An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
