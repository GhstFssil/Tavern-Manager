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

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-10 (06:00).** Checks scored: 8 per project, 7 for Lifebrained (no sweeps). Change since the 2026-12-09 second run: Lifebrained 0, Poly Runner 0, BSH Companion 0, Tavern +1. Both of yesterday's recommendations are in place (Tavern BACKLOG "Where things stand", BSH HANDOFF Next step 1). Since then: Tavern dropped the mini PC benchmark (server guide, BACKLOG B1/B2, HANDOFF all agree; the results table in section 9 lists only what is still asked); BSH's and Poly's backlog sweeps parked new fixes under "Built on Nightly-backlog", and Poly's other five sweeps added notes. No CLAUDE.md, README, ARCHITECTURE or sweep file changed, and no code changed on `main` or `next`, so those checks stand as yesterday. Rule counts: Lifebrained 26, Poly 27, BSH 26, Tavern 24.

### Failing and warning checks
**BSH Companion (7/8)**
- HANDOFF.md, warn: Next step 1 says merging `Nightly-backlog` brings "dead characters' turns skipped; percentage changes multiply" and that "the remaining Bugs entry (rule text vs 0.3.1) is the obvious first". Tonight's backlog sweep built the Shift card and Respite text fixes there too (84fc4a8, 6236254; BACKLOG lines 28-29), so the Bugs entry left on `main` is only the bow/crossbow range text in spawndata.js.

All passed: Lifebrained 7/7, Poly Runner 8/8 and Tavern 8/8. HANDOFF "Last updated" within a day of the newest `next` commit everywhere (BSH 12-09 11:45 vs 12-10 00:16; Poly 12-09 11:38 vs 12-10 05:32). HANDOFF.md and BACKLOG.md match on `main` and `next` in all four. Every non-merge commit since yesterday's run has its HISTORY.md line (BSH 1, Poly 10, Tavern 3), and no HISTORY.md lost a line (small note: Poly's perf line on `main`, 12-10 02:17, names `Nightly-perf` as its branch). Versions agree (Lifebrained 7 / `lifebrained-v7`, BSH 7 / `bloodsoup-v64`, Poly v218, Tavern 6). BSH's four and Poly's seventeen "Built on Nightly-backlog" entries match the unmerged `Nightly-backlog` commits. Every BACKLOG entry is in the right form, with no duplicates found.

### Comparison of the shared rules
Unchanged since 2026-12-09 (no CLAUDE.md changed):
- Session economy: the same in all four, except BSH and Poly add "Unattended: write the question in the report..." to "Ambiguous requirements". Intended (code sweeps).
- Docs: the HANDOFF bullets are the same; the ARCHITECTURE line names its contents in BSH and Poly; Poly adds GLOSSARY.md; BSH and Poly add the sweep BACKLOG form; HISTORY start dates and sweep-line wording differ. Intended.
- Testing: different per project. Intended.
- Shipping, shared branches: BSH and Poly add `Nightly-*` and the unattended conflict rule. Intended.
- Shipping, publishing: same shape in all four, with project extras (BSH README/SQL note, Tavern hosting note, Poly `--no-ff` and "his request is the go-ahead"). Intended.
- Shipping, bumps: `APP_VERSION` + `CACHE` (Lifebrained, BSH), `APP_VERSION` only (Tavern), the version label (Poly); BSH and Poly Nightly merges bump a decimal and clear "Built on Nightly-backlog". Intended.
- Shipping, docs-only and end-of-session pushes: two bullets in Lifebrained, BSH and Tavern, one combined bullet in Poly. Drift (harmless; splitting would put Poly at 28).
- Rules maintenance: the same in all four.

### Best example of each doc
- CLAUDE.md: Tavern. 24 rules, and everything it names exists.
- HANDOFF.md: Tavern. Updated the same day the plan changed (benchmark dropped), with the decision recorded and Next steps matching the guide.
- BACKLOG.md: Lifebrained. Three entries, all coded, none done, nothing stale.
- HISTORY.md: Poly Runner. Ten commits since yesterday from six sweeps and Ricky's answers, each with its line.
- ARCHITECTURE.md: Poly Runner. Every manifest part and nightly branch named, test layout and branch rules in one place.
- README.md: BSH Companion. A section per version, covering v7 and the 0.3.1 rules.
- Sweep docs: Poly Runner. Six sweeps; table, caps, times and prompt agree.

### Recommendations
1. [fact] BSH Companion, HANDOFF.md Next step 1: "Ricky: merge `Nightly-backlog` (dead characters' turns skipped; percentage changes multiply), then pick BACKLOG items; the remaining Bugs entry (rule text vs 0.3.1) is the obvious first." -> "Ricky: merge `Nightly-backlog` (dead characters' turns skipped; percentage changes multiply; Shift card and Respite text match 0.3.1), then pick BACKLOG items; the remaining Bugs entry (bow/crossbow range text in spawndata.js) is the obvious first." Update "Last updated".
