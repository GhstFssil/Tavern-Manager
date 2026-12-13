# Backlog service (Task: Tavern server, C1)

`backlog_service.py` lets the landing's dev-only backlog page (`backlog.html`, C2) load and save each repo's `BACKLOG.md` on `main`. Plain Python 3 standard library, localhost only.

- `GET /api/backlog/repos`, `GET /api/backlog/<repo>` (text and commit), `PUT /api/backlog/<repo>` with `{base, text, summary}`: saves one commit (BACKLOG.md plus its HISTORY.md line, author = the dev's username) if `main` is still `base`, else 409 with the latest text and commit.
- `GET /api/backlog/dials/<repo>` (`{repo, commit, dials: [{name, value, what}]}`) and `PUT` with `{base, values: {name: value}}`: the Sweeps/Trends page's Dials tab; reads and saves `SWEEP-DIALS.md` on `main` (whole numbers, no upper limit, `"any"` only for `edits:` dials), one commit with its HISTORY.md line, 409 with the latest dials if `main` moved.
- `GET /api/backlog/docs/<repo>`: every `.md` file (path, size) on `main`, `next` and each `Nightly-*` branch; `GET /api/backlog/docs/<repo>/file?branch=<b>&path=<p>`: one of them, as text (read-only, for the landing's `docs.html`; other branches, other files and paths with `..` are refused).
- `GET /api/backlog/sql`, `/sql/<repo>`: the newest release SQL files; `GET /api/backlog/logs`, `/logs/file?name=`: the nightly sweep summaries; `GET /api/backlog/logs/running`: the sweep going now (from its live `.log`, while `/srv/sweeps/.lock` is held; the lock is only looked up in `/proc/locks`); `GET /api/backlog/sweeps`: the sweeps manager (each sweep in `/srv/sweeps/nightly`'s table, its last run and message, run minutes, its `Nightly-<tag>` branch over `next`). `GET /api/backlog/trends`: everything the nightly run scores and tracks, from DOCS-SCORECARD.md on the landing's `main`, summed by `tools/sweep-stats.py` (copied beside the service as `sweep-stats.py`; after changing either, copy both and restart). Settings: `SWEEP_LOGS`, `SWEEP_LOCK`, `SWEEP_SCRIPT` (defaults under `/srv/sweeps`), `SCORECARD_REPO`, `SWEEP_STATS`.
- `POST /api/backlog/publish/<repo>?dry=1` (preview) and `POST /api/backlog/publish/<repo>` with `{state, changelog?}`: the Docs page's Publish button, done by `publish.py` (beside this file) in a throwaway clone (`PUBLISH_TMP`, default the system temp); pushes `main` and `next` together into the bare repo, so `post-receive` deploys and releases. Test: `python3 tests/publish-smoke.py .`.
- Every request needs a dev account's Tavern sign-in token (Supabase `/auth/v1/user`, then `rpc is_dev`, cached 60 s). It uses the publishable key only: no secrets on the box.
- The commit is built without a worktree, then pushed into the repo itself, so `post-receive` deploys and forwards it like any push (a BACKLOG-only change makes no release).
- Test: `python3 tests/backlog-service-smoke.py .` (sandbox repos, fake Supabase). The page: `node tests/backlog-page-smoke.js .`.

## Install on the server (C3)
1. `sudo install -d -o ricky /srv/backlog-service` and copy `backlog_service.py` and `publish.py` there.
2. `backlog-service.service` into `~/.config/systemd/user/`, then `systemctl --user daemon-reload && systemctl --user enable --now backlog-service`. Logs: `journalctl --user -u backlog-service`.
3. In `/srv/www/Caddyfile`, inside the landing's block (before `import site`): `handle /api/backlog/* { reverse_proxy 127.0.0.1:8090 }`, then `caddy reload --config /etc/caddy/Caddyfile`.
4. Publish the landing (`backlog.html`, the Backlog button). Check: signed out, `https://theunassumingtavern.dev/api/backlog/repos` answers 401.
