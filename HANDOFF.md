# Handoff
Last updated 2026-12-11 19:02 (Part C done: backlog editor live in landing v7).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Task: Tavern server: Part A (one Tavern account) done 2026-12-08; B1-B3 done 2026-12-11; Part C (dev-only backlog editor) done 2026-12-11. Left: B4 (backups) and B5 (unplug GitHub), when Ricky chooses.

## Done
- B3 done 2026-12-11: how the server runs is in `SERVER.md`; script copies in `tools/server/`.
- C1 (2026-12-11): `tools/backlog-service/` (stdlib Python, localhost:8090): list, load, save one commit pushed into the bare repo (hooks run), 409 if `main` moved; dev accounts only. Installed at C3 (`SERVER.md`, Services; Web).
- C2 (2026-12-11): `backlog.html`/`.js`/`.css` (four tabs; add/edit/tick/move/delete; Undo, Discard; 409 replays the edits on the latest copy) and a Backlog button in the dev account panel.

## In progress
- Nothing running. The backlog editor is live (landing v7): `backlog.html`, service `backlog-service` (`SERVER.md`, Services).
- Watch: the home network's gateway still sent theunassumingtavern.dev to GitHub Pages' old addresses at 19:00 (public DNS is right); at home the editor fails until that cache clears.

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
1. Ricky: try the editor from the phone (Tavern sign-in as dev, Backlog button); if it fails at home only, it's the gateway's DNS cache (try mobile data).
2. Check the first full night of sweeps (`/srv/sweeps/logs/2026-12-12-*.md`).
3. Later: B4 backups, B5 GitHub sunset (due 2026-12-20).

## Gotchas
- Pushes go to `origin` (`/srv/git`); until B5 refused forwards show in `/srv/git/forward.log` (`SERVER.md`, Mirror until B5).
- Restarting `claude-remote` ends every session on the box: do it over SSH (`SERVER.md`, Services).
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .`, `node tests/backlog-page-smoke.js .` (Playwright; `NODE_PATH=$(npm root -g)` on the box), `python3 tests/backlog-service-smoke.py .`; `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Never push tags yourself: the server's release hook makes them.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
