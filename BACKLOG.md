# Backlog
Either of us adds items here (bugs, ideas, questions). Newest at the top of each section. Delete an item when it's done (HISTORY.md records the change).
Format: `- [ ] (XYYMMDD) short description; where/how to reproduce`, X = who (C Claude, R Ricky), e.g. `(C261206)`.

## Task: Tavern server
Status: planned 2026-12-07, awaiting Ricky's review (PROJECT-TASKS.md, Review). Not started; no task lock.

### Goal
Get ready for the repos moving to Ricky's home server (bare SSH repos, around 2026-12-14 to 12-17; no GitHub version): a backlog editor that edits every repo's BACKLOG.md from the landing, then one Tavern account across the apps (R261121: one master account, unified Supabase project, current accounts' data carries over).

### Where things stand
Landing v5, static, no backend. Nothing built yet.

### Phases
1. Backlog service (`tools/` only, ships nothing)
   - [ ] `tools/backlog-service/`: stdlib Python beside the bare repos: list repos, load `main:BACKLOG.md`, save only if `main` is unchanged (else 409). Smoke: list, load.
   - [ ] Each save is one commit with BACKLOG.md + its HISTORY.md line (git plumbing, no worktree). Smoke: save, then 409 on a stale save.
   - [ ] Auth: one secret kept on Ricky's device. Smoke: rejected without it.
   - Done when: tests against sandbox bare repos pass.
2. Backlog page (on `next`, unpublished)
   - [ ] `backlog.html`: four tabs, add/edit/delete/move entries, auto `(RYYMMDD)`; locked while the service address in `config.js` is blank. Smoke: loads, locked.
   - [ ] Small link from the landing. Smoke: link present, three doors still present.
   - Done when: CLAUDE.md checks pass, plus light/dark, against the sandbox service.
3. Docs
   - [ ] ARCHITECTURE.md and README: the service, the page, setup notes (service, HTTPS, secret) with blanks for the server details.
   - [ ] CLAUDE.md "no backend" wording, only per Q1.
4. Tavern account design doc (docs only)
   - [ ] One main Supabase project, a schema per app, merge users by email, dry run on a copy; covers Lifebrained and BSH-Companion; login replaces the backlog secret.

After the task (interactive, at the move): server OS, Python 3, address; fill the setup notes; publish as v6. Building the account follows the design doc.

### Tests
Phase 1: service tests on sandbox bare repos. Phase 2: CLAUDE.md quick check + the page against the sandbox service.

### Risks
- A save racing another commit to `main` (sweeps, sessions): the 409 check covers it.
- The secret on the device is the only lock until the account exists.

### Questions
- Q1: CLAUDE.md says no backend or saved data. Change it to name the backlog service? Recommended: yes, one line; Ricky approves the wording.
- Q2: Build the Tavern account now or once Supabase is self-hosted? Recommended: design doc now (phase 4), build after self-hosting.

### Reports

## Bugs
_none logged yet_

## Ideas

## Watch (untested)

## Future Projects (Coding ideas that don't have a home or manifestation yet)
- [ ] (R261121) Wrapper for a trading platform (Webull?) that runs an algorithm to make trades automatically, with a set scope, at set intervals and with adjustable criteria dials, logging each decision it makes in a digestible way and generating analyses.
- [ ] (R261121) Storage cleaner, simple local system that analyzes files, particularly photos, identifies similar ones and easily deletes duplicates, and sorts the unsorted ones - could be an algorithm or a low-power/narrow-scope AI
- [ ] (R261121) "Klaus", a local AI that periodically reads all other projects, monitors overall system health (software and hardware) and subordinate watchdogs, hunts for bugs in the code or out-of-step repositories, offers performance/economy/security improvement suggestions, and benchmarks common functions and documents across projects. Would also move across the local network and maybe even a VPN tunnel to work and perform tasks on any device, server, desktop, phone, whatever. Has a twin; the two split the workload and monitor each other as well.
- [ ] (R261121) A better analysis and digitization system for Magic cards, possibly with market monitoring and semi-automatic purchasing/selling capabilities.
- [ ] (R261124) Balancing/development/analysis app for Portent.
- [ ] (R261205) An app/agent that finds candidates on local ballots, scrapes the internet for information about their views and records, and compares them side by side.
