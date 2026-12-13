# Handoff
Last updated 2026-12-12 19:52 (docs: Ricky approved the plan for the nine new Ideas plus a Publish button; step 1 done in all five repos: backlog sweep order and a Counts line in SWEEPS.md).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Task: Tavern server closed 2026-12-11 (one Tavern account, home server, backlog editor; HISTORY.md). Its leftovers, B4 (backups) and B5 (GitHub sunset), are in BACKLOG.md "Server: on or after 2026-12-20".

## Done
- v11 (published 2026-12-12): Docs page "Trends" tab (`trends.js`): nightly totals, docs scores, sweeps' own against stat scores, backlog questions and items, as line charts with tables; service route `/trends` (uses `sweep-stats.py` installed beside it). Backlog trends (`sweep-stats.py backlog`, `backlog-trends`; "Backlog by nights" in DOCS-SCORECARD.md, seeded 12-11/12-12) added to the docs benchmark. CLAUDE.md Project wording for the benchmark's questions (Ricky approved). Tests: service 89/89, docs page 106/106, sweep stats 25/25, backlog 42/42, questions 34/34, account 28/28.
- 2026-12-12: docs benchmark (SWEEP-DOCS.md, Ricky): up to ten recommendations a night go only to `docs:` questions in the BACKLOG.md of the repo each is about (answered on the Questions page, built by that repo's backlog sweep); sweep efficiency now measured: "Stats by nights" in DOCS-SCORECARD.md (own score, minutes, turns, tokens, cost, commits, files, lines, judged impact), summed by `tools/sweep-stats.py trends` with a stat score to set against the own score. Seeded with 2026-12-11/12 (impact "?"). Test 21/21. Later: new repo `portent-companion` (Portent Companion, docs only so far) on the server; SWEEP-DOCS.md scores it (with rules for a repo with no code yet, and its Scores column added on its first night); `tools/server/nightly` copy on `next` clones it for the Tavern sweeps (until installed, the benchmark clones it itself).
- v10 (published 2026-12-12): Docs page "Running now" button in Sweep logs (the sweep going now: task list, last message, last steps, refreshed every 30 s) and a read-only "Sweeps" tab, the sweeps manager (Ricky took the Rec: read-only first). Service routes `/logs/running`, `/sweeps` deployed to `/srv/backlog-service`, restarted (additive; the live page doesn't call them until v10). Tests: service 82/82, docs page 80/80, backlog 42/42, questions 34/34, account 28/28.
- C1/C2 (2026-12-11): `tools/backlog-service/` (stdlib Python, localhost:8090; save one commit, 409 if `main` moved; dev only; `SERVER.md`, Services); the backlog editor `backlog.html`.

## In progress
- Live (landing v11): backlog editor, Nightly Sweep Questions and Docs pages, service `backlog-service` (`SERVER.md`, Services). `tools/server/nightly` copy sets `SWEEP_START` and logs run minutes (Ricky installs to `/srv/sweeps/nightly`; the installed copy still lacks it, so the Sweeps tab works run minutes out from start and end times).

## Decisions
- Ricky (2026-12-11): a backlog night with nothing left to build becomes a test sweep night (`SWEEP-TESTS.md`). Every question for Ricky in BACKLOG.md gives `Rec: <answer> (NN%)`; the backlog sweep notes each date it asks one, and after two asks a Rec of 80%+ is taken as the answer and built. A nightly performance & etc. sweep (`SWEEP-PERF-ETC.md`, `Nightly-perf-etc`) measures the code and reads the files no other sweep reads; test sweeps read for economy (combine tests, stale files, simpler wording). Ricky (2026-12-11): every sweep reports its run time and a 1-100 efficiency score and proposes one or two efficiency changes as BACKLOG questions; sweeps ask nothing in the session: questions go to BACKLOG.md "## Nightly Sweep Questions", answered on the Tavern landing's Nightly Sweep Questions page (SWEEPS.md, Time and efficiency; Answers from Ricky). Ricky (2026-12-11): branch sweeps' HISTORY.md lines give their minutes and efficiency too; the docs benchmark scores every sweep's efficiency (minutes, own score, what it did) in DOCS-SCORECARD.md, Sweep efficiency, with each sweep's average and trend.
- Ricky (2026-12-11): docs describe the home server, not GitHub/Pages; the GitHub mirror is written up only in `SERVER.md` ("Mirror until B5"). Sweep messages go to log files, read on the Docs page (Sweep logs, Sweeps).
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
1. The Ideas plan (Ricky approved 2026-12-12; BACKLOG.md Ideas): 2 usage per sweep, before and after each auto session only (rate_limit_event lines in its log), 3 Publish button on the Docs page, 4 Trends (goal sizes, readout, contributions, health HUD), 5 dials (`SWEEP-DIALS.md` per repo), 6 fourth door (Portent Companion v1 is live), 7 sweeps on a fixed interval cycle (skip the 13:30 reboot slot).
2. Tonight, check the first docs benchmark with questions and stats (questions in all four BACKLOG.md files, stats rows with impact), the Running now view on a live `.log` (first real run), and that the first full night's sweeps (`/srv/sweeps/logs/2026-12-12-*.md`) all finished with no pushes refused.
3. On or after 2026-12-20: tell Ricky the GitHub sunset (B5) is due; B4 backups when he chooses (BACKLOG.md, Server section). Also, when Ricky chooses: retire the old Lifebrained project.

## Gotchas
- Pushes go to `origin` (`/srv/git`); until B5 refused forwards show in `/srv/git/forward.log` (`SERVER.md`, Mirror until B5).
- Restarting `claude-remote` ends every session on the box: do it over SSH (`SERVER.md`, Services).
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .`, `node tests/backlog-page-smoke.js .`, `questions-page-smoke.js`, `docs-page-smoke.js` (Playwright; `NODE_PATH=$(npm root -g)` on the box), `python3 tests/backlog-service-smoke.py .`; `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
