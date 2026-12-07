# Docs scorecard (all four projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky's answers go in through that night's session. It scores each project's docs against that project's CLAUDE.md doc rules and its code.

## Scores
One row per night, appended (never edit earlier rows). A score is checks passed / checks scored; "-" means not reached.

| Night | Lifebrained | Poly Runner | BSH Companion | Tavern | Worst problem tonight |
|---|---|---|---|---|---|
| 2026-12-06 | 3/7 | 2/8 | 4/8 | 4/8 | Poly Runner CLAUDE.md has 33 rules against its ~25 limit |
| 2026-12-07 | 3/7 | 3/8 | 7/8 | 7/8 | Poly Runner HANDOFF.md last updated 2026-12-05, misses the 12-06 docs work |

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-07.** Checks scored: 8 per project, 7 for Lifebrained (no sweeps). Change since 2026-12-06: Lifebrained 0, Poly Runner +1, BSH Companion +3, Tavern +3. Most of last night's fixes held; the new PROJECT-TASKS.md bullets (two per CLAUDE.md) pushed three repos back over the ~25-rule limit.

### Failing and warning checks
**Lifebrained (3/7)**
- CLAUDE.md, warn: 27 rules against "under ~25" (all named files exist).
- HANDOFF.md, warn: Next step 2 says "Backlog has 1 open item"; there are 3 (Ricky added two on 2026-12-06 21:32).
- HISTORY.md, warn: Ricky's GitHub-web "Update BACKLOG.md" of 2026-12-06 21:32 has no line (it came after the catch-up line); every other commit has one.
- README.md, warn: the opening feature list still leaves out Pattern View (Patterns tab) and the week-start setting (v5).
- (Not scored: BACKLOG.md on `next` lacks Ricky's two new entries; `next` is simply behind `main` until the next session merges.)

**Poly Runner (3/8)**
- HANDOFF.md, fail: "Last updated 2026-12-05 21:15", newest commit on `next` 2026-12-07 05:32; the 2026-12-06 docs work (benchmark answers, CLAUDE.md 32 -> 26 rules, PROJECT-TASKS.md and the task lock) isn't in it.
- CLAUDE.md, warn: 28 rules against "under ~25" (26 after last night's trim, plus the two PROJECT-TASKS bullets); all named files and commands exist.
- BACKLOG.md, warn: "(C261205) tests: Some sandbox test names use feature words that GLOSSARY.md doesn't list..." and "(C261206) tests: Two characters test names aren't GLOSSARY.md terms..." ask a question Ricky answered on 2026-12-06 (test names need not be GLOSSARY terms; CLAUDE.md now says "encouraged, not required").
- HISTORY.md, warn: Ricky's web "Update BACKLOG.md" of 2026-12-01 11:46 has no line (the catch-up line lists 12-01 20:45 and 21:04 and 12-05 19:22, not this one). Sweep lines out of time order (union merges) and the repeated 12-05 01:25 line are already corrected by last night's line.
- README.md, warn: no features, only run/test/update pointers.

**BSH Companion (7/8)**
- CLAUDE.md, warn: 27 rules against "under ~25" (25 after last night's trim, plus the two PROJECT-TASKS bullets); all named files exist.

**Tavern (7/8)**
- HANDOFF.md, warn: "Last updated 2026-12-07", but it was written 2026-12-06 19:59 Chicago time (the UTC date was used).
- Note: this sweep runs at 5:37; tonight Poly Runner's tests sweep pushed at 05:32, only five minutes earlier. A slow night would make this sweep score Poly Runner before its last sweep lands.

All passed: every path in each ARCHITECTURE.md exists (Poly's `latest.json` is made by `pages.yml`); versions agree (Lifebrained 6 / `lifebrained-v6`, BSH 6 / `bloodsoup-v62`, Poly v217, Tavern 5); hosting addresses and branches agree in HANDOFF, ARCHITECTURE and README; sweep tables, times and prompts match their SWEEP-*.md files (Poly, BSH, Tavern); BACKLOG entries all use `(XYYMMDD)` with no duplicates; no deletions in any HISTORY.md; HANDOFF.md matches on `main` and `next` everywhere.

### Comparison of the shared rules
- Session economy, "Ambiguous requirements": BSH and Poly add "Unattended: write the question in the report...". Intended (code sweeps; Tavern's docs sweep is covered by its SWEEPS.md).
- Docs, ARCHITECTURE line: BSH and Poly name what it holds. Intended.
- Docs, BACKLOG: BSH and Poly add the sweep form `(CYYMMDD) <tag>: text`. Intended.
- Docs, PROJECT-TASKS.md and task lock: the same two bullets in all four. Same.
- Docs, HISTORY: start dates, Poly's audit-notes/CHANGELOG pointers, and the sweep line ("nightly sweeps" in BSH/Poly, "nightly docs sweep" in Tavern, none in Lifebrained). Intended.
- Testing: different per project. Intended.
- Shipping, shared branches: BSH and Poly add `Nightly-*` and the unattended conflict rule. Intended.
- Shipping, publishing: Lifebrained, BSH, Tavern "Publish only when Ricky says so: merge `main` into `next`, bump..., then push `next` to `main`"; Poly "Publish means merging `next` into `main` as the next version, only when Ricky asks (his request is the go-ahead; otherwise ask first)". Same intent, different wording. Drift.
- Shipping, docs-only and end-of-session pushes: two bullets in three repos, one in Poly. Drift (harmless).
- Shipping, zips/artifacts: now the same in all four (fixed since last night).
- Shipping, bumps: `APP_VERSION` + `CACHE` (Lifebrained, BSH), `APP_VERSION` only (Tavern), the version label (Poly). Intended.
- Rules maintenance: the same in all four.

### Best example of each doc
- CLAUDE.md: Tavern. 25 rules, everything it names exists.
- HANDOFF.md: BSH Companion. Current, "Done" includes the sweep and the code change, decisions say who and when.
- BACKLOG.md: BSH Companion. Every entry coded, built items and Ricky's questions in their own sections.
- HISTORY.md: BSH Companion. Every commit of the week has a line, in order, sweeps included.
- ARCHITECTURE.md: BSH Companion. "Rules as implemented" and "Features as implemented" match the code; every path exists.
- README.md: BSH Companion. A section per version's features.
- Sweep docs: BSH Companion. One sweep; table, time and prompt agree.

### Recommendations
1. [fact] Poly Runner, HANDOFF.md: update "Last updated", and add to Done the 2026-12-06 docs work (benchmark answers, CLAUDE.md trimmed to 26 rules, PROJECT-TASKS.md and the task lock).
2. [fact] Lifebrained, HANDOFF.md: Next step 2 "Backlog has 1 open item" -> "3 open items".
3. [fact] Tavern, HANDOFF.md: "Last updated 2026-12-07" -> "2026-12-06" (Chicago date).
4. [fact] Lifebrained and Poly Runner, HISTORY.md: one catch-up line each: Lifebrained for Ricky's web BACKLOG.md edit of 2026-12-06 21:32; Poly Runner for 2026-12-01 11:46.
5. [decision] Poly Runner, BACKLOG.md: delete the two GLOSSARY test-name entries (C261205 sandbox names, C261206 characters names), since test names need not be GLOSSARY terms; or keep them if Ricky wants those terms added anyway.
6. [decision] All four CLAUDE.md files: merge the two PROJECT-TASKS bullets into one: "A task too large for one session follows PROJECT-TASKS.md (plan, review with Ricky, scheduled phase sessions); HANDOFF.md states when it begins and ends, and no other work starts while a started task has no end (task lock)." Brings BSH to 26, Lifebrained 26, Poly 27, Tavern 24; one more merge each in the first three would reach 25.
7. [decision] Lifebrained, README.md: add Pattern View (Patterns tab) and the week-start setting to the opening feature list (it lists every other feature, so these read as missing). Last night's 13, re-asked.
8. [decision] Poly Runner, README.md: add a short feature summary (characters, Path Editor, Rig Editor, Physics Engine, the Downloads page), or drop the features check for Poly.
9. [decision] Poly Runner, CLAUDE.md Shipping: say publishing the same way as the other three ("merge `main` into `next`, bump the label, then push `next` to `main`"), keeping "his request is the go-ahead".
10. [decision] Tavern, SWEEPS.md and the scheduled task: move the docs sweep from 5:37 to about 6:15, so Poly Runner's 4:17 tests sweep (done 05:32 tonight) always lands first.

Applied (2026-12-07): 1, 2 (and a CLAUDE.md rule in all four: HANDOFF.md doesn't count BACKLOG.md entries), 3, 4, 5, 6, 8 (README features check dropped for Poly Runner in SWEEP-DOCS.md), 9 (wording shaped like the others; Poly still merges `next` into `main` with `--no-ff`, as ARCHITECTURE.md says). 10: the task runs at 6:00, not 5:37; SWEEPS.md said 5:37 and is corrected, so the 28-minute gap after Poly Runner's tests sweep was real. Not applied: 7 (Ricky: no).

Applied (2026-12-07): handoff date rule added to the HANDOFF bullet in all four CLAUDE.md files; declined recommendations now listed under "Declined" and never re-raised (SWEEP-DOCS.md); 7 is the first entry.

Applied (2026-12-07): the CLAUDE.md limit is now 25 +/- 3 rules (22 to 28) in all four repos and in this benchmark (Ricky), so tonight's 26 to 28 counts would pass.
