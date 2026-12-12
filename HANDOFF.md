# Handoff
Last updated 2026-12-11 18:17 (B3 part 6 done: nightly sweeps run on the server; docs scrubbed of GitHub/Pages; install guide retired, running notes in SERVER.md).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Now: Task: Tavern server, Part B (home server; Part A, one Tavern account across the four apps on BSH's Supabase project, done 2026-12-08).

## Done
- B2 (Ricky, 2026-12-10): Debian 13 on the SSD, wired only (Wi-Fi commented out), SSH keys with password logins off, ufw (SSH from the home network only), unattended upgrades, Claude Code 2.1.345 with Remote Control in tmux; done check passed.
- Part A done 2026-12-08 (Ricky: data check good). All four apps on the Tavern pr## In progress
- B3 done 2026-12-11 (all six parts). How the server runs: `SERVER.md` (services, repos, Caddy, tunnel `tavern`, release hook, nightly sweeps, GitHub mirror until B5). Script copies: `tools/server/` on `next`.
- Part 6: `/srv/sweeps/nightly` runs the eight sweeps in order from 0:00 (`nightly-sweeps.timer`), each in a fresh clone, messages in `/srv/sweeps/logs/`. Docs sweep test run 2026-12-11 18:11 passed (4 min, pushed `main` and `next`). The cloud scheduled tasks are off (not deleted).
- Box now has node 20, npm, Playwright (Python and node) and Chromium for the sweeps' tests. Still no rclone (B4).

mode bypassPermissions`. No node (so no Playwright checks on the box yet) or rclone.

## Decisions
- Ricky (2026-12-11): docs describe the home server, not GitHub/Pages; the GitHub mirror is written up only in `SERVER.md` ("Mirror until B5"). Sweep messages go to log files for now; reading them on the landing is a BACKLOG idea.
- Ricky (2026-12-11): Claude on the server gets full passwordless sudo and no approval prompts (bypassPermissions); risk accepted, nothing on the box he can't afford to lose; a regular security sweep comes later (BACKLOG, Ideas).
- Ricky (2026-12-11): backups are the eMMC (layer 1, nightly) and Google Drive via rclone (layer 2, off-site), and that's all for now; Old Beast (Q3) parked.
- Ricky (2026-12-10): unattended-upgrades reboots at 13:30, and it stays there (not moved at B3). No DHCP reservation: the T-Mobile gateway has none; the box is reached as `tavern.local`.
- Ricky (2026-12-10): Debian goes on the added 512 GB SSD, not the 64 GB eMMC (eMMC left alone for now). The box is set up at the TV (far from the router) via phone USB tethering or Wi-Fi, then moved to Ethernet.
- Ricky (2026-12-09): no hardware benchmark of the mini PC (it works; B4 backs up). The live-stick Claude Code check stays (no AVX).
- Ricky (2026-12-08): Part B starts without waiting out A6's week. The old Lifebrained project stays as the rollback until Ricky retires it.
- Ricky (2026-12-08): no scheduled phase sessions (they can't get the repos attached); Task: Tavern server phases run in sessions Ricky starts (BACKLOG.md, Workflow).
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
1. Check the first full night (`/srv/sweeps/logs/2026-12-12-*.md`): every sweep finished, run times on this box, no pushes refused.
2. B4: eMMC + Google Drive backups (plan settled), restore tested from each.
3. Ricky, when he chooses: retire the old Lifebrained project.

## Gotchas
- Pushes go to `origin` (`/srv/git`); until B5 refused forwards show in `/srv/git/forward.log` (`SERVER.md`, Mirror until B5).
- Restarting `claude-remote` ends every session on the box: do it over SSH (`SERVER.md`, Services).
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .` (Playwright); `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Never push tags yourself: the server's release hook makes them.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
