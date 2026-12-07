# Docs scorecard (all four projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky's answers go in through that night's session. It scores each project's docs against that project's CLAUDE.md doc rules and its code.

## Scores
One row per night, appended (never edit earlier rows). A score is checks passed / checks scored; "-" means not reached.

| Night | Lifebrained | Poly Runner | BSH Companion | Tavern | Worst problem tonight |
|---|---|---|---|---|---|
| 2026-12-06 | 3/7 | 2/8 | 4/8 | 4/8 | Poly Runner CLAUDE.md has 33 rules against its ~25 limit |

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-06 (first night, so no change to compare).** Checks scored: 8 per project, 7 for Lifebrained (no sweeps, so no sweep-docs check).

### Failing and warning checks
**Lifebrained (3/7)**
- HANDOFF.md, fail: Next step 1 ("Ricky: delete the `edit-entries` branch") and the Done note are already done; GitHub has no `edit-entries` branch any more.
- HISTORY.md, warn: 5 of Ricky's GitHub-web "Update BACKLOG.md" commits (2026-11-29 to 12-02) have no line; every Claude commit has one.
- ARCHITECTURE.md, warn: says `app.js` is ~2,100 lines; it is 2,385.
- README.md, warn: no current version, and the feature list leaves out Pattern View (Patterns tab) and the week-start setting (v5).

**Poly Runner (2/8)**
- CLAUDE.md, fail: 33 rules against "under ~25" (all named files and commands exist).
- BACKLOG.md, fail: 3 Planned entries have no `(who, date)` (faceplant collision, level start animations, level progression); 3 dates written `2026-12-5`; the 2026-12-04 "Flaky ... view3d_picking" entry is overtaken by "No test: View 3D picking" (test deleted); "(2026-12-04-perf) core/sidestep.py is flaky" repeats "(2026-12-04-tests) No test: Sidestep".
- HISTORY.md, warn: lines for phase 7a/7b say 15:40/16:05, commits were 15:13/15:17 (and 2026-12-03 HANDOFF: 20:05 vs 19:20); the v216 publish line (16:18) sits after 17:45 lines; one Nightly-bugs line appears 3 times (union merges); 3 Ricky web BACKLOG edits have no line.
- ARCHITECTURE.md, warn: Docs list leaves out `PHYSICS.md` and `PHYSICS-PHASE7-PLAN.md`, and calls `PHYSICS-PHASE6-PLAN.md` a plan "to start once phases 4 and 5 are done" (phase 6 shipped in v216).
- README.md, warn: no current version (v217) and no features, only run/test/update pointers.
- Sweep docs, warn: table, times and prompt match the five SWEEP-*.md files; but test names `characters/hover_pose`, `characters/shipped_defaults` and several sandbox tests use terms GLOSSARY.md doesn't list (the tests sweep flagged it too).

**BSH Companion (4/8)**
- CLAUDE.md, warn: 29 rules against "under ~25" (all named files exist).
- HANDOFF.md, warn: "In progress" says both "Nightly backlog sweep ... Ricky creates the scheduled task himself" and "Nothing."; the sweep has already run two nights (2026-12-05, 12-06).
- HISTORY.md, warn: 1 Ricky web "Update BACKLOG.md" commit (2026-12-01) has no line; all Claude commits do.

**Tavern (4/8)**
- BACKLOG.md, warn: one date written `2026-12-5` (ballot-candidates idea).
- HISTORY.md, warn: 2 Ricky web "Update BACKLOG.md" commits (2026-11-29, 12-05) have no line.
- ARCHITECTURE.md, warn: says `app.js` is ~80 lines; it is 57.
- README.md, warn: no current version (v5).
- (Passed, but now stale: HANDOFF "In progress" still waits for Ricky to create this sweep's task; it ran tonight.)

All passed: cross-doc checks (version, address, branches agree in every repo); no HISTORY.md deletions in any repo; HANDOFF and BACKLOG on `next` match `main` everywhere.

### Comparison of the shared rules
- Session economy, "Ambiguous requirements": BSH and Poly add "Unattended: write the question in the report..." Intended (they have code sweeps).
- Docs, ARCHITECTURE line: BSH and Poly name what it holds; Lifebrained and Tavern say "stable project facts". Intended.
- Docs, BACKLOG: BSH and Poly add the sweep tag `(YYYY-MM-DD-<tag>)`. Intended. Tavern's docs sweep logs no BACKLOG entries, so fine.
- Docs, HISTORY: Tavern starts 2026-11-21 (repo began later). Intended. BSH and Poly say "The nightly sweeps add their own line every night"; Tavern doesn't, though its docs sweep now does. Drift.
- Testing: different per project. Intended.
- Shipping, shared branches: BSH and Poly add `Nightly-*` and an unattended conflict rule. Intended.
- Shipping, publishing: Lifebrained, BSH, Tavern "merge `main` into `next`, bump, push `next` to `main`"; Poly "merge `next` into `main`" (`--no-ff`). Same intent, different wording. Drift.
- Shipping, zips: Poly "Never send a zip or publish an artifact unless asked"; the others "Never give Ricky zips or artifacts unless he asks". Drift.
- Shipping, end of session docs push: its own bullet in three repos, folded into the docs-only bullet in Poly. Drift (harmless).
- Shipping, attribution: only Poly has "Commit messages end with the attribution lines". Drift.
- Shipping, bumps: `APP_VERSION` + `CACHE` (Lifebrained, BSH), `APP_VERSION` only (Tavern, no service worker), the version label (Poly). Intended.
- Rules maintenance: the same in all four.

### Best example of each doc
- CLAUDE.md: Tavern. 23 rules, everything it names exists.
- HANDOFF.md: Poly Runner. Short, current, decisions say who made them, gotchas are concrete.
- BACKLOG.md: BSH Companion. Every entry tagged, and a clear "Built on Nightly-backlog" section.
- HISTORY.md: Lifebrained. Every Claude commit has a line at the right time, in order.
- ARCHITECTURE.md: BSH Companion. "Rules as implemented" and "Features as implemented" match the code; every path exists.
- README.md: BSH Companion. Current version and a section per version's features.
- Sweep docs: BSH Companion. One sweep; table, time and prompt agree.

### Recommendations
1. [decision] Poly Runner, CLAUDE.md: trim 33 rules to about 25. For example, move the three Testing bullets on folders, names and the check contract into ARCHITECTURE.md "Run and test" with a one-line pointer, merge the two Nightly-sweep bullets under Project, and merge the docs-only and end-of-session bullets under Shipping.
2. [decision] BSH Companion, CLAUDE.md: trim 29 rules to about 25. For example, move "Nightly sweeps: one decimal bump..." to ARCHITECTURE.md Deploy (already detailed there), and merge the two Nightly-sweep bullets under Project.
3. [fact] Lifebrained, HANDOFF.md: remove Next step 1 and the "`edit-entries` still needs deleting" note in Done; the branch is gone.
4. [fact] BSH Companion, HANDOFF.md: in "In progress", drop "Nothing." and "Ricky creates the scheduled task himself"; the backlog sweep runs nightly (move it to Done).
5. [fact] Tavern, HANDOFF.md: move the docs benchmark from "In progress" to Done (first night 2026-12-06); Next step 1 now only needs the push-access part.
6. [fact] Poly Runner, BACKLOG.md: add `(who, date)` to the three untagged Planned entries (faceplant collision, level start animations, level progression); Ricky to say who and roughly when.
7. [fact] Poly Runner, BACKLOG.md: delete "(2026-12-04-perf) core/sidestep.py is flaky" (covered by "No test: Sidestep"), and cut the `view3d_picking` half of the 2026-12-04 "Flaky on v214" entry (covered by "No test: View 3D picking").
8. [fact] Poly Runner (3 entries) and Tavern (1 entry), BACKLOG.md: write `2026-12-5` as `2026-12-05`.
9. [decision] All four repos, HISTORY.md: Ricky's GitHub-web "Update BACKLOG.md" edits get no line (11 this week). Either say in CLAUDE.md that Ricky's own web edits are exempt, or have the next session add one catch-up line per repo.
10. [fact] Poly Runner, HISTORY.md: append one correction line: phase 7a/7b were committed 15:13/15:17 (not 15:40/16:05), and the 2026-12-05 01:25 Nightly-bugs line appears three times by mistake.
11. [fact] Poly Runner, ARCHITECTURE.md Docs: add `PHYSICS.md` and `PHYSICS-PHASE7-PLAN.md`; call `PHYSICS-PHASE6-PLAN.md` done (shipped in v216).
12. [fact] Tavern, ARCHITECTURE.md: `app.js` "~80 lines" to "~60 lines". Lifebrained, ARCHITECTURE.md: "~2,100 lines" to "~2,400 lines".
13. [fact] Lifebrained, README.md: add Pattern View (Patterns tab) and the week-start setting to the opening feature list.
14. [decision] Lifebrained, Poly Runner, Tavern, README.md: state the current version in one line (as BSH does), or drop "current version" from this benchmark's README check.
15. [decision] Poly Runner, GLOSSARY.md: add "Hover Pose" and "Shipped Defaults" (names of `tests/characters/` tests), or rename those tests to listed terms.
16. [decision] Tavern, CLAUDE.md Docs: add "The nightly docs sweep adds its own line every night" to the HISTORY rule, as in BSH and Poly.
17. [decision] Shared rules: pick one wording in all four CLAUDE.md files for the zips/artifacts rule and the commit-attribution rule (Poly only).

Applied (2026-12-06): 3, 4, 5, 6 (with 8: every BACKLOG entry now uses the `(XYYMMDD)` code, CLAUDE.md and sweep docs in all four repos updated), 7, 9, 10, 11 (and the phase 7 plan marked done), 12, 14 (README version check dropped from SWEEP-DOCS.md), 15, 16, 17 (Poly: zips wording made the same, its attribution bullet dropped). Drafted only, awaiting Ricky: 1, 2. Not applied: 13 (Ricky asked why).

Applied (2026-12-06): 1, 2 (Poly Runner CLAUDE.md 32 -> 26 rules, testing details moved to ARCHITECTURE.md; BSH Companion CLAUDE.md 29 -> 25 rules).
