# Handoff
Last updated 2026-12-08 18:26 (A4 done; A5 next, same session). Overwrite each time; keep under 40 lines. Change record: HISTORY.md (don't read unless asked).
Task: Tavern server | started 2026-12-08 12:52 | Part A, phase A5 of A1-A6 | plan: BACKLOG.md, Task: Tavern server

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: pixel-art tavern floor, title sign, three buttons to Poly Runner, Bloodsoup Hell and Lifebrained on their own subdomains, all served by GitHub Pages (interim bridge before the home server, Master Controller plan item 7).

## Done
- A4 (2026-12-08): Lifebrained Tavern account sign-up, wording and backup-before-replace; BSH "Tavern account" wording. On each repo's `next`, unpublished.
- A3 (2026-12-08): `tools/lifebrained-export.sql` + `tools/lifebrained-check.sql`, smoke `tests/tavern-migrate.sh` (13 checks). On `next`, unpublished.
- A2 (2026-12-08): `supabase/tavern-account.sql` (roles, `is_dev()`) and `tests/tavern-sql.sh` (mock Postgres smoke, 20 checks); Lifebrained's SQL fits on BSH's. On `next`, unpublished.
- A1 (2026-12-08): inventories in, `docs/tavern-account.md` approved.
- 2026-11-21/22: page built and published as v1-v3; DNS and Pages custom domains live for the landing, Lifebrained and BSH-Companion (see HISTORY.md).
- 2026-11-23: torches and sign chains removed; published as v4.
- 2026-11-28: Poly Runner door (`subdomain: 'poly-runner'` -> https://poly-runner.theunassumingtavern.dev/, the Downloads page); published as v5.
- 2026-12-04: docs consistency pass across all four repos (plan step 2): Netlify references gone, one Shipping wording in every CLAUDE.md (Ricky approved), README/ARCHITECTURE match `config.js`. Then a shared-branch rule in every CLAUDE.md (start work by merging `main`, `next` and, in Poly, `Nightly-*`; sweeps never take `next`).
- 2026-12-06: nightly docs benchmark running (SWEEPS.md, SWEEP-DOCS.md; writes only `DOCS-SCORECARD.md` here). First night's answers applied across the four repos, incl. the `(XYYMMDD)` BACKLOG code.

## In progress
- A2-A5 (auto) run back to back in the interactive session Ricky started (2026-12-08: scheduled fresh sessions had no push access), until a Ricky phase.

## Decisions
- Task: Tavern server (Tavern account, home server, backlog editor) has its own workflow, only for that task: auto and Ricky phases, chain stops before a Ricky phase, lock only while a part runs, lock line in every repo the part touches (BACKLOG.md, Task: Tavern server, Workflow).
- `config.js` holds the domain and subdomains (Poly Runner: `poly-runner`, no GitHub Page fallback). Never guess an address.
- No service worker, backend or saved data (not a PWA). Repo is public for free Pages.
- Version bumps only with a push that makes a release; docs-only pushes go straight to `main` (CLAUDE.md, Shipping).

## Next steps
1. A5 (auto): landing and Poly Runner sign-in. Stop before A6 (Ricky: cut-over).

## Gotchas
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- SQL smoke: `sh tests/tavern-sql.sh` and `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Scheduled sessions that start fresh get no push access (git proxy 403, no `add_repo`); fire phases into a session that has the repos.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Floor is 192x192 and scales in whole-number steps; on tall phones only a slice shows (by design).
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
