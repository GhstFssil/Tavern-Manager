# Docs scorecard (all four projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky's answers go in through that night's session. It scores each project's docs against that project's CLAUDE.md doc rules and its code.

## Scores
One row per night, appended (never edit earlier rows). A score is checks passed / checks scored; "-" means not reached.

| Night | Lifebrained | Poly Runner | BSH Companion | Tavern | Worst problem tonight |
|---|---|---|---|---|---|
| 2026-12-06 | 3/7 | 2/8 | 4/8 | 4/8 | Poly Runner CLAUDE.md has 33 rules against its ~25 limit |
| 2026-12-07 | 3/7 | 3/8 | 7/8 | 7/8 | Poly Runner HANDOFF.md last updated 2026-12-05, misses the 12-06 docs work |
| 2026-12-08 | 6/7 | 7/8 | 7/8 | 7/8 | BSH Companion HANDOFF.md last updated 2026-12-06 18:55, misses the 12-07 CLAUDE.md changes |
| 2026-12-09 | 5/7 | 3/8 | 5/8 | 6/8 | BSH Companion BACKLOG.md still lists 8 items as "not yet published" that shipped in 6.1 |
| 2026-12-09 (2nd run) | 7/7 | 8/8 | 7/8 | 7/8 | Tavern BACKLOG.md "Where things stand" still describes the setup before Part A (separate projects, landing v5) |
| 2026-12-10 | 7/7 | 8/8 | 7/8 | 8/8 | BSH Companion HANDOFF.md Next step 1 misses the Shift and Respite fixes now built on `Nightly-backlog` |
| 2026-12-11 | 7/7 | 7/8 | 6/8 | 5/8 | Three SWEEPS.md files point to server guide step 15 and a nightly timer, neither there yet |

## Sweep efficiency
Each nightly sweep's efficiency, 1 to 100, scored by the docs benchmark from its minutes, its own score and what it got done (SWEEP-DOCS.md, Sweep efficiency). The table is rebuilt each night from "By nights"; "By nights" is appended, never edited.

| Sweep | Nights | Average | Trend (last 7 vs the 7 before) | Tonight |
|---|---|---|---|---|

### By nights
One line a night: `- YYYY-MM-DD: <repo> <tag> NN (NN min, own NN), ...` ("-" for a sweep that didn't run).

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-11 (18:11, first run on the home server).** Checks scored: 8 per project, 7 for Lifebrained (no sweeps). Change since 2026-12-10: Lifebrained 0, Poly Runner -1, BSH Companion -1, Tavern -3. Since then all four repos' docs were rewritten for the move off GitHub Pages onto the home server (Caddy, Cloudflare Tunnel, release hook, nightly run); no code changed on `main`. Yesterday's recommendation 1 (BSH HANDOFF Next step 1) was not applied. Rule counts: Lifebrained 26, Poly 27, BSH 26, Tavern 24. This run found no `nightly-sweeps.timer` among the user timers on the server (only `git-sync.timer`), and no other sweep's log in `/srv/sweeps/logs`, so tonight's run was started by hand.

### Failing and warning checks
**Tavern (5/8)**
- HISTORY.md, warn: three commits on `main` today have no HISTORY.md line: 22e4611 (16:47), e599fbd (17:51) and 2af8bd8 (17:55), all small HANDOFF.md edits. The 18:00 line also sits after the 18:05 line (out of time order; harmless).
- ARCHITECTURE.md, warn: it lists `tools/server/` (and "its README"), which is only on `next` (5 tools commits not yet on `main`); its `docs/` line says `server-setup.md` covers "nightly sweeps", but the guide ends at step 14 plus "Mirror until B5".
- Sweep docs, warn: SWEEPS.md, "The nightly run", points to `docs/server-setup.md` step 15, which doesn't exist yet (B3 part 6 is still Next step 1 in HANDOFF.md), and describes `nightly-sweeps.timer` at 0:00 as running, which isn't installed yet. Table and prompt match SWEEP-DOCS.md and `/srv/sweeps/nightly`.
- Also seen (not scored): `next` was missing `main`'s 18:11 docs commit (8de1cf7); tonight's merge of `main` into `next` brings it in. HANDOFF.md In progress says "move back: `docs/server-setup.md` step 13", but the move-back steps are in "Mirror until B5". The guide's step 12 still says Poly Runner's downloads "aren't there yet: B3 part 5" (done).

**Poly Runner (7/8)**
- Sweep docs, warn: SWEEPS.md, "The nightly run", points to Tavern-Manager's `docs/server-setup.md` step 15 (not written yet) and a timer that isn't installed yet. Table, caps, six sweep files and prompt agree with each other and with `/srv/sweeps/nightly`.
- Also seen (not scored): CLAUDE.md, Project calls `poly-runner.html` 3.4 MB; it is 6.2 MB (5.9 MB already on 12-04). CLAUDE.md Shipping ("The release workflow does the rest", "The release workflow publishes under the label"), ARCHITECTURE.md (Files, `poly-runner.html`: "the release workflow"; Branches and versions: "The workflow replaces the files") and GLOSSARY.md ("publish": "the release workflow does the rest") still name GitHub's workflow; the other three repos now name the server's release hook (GitHub's runs side by side until B5, so not wrong yet).

**BSH Companion (6/8)**
- HANDOFF.md, warn: Next step 1 says merging `Nightly-backlog` brings "dead characters' turns skipped; percentage changes multiply" and "the remaining Bugs entry (rule text vs 0.3.1) is the obvious first". BACKLOG.md now has no Bugs entries: the branch also holds the Shift card and Respite text (12-10), the bow/crossbow range text and SP back to full at encounter end (12-11; f57ff3a, 9c610d9; BACKLOG lines 28-31). In progress still says "BACKLOG.md holds the app-vs-rules mismatch (Bugs)". The SP change needs `campaigns.sql` re-run when published.
- Sweep docs, warn: SWEEPS.md, "The nightly run", points to Tavern-Manager's `docs/server-setup.md` step 15 (not written yet) and a timer that isn't installed yet. Table and prompt match SWEEP-BACKLOG.md and `/srv/sweeps/nightly`.

All passed: Lifebrained 7/7. HANDOFF "Last updated" within minutes of the newest `next` commit everywhere (Lifebrained, Poly, BSH 18:10; Tavern 18:05 vs 18:00). HANDOFF.md and BACKLOG.md match on `main` and `next` in Lifebrained, Poly and BSH (Tavern's BACKLOG.md differs only because of the unmerged 8de1cf7). Every non-merge commit in the last 7 days has its HISTORY.md line, apart from Tavern's three above and Ricky's own "Update BACKLOG.md" edits (Lifebrained 3, Poly 2, Tavern 2), and no HISTORY.md lost a line. Versions agree (Lifebrained 7 / `lifebrained-v7`, BSH 7 / `bloodsoup-v64`, Poly v218, Tavern 6). BSH's six "Built on Nightly-backlog" entries match its unmerged `Nightly-backlog` commits. Every BACKLOG entry is in the right form (Tavern's Task phases excepted, as before), no duplicates. Hosting address and branches agree in HANDOFF, ARCHITECTURE and README in all four; no doc outside the history, scorecard and the B5 plan still says GitHub Pages or Netlify serves a site.

### Comparison of the shared rules
Session economy, Docs, Testing and Rules maintenance: unchanged since 2026-12-10 (intended differences as listed then: BSH and Poly's "Unattended" sentence, sweep BACKLOG form, ARCHITECTURE contents lists, HISTORY start dates; Testing differs per project).
- Shipping, publishing: today's move rewrote it. Tavern: "A push of `main` to the server (`origin`) publishes it. The server's release hook makes the `vN` release". Lifebrained and BSH: the publishing note moved to Project ("a push of `main` to the server (`origin`) publishes the live site"), Shipping names the release hook and its `/srv/releases/<repo>/` folder. Intended (same meaning, placed by each file's layout). Poly: "The release workflow does the rest" and "The release workflow publishes under the label" while its bump rule now says "the release hook's paths". Drift (left from before the move).
- Shipping, bumps, shared branches, docs-only and end-of-session pushes: as on 2026-12-10 (Poly's one combined bullet is harmless drift).

### Best example of each doc
- CLAUDE.md: Tavern. 24 rules, everything it names exists on `main`, and today's hosting change reads the same in Project and Shipping.
- HANDOFF.md: Lifebrained. Hosting, release and rollback steps current, nothing stale in Next steps.
- BACKLOG.md: Lifebrained. Six entries, all coded, none done.
- HISTORY.md: BSH Companion. Every commit this week has its line, sweeps' and Ricky's answers included.
- ARCHITECTURE.md: Lifebrained. Its Deploy section names repo, web folder, tunnel, address and release folder in one paragraph, all true on the box.
- README.md: BSH Companion. A section per version, and today's Deploy section keeps the install steps per device.
- Sweep docs: Poly Runner. Six sweeps; table, caps and prompt agree with the nightly script.

### Recommendations
1. [fact] BSH Companion, HANDOFF.md Next step 1: -> "Ricky: merge `Nightly-backlog` (dead characters' turns skipped; percentage changes multiply; Shift card, Respite and bow/crossbow texts match 0.3.1; SP back to full when an encounter ends, so `campaigns.sql` must be re-run when published), then pick BACKLOG items (no Bugs entries are left)." In progress: drop "the app-vs-rules mismatch (Bugs) and"; keep "BACKLOG.md holds the mechanics-automation ideas list". Update "Last updated".
2. [fact] Tavern, SWEEPS.md (and the same sentence in Poly Runner's and BSH Companion's SWEEPS.md), "The nightly run": until B3 part 6 is done, add "(set up in B3 part 6; until then the run is started by hand)" after "at 0:00 America/Chicago", or write `docs/server-setup.md` step 15 with the timer when part 6 lands, whichever comes first.
3. [fact] Tavern, ARCHITECTURE.md Files: `tools/server/` line -> "`tools/server/` (on `next` until the next publish): copies of the server's scripts and unit files (its README says where each lives)."; `docs/` line: "releases, nightly sweeps" -> "releases (nightly sweeps: step 15, B3 part 6)".
4. [fact] Tavern, HANDOFF.md In progress, Part 4: "(move back: `docs/server-setup.md` step 13)" -> "(move back: `docs/server-setup.md`, Mirror until B5)". Update "Last updated".
5. [fact] Tavern, HISTORY.md: append one correcting line for the three unlogged HANDOFF edits, e.g. `- 2026-12-11 HH:MM | main (docs) | HISTORY: lines missing for 22e4611, e599fbd, 2af8bd8 (HANDOFF trimmed under 40 lines, part count)`.
6. [fact] Tavern, `docs/server-setup.md` step 12: drop "Poly Runner's downloads (release zips, `latest.json`) aren't there yet: B3 part 5." (step 13 now says where they live).
7. [fact] Poly Runner, ARCHITECTURE.md: Files, `poly-runner.html`: "the release workflow" -> "the release hook"; Branches and versions: "The workflow replaces the files of a release with the same label" -> "The release hook rebuilds the files of a release with the same label (the tag stays where it was)". GLOSSARY.md "publish": "the release workflow does the rest" -> "the server's release hook does the rest".
8. [decision] Poly Runner, CLAUDE.md: Project "(3.4 MB, generated, committed)" -> "(about 6 MB, generated, committed)"; Shipping "The release workflow does the rest" -> "The server's release hook does the rest" and "The release workflow publishes under the label" -> "The release hook publishes under the label".
