# Handoff
Last updated 2026-12-08 19:03 (A6: Ricky's steps 1-8 done; waiting on "publish"). Overwrite each time; keep under 40 lines. Change record: HISTORY.md (don't read unless asked).
Task: Tavern server | started 2026-12-08 12:52 | Part A, phase A6 of A1-A6 | plan: BACKLOG.md, Task: Tavern server

## Goal
Landing page for the whole project ("the Unassuming Tavern") on theunassumingtavern.dev: three doors to Poly Runner, Bloodsoup Hell and Lifebrained. Now: Task: Tavern server, Part A (one Tavern account across the four apps, on BSH's Supabase project).

## Done
- A2-A5 (2026-12-08, one interactive session): `supabase/tavern-account.sql` (roles, `is_dev()`); Lifebrained export/check SQL; Lifebrained sign-up + backup-before-replace, BSH wording; landing and Poly Runner sign-in. All on each repo's `next`, unpublished. Reports: BACKLOG.md, Task: Tavern server.
- A1 (2026-12-08): inventories in, `docs/tavern-account.md` approved.
- Landing published as v6 (2026-12-08, Tavern sign-in live; v5 2026-11-28). Earlier history: HISTORY.md.

## In progress
- Nothing running. Unpublished on `next`: landing sign-in (`vendor/supabase.js`, `config.js` `tavernUrl`/`tavernKey` blank, `tests/`).

## Decisions
- Task: Tavern server has its own workflow (BACKLOG.md, Task: Tavern server, Workflow): auto and Ricky phases, chain stops before a Ricky phase, lock line in every repo the part touches.
- Sign-in on the landing and in Poly Runner stays hidden, and the library unloaded, until the Tavern project's URL and key are set (A6).
- Tavern project = BSH's project; its URL and publishable key are already in BSH's `config.js`.
- Never guess an address in `config.js`. Version bumps only with a push that makes a release.

## Next steps
A6 (cut-over) in progress. Ricky's steps 1-8 done 2026-12-08: devices synced and exported, both projects backed up, Tavern SQL run in BSH's project, Ricky set as dev, Lifebrained data imported and check fingerprints match, Q1 answered (landing CLAUDE.md updated). Lifebrained sign-in: same password as BSH.
1. Waiting on Ricky: say "publish". Then Claude puts BSH's URL and publishable key (from BSH's `config.js`) into Lifebrained, the landing and Poly Runner, publishes all four (version bumps), and checks Ricky's data with him.
2. Old Lifebrained project retired a week after publishing; then end the Part A lock in all four repos.

## Gotchas
- Start work by merging the shared branches (CLAUDE.md, Shipping); a docs-only push to `main` starts from `main` alone.
- Tests: `node tests/account-smoke.js .` (Playwright); `sh tests/tavern-sql.sh`, `sh tests/tavern-migrate.sh` (need `service postgresql start` and the sibling repos beside this one).
- Scheduled sessions that start fresh get no push access (git proxy 403, no `add_repo`); fire phases into a session that has the repos.
- Tag pushes from the Claude session get 403; the release workflow makes tags.
- Locked buttons use `aria-disabled`, not `disabled`, so they stay tappable and show the toast.
