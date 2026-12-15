# The Unassuming Tavern (landing page)

A single static page: a worn wooden tavern floor in 32-bit pixel art, a title sign reading "the Unassuming Tavern", and four bright orange and teal buttons that open Poly Runner, Bloodsoup Hell, Lifebrained and Portent Companion. No build step. Its backends are the Tavern account sign-in (corner of the page; the shared Supabase project in `config.js`) and, for dev accounts, the backlog service behind the Backlog, Nightly Sweep Questions, Docs and Sweeps/Trends pages; it keeps no data of its own.

## Deploy (home server)
Ricky's home server hosts everything (`SERVER.md`): the repo is `/srv/git/tavern-manager.git` (`origin`), Caddy serves `main` from `/srv/www/tavern-manager`, and the Cloudflare Tunnel `tavern` puts it online with https. Pushing `main` to the server publishes it.

## Domain setup
Current values (also in `config.js`):

| What | Value |
|---|---|
| Custom domain | `theunassumingtavern.dev` |
| Poly Runner subdomain | `poly-runner.theunassumingtavern.dev` (its Downloads page) |
| Bloodsoup Hell subdomain | `bsh-companion.theunassumingtavern.dev` |
| Lifebrained subdomain | `lifebrained.theunassumingtavern.dev` |
| Portent Companion subdomain | `portent-companion.theunassumingtavern.dev` |

DNS is at Cloudflare: each of the four names is a proxied CNAME to the tunnel, and `~/.cloudflared/config.yml` on the server sends it to Caddy (`SERVER.md`, Web, also says how to add a name).

`config.js` sets `domain` and each site's `subdomain`, and the buttons link to `https://<subdomain>.<domain>/`. Its `githubPage` fields are old fallback addresses, used only when a subdomain is blank. Anything left blank shows "Coming soon" when pressed.

## Updating
The version is `APP_VERSION` in `app.js`, bumped with every push to `main` that makes a release (anything but docs, `tests/` and `tools/`). Each such push also makes a release with a zip of the site on the server (`/srv/releases/tavern-manager/`). To redraw the floor: `python3 tools/make_floor.py` (needs Pillow and numpy).

## Files
See `ARCHITECTURE.md` for what each file does. The fonts (Press Start 2P and VT323) are under the SIL Open Font License; the license files sit in `assets/fonts/`.
