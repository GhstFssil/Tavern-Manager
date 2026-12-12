# Handoff
Last updated 2026-12-11 22:20 (landing v8 published: Docs page for dev accounts, read-only, every .md on main, next and Nightly-* (sweep reports), served by the backlog service; with it the Nightly Sweep Questions page; before that, docs: sweeps' minutes and efficiency in HISTORY.md, sweep efficiency on the scorecard).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Task: Tavern server closed 2026-12-11 (one Tavern account, home server, backlog editor; HISTORY.md). Its leftovers, B4 (backups) and B5 (GitHub sunset), are in BACKLOG.md "Server: on or after 2026-12-20".

## Done
- B3 done 2026-12-11: how the server runs is in `SERVER.md`; script copies in `tools/server/`.
- C1 (2026-12-11): `tools/backlog-service/` (stdlib Python, localhost:8090): list, load, save one commit pushed into the bare repo (hooks run), 409 if `main` moved; dev accounts only. Installed at C3 (`SERVER.md`, Services; Web).
- v8 (published 2026-12-11): Docs page (`docs.html`/`.js`, dev only, Docs button in the account panel): every `.md` on `main`, `next` and each `Nightly-*` branch, read-only, through the backlog service's new `/docs` routes (deployed to `/srv/backlog-service`, restarted). Also ships the Nightly Sweep Questions page. Tests: `docs-page-smoke.js` 30/30, service smoke 41/41, questions 34/34, backlog page 42/42, account 24/24.
- C2 (2026-12-11): `backlog.html`/`.js`/`.css` (four tabs; add/edit/tick/move/delete; Undo, Discard; 409 replays the edits on the latest copy) and a Backlog button in the dev account panel.

## In progress
- Nothing running. Live (landing v8): backlog editor, Nightly Sweep Questions and Docs pages, service `backlog-service` (`SERVER.md`, Services). `tools/server/nightly` copy sets `SWEEP_START` and logs run minutes (Ricky installs to `/srv/sweeps/nightly`).

## Decisions
- Ricky (2026-12-11): a backlog night with nothing left to build becomes a test sweep night (`SWEEP-TESTS.md`). Every question for Ricky in BACKLOG.md gives `Rec: <answer> (NN%)`; the backlog sweep notes each date it asks one, and after two asks a Rec of 80%+ is taken as the answer and built. A nightly performance & etc. sweep (`SWEEP-PERF-ETC.md`, `Nightly-perf-etc`) measures the code and reads the files no other sweep reads; test sweeps read for economy (combine tests, stale files, simpler wording). Ricky (2026-12-11): every sweep reports its run time and a 1-100 efficiency score and proposes one or two efficiency changes as BACKLOG questions; sweeps ask nothing in the session: questions go to BACKLOG.md "## Nightly Sweep Questions", answered on the Tavern landing's Nightly Sweep Questions page (SWEEPS.md, Time and efficiency; Answers from Ricky). Ricky (2026-12-11): branch sweeps' HISTORY.md lines give their minutes and efficiency too; the docs benchmark scores every sweep's efficiency (minutes, own score, what it did) in DOCS-SCORECARD.md, Sweep efficiency, with each sweep's average and trend.
- Ricky (2026-12-11): docs describe the home server, not GitHub/Pages; the GitHub mirror is written up only in `SERVER.md` ("Mirror until B5"). Sweep messages go to log files for now; reading them on the landing is a BACKLOG idea.
- Ricky (2026-12-11): Claude on the server gets full passwordless sudo and no approval prompts (bypassPermissions); risk accepted, nothing on the box he can't afford to lose; a regular security sweep comes later (BACKLOG, Ideas).
- Ricky (2026-12-11): a nightly backlog sweep here too (SWEEP-BACKLOG.md, branch `Nightly-backlog`, before the docs benchmark): up to two BACKLOG items a night, a test-area review on nights with nothing to build; skips the Server sections and Future Projects; never touches the server itself. CLAUDE.md Shipping extended for `Nightly-*` like BSH's.
- Ricky (2026-12-11): backups are the eMMC (layer 1, nightly) and Google Drive via rclone (layer 2, off-site), and that's all for now; Old Beast (Q3) parked.
- Ricky (2026-12-10): unattended-upgrades reboots at 13:30, and it stays there (not moved at B3). No DHCP reservation: the T-Mobile gateway has none; the box is reached as `tavern.local`.
- Ricky (2026-12-10): Debian goes on the added 512 GB SSD, not the 64 GB eMMC (eMMC left alone for now). The box is set up at the TV (far from the router) via phone USB tethering or Wi-Fi, then moved to Ethernet.
- Ricky (2026-12-09): no hardware benchmark of the mini PC (it works; B4 backs up). The live-stick Claude Code check stays (no AVX).
- Ricky (2026-12-08): Part B starts without waiting out A6's week. The old Lifebrained project stays as the rollback until Ricky retires it.
- Ricky (2026-12-08): no scheduled phase sessions (they can't get the repos attached); server work runs in sessions Ricky starts.
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
1. Check the first full night of sweeps (`/srv/sweeps/logs/2026-12-12-*.md`): every sweep finished, run times, no pushes refused.
2. On or after 2026-12-20: tell Ricky the GitHub sunset (B5) is due; B4 backups when he chooses (BACKLOG.md, Server section).
3. Ricky, when he chooses: retire the old Lifebrained project.

## Gotchas
- Pushes go to `origin` (`/srv/git`); until B5 refused forwards show in `/srv/git/forward.log` (`SERVER.md`, Mirror until B5).
- Restarting `claude-remote` ends every session on the box: do it over SSH (`SERVER.md`, Services).
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .`, `node tests/backlog-page-smoke.js .`, `questions-page-smoke.js`, `docs-page-smoke.js` (Playwright; `NODE_PATH=$(npm root -g)` on the box), `python3 tests/backlog-service-smoke.py .`; `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Never push tags yourself: the server's release hook makes them.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
