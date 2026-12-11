# Handoff
Last updated 2026-12-11 16:52 (B3 part 4 under way: cloudflared installed and signed in; Claude now has sudo and no approval prompts).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Now: Task: Tavern server, Part B (home server; Part A, one Tavern account across the four apps on BSH's Supabase project, done 2026-12-08).

## Done
- B2 (Ricky, 2026-12-10): Debian 13 on the SSD, wired only (Wi-Fi commented out), SSH keys with password logins off, ufw (SSH from the home network only), unattended upgrades, Claude Code 2.1.345 with Remote Control in tmux; done check passed. Results: `docs/server-setup.md`, step 9.
- B1 (2026-12-08): `docs/server-setup.md`, the home server guide for the Ouvislite AK3V (N3350, 4 GB, 64 GB eMMC): live-stick checks (Claude Code runs, second drive), Debian 13 headless, SSH keys, ufw, unattended upgrades, Claude Code + Remote Control in tmux.
- Part A done 2026-12-08 (Ricky: data check good). All four apps on the Tavern project (BSH's Supabase project): landing v6, Lifebrained v7, BSH 7, Poly Runner v218.
- A1-A5 (2026-12-08): account SQL, Lifebrained migration, app changes, new logins. Earlier history: HISTORY.md.

## In progress
- B3 parts 1-3 of 6 done 2026-12-11 (order: service, bare repos, Caddy web server, Cloudflare Tunnel, release hooks, sweeps). Remote Control: user service `claude-remote`. Repos: `/srv/git/<repo>.git` (18 MB in all), working copies `~/work/<repo>` with `origin` = server, `github` = GitHub; details `docs/server-setup.md` step 11. Web: Caddy, `/srv/www/<repo>` deployed from `main` (step 12); scripts copied to `tools/server/` on `next`.
- Part 4 (tunnel): DNS is on Cloudflare. `cloudflared` installed (auto-updated), signed in (`~/.cloudflared/cert.pem`). Next: `cloudflared tunnel create tavern`, run it as a user service like `claude-remote`, test on new name `test.theunassumingtavern.dev` (landing, `httpHostHeader`), then move the four real names only on Ricky's go. Today they point at GitHub Pages (apex A 185.199.108-111.153; subdomains to GitHub); switching back = point them there again.
- Box: Claude has passwordless sudo (`/etc/sudoers.d/90-ricky-nopasswd`) and Remote Control runs with `--permission-mode bypassPermissions`. No node (so no Playwright checks on the box yet) or rclone.

## Decisions
- Ricky (2026-12-11): Claude on the server gets full passwordless sudo and no approval prompts (bypassPermissions); risk accepted, nothing on the box he can't afford to lose; a regular security sweep comes later (BACKLOG, Ideas).
- Ricky (2026-12-11): backups are the eMMC (layer 1, nightly) and Google Drive via rclone (layer 2, off-site), and that's all for now; Old Beast (Q3) parked.
- Ricky (2026-12-10): unattended-upgrades reboots at 13:30, and it stays there (not moved at B3). No DHCP reservation: the T-Mobile gateway has none; the box is reached as `tavern.local`.
- Ricky (2026-12-10): Debian goes on the added 512 GB SSD, not the 64 GB eMMC (eMMC left alone for now). The box is set up at the TV (far from the router) via phone USB tethering or Wi-Fi, then moved to Ethernet (`docs/server-setup.md`, step 2).
- Ricky (2026-12-09): no hardware benchmark of the mini PC (it works; B4 backs up). The live-stick Claude Code check stays (no AVX).
- Ricky (2026-12-08): Part B starts without waiting out A6's week. The old Lifebrained project stays as the rollback until Ricky retires it.
- Ricky (2026-12-08): no scheduled phase sessions (they can't get the repos attached); Task: Tavern server phases run in sessions Ricky starts (BACKLOG.md, Workflow).
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
1. B3 part 4: create the tunnel and test it (see In progress). Then release hooks (part 5, incl. Poly Runner downloads), sweeps (part 6).
2. B4: eMMC + Google Drive backups (plan settled), restore tested from each.
3. Ricky, when he chooses: retire the old Lifebrained project.

## Gotchas
- Server pushes go to `origin` (`/srv/git`), which forwards to GitHub; `/srv/git/forward.log` lists any refused forward or sync (both sides changed a branch: merge and push again). GitHub token expires 2027-03-11.
- Server: Remote Control is `systemctl --user` service `claude-remote` (logs: `journalctl --user -u claude-remote`); restarting it ends every session on the box, so do it over SSH. Check `timedatectl` shows America/Chicago.
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .` (Playwright); `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Scheduled sessions that start fresh get no push access (git proxy 403, no `add_repo`); fire phases into a session that has the repos.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
