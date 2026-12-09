# Handoff
Last updated 2026-12-08 19:37 (CLAUDE.md: check before saying a thing can be done; PROJECT-TASKS.md and the task lock removed; A6: all four published, waiting on Ricky's data check). Overwrite each time; keep under 40 lines. Change record: HISTORY.md (don't read unless asked).

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Now: Task: Tavern server, Part A (one Tavern account across the four apps, on BSH's Supabase project).

## Done
- A2-A5 (2026-12-08, one interactive session): `supabase/tavern-account.sql` (roles, `is_dev()`); Lifebrained export/check SQL; Lifebrained sign-up + backup-before-replace, BSH wording; landing and Poly Runner sign-in. All on each repo's `next`, unpublished. Reports: BACKLOG.md, Task: Tavern server.
- A1 (2026-12-08): inventories in, `docs/tavern-account.md` approved.
- Landing published as v6 (2026-12-08, Tavern sign-in live; v5 2026-11-28). Earlier history: HISTORY.md.

## In progress
- Nothing running. Unpublished on `next`: landing sign-in (`vendor/supabase.js`, `config.js` `tavernUrl`/`tavernKey` blank, `tests/`).

## Decisions
- Ricky (2026-12-08): PROJECT-TASKS.md and the task lock removed in all four repos: scheduled sessions can't get the repos attached, so chained phase sessions don't work. Task: Tavern server phases run in sessions Ricky starts (BACKLOG.md, Workflow).
- Sign-in on the landing and in Poly Runner stays hidden, and the library unloaded, until the Tavern project's URL and key are set (A6).
- Tavern project = BSH's project; its URL and publishable key are already in BSH's `config.js`.
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
A6 (cut-over): Ricky's steps 1-8 done; all four published 2026-12-08 (landing v6, Lifebrained v7, BSH 7, Poly Runner v218), all pointing at BSH's Supabase project (the Tavern project).
1. Waiting on Ricky: add `https://lifebrained.theunassumingtavern.dev` to the BSH project's Authentication > URL Configuration > Redirect URLs (Lifebrained's reset/sign-up emails); sign in to Lifebrained on each device (BSH password) and check the data with Claude; try the landing and Poly Runner sign-in (dev badge).
2. A week after a good check: retire the old Lifebrained project and tick A6 (Part A done).

## Gotchas
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .` (Playwright); `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Scheduled sessions that start fresh get no push access (git proxy 403, no `add_repo`); fire phases into a session that has the repos.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
