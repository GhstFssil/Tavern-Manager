# Handoff
Last updated 2026-12-08 18:34 (A5 done; chain stopped: waiting on Ricky for A6). Overwrite each time; keep under 40 lines. Change record: HISTORY.md (don't read unless asked).
Task: Tavern server | started 2026-12-08 12:52 | Part A, phase A6 of A1-A6 | plan: BACKLOG.md, Task: Tavern server

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Now: Task: Tavern server, Part A (one Tavern account across the four apps, on BSH's Supabase project).

## Done
- A2-A5 (2026-12-08, one interactive session): `supabase/tavern-account.sql` (roles, `is_dev()`); Lifebrained export/check SQL; Lifebrained sign-up + backup-before-replace, BSH wording; landing and Poly Runner sign-in. All on each repo's `next`, unpublished. Reports: BACKLOG.md, Task: Tavern server.
- A1 (2026-12-08): inventories in, `docs/tavern-account.md` approved.
- Landing published as v5 (2026-11-28). Earlier history: HISTORY.md.

## In progress
- Nothing running. Unpublished on `next`: landing sign-in (`vendor/supabase.js`, `config.js` `tavernUrl`/`tavernKey` blank, `tests/`).

## Decisions
- Task: Tavern server has its own workflow (BACKLOG.md, Task: Tavern server, Workflow): auto and Ricky phases, chain stops before a Ricky phase, lock line in every repo the part touches.
- Sign-in on the landing and in Poly Runner stays hidden, and the library unloaded, until the Tavern project's URL and key are set (A6).
- Tavern project = BSH's project; its URL and publishable key are already in BSH's `config.js`.
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
Waiting on Ricky: A6 (cut-over). Your checklist, in order:
1. On every Lifebrained device: wait for "Synced", then export a copy (Settings).
2. Back up both Supabase projects (BSH and Lifebrained).
3. Lifebrained password: use your BSH password, or reset it after the move? (either is fine; tell Claude)
4. In the BSH project's SQL editor, run `supabase/tavern-account.sql` (this repo), then Lifebrained's `supabase-setup.sql`.
5. Same editor: make yourself dev with the snippet at the top of `tavern-account.sql` (your email).
6. In the OLD Lifebrained project, run `tools/lifebrained-export.sql` with your email on its marked line; copy the whole result cell, paste it into the BSH project's editor and run it.
7. Run `tools/lifebrained-check.sql` (your email) in both projects: the results must match.
8. Answer Q1 (landing CLAUDE.md "no backend" line; BACKLOG.md, Questions).
9. Say "publish": Claude puts BSH's URL and publishable key into Lifebrained, the landing and Poly Runner, publishes all four, and checks your data with you. Old Lifebrained project retired a week later.

## Gotchas
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .` (Playwright); `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Scheduled sessions that start fresh get no push access (git proxy 403, no `add_repo`); fire phases into a session that has the repos.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
