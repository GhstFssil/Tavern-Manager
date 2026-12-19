# Home server: how it runs

The box that hosts the five repos and sites (Task: Tavern server, Part B). Stable facts; update when they change. The old install guide (`docs/server-setup.md`) is retired: it is in git history. Copies of the server's scripts and unit files: `tools/server/` (on `next`; its README says where each lives).

## The box
- Ouvislite AK3V: Celeron N3350 (2 cores, no AVX), 4 GB RAM, 512 GB SSD (Debian 13, `sda`), 64 GB eMMC (`mmcblk1`, old partitions untouched; B4's first backup layer). Hostname `tavern`, reached as `tavern.local` (avahi); no fixed address (the T-Mobile gateway has no DHCP reservation). Wired only: Wi-Fi is commented out in `/etc/network/interfaces`, Ethernet in `/etc/network/interfaces.d/ethernet`.
- BIOS: power on after power loss ("State After G3: Power On"); boots `UEFI Hard Disk: debian` first.
- Slow at browser tests and short of memory: run one browser at a time. zram gives about 2 GB of compressed swap (`/etc/default/zramswap`); the journal is capped at 200 MB.
- Time zone America/Chicago (`timedatectl`): the reboot time and the sweep cycle depend on it.
- Clock: `systemd-timesyncd` keeps it in sync (installed 2026-12-19; before that it ran about 75 s fast). `timedatectl` should say "System clock synchronized: yes". The hardware clock is set to local time (`timedatectl` warns about it); left as is.

## Access and safety
- SSH with keys only (`/etc/ssh/sshd_config.d/10-tavern.conf`: no passwords, no root). Locked out: at the console, `sudo rm` that file and `sudo systemctl reload ssh`. Keep the key backed up.
- ufw: nothing in from outside; SSH (22), and Caddy's home ports (80, 8081-8084), from the home network only. The router forwards no ports. The tunnel and Remote Control connect outwards.
- unattended-upgrades installs security updates and reboots by itself at 13:30 when needed (Ricky, 2026-12-10; `/etc/apt/apt.conf.d/52tavern-reboot`). `cloudflared` updates the same way (`52unattended-upgrades-cloudflared`).
- Claude on the server has passwordless sudo (`/etc/sudoers.d/90-ricky-nopasswd`) and no approval prompts (Ricky, 2026-12-11; risk accepted).

## Services (`systemctl --user`, linger on, so they run at boot)
| Unit | What | Logs |
|---|---|---|
| `claude-remote` | Claude Code Remote Control in `~/work`, `--permission-mode bypassPermissions`. Restarting it ends every session on the box: do it over SSH. The first start after a reboot can fail (network not up); it retries after 30 s. | `journalctl --user -u claude-remote` |
| `cloudflared-tavern` | the Cloudflare Tunnel (below); retries after 30 s | `journalctl --user -u cloudflared-tavern` |
| `sweep-cycle.service` | the sweep cycle, one sweep a slot (below) | `/srv/sweeps/logs/`, `journalctl --user -u sweep-cycle` |
| `git-sync.timer` | until B5 only (below) | `/srv/git/forward.log` |
| `backlog-service` | the backlog service for the landing's dev-only editor: `/srv/backlog-service/backlog_service.py` on 127.0.0.1:8090, Caddy sends `/api/backlog/*` on the landing to it. Code and tests: `tools/backlog-service/` in tavern-manager; after changing it (or `tools/sweep-stats.py`, copied beside it as `sweep-stats.py`), copy it there (with `publish.py`, the Publish button) and restart the unit | `journalctl --user -u backlog-service` |
| `test-watcher.service` | the test watcher (2026-12-16; `/srv/sweeps/test-watcher` and `test-watcher-quick.js`, a plain program, no Claude usage): `/srv/sweeps/run` starts it (`systemctl --user start --no-block`) each time a sweep session ends; it tests what sweeps built on the `Sweep-*` branches (not on `main` or `next`) under the sweep lock, one test at a time, never near the 13:30 reboot, and adds `tests:` entries under Bugs in the repo's BACKLOG.md for failures. Its clones are `/srv/sweeps/watch/`, results `/srv/sweeps/tests-state.json`, output `/srv/sweeps/test-logs/`. While it runs, `flock -n /srv/sweeps/.lock true` fails and no `.log` in `/srv/sweeps/logs` is new: that is the watcher, not a sweep. `test-watcher --list` shows what waits | `journalctl --user -u test-watcher` |
| `session-watchdog.timer` | at 00:43, 06:43, 12:43 and 18:43, `~/.local/bin/session-watchdog` archives this server's Remote Control sessions that are idle with no activity for 6 hours (since 2026-12-14; a plain program, no Claude usage). It finds the server's environment ID in the `claude-remote` log and calls the undocumented `/v1/sessions` address with Claude Code's saved login, so a Claude Code update can break it; a failed run is retried after 20 min. `--dry-run` lists what it would archive; an archived session can be restored in the app | `journalctl --user -u session-watchdog` |

If Remote Control keeps exiting, run it by hand in tmux (`tmux new -s claude`, then `cd ~/work && claude remote-control`) and check the journal. Signed out: `claude`, then `/login` (it shows a link to open on the phone).

## Repos
- `/srv/git/<repo>.git`: bare repos for `tavern-manager`, `bsh-companion`, `poly-runner`, `lifebrained`, `portent-companion` (since 2026-12-12; no GitHub mirror), every branch and tag. `~/work/<repo>`: interactive sessions' working copies, `origin` = the server repo.
- `/srv/git/hooks/post-receive` (linked into each repo): a pushed `main` is deployed at once and released in the background.

## Web
- Caddy: `/etc/caddy/Caddyfile` only imports `/srv/www/Caddyfile`; Claude edits that and reloads without sudo (`caddy reload --config /etc/caddy/Caddyfile`). Plain http on port 80 for the five real names; at home also `http://tavern.local` (landing), `:8081` Poly Runner, `:8082` BSH, `:8083` Lifebrained, `:8084` Portent Companion (which refuses `/design/*`, Ricky's unpublished design documents). On the landing, `/api/backlog/*` goes to the backlog service (with its own headers: no `max-age`).
- `/srv/www/<repo>` is each repo's `main` (Poly Runner: its `site/` folder, plus its downloads from `/srv/www/.downloads/poly-runner`), switched live in one step by `/srv/git/hooks/deploy <repo>`.
- Cloudflare Tunnel `tavern` (id `7ecd06eb-d21a-4344-b421-78da0ec824cd`). DNS is at Cloudflare: the five names are proxied CNAMEs to the tunnel; Cloudflare does https, no ports are open and the home IP stays hidden. `~/.cloudflared/config.yml` lists the names that reach Caddy (anything else 404); `test.theunassumingtavern.dev` serves the landing for checks. Secret: `~/.cloudflared/7ecd06eb-...json` (if lost: `cloudflared tunnel token --cred-file <that path> tavern`); `cert.pem` beside it lets Claude add DNS names.
- Adding a name: put it in `config.yml`, restart `cloudflared-tavern`, then `cloudflared tunnel route dns tavern <name>` (`--overwrite-dns` to replace a record).
- Plain http isn't redirected to https (the tunnel's token can't change zone settings); to be thorough, turn on Always Use HTTPS (SSL/TLS > Edge Certificates) in the Cloudflare dashboard.

## Releases
- `/srv/git/hooks/release <repo>` runs after a pushed `main`. Landing, BSH, Lifebrained and Portent Companion release when a change touches anything but `.md` files, `tests/`, `tools/`, `.gitignore`, `.gitattributes`; Poly Runner when `poly-runner.html`, `desktop/`, `tools/build_release.py` or the release hook change.
- Results in `/srv/releases/<repo>/<tag>/`: the zip (Poly Runner: game and desktop zips, from its `tools/build_release.py`; Portent Companion's leaves out `design/`), the SQL file (BSH `campaigns.sql`, Lifebrained `supabase-setup.sql`, Portent Companion `portent.sql`), `notes.md`, `release.json`. The tag `vN` goes into the server repo on the released commit and is never moved. Poly Runner's three.js and fonts come from the npm registry, cached in `/srv/releases/.deps`; after a build its downloads page is refreshed and redeployed.
- By hand: `/srv/git/hooks/release <repo> --force`. Every run is one line in `/srv/releases/release.log`.

## Sweeps
- Since 2026-12-12 the sweeps run on a cycle, not scheduled (Ricky): `sweep-cycle.service` runs `/srv/sweeps/cycle`, which starts one sweep a slot through `/srv/sweeps/run <key>` (SWEEPS.md, The sweep cycle: the grid, the `interval` dial, the reboot skip, the docs benchmark in the day's last slot). Its state is `/srv/sweeps/cycle-state.json`; `/srv/sweeps/cycle --plan` prints the next 24 hours' slots and runs nothing. Restarting the service ends a sweep that is running.
- `/srv/sweeps/run` with no key runs all fifteen one after another (by hand only; `sweep-run.service`): BSH backlog, performance & etc.; Lifebrained backlog, performance & etc.; Portent Companion backlog, performance & etc.; Poly Runner backlog, bugs, perf, gameplay edges, Editor edges & etc., tests; Tavern backlog, performance & etc.; the Tavern docs benchmark last. One sweep by hand: `/srv/sweeps/run <key>` (keys in the script, e.g. `tavern-docs`); a lock stops two runs at once (the cycle waits for the next slot).
- Each sweep gets a fresh clone in `/srv/sweeps/work/<repo>` (the Tavern sweeps: all five, with `BSH-Companion` and `Lifebrained` links for the SQL tests), runs `claude -p` headless with no approval prompts, at most 90 minutes. Its final message: `/srv/sweeps/logs/<date>-<HHMM>-<repo>-<tag>.md` (HHMM: its start; by hand without the cycle, `<date>-<repo>-<tag>.md`) (with start, end, whether it finished, and the weekly usage at its first and last reading: the `Usage:` line, from the `.log`'s rate-limit lines); the whole session: the `.log` beside it, kept 60 days. The clone is set up by `/srv/sweeps/sweep` (SWEEPS.md, The sweep helper) before the session starts.
- Tools for the tests: Node 22 with its npm (NodeSource apt repo, `/etc/apt/sources.list.d/nodesource.list`, updated by unattended-upgrades via `52unattended-upgrades-nodesource`; `/usr/etc/npmrc` keeps global modules in `/usr/local`), Python `markdown` (apt `python3-markdown`, for BSH's `tools/build_guide.py`), Playwright for Python (`pip --user`) and node (global, same version), Chromium headless shell in `~/.cache/ms-playwright`. Node scripts need `NODE_PATH=$(npm root -g)` (the script sets it).
- The rules for the sweeps themselves are each repo's `SWEEPS.md`.

## Watchdog scripts
Plain programs (no Claude usage) that do the routine work the sweeps used to do. Copies are in `tools/server/` (`tools/server/README.md` says where each lives); the first two are in `tools/`.
| Script | What it does |
|---|---|
| `sweep` | the sweeps' routine git work (open a clean clone, merge the shared branches, close and push) in a few commands, so a sweep spends no time on it |
| `test-watcher`, `test-watcher-quick.js` | after each sweep, runs the tests on what the sweep built on its `Sweep-*` branch and writes any failure into BACKLOG.md as a `tests:` entry |
| `daily-checks` | once a day (03:23): checks the server's copies match the live files, `floor.png` regenerates the same, Poly Runner's builds are identical twice, no sweep failed in the last 24 hours, the sweep cycle is running (or paused), and the disks have room; results in `/srv/sweeps/logs/daily-checks.txt` |
| `session-watchdog` | four times a day: archives Remote Control sessions idle for 6 hours so they don't pile up |
| `docs-checks.sh` | the docs benchmark's mechanical checks for all five repos (rule counts, HANDOFF and BACKLOG form, HISTORY lines, versions) and the comparison of their shared rules |
| `sweep-stats.py` | the benchmark's tables: `new` lists finished sweeps' stats; `update` fills in all the other scorecard tables |

## Mirror until B5
GitHub stays in step until Ricky archives it at B5; then this section goes (with `post-receive`'s forward, `sync-from-github`, `git-sync.timer` and the token).
- Every push to the server is forwarded to GitHub. It never forces: if GitHub has moved on, the push says "NOT forwarded" and `/srv/git/forward.log` says why (both sides changed the same branch: merge and push again). The working copies' `github` remote is for reading only.
- `git-sync.timer` (every 15 min) fetches pushes made on GitHub into the server repos, never forcing; refusals go to the same log. A `main` that arrives this way deploys and releases like a push.
- GitHub login: a fine-grained token (four repos, Contents + Workflows read/write) in `~/.git-credentials`, made 2026-12-11, expires 2027-03-11. To renew: make a new one, then `read -rsp 'token: ' T` and `printf` it into that file.
- GitHub's `release.yml` still makes its own releases from the same commits (same tags); the server never pushes tags there. At B5 each repo's `release.yml` (and Poly Runner's `pages.yml`) goes.
- Moving the sites back to GitHub Pages (Cloudflare dashboard, DNS only, not proxied): apex A records 185.199.108.153, .109, .110, .111; `poly-runner`, `bsh-companion`, `lifebrained` CNAME to `ghstfssil.github.io`.
