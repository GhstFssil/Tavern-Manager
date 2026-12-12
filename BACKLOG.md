# Backlog
Either of us adds items here (bugs, ideas, questions). Newest at the top of each section. Delete an item when it's done (HISTORY.md records the change).
Format: `- [ ] (XYYMMDD) short description; where/how to reproduce`, X = who (C Claude, R Ricky), e.g. `(C261206)`.

## Task: Tavern server
Status: approved 2026-12-07; Part A started 2026-12-08 12:52, done 2026-12-08; Part B started 2026-12-08.

### Goal
One Tavern account across all four apps (still on Supabase), the project moved off GitHub onto Ricky's home server (mini PC) with backups, then a dev-only backlog editor on the landing.

### Where things stand
Part A done 2026-12-08: one Tavern account on BSH's Supabase project across the four apps; landing v6 with the Tavern sign-in. Part B: B1-B3 done 2026-12-11 (the home server holds the repos, serves the sites through the Cloudflare Tunnel, makes the releases and runs the nightly sweeps); B4 (backups) and B5 (unplug GitHub) later, Ricky's call. Part C done 2026-12-11: the backlog editor is live on the landing (v7) for dev accounts.

### Workflow
- Phases are **Claude** (Claude works in a session Ricky starts with the repos attached) or **Ricky** (needs Ricky's actions). No scheduled phase sessions: they can't get the repos attached.
- The plan and its reports live here; per-repo changes follow each repo's own CLAUDE.md (tests, HISTORY.md, version bumps).

### Part A: Tavern account (Supabase stays)
A1 (Ricky) Inventory and design
- [x] Claude writes read-only inventory SQL (users, tables, row counts, sizes); Ricky runs it in both projects.
- [x] `docs/tavern-account.md`: main project, tables per app, roles, migration and rollback. Approved 2026-12-08. Done when Ricky approves it.
A2 (Claude) Account SQL (design: `docs/tavern-account.md`, approved 2026-12-08)
- [x] `supabase/tavern-account.sql` (this repo, idempotent): `tavern_roles (user_id, role)` with role `dev` only, read-own-row rule, no write rules; `public.is_dev()`. BSH's `profiles` and its trigger stay as they are. Smoke: against a local Postgres loaded with BSH's SQL (stub `auth` schema; see A1 report).
- [x] Lifebrained's `supabase-setup.sql` runs cleanly on top of BSH's SQL in that same database (no clashes). Smoke: both load, RLS on.
A3 (Claude) Migration
- [x] `tools/lifebrained-export.sql` (run in the OLD project): writes one SQL text block inserting his `lifebrained_state` row (`data`, `rev`, `updated_at` exact) and all backups, user found by email; refuses if a row already exists. Smoke: dry run old -> new local databases, rows and JSON equal, second run refused.
- [x] Check query (counts and sizes) for both sides: `tools/lifebrained-check.sql` (rows, bytes, rev, latest time, fingerprint).
A4 (Claude) App changes (on `next`, unpublished)
- [x] Lifebrained: sign-up asks username and display name (BSH's rules); "Tavern account" wording; before the server copy replaces local data with unsynced changes, save the local copy as a backup. Config still points at the old project until A6. Smoke: Lifebrained's checks, light/dark.
- [x] BSH: "Tavern account" wording. Smoke: BSH's sign-in tests.
A5 (Claude) New logins (sign-in stays local to each app)
- [x] Landing: `vendor/supabase.js`, sign in/out, username and dev badge; locked while the Tavern project in `config.js` is blank (filled at A6). Needs Q1 (no-backend wording): until Ricky answers, build it and leave CLAUDE.md alone. Smoke: CLAUDE.md checks.
- [x] Poly Runner: sign in/out in the menus, nothing stored yet, vendored library. Smoke: area tests.
A6 (Ricky) Cut-over
- [x] Ricky backs up both projects, runs the SQL and the migration; Claude publishes the four apps; check Ricky's data together. Done 2026-12-08 (Ricky: data check good; Part B starts without waiting out the week). Old Lifebrained project stays as the rollback until Ricky retires it.

### Part B: Home server
B1 (Claude) Setup guide
- [x] `docs/server-setup.md`: Debian 13 headless install, SSH keys, firewall, automatic security updates, Claude Code + Remote Control. Retired 2026-12-11 (Ricky): how the server runs is in `SERVER.md`.
B2 (Ricky) Install
- [x] Check Claude Code runs and look for a second drive (live stick), wipe, install, follow the guide. Done when a session can attach to the server. Done 2026-12-10.
B3 (Ricky + Claude on the server) Repos and hosting
- [x] Bare repos with every branch; working copies for Claude Code. Done 2026-12-11 (`SERVER.md`, Repos).
- [x] Web server for the three sites and the landing; Cloudflare Tunnel (no open ports, home IP hidden); DNS moves. Done 2026-12-11 (`SERVER.md`, Web).
- [x] Git hooks replace Pages publishing and release.yml (tag, zip, SQL per repo). Done 2026-12-11 (`SERVER.md`, Releases); the workflows themselves go at B5.
- [x] Nightly sweeps move to Claude Code on the server (local scheduled jobs). Done 2026-12-11 (`SERVER.md`, Nightly sweeps): one runner, all eight in order from 0:00; docs sweep test run passed.
B4 (Ricky + Claude) Backups
- [ ] Layer 1: nightly snapshot to the 64 GB eMMC (Ricky, 2026-12-11).
- [ ] Layer 2: nightly copy to Ricky's Google Drive (off-site).
- [ ] Layer 3 (not now, Ricky 2026-12-11; B4 is layers 1-2 only): weekly copy to the Old Beast (14-year-old desktop, 1 TB drive; never mission critical).
- [ ] All layers include the repos and Supabase dumps. Done when a restore from each is tested.
B5 (Ricky) Unplug GitHub
- [ ] About a week side by side, then archive the GitHub repos (read-only, not deleted); Pages off; delete each repo's `release.yml` (and Poly Runner's `pages.yml`) first. Decide whether `/srv/releases` gets a public page (GitHub's Releases page is the only list today).
- [ ] Every repo's docs updated (ARCHITECTURE.md, CLAUDE.md with Ricky's approval, SWEEPS.md).

### Part C: Backlog editor
C1 (Claude) Service
- [x] `tools/backlog-service/`: stdlib Python beside the bare repos: list repos, load `main:BACKLOG.md`, save only if `main` is unchanged (else 409); each save is one commit with BACKLOG.md + its HISTORY.md line (plumbing, no worktree). Smoke: list, load, save, 409. Done 2026-12-11 (on `next`): the commit is pushed into the repo itself so `post-receive` deploys and forwards it.
- [x] Auth: checks the Tavern sign-in with Supabase; only dev accounts may save. Smoke: user rejected, dev allowed. Done 2026-12-11; every request (load too) needs a dev account.
C2 (Claude) Page
- [x] Dev-only backlog page on the landing: four tabs, add/edit/delete/move entries, auto `(RYYMMDD)`. Smoke: CLAUDE.md checks; hidden for user accounts. Done 2026-12-11 (on `next`): `backlog.html`, Backlog button in the dev account panel.
- [x] C3 (Ricky) Deploy and publish. Done 2026-12-11 (Claude on Ricky's go): `backlog-service` user unit, Caddy route `/api/backlog/*`, landing v7.

### Tests
Each repo's own suite for what it touches; SQL and migration against the mock; the service against sandbox bare repos; restores from each backup layer.

### Risks
- Migration must keep Lifebrained's `rev` and backups, or sync breaks.
- Old Beast is unreliable: never the only copy.
- Google Drive access from the server needs a token kept on the server only.
- Measured at B3 (2026-12-11): full git history is 18 MB for all four repos (Poly Runner 15 MB). Not a risk.

### Questions
- Settled 2026-12-07 (Ricky): only BSH accounts exist besides Ricky's Lifebrained account; sign-in local to each app; Claude Code on the server, cloud sessions only for special cases; lock only while a part runs; these workflow exceptions live only here and in HANDOFF.md. Recommendations approved: BSH's project is the main one; Debian 13; Cloudflare Tunnel; archive GitHub, don't delete.
- Q1 settled 2026-12-08 (Ricky): yes; landing CLAUDE.md now says its only backend is the Tavern sign-in and it keeps no data of its own (revisit the wording at C2 for the service).
- Q2 settled 2026-12-11 (Ricky): back up to Google Drive; via rclone, limited to one app folder.
- Q3 parked 2026-12-11 (Ricky): no Old Beast layer for now. If revived: it pulls over SSH when on; a missed week is logged, not fatal.

### Reports
- C3 (2026-12-11 19:02): on Ricky's go: `backlog-service` user unit (`/srv/backlog-service`), Caddy route on the landing (API answers keep their own no-store header), CLAUDE.md wording approved and applied, landing v7 published. Signed out, `/api/backlog/repos` answers 401 through the tunnel. The home network's T-Mobile gateway still resolved the apex to GitHub Pages' old addresses an hour after the DNS move (public DNS is right); cleared by 19:05.
- C1-C2 (2026-12-11 19:05): service and page on `next`. `python3 tests/backlog-service-smoke.py .` 28/28, `node tests/backlog-page-smoke.js .` 42/42, `node tests/account-smoke.js .` 24/24; all four real backlogs parse and save back byte for byte; end to end (real page + service on bare copies of the four repos) saved a one-commit change to Poly Runner's backlog. Not installed: C3 is Ricky's.
- B3 parts 1-2 (2026-12-11 12:30): Remote Control is a user service (`claude-remote`, linger on), reboot check passed. `/srv/git` holds bare copies of the four repos (18 MB); pushes there forward to GitHub (never forced), a 15-min timer fetches GitHub-side pushes back; `~/work` working copies push to the server. Next: part 3, Caddy.
- B3 part 3 (2026-12-11 13:00): Caddy serves all four sites from `/srv/www` (byte-identical to Pages), deployed from `main` on push or sync. Poly Runner downloads wait for part 5. Next: part 4, tunnel (Ricky: Cloudflare account and DNS?).
- B3 part 4 done (2026-12-11 17:55): on Ricky's go all four names moved to the tunnel (apex A records deleted, then CNAMEs; subdomains overwritten); every page, Poly Runner's latest.json and zips byte-identical over https. Poly downloads copied from Pages into `/srv/www/.downloads/poly-runner` (deploy adds them) until part 5. Next: part 5.
- B3 part 5 done (2026-12-11 18:05): `/srv/git/hooks/release` follows each release.yml (same triggers, zips, SQL, notes; tag into the server repo); Poly Runner builds without node (npm tarballs cached) and refreshes its downloads page. Current releases rebuilt on the server match GitHub's file for file. Runs after a server push or a GitHub sync of `main`. Next: part 6, sweeps.
- B3 part 4 tunnel (2026-12-11 17:45): tunnel `tavern` (made earlier, credentials pulled back with `cloudflared tunnel token`) runs as user service `cloudflared-tavern`; only `test.theunassumingtavern.dev` routed (landing, byte-identical over https, `.git` 404, unknown names refused). Real names untouched: waiting on Ricky. Step 13.
- B3 part 4 started (2026-12-11 16:50): DNS is on Cloudflare; `cloudflared` 2026.12.0 installed from Cloudflare's repo (kept updated by unattended-upgrades, `/etc/apt/apt.conf.d/52unattended-upgrades-cloudflared`); `cloudflared tunnel login` done (`~/.cloudflared/cert.pem`). No tunnel created yet.
- B1 (2026-12-08 20:38): `docs/server-setup.md` written for the Ouvislite AK3V (N3350, 4 GB, 64 GB eMMC). Benchmark runs from the Debian live stick before the wipe, including a Claude Code test first: the N3350 has no AVX, untested here. Also zram swap, journald cap, eMMC wear check, power-on after power loss. B2 is Ricky's: follow the guide, send the results table.
- A5 (2026-12-08 18:34): both sub-steps done, on `next`. Landing cd3a075: corner sign-in (username or email, username, DEV badge, sign out), `vendor/supabase.js` = BSH's 2.119.0, loaded only once `tavernUrl`/`tavernKey` in `config.js` are set (blank now: page unchanged); `node tests/account-smoke.js .` 24/24. Poly Runner 78c1aa8: Tavern Account on main + pause menus, library built in as inert text (+226 KB), hidden while `TAVERN_URL`/`TAVERN_KEY` are blank; ui area 11 pass + 1 flaky (`copy_settings`, logged in its BACKLOG). Q1 still open: landing CLAUDE.md untouched. Chain stopped: A6 is Ricky's.
- A4 (2026-12-08 18:26): both sub-steps done (Lifebrained 81c4fb6, BSH eebdbcc, on `next`). Lifebrained: sign-up asks display name + username (BSH rules, metadata `name`/`username`, availability checked only where `username_available` exists, password 8+); "Tavern account" wording; unsynced device data goes to Cloud backups + `lifebrained-kept-copy` before another account's copy replaces it. BSH: wording + guide.
- A4 tests: Lifebrained mock-Supabase smoke at 390px light/dark 27/27 (sign-up, taken username, backup before replace). BSH `run-all.js`: clean on rerun; first run had one timing fail in `wa.js` (combat, untouched; passes alone twice).
- A2 (2026-12-08 18:04): both sub-steps done. `supabase/tavern-account.sql` (`tavern_roles`, dev only, read-own-row, no write grants; `is_dev()`); Lifebrained's SQL loads on BSH's with no change. `sh tests/tavern-sql.sh` (local Postgres 16, Supabase-like default grants): 20/20 pass; landing quick check OK at 390/1280. A3 not scheduled yet (Ricky reviewing push access for chained sessions).
- A3 (2026-12-08 18:09): both sub-steps done. `tools/lifebrained-export.sql` (old project -> one all-or-nothing import block; refuses if data exists or no account) and `tools/lifebrained-check.sql` (rows, bytes, rev, fingerprint). `sh tests/tavern-migrate.sh` (old -> new mock, awkward JSON, 17 backups): 13/13 pass; `tests/tavern-sql.sh` 20/20.
- A1 (2026-12-08 17:47): inventories in (BSH 4 accounts, Lifebrained 1, no name clashes); design approved (BSH project = Tavern project, tables stay in `public`, `tavern_roles`, Lifebrained data moves by email; Ricky signs in to Lifebrained with his BSH password). Mock: Postgres 16 is installed; run as user `postgres` with a stub `auth` schema (users, identities, `auth.uid()`), then load the repos' SQL.
- A6 (2026-12-08 19:12): Ricky ran the SQL, import and check (fingerprints match); Q1 settled. Published landing v6, Lifebrained v7, BSH 7, Poly Runner v218, all on the Tavern project. Left: Lifebrained redirect URL in BSH's Supabase auth settings, data check on devices, old project retired after a week.

## Bugs
- [ ] (R261208) Tavern sign-in with email fails, username works (seen after the A6 publish; field says "Username or email"). Landing, BSH and Poly all branch on '@' and send the trimmed, lowercased email to signInWithPassword, so check first whether the email typed matches the one on the account (the username lookup returns the stored one), then the email path in each app.

## Ideas
- [ ] (R261211) REMINDER, due Sunday 2026-12-20: fully sunset GitHub that day (B5, Unplug GitHub). Don't act on it before then. On or after 2026-12-20, any session that reads this entry tells Ricky first thing that the GitHub sunset is due.
- [ ] (R261211) Regular security sweep across the whole setup (server, repos, sites), and a third-party check of any sensitive files added later. Context: Claude on the server has full sudo and no approval prompts (Ricky's choice, 2026-12-11).
- [ ] (R261211) See if there's a way to run terminal commands on the server from Ricky's phone, ideally through the Tavern landing page.
- [ ] (R261211) Tavern landing, dev accounts only: read the nightly sweep logs (`/srv/sweeps/logs/<date>-<repo>-<tag>.md`, one per sweep per night) on the page, newest first.
- [ ] (C261211) At B5: remove the `githubPage` fallbacks from `config.js` and `doorUrl()` (old github.io addresses; a landing release), and the CLAUDE.md test rule that names them (Ricky approves).

## Watch (untested)
- [ ] (R261211) Test: This is the first backlog entry from the tavern landing. If you can read it, say "Hippopotamus" in the session and then close this item.

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) Balancing/development/analysis app for Portent.
- [ ] (R261205) An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
