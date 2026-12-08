# Docs scorecard (all four projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky's answers go in through that night's session. It scores each project's docs against that project's CLAUDE.md doc rules and its code.

## Scores
One row per night, appended (never edit earlier rows). A score is checks passed / checks scored; "-" means not reached.

| Night | Lifebrained | Poly Runner | BSH Companion | Tavern | Worst problem tonight |
|---|---|---|---|---|---|
| 2026-12-06 | 3/7 | 2/8 | 4/8 | 4/8 | Poly Runner CLAUDE.md has 33 rules against its ~25 limit |
| 2026-12-07 | 3/7 | 3/8 | 7/8 | 7/8 | Poly Runner HANDOFF.md last updated 2026-12-05, misses the 12-06 docs work |
| 2026-12-08 | 6/7 | 7/8 | 7/8 | 7/8 | BSH Companion HANDOFF.md last updated 2026-12-06 18:55, misses the 12-07 CLAUDE.md changes |

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-08.** Checks scored: 8 per project, 7 for Lifebrained (no sweeps). Change since 2026-12-07: Lifebrained +3, Poly Runner +4, BSH Companion 0, Tavern 0. Every CLAUDE.md is now inside 25 +/- 3 (Lifebrained 26, Poly 27, BSH 26, Tavern 24). Tonight's problems are all small: two HANDOFF.md files not brought up to date after the 2026-12-07 rule changes, one missing HISTORY line, one term missing from GLOSSARY.md. No code or README changed anywhere since last night.

### Failing and warning checks
**Lifebrained (6/7)**
- HANDOFF.md, warn: "Last updated 2026-12-06 (docs benchmark fixes)" has no time, and HANDOFF.md was edited 2026-12-07 09:13 (Next step 2 reworded) without changing it; Done doesn't mention the 2026-12-07 CLAUDE.md changes (HANDOFF rule, task bullet merged, 25 +/- 3 limit). CLAUDE.md asks for the Chicago date and time, docs-only sessions included.

**Poly Runner (7/8)**
- Sweep docs (GLOSSARY terms), warn: tonight's tests entry "(C261208) tests: Missing test: Breath, ..." uses "Breath", a named feature in src/ui/health.js (`BREATH_N`, `drawBreath`, `breathReset`) that GLOSSARY.md doesn't list.

**BSH Companion (7/8)**
- HANDOFF.md, fail: "Last updated 2026-12-06 18:55"; newest commit on `next` 2026-12-08 03:02 (backlog sweep). Sweeps don't write HANDOFF.md, but the 2026-12-07 interactive docs sessions (09:13, 09:18, 10:23: task bullet merged, HANDOFF rule, 25 +/- 3 limit) didn't update it either, and Done doesn't mention them.

**Tavern (7/8)**
- HISTORY.md, warn: Ricky's GitHub-web "Update BACKLOG.md" of 2026-12-07 11:37 (removed "(R261121) Solve the add repo and push permissions issue...") has no line; the 11:47 line covers the next commit only.

All passed: every file, path and command named in each CLAUDE.md and ARCHITECTURE.md exists (generic `tests/`/`tools/` mentions and Poly's `files/`/`latest.json`, made by `pages.yml`, aside); versions agree (Lifebrained 6 / `lifebrained-v6`, BSH 6 / `bloodsoup-v62`, Poly v217, Tavern 5); hosting addresses and branches agree in HANDOFF, ARCHITECTURE and README; every BACKLOG entry uses `(XYYMMDD)`, no duplicates; every other commit of the last 7 days has its HISTORY line and no HISTORY.md lost a line; sweep tables, times and prompts match their SWEEP-*.md files; HANDOFF.md and BACKLOG.md match on `main` and `next` everywhere; no task lock is set (Tavern's Task: Tavern server is planned, not started). Poly's BACKLOG now has a "Built on Nightly-backlog" section with `- [x]` entries like BSH's; counted as passing.

### Comparison of the shared rules
- Session economy, "Ambiguous requirements": BSH and Poly add "Unattended: write the question in the report...". Intended (code sweeps; Tavern's docs sweep is covered by its SWEEPS.md).
- Docs, ARCHITECTURE line: BSH and Poly name what it holds; Poly adds the GLOSSARY.md rule. Intended.
- Docs, HANDOFF and task-lock bullets: now word for word the same in all four. Same.
- Docs, BACKLOG: BSH and Poly add the sweep form `(CYYMMDD) <tag>: text`. Intended.
- Docs, HISTORY: start dates (Tavern 2026-11-21), Poly's audit-notes/CHANGELOG pointers, sweep line wording. Intended.
- Testing: different per project. Intended.
- Shipping, shared branches: BSH and Poly add `Nightly-*` and the unattended conflict rule. Intended.
- Shipping, publishing: the same shape in all four since last night; BSH adds README and the SQL re-run note, Tavern "Pages publishes from `main` by itself", Poly "his request is the go-ahead" and `--no-ff`. Intended.
- Shipping, docs-only and end-of-session pushes: two bullets in Lifebrained, BSH and Tavern, one combined bullet in Poly. Drift (harmless; splitting would put Poly at 28 rules).
- Shipping, bumps: `APP_VERSION` + `CACHE` (Lifebrained, BSH), `APP_VERSION` only (Tavern), the version label with release.yml's paths (Poly). Intended.
- Rules maintenance: the same in all four.

### Best example of each doc
- CLAUDE.md: Tavern. 24 rules, everything it names exists.
- HANDOFF.md: Tavern. Updated to the minute of its newest commit; one clear next step that names who acts.
- BACKLOG.md: BSH Companion. Every entry coded, built items and Ricky's questions in their own sections.
- HISTORY.md: BSH Companion. Every commit of the week has a line, in order, sweeps included.
- ARCHITECTURE.md: BSH Companion. "Rules as implemented" and "Features as implemented" match the code; every path exists.
- README.md: BSH Companion. A section per version's features.
- Sweep docs: BSH Companion. One sweep; table, time and prompt agree.

### Recommendations
1. [fact] BSH Companion, HANDOFF.md: set "Last updated" to the Chicago date and time of the edit, and add to Done the 2026-12-07 docs changes (task bullets merged into one, HANDOFF no longer counts BACKLOG entries, "Last updated" rule, 25 +/- 3 limit).
2. [fact] Lifebrained, HANDOFF.md: "Last updated 2026-12-06 (docs benchmark fixes)" -> the Chicago date and time of the edit, and add the same 2026-12-07 docs changes to Done.
3. [fact] Tavern, HISTORY.md: one catch-up line for Ricky's GitHub-web BACKLOG.md edit of 2026-12-07 11:37 (removed the add-repo and push-permissions entry).
4. [decision] Poly Runner, GLOSSARY.md: add "Breath": under water, five bubbles below the hearts, one pops every 10 s, the last sends her back; refills out of the water (`BREATH_N`, `drawBreath`, `breathReset`, src/ui/health.js).
5. [decision] Tavern, SWEEP-DOCS.md, BACKLOG check: "BSH-Companion's "Built on Nightly-backlog" entries use `- [x]`" -> "BSH-Companion's and Poly-Runner's ...", since Poly now has the same section.

Applied (2026-12-08): 1, 2, 3, 4, 5.
