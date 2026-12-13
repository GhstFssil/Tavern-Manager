# Docs scorecard (all five projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky's answers go in through that night's session. It scores each project's docs against that project's CLAUDE.md doc rules and its code.

## Scores
One row per night, appended (never edit earlier rows). A score is checks passed / checks scored; "-" means not reached.

| Night | Lifebrained | Poly Runner | BSH Companion | Tavern | Portent Companion | Worst problem tonight |
|---|---|---|---|---|---|---|
| 2026-12-06 | 3/7 | 2/8 | 4/8 | 4/8 | - | Poly Runner CLAUDE.md has 33 rules against its ~25 limit |
| 2026-12-07 | 3/7 | 3/8 | 7/8 | 7/8 | - | Poly Runner HANDOFF.md last updated 2026-12-05, misses the 12-06 docs work |
| 2026-12-08 | 6/7 | 7/8 | 7/8 | 7/8 | - | BSH Companion HANDOFF.md last updated 2026-12-06 18:55, misses the 12-07 CLAUDE.md changes |
| 2026-12-09 | 5/7 | 3/8 | 5/8 | 6/8 | - | BSH Companion BACKLOG.md still lists 8 items as "not yet published" that shipped in 6.1 |
| 2026-12-09 (2nd run) | 7/7 | 8/8 | 7/8 | 7/8 | - | Tavern BACKLOG.md "Where things stand" still describes the setup before Part A (separate projects, landing v5) |
| 2026-12-10 | 7/7 | 8/8 | 7/8 | 8/8 | - | BSH Companion HANDOFF.md Next step 1 misses the Shift and Respite fixes now built on `Nightly-backlog` |
| 2026-12-11 | 7/7 | 7/8 | 6/8 | 5/8 | - | Three SWEEPS.md files point to server guide step 15 and a nightly timer, neither there yet |
| 2026-12-12 | 8/9 | 8/9 | 7/9 | 6/9 | - | BSH Companion HANDOFF.md Next steps still say merge `Nightly-backlog` and publish 8 / `bloodsoup-v65`; 7.3 / `bloodsoup-v67` shipped this morning |
| 2026-12-12 run 2 | 8/9 | 8/9 | 7/9 | 5/9 | 8/9 | BSH Companion HANDOFF.md Next steps still say merge `Nightly-backlog` and publish 8 / `bloodsoup-v65`; 7.3 and 8 (`bloodsoup-v68`) are both live |
| 2026-12-13 06:00 | 7/9 | 7/9 | 7/9 | 4/9 | 8/9 | Publish-button releases left three HANDOFFs stale: Poly Runner (v218.5), BSH Companion (8.1) and Lifebrained (8.2) still read 2026-12-11 21:52 |

## Sweep efficiency
Each nightly sweep's stats, from `tools/sweep-stats.py trends` over "Stats by nights" (SWEEP-DOCS.md, Sweep efficiency): each cell is the average over all its nights, then the trend (the mean of the last 7 nights less the 7 before; none under 8 nights). Own: the sweep's own score; Stat: the stat score (the script's header has the formula); Gap: own less stat. Rebuilt each night.

| Sweep | Nights | Own | Stat | Gap | Min | Turns | Tokens k | Cost $ | Commits | Lines | Impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bsh-companion backlog | 3 | 73 | 90 | -10 | 16 | 58 | 4769 | 2.14 | 4 | 120 | 2.5 |
| bsh-companion perf-etc | 3 | 83 | 90 | -2 | 9 | 33 | 1785 | 1.12 | 4 | 69 | 2.5 |
| lifebrained backlog | 3 | 87 | 80 | 8 | 3 | 27 | 1536 | 1.14 | 4 | 142 | 2.0 |
| lifebrained perf-etc | 3 | 79 | 80 | 0 | 9 | 29 | 1646 | 1.12 | 3 | 132 | 2.0 |
| poly-runner backlog | 3 | 81 | 96 | -15 | 13 | 56 | 4670 | 2.52 | 5 | 209 | 3.0 |
| poly-runner bugs | 3 | 82 | 70 | 14 | 16 | 38 | 2798 | 1.62 | 3 | 81 | 1.5 |
| poly-runner gameplay-edges | 2 | 71 | 95 | -23 | 14 | 48 | 3636 | 1.92 | 3 | 78 | 3.0 |
| poly-runner path-editor-edges | 2 | 80 | 86 | -14 | 6 | 40 | 3011 | 1.69 | 2 | 83 | 3.0 |
| poly-runner perf | 3 | 70 | 78 | -5 | 21 | 36 | 2473 | 1.43 | 4 | 82 | 2.0 |
| poly-runner tests | 2 | 77 | 77 | -3 | 30 | 54 | 3394 | 1.78 | 4 | 176 | 2.0 |
| tavern-manager backlog | 2 | 82 | 80 | 5 | 4 | 28 | 1379 | 1.10 | 5 | 131 | 2.0 |
| tavern-manager docs | 3 | 78 | 80 | 0 | 6 | 38 | 3144 | 2.10 | 2 | 130 | 2.0 |
| tavern-manager perf-etc | 2 | 82 | 74 | 6 | 4 | 18 | 906 | 0.84 | 4 | 98 | 2.0 |
| All (night totals; scores and impact: means) | 4 | 79 | 83 | -3 | 100 | 315 | 22110 | 12.93 | 31 | 1006 | 2.3 |

### Stats by nights
One row per sweep per night, appended by the docs benchmark (`tools/sweep-stats.py new`, Impact judged by the benchmark); never edited, except that a "?" Impact can be filled in later. Before 2026-12-13 the Impact wasn't judged ("?").

| Night | Sweep | Ended | Own | Min | Turns | Tokens k | Out k | Cost $ | Commits | Files | Lines | Impact |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-11 | tavern-manager docs | ok | - | 4 | 38 | 3378 | 23 | 2.24 | 2 | 8 | 136 | ? |
| 2026-12-12 | bsh-companion backlog | ok | 60 | 34 | 103 | 9878 | 40 | 3.76 | 4 | 13 | 199 | ? |
| 2026-12-12 | bsh-companion perf-etc | ok | 72 | 20 | 44 | 2599 | 20 | 1.46 | 4 | 6 | 96 | ? |
| 2026-12-12 | lifebrained backlog | ok | 85 | 6 | 29 | 1865 | 22 | 1.39 | 4 | 9 | 225 | ? |
| 2026-12-12 | lifebrained perf-etc | ok | 78 | 17 | 32 | 1928 | 18 | 1.31 | 4 | 11 | 207 | ? |
| 2026-12-12 | poly-runner backlog | code 143 | - | 12 | - | - | - | - | 2 | 2 | 40 | ? |
| 2026-12-12 | poly-runner bugs | ok | 78 | 39 | 57 | 4320 | 26 | 2.09 | 5 | 7 | 107 | ? |
| 2026-12-12 | poly-runner gameplay-edges | ok | 70 | 14 | 40 | 2658 | 22 | 1.62 | 4 | 9 | 84 | ? |
| 2026-12-12 | poly-runner path-editor-edges | ok | 88 | 3 | 25 | 1567 | 12 | 1.13 | 2 | 7 | 44 | ? |
| 2026-12-12 | poly-runner perf | ok | 62 | 48 | 43 | 2755 | 21 | 1.53 | 8 | 12 | 171 | ? |
| 2026-12-12 | poly-runner tests | ok | 80 | 45 | 51 | 3032 | 19 | 1.52 | 6 | 14 | 198 | ? |
| 2026-12-12 | tavern-manager backlog | ok | 80 | 5 | 31 | 1635 | 19 | 1.21 | 6 | 7 | 127 | ? |
| 2026-12-12 | tavern-manager docs | ok | 76 | 8 | 36 | 2766 | 32 | 1.99 | 3 | 5 | 133 | ? |
| 2026-12-12 | tavern-manager perf-etc | ok | 85 | 3 | 16 | 696 | 12 | 0.74 | 4 | 7 | 119 | ? |
| 2026-12-12 run 2 | bsh-companion backlog | ok | 90 | 2 | 16 | 672 | 9 | 0.65 | 5 | 5 | 83 | 2 |
| 2026-12-12 run 2 | bsh-companion perf-etc | ok | 88 | 2 | 22 | 1000 | 9 | 0.74 | 5 | 6 | 70 | 2 |
| 2026-12-12 run 2 | lifebrained backlog | ok | 88 | 2 | 27 | 1440 | 15 | 1.07 | 4 | 8 | 127 | 2 |
| 2026-12-12 run 2 | lifebrained perf-etc | ok | 74 | 9 | 34 | 1932 | 17 | 1.20 | 3 | 8 | 126 | 3 |
| 2026-12-12 run 2 | poly-runner backlog | ok | 82 | 11 | 46 | 3561 | 28 | 2.04 | 6 | 22 | 327 | 3 |
| 2026-12-12 run 2 | poly-runner bugs | ok | 85 | 5 | 33 | 2299 | 16 | 1.43 | 3 | 6 | 108 | 2 |
| 2026-12-12 run 2 | poly-runner gameplay-edges | ok | 72 | 15 | 55 | 4615 | 25 | 2.22 | 2 | 10 | 72 | 3 |
| 2026-12-12 run 2 | poly-runner path-editor-edges | ok | 72 | 10 | 54 | 4455 | 29 | 2.24 | 2 | 8 | 122 | 3 |
| 2026-12-12 run 2 | poly-runner perf | ok | 72 | 4 | 27 | 1603 | 14 | 1.09 | 2 | 3 | 28 | 1 |
| 2026-12-12 run 2 | poly-runner tests | ok | 74 | 16 | 57 | 3755 | 32 | 2.04 | 2 | 6 | 154 | 2 |
| 2026-12-12 run 2 | tavern-manager backlog | ok | 85 | 3 | 24 | 1123 | 16 | 1.00 | 4 | 8 | 135 | 2 |
| 2026-12-12 run 2 | tavern-manager perf-etc | ok | 80 | 5 | 19 | 1116 | 13 | 0.95 | 5 | 6 | 76 | 2 |
| 2026-12-12 run 2 | tavern-manager docs | ok | 80 | 5 | 41 | 3287 | 28 | 2.06 | 1 | 2 | 122 | 2 |
| 2026-12-13 00:45 | bsh-companion backlog | ok | 70 | 12 | 54 | 3757 | 29 | 2.01 | 3 | 6 | 78 | 3 |
| 2026-12-13 01:30 | bsh-companion perf-etc | ok | 88 | 5 | 32 | 1756 | 18 | 1.16 | 2 | 4 | 40 | 3 |
| 2026-12-13 02:15 | lifebrained backlog | ok | 88 | 2 | 26 | 1304 | 14 | 0.96 | 4 | 6 | 73 | 2 |
| 2026-12-13 03:00 | lifebrained perf-etc | ok | 86 | 2 | 21 | 1077 | 10 | 0.84 | 2 | 5 | 64 | 1 |
| 2026-12-13 03:45 | poly-runner backlog | ok | 80 | 17 | 65 | 5779 | 45 | 3.00 | 7 | 15 | 259 | 3 |
| 2026-12-13 04:30 | poly-runner bugs | ok | 82 | 3 | 24 | 1774 | 16 | 1.33 | 2 | 3 | 28 | 1 |
| 2026-12-13 05:15 | poly-runner perf | ok | 75 | 11 | 38 | 3060 | 18 | 1.68 | 2 | 5 | 48 | 3 |

## Backlog trends
Each repo's open questions ("Nightly Sweep Questions") and open items in BACKLOG.md at the end of each night's run, and how many of each the run added and removed: the average over all nights, then the trend (the last 7 nights less the 7 before). From `tools/sweep-stats.py backlog-trends` over "Backlog by nights"; rebuilt each night.

| Repo | Nights | Questions | Items | Q added | Q removed | Items added | Items removed |
|---|---|---|---|---|---|---|---|
| bsh-companion | 3 | 3 | 18 | 2 | 1 | 1 | 0 |
| lifebrained | 3 | 3 | 4 | 2 | 1 | 0 | 1 |
| poly-runner | 3 | 9 | 75 | 9 | 7 | 4 | 5 |
| tavern-manager | 3 | 7 | 19 | 5 | 1 | 3 | 2 |
| All (night totals) | 3 | 21 | 117 | 18 | 9 | 8 | 9 |

### Backlog by nights
One row per repo per finished night, appended by the docs benchmark (`tools/sweep-stats.py backlog`: BACKLOG.md on `main` at the start and end of the night's run, from git); never edited. A night is added the night after (the benchmark is the run's last sweep).

| Night | Repo | Questions | Items | Q added | Q removed | Items added | Items removed |
|---|---|---|---|---|---|---|---|
| 2026-12-11 | bsh-companion | 0 | 17 | 0 | 0 | 0 | 0 |
| 2026-12-11 | lifebrained | 0 | 6 | 0 | 0 | 0 | 0 |
| 2026-12-11 | poly-runner | 0 | 79 | 0 | 0 | 0 | 0 |
| 2026-12-11 | tavern-manager | 0 | 21 | 0 | 0 | 2 | 0 |
| 2026-12-12 | bsh-companion | 4 | 19 | 4 | 1 | 4 | 1 |
| 2026-12-12 | lifebrained | 3 | 3 | 3 | 0 | 0 | 3 |
| 2026-12-12 | poly-runner | 13 | 71 | 13 | 7 | 2 | 11 |
| 2026-12-12 | tavern-manager | 8 | 14 | 8 | 0 | 0 | 6 |
| 2026-12-12 run 2 | bsh-companion | 4 | 19 | 1 | 1 | 0 | 0 |
| 2026-12-12 run 2 | lifebrained | 5 | 3 | 4 | 2 | 0 | 0 |
| 2026-12-12 run 2 | poly-runner | 14 | 75 | 14 | 13 | 9 | 5 |
| 2026-12-12 run 2 | tavern-manager | 13 | 23 | 8 | 2 | 8 | 0 |

## Progress trends
The work the sweeps do each night, per repo: items completed in the run, Ricky's answers since the night before, and the contributions from the sweeps' own `Counts:` lines (built + added + asked + resolved + own; own = changes on their own, never on the backlog); each its average a night (with the trend once there are 8 nights) and last night's. From `tools/sweep-stats.py progress-trends` over "Progress by nights"; rebuilt each night. The Docs page's Trends tab shows it as the readout, with the efficiency health HUD.

| Repo | Nights | Completed | Completed last | Answered | Answered last | Contributions | Contributions last | Own | Own last |
|---|---|---|---|---|---|---|---|---|---|
| bsh-companion | 3 | 0.7 | 2 | 1.7 | 5 | - | - | - | - |
| lifebrained | 3 | 0.7 | 2 | 2.0 | 6 | - | - | - | - |
| poly-runner | 3 | 5.7 | 5 | 10.3 | 11 | - | - | - | - |
| tavern-manager | 3 | 2.7 | 2 | 3.7 | 11 | - | - | - | - |
| All (night totals) | 3 | 9.7 | 11 | 17.7 | 33 | - | - | - | - |

### Progress by nights
One row per repo per finished night, appended by the docs benchmark (`tools/sweep-stats.py progress`); never edited. Completed and Answered from git (Completed: newly parked under "Built on ..." or gone from the open items, whichever is more; Answered: `- A (Ricky...` lines added on `main` since the previous night's run); Built to Own from the sweeps' Counts lines ("-" before 2026-12-13, when the sweeps first write them). Seeded 2026-12-12 from git.

| Night | Repo | Completed | Answered | Built | Added | Asked | Resolved | Own |
|---|---|---|---|---|---|---|---|---|
| 2026-12-11 | bsh-companion | 0 | 0 | - | - | - | - | - |
| 2026-12-11 | lifebrained | 0 | 0 | - | - | - | - | - |
| 2026-12-11 | poly-runner | 0 | 0 | - | - | - | - | - |
| 2026-12-11 | tavern-manager | 0 | 0 | - | - | - | - | - |
| 2026-12-12 | bsh-companion | 0 | 0 | - | - | - | - | - |
| 2026-12-12 | lifebrained | 0 | 0 | - | - | - | - | - |
| 2026-12-12 | poly-runner | 12 | 20 | - | - | - | - | - |
| 2026-12-12 | tavern-manager | 6 | 0 | - | - | - | - | - |
| 2026-12-12 run 2 | bsh-companion | 2 | 5 | - | - | - | - | - |
| 2026-12-12 run 2 | lifebrained | 2 | 6 | - | - | - | - | - |
| 2026-12-12 run 2 | poly-runner | 5 | 11 | - | - | - | - | - |
| 2026-12-12 run 2 | tavern-manager | 2 | 11 | - | - | - | - | - |

## Usage trends
The weekly usage limit (seven-day percent) per day, midnight to midnight (Chicago): what the sweeps themselves used (each from its own session's first and last reading), what other use took before and between them (interactive sessions, chat), and the week's percent at the end of the day; then the averages and trends over the days that are over (today is "(so far)"). Goal: sweeps about 12% a day, 85% a week (Ricky, 2026-12-12); the health HUD judges it per day. From `tools/sweep-stats.py usage-trends` over "Usage by nights"; rebuilt each run.

| Day | Sweeps | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|
| 2026-12-11 | 1 | 1 | - | 5 |
| 2026-12-12 | 13 | 12 | 13 | 30 |
| 2026-12-12 run 2 | 13 | 10 | 5 | 45 |
| 2026-12-13 (so far) | 7 | 4 | 10 | 59 |
| Average (trend) | 3 | 8 | 9 | 27 |

### Usage by cycles
The same per round of the sweep cycle (every sweep but the docs benchmark once; before the cycle, each night was one): its first and last run, hours to the next round's start, the sweeps' total, other use and the week at its end. The docs benchmark runs once a day, so its own use counts per day only. The round still going is "(so far)" and out of the averages. From `tools/sweep-stats.py usage-cycles`; rebuilt each run (Ricky, 2026-12-13).

| Cycle | Last run | Sweeps | Hours | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|---|---|
| 2026-12-12 | 2026-12-12 | 12 | - | 11 | 13 | 30 |
| 2026-12-12 run 2 | 2026-12-12 run 2 | 12 | - | 7 | 5 | 45 |
| 2026-12-13 00:45 (so far) | 2026-12-13 05:15 | 7 | - | 4 | 10 | 59 |
| Average (trend) |  | 2 | - | 9 | 9 | 38 |

### Usage by nights
Appended each night from `tools/sweep-stats.py usage`; never edited. Percent are whole numbers (the readings are), so a short sweep can show 0. Seeded 2026-12-12 from the logs.

| Night | Sweep | Start % | End % | Sweep % | Other use before % |
|---|---|---|---|---|---|
| 2026-12-11 | tavern-manager docs | 4 | 5 | 1 | - |
| 2026-12-12 | bsh-companion backlog | 17 | 19 | 2 | 12 |
| 2026-12-12 | bsh-companion perf-etc | 19 | 19 | 0 | 0 |
| 2026-12-12 | lifebrained backlog | 19 | 20 | 1 | 0 |
| 2026-12-12 | lifebrained perf-etc | 20 | 21 | 1 | 0 |
| 2026-12-12 | poly-runner backlog | 21 | 21 | 0 | 0 |
| 2026-12-12 | poly-runner bugs | 21 | 23 | 2 | 0 |
| 2026-12-12 | poly-runner perf | 23 | 24 | 1 | 0 |
| 2026-12-12 | poly-runner gameplay-edges | 24 | 25 | 1 | 0 |
| 2026-12-12 | poly-runner path-editor-edges | 26 | 27 | 1 | 1 |
| 2026-12-12 | poly-runner tests | 27 | 28 | 1 | 0 |
| 2026-12-12 | tavern-manager backlog | 28 | 28 | 0 | 0 |
| 2026-12-12 | tavern-manager perf-etc | 28 | 29 | 1 | 0 |
| 2026-12-12 | tavern-manager docs | 29 | 30 | 1 | 0 |
| 2026-12-12 run 2 | bsh-companion backlog | 35 | 35 | 0 | 5 |
| 2026-12-12 run 2 | bsh-companion perf-etc | 35 | 35 | 0 | 0 |
| 2026-12-12 run 2 | lifebrained backlog | 35 | 36 | 1 | 0 |
| 2026-12-12 run 2 | lifebrained perf-etc | 36 | 36 | 0 | 0 |
| 2026-12-12 run 2 | poly-runner backlog | 36 | 37 | 1 | 0 |
| 2026-12-12 run 2 | poly-runner bugs | 37 | 38 | 1 | 0 |
| 2026-12-12 run 2 | poly-runner perf | 38 | 38 | 0 | 0 |
| 2026-12-12 run 2 | poly-runner gameplay-edges | 38 | 39 | 1 | 0 |
| 2026-12-12 run 2 | poly-runner path-editor-edges | 39 | 40 | 1 | 0 |
| 2026-12-12 run 2 | poly-runner tests | 40 | 41 | 1 | 0 |
| 2026-12-12 run 2 | tavern-manager backlog | 41 | 41 | 0 | 0 |
| 2026-12-12 run 2 | tavern-manager perf-etc | 41 | 42 | 1 | 0 |
| 2026-12-12 run 2 | tavern-manager docs | 42 | 45 | 3 | 0 |
| 2026-12-13 00:45 | bsh-companion backlog | 55 | 55 | 0 | 10 |
| 2026-12-13 01:30 | bsh-companion perf-etc | 55 | 56 | 1 | 0 |
| 2026-12-13 02:15 | lifebrained backlog | 56 | 56 | 0 | 0 |
| 2026-12-13 03:00 | lifebrained perf-etc | 56 | 57 | 1 | 0 |
| 2026-12-13 03:45 | poly-runner backlog | 57 | 58 | 1 | 0 |
| 2026-12-13 04:30 | poly-runner bugs | 58 | 59 | 1 | 0 |
| 2026-12-13 05:15 | poly-runner perf | 59 | 59 | 0 | 0 |

### Old efficiency by nights
The blended efficiency used until 2026-12-12 (0.4 x own + 0.6 x the benchmark's Result, less time points), kept for the record.
- 2026-12-12: bsh-companion backlog 69 (33 min, own 60), bsh-companion perf-etc 68 (21 min, own 72), lifebrained backlog 82 (5 min, own 85), lifebrained perf-etc 82 (16 min, own 78), poly-runner backlog 76 (180 min, own 55), poly-runner bugs 76 (37 min, own 78), poly-runner perf 67 (46 min, own 62), poly-runner gameplay-edges 65 (13 min, own 70), poly-runner path-editor-edges 77 (2 min, own 88), poly-runner tests 80 (32 min, own 80), tavern-manager backlog 59 (1 min, own 80), tavern-manager tests 79 (4 min, own 85), tavern-manager perf-etc 79 (2 min, own 85), tavern-manager docs 76 (8 min, own 78)

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-13 06:00 (the sweep cycle's first daily docs slot).** Checks scored: 9 per project. Change since the 2026-12-12 run 2 row: Lifebrained 8/9 -> 7/9, Poly Runner 8/9 -> 7/9, BSH Companion 7/9 -> 7/9, Tavern 5/9 -> 4/9, Portent Companion 8/9 -> 8/9. Rule counts: Lifebrained 27, Poly 27, BSH 26, Tavern 25, Portent 27. The Docs page's Publish button published all four apps at 22:04-22:05 (Tavern v13, Poly v218.5, BSH 8.1, Lifebrained 8.2) and wrote their HISTORY lines, but no HANDOFF.md; with tonight's sweep merges into `next`, three HANDOFFs (2026-12-11 21:52) are now over a day behind. Of last run's ten docs questions, Ricky answered Tavern's five yes (not built yet: the Tavern backlog sweep hasn't run this round); the others are still open. Stats: `tools/sweep-stats.py` read last run's own score as 12 (from "efficiency questions ... 12"); set to 80 from its message.

### Failing and warning checks
**Tavern (4/9)**
- HANDOFF.md, warn (new): In progress "Live (landing v12)" and Next step 1 "(publish them: v13; ...)": v13 went live at 22:04, after the 22:00 "Last updated".
- ARCHITECTURE.md, warn (new): Hosting "The home server hosts this page and the three apps"; it hosts four (Portent Companion since 2026-12-12).
- BACKLOG.md, warn: B5 step 1 still says "first, the landing must serve the latest SQL files, see Ideas" (answered yes, not built).
- HISTORY.md, warn: 22e4611, e599fbd, 2af8bd8 and e232d08 (2026-12-11) still have no line (answered yes, not built).
- Economy, warn: SWEEPS.md, Testing rules, "A sweep that changes only `.md` files tests nothing." repeats the bullet above it (answered yes, not built).
- Also seen (not scored): SWEEPS.md, Testing rules, still says "all three doors present" (CLAUDE.md: four); SWEEP-DOCS.md's two "below 13" / "until ... v13" sentences are out of date now v13 is live.

**Lifebrained (7/9)**
- HANDOFF.md, fail (new): "Last updated 2026-12-11 21:52", newest `next` commit 2026-12-13 03:01; Done misses 8 and 8.2 (published 2026-12-12 22:05); Gotchas "Version is 7".
- Cross-doc, warn: HANDOFF "Version is 7" against the code's 8.2 (`CACHE` `lifebrained-v11`).

**Poly Runner (7/9)**
- HANDOFF.md, fail (new): "Last updated 2026-12-11 21:52", newest `next` commit 2026-12-13 05:26; Done misses v218.1 and v218.5 (published 22:04); Next step 1 "fix Terminal Velocity on Slopes" is built on `Nightly-backlog` (parked 2026-12-13).
- ARCHITECTURE.md, warn: Branches and versions still says "The workflow replaces the files of a release with the same label" (question open).

**BSH Companion (7/9)**
- HANDOFF.md, fail: Done stops at version 7; Next step 1 ("merge `Nightly-backlog`") done, step 2 ("version 8, cache `bloodsoup-v65`") out of date: 8.1 (`bloodsoup-v69`) is live; "Last updated" 2026-12-11 21:52 against `next` 2026-12-13 01:34.
- Cross-doc, warn: HANDOFF's 7 / `bloodsoup-v64` against the code's 8.1 / `bloodsoup-v69`.
- Also seen (not scored): Ideas entries still start `(C261211, split 2026-12-12-backlog)`.

**Portent Companion (8/9)**
- HANDOFF.md, warn: Next step 4 "the Portent door on the Tavern landing when Ricky says" is done (Tavern v13); In progress waits on Ricky's approval of the drafted player incantations and the Veil or Burn timing, but BACKLOG.md has no question for them (its two questions are on conditional detection and outcomes).
- Passed: `app.js` exists now (version 2), so the version and cache checks were scored: ARCHITECTURE and HANDOFF say version 2, `CACHE` `portent-v2`; planned files (`engine.js`, `sim.js`, `server/`) marked Planned.

All passed elsewhere: every CLAUDE.md within 22 to 28 rules and naming only files that exist (or Portent's planned ones). Every HANDOFF under 40 lines with all six sections, the same on `main` and `next`. No HISTORY.md lost a line; every other non-merge commit of the week has its line (Lifebrained's three "Update BACKLOG.md" web edits excepted). Every SWEEPS.md table matches its SWEEP-*.md files; the installed `/srv/sweeps/nightly` and `/srv/sweeps/cycle` are identical to `tools/server/`, and the cycle's order, daytime list and 6:00 docs slot match Tavern SWEEPS.md.

### Comparison of the shared rules
Session economy, Testing and Rules maintenance: the same in all five. The two new Shipping rules (another session at work, 2026-12-12; the Docs page's Publish button) read the same everywhere.
- Shipping, Publish: Poly Runner adds "(his request is the go-ahead; otherwise ask first)" and says "label"; BSH and Portent add the `CACHE` bump: intended (each project's release rules).
- Docs, HISTORY: start dates 2026-11-20 (Lifebrained, Poly, BSH), 2026-11-21 (Tavern), 2026-12-12 (Portent): intended. Lifebrained alone "The nightly sweep adds its own line" (singular): drift.
- Project: Portent names its address by pointer, the others spell it out: intended.
- Shipping: Portent "unless asked", the others "unless he asks": harmless drift. Tavern alone names what the docs benchmark writes to `main`: intended.

### Best example of each doc
- CLAUDE.md: Portent Companion. 27 rules, the BSH set adapted, both new Shipping rules folded into one commit.
- HANDOFF.md: Portent Companion. Updated the evening of each change, both publishes in Done.
- BACKLOG.md: Lifebrained. Few entries, answers under each question, built items parked.
- HISTORY.md: Poly Runner. 198 commits this week, every one with its line, the publish and four sweeps tonight included.
- ARCHITECTURE.md: Portent Companion. Planned files marked, version and cache now matching the code.
- README.md: BSH Companion. A section per feature, with the SQL re-runs said.
- Sweep docs: Tavern. SWEEPS.md matches the installed cycle and nightly scripts line for line.

Recommendation questions tonight: Tavern 5 (plus 1 efficiency), Poly Runner 1, Portent Companion 1, Lifebrained 0 and BSH Companion 0 (their open HANDOFF questions noted as asked again, with the new versions).
