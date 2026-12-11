# Server files (B3)
Copies of what runs on the home server (`docs/server-setup.md`, steps 10-13). The server's own copies are the live ones; after changing one there, copy it here.

| File | Lives at |
|---|---|
| `post-receive` | `/srv/git/hooks/` (linked into each `/srv/git/<repo>.git/hooks/`): forward pushes to GitHub, deploy `main` |
| `sync-from-github` | `/srv/git/hooks/`: fetch GitHub-side pushes, deploy a changed `main` |
| `release` | `/srv/git/hooks/`: a repo's release (release.yml's rules) into `/srv/releases/<repo>/<tag>/` |
| `deploy` | `/srv/git/hooks/`: put a repo's `main` live in `/srv/www/<repo>` |
| `Caddyfile` | `/srv/www/Caddyfile` (imported by `/etc/caddy/Caddyfile`) |
| `claude-remote.service`, `git-sync.service`, `git-sync.timer` | `~/.config/systemd/user/` |
| `cloudflared-config.yml` | `~/.cloudflared/config.yml`: which public names the tunnel sends to Caddy (the secret JSON beside it is never copied here) |
| `cloudflared-tavern.service` | `~/.config/systemd/user/` |
