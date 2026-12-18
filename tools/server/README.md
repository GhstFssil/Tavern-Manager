# Server files (B3)
Copies of what runs on the home server (`SERVER.md` says how they fit together). The server's own copies are the live ones; after changing one there, copy it here.

| File | Lives at |
|---|---|
| `post-receive` | `/srv/git/hooks/` (linked into each `/srv/git/<repo>.git/hooks/`): deploy and release a pushed `main` (and, until B5, forward it: `SERVER.md`, "Mirror until B5") |
| `sync-from-github` | `/srv/git/hooks/`: until B5 only, fetch outside pushes and deploy a changed `main` |
| `release` | `/srv/git/hooks/`: a repo's release into `/srv/releases/<repo>/<tag>/` |
| `deploy` | `/srv/git/hooks/`: put a repo's `main` live in `/srv/www/<repo>` |
| `Caddyfile` | `/srv/www/Caddyfile` (imported by `/etc/caddy/Caddyfile`) |
| `claude-remote.service`, `git-sync.service`, `git-sync.timer` | `~/.config/systemd/user/` |
| `cloudflared-config.yml` | `~/.cloudflared/config.yml`: which public names the tunnel sends to Caddy (the secret JSON beside it is never copied here) |
| `cloudflared-tavern.service` | `~/.config/systemd/user/` |
| `nightly` | `/srv/sweeps/nightly`: the sweeps (all, or the keys given), one after another, each in a fresh clone in `/srv/sweeps/work/`; messages in `/srv/sweeps/logs/` (`SERVER.md`, Sweeps) |
| `sweep` | `/srv/sweeps/sweep`: the sweeps' routine git work, for all five repos (SWEEPS.md, The sweep helper); `nightly` runs its `open` before each session; test: `tests/sweep-helper-smoke.py` |
| `backlog-service.service` | `~/.config/systemd/user/`: the backlog service (C1), running `/srv/backlog-service/backlog_service.py` (a copy of `tools/backlog-service/backlog_service.py`) |
| `cycle`, `sweep-cycle.service` | `/srv/sweeps/cycle` and `~/.config/systemd/user/` (enabled): the sweep cycle, one sweep a slot (`SERVER.md`, Sweeps) |
| `nightly-sweeps.service` | `~/.config/systemd/user/`: every sweep once, by hand (its timer was retired for the cycle) |
| `session-watchdog` | `~/.local/bin/`: archives Remote Control sessions idle for 6 hours (`SERVER.md`, Services) |
| `session-watchdog.service`, `session-watchdog.timer` | `~/.config/systemd/user/` (timer enabled) |
| `test-watcher`, `test-watcher-quick.js` | `/srv/sweeps/` (SWEEPS.md, The test watcher) |
| `test-watcher.service` | `~/.config/systemd/user/` (enabled; started by `nightly`, not a timer) |
| `daily-checks` | `~/.local/bin/`: daily checks that need no judgement (server copies match the live files, `floor.png` regenerates identically, Poly Runner's builds are byte-identical, no sweep failed in 24 hours, the sweep cycle is running or paused, disk space; no GitHub checks, the mirror goes at B5); writes `/srv/sweeps/logs/daily-checks.txt` (`ok`/`FAIL`/`skip` lines) |
| `daily-checks.service`, `daily-checks.timer` | `~/.config/systemd/user/` (timer enabled, 03:23 Chicago) |
