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

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-09 (second run, started by hand at 11:40).** Checks scored: 8 per project, 7 for Lifebrained (no sweeps). Change since this morning's row: Lifebrained +2, Poly Runner +5, BSH Companion +2, Tavern +1. All 14 of this morning's recommendations are in place on `main` and `next` (checked one by one). Since then: Poly's tests and backlog sweeps now write missing tests (SWEEPS.md table, SWEEP-TESTS.md and SWEEP-BACKLOG.md agree), and BSH recorded Ricky's Bleed/Wound Token answer. Every CLAUDE.md is inside 25 +/- 3 (Lifebrained 26, Poly 27, BSH 26, Tavern 24), and every path and script each one names exists.

### Failing and warning checks
**BSH Companion (7/8)**
- HANDOFF.md, warn: Next steps 1 says "the Bugs entry (app math vs 0.3.1) is the obvious first", but the math part is already built on `Nightly-backlog` (7280d28, a1aae93, parked in BACKLOG under "Built on Nightly-backlog"); the Bugs entry left on `main` is only the out-of-date rule text (Shift, Respite "Trained", bow/crossbow range). What waits on Ricky first is merging `Nightly-backlog`.

**Tavern (7/8)**
- BACKLOG.md, warn: Task "Where things stand" (line 12) still says Lifebrained and BSH each have their own Supabase project and "Landing v5, static". Part A is done (one Tavern project, landing v6 with the sign-in; Reports A6, HANDOFF Done).

All passed: Lifebrained 7/7 and Poly Runner 8/8. HANDOFF "Last updated" within a day of the newest `next` commit everywhere (BSH 09:43 vs 11:18). HANDOFF.md and BACKLOG.md match on `main` and `next` in all four. Every non-merge commit of the last 7 days has its HISTORY.md line (including Poly 11:38 and BSH 11:18), and no HISTORY.md lost a line. Versions agree (Lifebrained 7 / `lifebrained-v7`, BSH 7 / `bloodsoup-v64`, Poly v218, Tavern 6). BSH's two "Built on Nightly-backlog" entries match the unmerged `Nightly-backlog` commits. Poly's ARCHITECTURE now names every manifest part and all six `Nightly-*` branches.

### Comparison of the shared rules
- Session economy: the same in all four, except BSH and Poly add "Unattended: write the question in the report..." to "Ambiguous requirements". Intended (code sweeps).
- Docs: the HANDOFF bullets are the same; the ARCHITECTURE line names its contents in BSH and Poly; Poly adds GLOSSARY.md; BSH and Poly add the sweep BACKLOG form; HISTORY start dates and sweep-line wording differ. Intended.
- Testing: different per project. Intended.
- Shipping, shared branches: BSH and Poly add `Nightly-*` and the unattended conflict rule. Intended.
- Shipping, publishing: same shape in all four, with project extras (BSH README/SQL note, Tavern Pages note, Poly `--no-ff` and "his request is the go-ahead"). Intended.
- Shipping, bumps: `APP_VERSION` + `CACHE` (Lifebrained, BSH), `APP_VERSION` only (Tavern), the version label (Poly). New today in BSH and Poly: Nightly merges also delete the "Built on Nightly-backlog" entries. Intended (only they have that sweep).
- Shipping, docs-only and end-of-session pushes: two bullets in Lifebrained, BSH and Tavern, one combined bullet in Poly. Drift (harmless; splitting would put Poly at 28).
- Rules maintenance: the same in all four.

### Best example of each doc
- CLAUDE.md: Tavern. 24 rules, and everything it names exists.
- HANDOFF.md: Poly Runner. Updated with today's sweep change, In progress and Next steps both open questions for Ricky, nothing stale.
- BACKLOG.md: Lifebrained. Three entries, all coded, none done, nothing stale.
- HISTORY.md: Tavern. Every commit of the week has a line, with catch-ups for web edits.
- ARCHITECTURE.md: Poly Runner. Every manifest part and nightly branch named, test layout and branch rules in one place.
- README.md: BSH Companion. A section per version, covering v7 and the 0.3.1 rules.
- Sweep docs: Poly Runner. Six sweeps; table, caps, times and prompt agree after today's change.

### Recommendations
1. [fact] Tavern, BACKLOG.md, Task "Where things stand": replace with "Part A done 2026-12-08: one Tavern account on BSH's Supabase project across the four apps; landing v6 with the Tavern sign-in. Part B: B1 guide written, B2 (Ricky's install) next. GitHub still hosts the repos, Pages, releases and every Claude session and sweep."
2. [fact] BSH Companion, HANDOFF.md Next steps 1: "Ricky picks which BACKLOG items to build; the Bugs entry (app math vs 0.3.1) is the obvious first." -> "Ricky: merge `Nightly-backlog` (dead characters' turns skipped; percentage changes multiply), then pick BACKLOG items; the remaining Bugs entry (rule text vs 0.3.1) is the obvious first." Update "Last updated".

Applied (2026-12-09): 1, 2.
