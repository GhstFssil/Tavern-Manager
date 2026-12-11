# Handoff
Last updated 2026-12-10 22:46 (B2 done: Ricky finished steps 5-8 on the server, results in `docs/server-setup.md` step 9; reboot time 13:30; no DHCP reservation on the T-Mobile gateway). Overwrite each time; keep under 40 lines. Change record: HISTORY.md (don't read unless asked).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Now: Task: Tavern server, Part B (home server; Part A, one Tavern account across the four apps on BSH's Supabase project, done 2026-12-08).

## Done
- B2 (Ricky, 2026-12-10): Debian 13 on the SSD, wired only (Wi-Fi commented out), SSH keys with password logins off, ufw (SSH from the home network only), unattended upgrades, Claude Code 2.1.345 with Remote Control in tmux; done check passed. Results: `docs/server-setup.md`, step 9.
- B1 (2026-12-08): `docs/server-setup.md`, the home server guide for the Ouvislite AK3V (N3350, 4 GB, 64 GB eMMC): live-stick checks (Claude Code runs, second drive), Debian 13 headless, SSH keys, ufw, unattended upgrades, Claude Code + Remote Control in tmux.
- Part A done 2026-12-08 (Ricky: data check good). All four apps on the Tavern project (BSH's Supabase project): landing v6, Lifebrained v7, BSH 7, Poly Runner v218.
- A1-A5 (2026-12-08): account SQL, Lifebrained migration, app changes, new logins. Earlier history: HISTORY.md.

## In progress
- Nothing. Next is B3.

## Decisions
- Ricky (2026-12-10): unattended-upgrades reboots at 13:30, and it stays there (not moved at B3). No DHCP reservation: the T-Mobile gateway has none; the box is reached as `tavern.local`.
- Ricky (2026-12-10): Debian goes on the added 512 GB SSD, not the 64 GB eMMC (eMMC left alone for now). The box is set up at the TV (far from the router) via phone USB tethering or Wi-Fi, then moved to Ethernet (`docs/server-setup.md`, step 2).
- Ricky (2026-12-09): no hardware benchmark of the mini PC (it works; B4 backs up). The live-stick Claude Code check stays (no AVX).
- Ricky (2026-12-08): Part B starts without waiting out A6's week. The old Lifebrained project stays as the rollback until Ricky retires it.
- Ricky (2026-12-08): no scheduled phase sessions (they can't get the repos attached); Task: Tavern server phases run in sessions Ricky starts (BACKLOG.md, Workflow).
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
1. B3 (Ricky + Claude on the server): bare repos, web server, Cloudflare Tunnel, git hooks for releases, sweeps as local jobs. Measure full git history size there.
2. Before B4: pick a new first backup layer (the SSD is now the main drive: eMMC or USB drive?); answer Q2 (Google Drive via rclone?) and Q3 (Old Beast pulls over SSH?) in BACKLOG.md.
3. Ricky, when he chooses: retire the old Lifebrained project.

## Gotchas
- Server: Remote Control runs in tmux (`tmux attach -t claude`) and doesn't come back after a reboot (13:30 when updates need one) until B3 makes it a service. Check `timedatectl` shows America/Chicago.
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .` (Playwright); `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Scheduled sessions that start fresh get no push access (git proxy 403, no `add_repo`); fire phases into a session that has the repos.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
