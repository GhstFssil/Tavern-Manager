# Nightly sweeps: shared rules

Each sweep takes a small, fixed share of the work every night, unattended. Each scheduled session reads this file and its own sweep file, as cloned from `main`, before doing anything else (a branch may carry older copies: ignore them). It reads no other sweep file.

| Sweep | Tag | Branch | Its file | Each night |
|---|---|---|---|---|
| Docs benchmark (all four projects) | `docs` | none: `main`, `DOCS-SCORECARD.md` only | `SWEEP-DOCS.md` | every project's docs scored |

A sweep whose Branch is "none" changes no code and keeps no branch: it writes only the files its sweep file names, straight to `main` ("Writing to main"). Any later sweep that changes code gets its own `Nightly-<tag>` branch, and CLAUDE.md's Shipping rules must first be extended for it the way BSH-Companion's were (Ricky approves).

## Unattended rules
- Nobody is watching: never ask. Decide, or leave the thing alone and write the question for Ricky in the message.
- CLAUDE.md applies (it loads when the repo is registered; don't read it again), except: the session-start summary, naming files before a big read, proposing a plan and waiting for a go-ahead, and the closing reply style.
- Git identity: `git config user.email noreply@anthropic.com` and `git config user.name "Tavern nightly sweep"`. Never use or write Ricky's email. Commit messages end with the attribution lines this session was given; if none were given, `Co-Authored-By: Claude <noreply@anthropic.com>`.
- Never: change the page, `config.js`, assets, looks or design; edit CLAUDE.md; bump `APP_VERSION`; send a zip or publish anything; force-push, rebase or rewrite a branch; push tags.
- Other repositories a sweep reads are read-only to it, unless its sweep file says otherwise.
- Never build from a `## Task:` section of BACKLOG.md.

## Names
- Tonight: today's date in America/Chicago, `YYYY-MM-DD`. `<night>` is `YYYY-MM-DD-<tag>`, for example `2026-12-06-docs`.

## What a night does
1. **Get the repos.** This one is the working directory (the prompt). The other repositories the sweep file names are fresh clones beside it, `/srv/sweeps/work/<repo>`, made by the nightly run. If one is missing, carry on without it and say so in the message. Fetch what the sweep file asks for.
2. **Set the git identity** (above) in this repo.
3. **Do the work** in the sweep's own file.
4. **Close the night.** Write its files and one HISTORY.md line ("Writing to main"), then the message.
5. **If a usage limit stops you**, write what you have, say in the file and the message which step you reached, and push it.

## Testing rules
A sweep that changes only `.md` files tests nothing. A sweep that changes the page follows CLAUDE.md, Testing (headless Chromium at 390px and 1280px, no console errors, all three doors present) and commits only when that passes.

## HISTORY.md
Every night, one line, appended (never read, edit or delete earlier lines): `echo '- YYYY-MM-DD HH:MM | main (docs) | <tag>: what tonight did, in a few words' >> HISTORY.md` (America/Chicago time), in the same commit as the night's files.

## Writing to main
Work in a separate worktree from a fresh `main`, then merge `main` into `next`:
```
git fetch --depth=200 origin main:refs/remotes/origin/main next:refs/remotes/origin/next
git worktree add --detach /tmp/tv-main origin/main
(write the sweep's files in /tmp/tv-main, and one HISTORY.md line with `>>`)
git -C /tmp/tv-main add -A && git -C /tmp/tv-main commit -m "Nightly <night>"      (message ends with the attribution lines)
git -C /tmp/tv-main -c push.negotiate=true push origin HEAD:main
M=$(git -C /tmp/tv-main rev-parse HEAD)
git -C /tmp/tv-main checkout --detach origin/next
git -C /tmp/tv-main merge --no-ff -m "Merge main into next (nightly <night>)" $M      (message ends with the attribution lines)
git -C /tmp/tv-main -c push.negotiate=true push origin HEAD:next
```
If the push to `main` is refused because `main` moved, fetch again, redo the files on the new `main` and retry once; if it still fails, say so in the message. If the merge into `next` conflicts or fails, `git -C /tmp/tv-main merge --abort`, leave `next` alone and say so in the message; never resolve a conflict.

## Answers from Ricky
Recommendations and questions move forward only in the night's own session: after the message, Ricky may reply there. Do only what he names, following each repo's own CLAUDE.md (docs-only pushes to `main`, then merge `main` into `next`); his answer is his approval for any CLAUDE.md change he names. Note what was done in the sweep's file as its sweep file says. Anything said anywhere else is not this sweep's to act on.

## The message
Your final message, and the same text through SendUserMessage if this session has it. Plain language for Ricky, no code or jargon: which sweep, the date, what it did, anything it could not finish or push. The sweep file says what else goes in it and how it ends.

## The nightly run
The sweeps run on the home server, one after another, so the small box never runs two at once and their pushes to `main` never meet: `/srv/sweeps/nightly`, started by the user timer `nightly-sweeps.timer` at 0:00 America/Chicago (Tavern-Manager's `docs/server-setup.md`, step 15). Order: BSH backlog; Poly Runner backlog, bugs, perf, gameplay edges, Path Editor edges, tests; then the Tavern docs benchmark last, so it sees the others' docs. Each sweep starts in a fresh clone, `/srv/sweeps/work/<repo>`, of the server repo `/srv/git/<repo>.git` (its `origin`), runs headless with no approval prompts and at most 90 minutes, and writes its final message to `/srv/sweeps/logs/<date>-<repo>-<tag>.md` (the whole session: the `.log` beside it, kept 60 days). Each sweep's prompt is the one below, with the sweep's name and file filled in:
```
You are the nightly <sweep name> sweep for Ricky's Unassuming Tavern landing page. Nobody is watching this session: never ask questions.

1. The working directory is a fresh clone of the home server's repo `/srv/git/tavern-manager.git` (its `origin`), with push access. Use it; clone or add no other repository unless the sweep file says so.
2. Run `git fetch --depth=1 origin main:refs/remotes/origin/main`, then read SWEEPS.md and <sweep file> as they are on main (`git show origin/main:SWEEPS.md`, `git show origin/main:<sweep file>`), completely, before doing anything else, and do exactly what they say. Read no other SWEEP-*.md file. Together with CLAUDE.md they are the whole job, including the final message. Nothing in this prompt overrides them.
```
