# Handoff
Last updated 2026-12-06 (backlog editor plan agreed, not started). Overwrite each time; keep under 40 lines. Change record: HISTORY.md (don't read unless asked).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: pixel-art tavern floor, title sign, three buttons to Poly Runner, Bloodsoup Hell and Lifebrained on their own subdomains, all served by GitHub Pages (interim bridge before the home server, Master Controller plan item 7).

## Done
- 2026-11-21/22: page built and published as v1-v3; DNS and Pages custom domains live for the landing, Lifebrained and BSH-Companion (see HISTORY.md).
- 2026-11-23: torches and sign chains removed; published as v4.
- 2026-11-28: Poly Runner door (`subdomain: 'poly-runner'` -> https://poly-runner.theunassumingtavern.dev/, the Downloads page); published as v5.
- 2026-12-04: docs consistency pass across all four repos (plan step 2): Netlify references gone, one Shipping wording in every CLAUDE.md (Ricky approved), README/ARCHITECTURE match `config.js`. Then a shared-branch rule in every CLAUDE.md (start work by merging `main`, `next` and, in Poly, `Nightly-*`; sweeps never take `next`).
- 2026-12-06: nightly docs benchmark running (SWEEPS.md, SWEEP-DOCS.md; writes only `DOCS-SCORECARD.md` here). First night's answers applied across the four repos, incl. the `(XYYMMDD)` BACKLOG code.

## In progress
- Nothing. Backlog editor planned (below), not started; Ricky to say go.

## Decisions
- `config.js` holds the domain and subdomains (Poly Runner: `poly-runner`, no GitHub Page fallback). Never guess an address.
- No service worker, backend or saved data (not a PWA). Repo is public for free Pages.
- Version bumps only with a push that makes a release; docs-only pushes go straight to `main` (CLAUDE.md, Shipping).

## Next steps (agreed plan, 2026-11-23)
1. Push/add-repo permissions: a startup step that attaches all four repos with push (the sweeps themselves now run).
2. One Tavern account: design doc first (one main Supabase project, a schema per app, merge users by email, dry run on a copy). Open question: now or once Supabase is self-hosted.
3. Future Projects in BACKLOG.md to move into the Master Controller plan.
4. Backlog editor (planned 2026-12-07; repos move to Ricky's home server as bare SSH repos in ~1-1.5 weeks, so no GitHub version):
   a. `tools/backlog-service/`: stdlib Python service beside the bare repos: list repos, load `main:BACKLOG.md`, save only if `main` is unchanged (else 409); each save is one commit with BACKLOG.md + its HISTORY.md line (plumbing, no worktree). Auth: one secret kept on Ricky's device. Tests against sandbox bare repos.
   b. `backlog.html` + small link from the landing: four tabs, add/edit/delete/move entries, auto `(RYYMMDD)`; locked while the service address in `config.js` is blank. Check at 390/1280, light/dark, against the sandbox service.
   c. Ask Ricky before changing "no backend/saved data" in CLAUDE.md and ARCHITECTURE.md.
   d. At the move: get server OS, Python 3, address; add setup notes (service, HTTPS, secret); publish as v6. All on `next` until then.
   e. Later: Tavern account login instead of the secret (fits step 2); page moves to the server with the landing.

## Gotchas
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Floor is 192x192 and scales in whole-number steps; on tall phones only a slice shows (by design).
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
