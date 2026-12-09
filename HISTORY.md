# History
Append-only record of every change to this repo since 2026-11-21. Never edit or delete a line; correct a mistake with a new line. Sessions don't read this file unless Ricky asks. Times are America/Chicago.
Format: `- YYYY-MM-DD HH:MM | branch or version | what changed (and why, briefly)`
Add a line with `echo '- ...' >> HISTORY.md`.

- 2026-11-21 18:12 | main | Repo scaffolding matched to Poly-Runner, Lifebrained and BSH-Companion: CLAUDE.md, ARCHITECTURE.md, README.md, BACKLOG.md, HANDOFF.md, HISTORY.md, .gitattributes (union merge for HISTORY.md), .gitignore
- 2026-11-21 18:20 | next | Landing page built: index.html, style.css, app.js (APP_VERSION 0.1), config.js (domain, subdomains and GitHub Page addresses blank), generated pixel tavern floor (tools/make_floor.py), self-hosted fonts, favicon, release workflow
- 2026-11-21 19:10 | next | Removed the button icons; button labels now centered and sized to nearly fill the buttons (config.js no longer has an icon field)
- 2026-11-21 19:25 | next | Floor pixels twice as coarse: tools/make_floor.py averages the 384px drawing down to 192px (DOWN=2) and fitFloor() in app.js scales from 192
- 2026-11-22 08:31 | next | Version 1: first publish of the landing page (APP_VERSION 0.1 -> 1); pushed to main
- 2026-11-22 08:49 | next | Added github.io fallbacks for Bloodsoup Hell and Lifebrained (Poly Runner left blank); locked doors now say "<name>: Coming soon."; domain and subdomains still blank until DNS works
- 2026-11-22 08:52 | v2 | Published: github.io fallbacks for Bloodsoup Hell and Lifebrained, "Coming soon" on locked doors (APP_VERSION 1 -> 2); pushed next to main
- 2026-11-22 09:45 | v3 | Published: config.js now has domain theunassumingtavern.dev and subdomains bsh-companion and lifebrained (Poly Runner still blank, shows Coming soon); APP_VERSION 2 -> 3; pushed next to main
- 2026-11-23 17:58 | next | Removed the torches (sprites, buildTorches(), torch CSS) and the chains above the sign, per Ricky's backlog; docs and handoff updated
- 2026-11-23 18:00 | v4 | Published: torches and sign chains removed (APP_VERSION 3 -> 4); pushed next to main
- 2026-11-28 14:30 | next | Poly Runner door: config.js subdomain poly-runner (https://poly-runner.theunassumingtavern.dev/)
- 2026-11-28 13:37 | v5 | Published v5: Poly Runner door live (poly-runner.theunassumingtavern.dev)
- 2026-12-04 19:56 | main (docs) | Docs consistency pass (Ricky approved): CLAUDE.md Shipping aligned across repos (release-only bumps, one docs-only list, no tags, end-of-session docs push, cloud-session branches, HISTORY format, read HANDOFF first); stale/Netlify wording fixed in README/ARCHITECTURE/HANDOFF
- 2026-12-04 21:09 | main (docs) | Shared-branch rule (Ricky): every session first merges main and next (Poly: and every Nightly-*) into its working branch; sweeps take main and each other, never next; docs-only pushes start from main
- 2026-12-05 12:10 | main (docs) | Added DOCS-SCORECARD.md, the running scorecard the nightly docs benchmark keeps for all four projects (Ricky asked)
- 2026-12-05 12:16 | main (docs) | Added SWEEPS.md and SWEEP-DOCS.md so the docs benchmark works like the Poly Runner and BSH sweeps, with a short prompt pointing at them (Ricky asked)
- 2026-12-06 06:05 | main (docs) | docs: first nightly docs benchmark; scored four repos (Lifebrained 3/7, Poly 2/8, BSH 4/8, Tavern 4/8), 17 recommendations in DOCS-SCORECARD.md
- 2026-12-06 18:47 | main (docs) | catch-up: Ricky's GitHub-web BACKLOG.md edits of 2026-11-29 11:50 and 2026-12-05 09:48 had no line (docs benchmark item 9)
- 2026-12-06 18:47 | main (docs) | Docs benchmark answers applied (Ricky): (XYYMMDD) BACKLOG code in CLAUDE.md and BACKLOG; CLAUDE.md HISTORY rule names the docs sweep's nightly line; HANDOFF and ARCHITECTURE fixes; SWEEP-DOCS drops the README version check; scorecard notes what was applied
- 2026-12-06 18:54 | main (docs) | docs: Ricky applied recommendations 1 and 2 (Poly Runner and BSH CLAUDE.md trims); scorecard notes it
- 2026-12-06 19:59 | main (docs) | HANDOFF: backlog editor plan (server service for bare repos + backlog.html), agreed with Ricky, not started
- 2026-12-06 20:47 | main (docs) | Added PROJECT-TASKS.md (multi-session tasks: plan in BACKLOG.md, review, chained scheduled phase sessions) and the HANDOFF task lock; CLAUDE.md points to it; sweeps stand down while a task runs
- 2026-12-07 06:04 | main (docs) | docs: nightly benchmark 2026-12-07 (Lifebrained 3/7, Poly 3/8, BSH 7/8, Tavern 7/8), 10 recommendations
- 2026-12-07 09:13 | main (docs) | docs: Ricky's answers to the 2026-12-07 benchmark: CLAUDE.md (no BACKLOG counts in HANDOFF, PROJECT-TASKS bullets merged), HANDOFF date fixed to 2026-12-06, SWEEPS.md time 5:37 -> 6:00 (the task's real time), SWEEP-DOCS drops Poly's README features check; scorecard notes it
- 2026-12-07 09:18 | main (docs) | CLAUDE.md HANDOFF rule: "Last updated" in Chicago date and time, docs-only sessions update it too; SWEEP-DOCS: declined recommendations listed in the scorecard and never re-raised (Ricky)
- 2026-12-07 10:23 | main (docs) | CLAUDE.md rule limit: 25 +/- 3 rules (22 to 28) instead of "under ~25" (Ricky)
- 2026-12-07 11:47 | main (docs) | HANDOFF Next steps trimmed (startup step done, Master Controller doc obsolete); backlog editor and Tavern account plans unified into BACKLOG.md "Task: Tavern server" for review (Ricky)
- 2026-12-07 20:34 | main (docs) | BACKLOG.md Task: Tavern server widened to the whole project: Tavern account, home server move with three backup layers, then the backlog editor; own workflow (auto/Ricky phases, lock per part) in the plan and HANDOFF.md (Ricky)
- 2026-12-08 06:03 | main (docs) | docs: nightly benchmark 2026-12-08 (Lifebrained 6/7, Poly 7/8, BSH 7/8, Tavern 7/8), 5 recommendations
- 2026-12-08 07:02 | main (docs) | catch-up: Ricky's GitHub-web BACKLOG.md edit of 2026-12-07 11:37 (removed the add-repo and push-permissions entry) had no line (docs benchmark 2026-12-08 item 3)
- 2026-12-08 07:02 | main (docs) | SWEEP-DOCS.md: Poly-Runner's "Built on Nightly-backlog" [x] entries pass the BACKLOG check like BSH's (Ricky, docs benchmark 2026-12-08 item 5)
- 2026-12-08 12:52 | main (docs) | Task: Tavern server Part A started (lock in HANDOFF.md); A1 waiting on Ricky to run the inventory query (Ricky)
- 2026-12-08 12:52 | next | tools/supabase-inventory.sql: read-only inventory of a Supabase project for Task: Tavern server A1 (tested on mock copies of both databases)
- 2026-12-08 17:43 | main (docs) | docs/tavern-account.md: Tavern account design draft from the A1 inventories (BSH project becomes the Tavern project; Lifebrained data moves by email; roles in tavern_roles)
- 2026-12-08 17:47 | main (docs) | Task: Tavern server: A1 done (design approved), A2-A5 sub-steps updated to the design, lock moved to A2 (Ricky)
- 2026-12-08 18:03 | claude/server-project-phase-a2-hph7wo | Tavern server A2: supabase/tavern-account.sql (tavern_roles, dev only, read-own-row, no write rules; is_dev()) and tests/tavern-sql.sh smoke (local Postgres, BSH + Lifebrained SQL, 20 checks)
- 2026-12-08 18:03 | claude/server-project-phase-a2-hph7wo | Tavern server A2: Lifebrained supabase-setup.sql checked on top of BSH's SQL (tests/tavern-sql.sh loads it twice, RLS on, own-rows only); no SQL change needed
- 2026-12-08 18:04 | main (docs) | Tavern server A2 ended: report, plan check-offs, HANDOFF lock line to A3 (A3 not scheduled yet)
- 2026-12-08 18:08 | claude/server-project-phase-a2-hph7wo | Tavern server A3: tools/lifebrained-export.sql (old project -> one all-or-nothing import block, user by email, refuses if data exists or no account); tests/tavern-migrate.sh old->new dry run; auth stub moved to tests/supabase-stub.sql
- 2026-12-08 18:09 | claude/server-project-phase-a2-hph7wo | Tavern server A3: tools/lifebrained-check.sql (rows, bytes, rev, latest time and a fingerprint per side, by email; same result old and new in tests/tavern-migrate.sh)
- 2026-12-08 18:09 | main (docs) | Tavern server A3 ended: report, HANDOFF lock line to A4 (A2-A5 now run in Ricky's interactive session, not scheduled)
- 2026-12-08 18:26 | main (docs) | Task: Tavern server: A4 done (report, plan checked off), lock line to A5
- 2026-12-08 18:27 | main (docs) | HANDOFF.md: A4 Done line dated in Chicago time (was the UTC date)
- 2026-12-08 18:29 | next | Tavern server A5: landing sign-in (vendor/supabase.js from BSH, config.js tavernUrl/tavernKey blank so it stays hidden; username, DEV badge, sign out) and tests/account-smoke.js
- 2026-12-08 18:29 | next | Tavern server: A5 landing sub-step checked off
