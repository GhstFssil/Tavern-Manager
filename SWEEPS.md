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
- Task lock: if HANDOFF.md on `main` shows a started task with no end (PROJECT-TASKS.md), change nothing, say so in the message, and stop. Never build from a `## Task:` section of BACKLOG.md.

## Names
- Tonight: today's date in America/Chicago, `YYYY-MM-DD`. `<night>` is `YYYY-MM-DD-<tag>`, for example `2026-12-06-docs`.

## What a night does
1. **Get the repos.** This one comes from the task's prompt. Any other repository the sweep file names: unless the working directory already holds a clone of it, call add_repo (owner "GhstFssil", the repo name, access "read") and follow its instructions (shallow clone, register_repo_root). If one fails twice, carry on without it and quote its exact error in the message. Fetch what the sweep file asks for.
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

## The scheduled tasks
One Claude Code scheduled task per sweep (America/Chicago): docs 6:00, after the Poly Runner and BSH Companion sweeps, so it sees their docs. Each task's prompt is the one below, with the sweep's name and file filled in:
```
You are the nightly <sweep name> sweep for Ricky's Unassuming Tavern landing page (GitHub: GhstFssil/Tavern-Manager). Nobody is watching this session: never ask questions.

1. Get the repo with push access. If the working directory is already a clone of it (`git remote get-url origin` names GhstFssil/Tavern-Manager), use that. Otherwise call the add_repo tool with owner "GhstFssil", repo "Tavern-Manager", access "push", and follow its instructions exactly (one shallow clone with a 10-minute timeout, then register_repo_root; if CLAUDE.md does not appear by itself, read it). If a step fails, wait 5 seconds and retry it once. If it fails again, stop and report which step failed and its exact error text, verbatim, with nothing summarized.
2. Run `git fetch --depth=1 origin main:refs/remotes/origin/main`, then read SWEEPS.md and <sweep file> as they are on main (`git show origin/main:SWEEPS.md`, `git show origin/main:<sweep file>`), completely, before doing anything else, and do exactly what they say. Read no other SWEEP-*.md file. Together with CLAUDE.md they are the whole job, including the final message. Nothing in this prompt overrides them.
```
