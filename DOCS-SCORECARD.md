# Docs scorecard (all five projects)
Written only by the nightly docs benchmark (SWEEPS.md, SWEEP-DOCS.md). Don't edit by hand; Ricky answers its questions on the Nightly Sweep Questions page (SWEEP-DOCS.md, Ricky's answers). It scores each project's docs against that project's CLAUDE.md doc rules and its code.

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
| 2026-12-13 23:45 | 9/9 | 8/9 | 9/9 | 5/9 | 5/9 | Portent: HANDOFF, ARCHITECTURE and README still call published work unpublished or not begun |
| 2026-12-14 23:45 | 8/9 | 8/9 | 8/9 | 8/9 | 8/9 | Portent's performance sweep is told to run a test file that doesn't exist (`tests/guideui.js`) |

## Sweep efficiency
Each nightly sweep's stats, from `tools/sweep-stats.py trends` over "Stats by nights" (SWEEP-DOCS.md, Sweep efficiency): each cell is the average over all its nights, then the trend (the mean of the last 7 nights less the 7 before; none under 8 nights). Own: the sweep's own score; Stat: the stat score (the script's header has the formula); Gap: own less stat. Rebuilt each night.

| Sweep | Nights | Own | Stat | Gap | Min | Turns | Tokens k | Cost $ | Commits | Lines | Impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bsh-companion backlog | 5 | 74 | 94 | -16 | 13 | 53 | 4408 | 2.02 | 4 | 136 | 2.8 |
| bsh-companion perf-etc | 5 | 84 | 84 | 2 | 7 | 30 | 1765 | 1.03 | 3 | 58 | 2.2 |
| lifebrained backlog | 5 | 87 | 87 | 0 | 4 | 29 | 1754 | 1.19 | 4 | 165 | 2.5 |
| lifebrained perf-etc | 5 | 81 | 75 | 7 | 8 | 28 | 1539 | 0.98 | 3 | 154 | 1.8 |
| poly-runner backlog | 5 | 80 | 97 | -17 | 14 | 55 | 5250 | 2.11 | 6 | 254 | 3.0 |
| poly-runner bugs | 5 | 78 | 79 | 0 | 14 | 36 | 2876 | 1.42 | 3 | 109 | 2.0 |
| poly-runner gameplay-edges | 5 | 69 | 80 | -11 | 20 | 46 | 4026 | 1.68 | 2 | 105 | 2.2 |
| poly-runner path-editor-edges | 4 | 77 | 79 | -6 | 9 | 38 | 2896 | 1.53 | 2 | 76 | 2.3 |
| poly-runner perf | 5 | 73 | 83 | -8 | 18 | 32 | 2207 | 1.16 | 3 | 77 | 2.2 |
| poly-runner tests | 4 | 77 | 86 | -10 | 22 | 43 | 2618 | 1.40 | 3 | 126 | 2.3 |
| portent-companion backlog | 3 | 88 | 87 | 1 | 2 | 17 | 950 | 0.63 | 5 | 99 | 2.3 |
| portent-companion perf-etc | 3 | 84 | 69 | 15 | 2 | 19 | 998 | 0.58 | 4 | 80 | 1.7 |
| tavern-manager backlog | 4 | 83 | 88 | -4 | 6 | 34 | 2335 | 1.45 | 6 | 311 | 2.7 |
| tavern-manager docs | 5 | 78 | 80 | -1 | 5 | 41 | 3302 | 1.96 | 2 | 133 | 2.0 |
| tavern-manager perf-etc | 4 | 82 | 71 | 11 | 3 | 18 | 903 | 0.76 | 4 | 74 | 1.7 |
| All (night totals; scores and impact: means) | 5 | 79 | 83 | -3 | 138 | 469 | 34249 | 17.98 | 48 | 1767 | 2.3 |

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
| 2026-12-13 06:00 | tavern-manager docs | ok | 80 | 5 | 53 | 4146 | 34 | 2.33 | 1 | 2 | 122 | 2 |
| 2026-12-13 06:45 | poly-runner gameplay-edges | ok | 78 | 9 | 25 | 1808 | 14 | 1.33 | 2 | 6 | 51 | 2 |
| 2026-12-13 07:30 | poly-runner path-editor-edges | ok | 62 | 21 | 49 | 4070 | 25 | 2.08 | 4 | 8 | 72 | 2 |
| 2026-12-13 08:45 | portent-companion backlog | ok | 88 | 3 | 22 | 1090 | 13 | 0.91 | 4 | 7 | 89 | 2 |
| 2026-12-13 10:00 | portent-companion perf-etc | ok | 85 | 1 | 17 | 681 | 8 | 0.62 | 2 | 3 | 40 | 1 |
| 2026-12-13 11:15 | poly-runner tests | ok | 78 | 18 | 35 | 1891 | 20 | 1.25 | 2 | 6 | 54 | 3 |
| 2026-12-13 13:45 | tavern-manager backlog | ok | 85 | 7 | 52 | 4330 | 36 | 2.47 | 6 | 13 | 343 | 3 |
| 2026-12-13 15:00 | tavern-manager perf-etc | ok | 85 | 2 | 24 | 1206 | 12 | 0.94 | 3 | 4 | 55 | 2 |
| 2026-12-13 16:15 | bsh-companion backlog | ok | 80 | 11 | 71 | 6067 | 39 | 2.91 | 5 | 13 | 220 | 3 |
| 2026-12-13 17:30 | bsh-companion perf-etc | ok | 90 | 2 | 21 | 1255 | 9 | 1.02 | 2 | 4 | 38 | 2 |
| 2026-12-13 18:45 | lifebrained backlog | ok | 82 | 8 | 41 | 2652 | 27 | 1.71 | 5 | 9 | 188 | 3 |
| 2026-12-13 20:00 | lifebrained perf-etc | ok | 88 | 4 | 24 | 1080 | 11 | 0.78 | 2 | 5 | 52 | 1 |
| 2026-12-13 21:15 | portent-companion backlog | ok | 85 | 3 | 20 | 1286 | 18 | 0.67 | 6 | 12 | 145 | 3 |
| 2026-12-13 22:30 | portent-companion perf-etc | ok | 85 | 1 | 16 | 653 | 10 | 0.36 | 3 | 3 | 43 | 1 |
| 2026-12-13 23:45 | tavern-manager docs | ok | 76 | 4 | 35 | 2934 | 35 | 1.19 | 1 | 5 | 152 | 2 |
| 2026-12-14 00:00 | poly-runner backlog | ok | 78 | 16 | 53 | 5660 | 46 | 1.64 | 8 | 22 | 296 | 3 |
| 2026-12-14 01:15 | poly-runner bugs | ok | 66 | 13 | 29 | 2395 | 23 | 0.89 | 2 | 6 | 48 | 2 |
| 2026-12-14 02:30 | poly-runner perf | ok | 72 | 19 | 30 | 2157 | 21 | 0.83 | 2 | 5 | 82 | 3 |
| 2026-12-14 03:45 | poly-runner gameplay-edges | ok | 62 | 34 | 37 | 3390 | 19 | 1.03 | 2 | 3 | 31 | 1 |
| 2026-12-14 05:00 | poly-runner path-editor-edges | ok | 85 | 2 | 25 | 1491 | 19 | 0.68 | 2 | 6 | 65 | 2 |
| 2026-12-14 06:15 | poly-runner tests | ok | 75 | 10 | 29 | 1796 | 20 | 0.78 | 3 | 6 | 99 | 2 |
| 2026-12-14 07:30 | tavern-manager backlog | ok | 82 | 7 | 29 | 2251 | 34 | 1.11 | 6 | 15 | 638 | 3 |
| 2026-12-14 08:45 | tavern-manager perf-etc | ok | 80 | 2 | 15 | 593 | 11 | 0.42 | 2 | 3 | 47 | 1 |
| 2026-12-14 10:00 | bsh-companion backlog | ok | 70 | 8 | 23 | 1668 | 23 | 0.78 | 3 | 10 | 99 | 3 |
| 2026-12-14 11:15 | bsh-companion perf-etc | ok | 82 | 4 | 32 | 2217 | 18 | 0.78 | 2 | 4 | 45 | 2 |
| 2026-12-14 13:45 | lifebrained backlog | ok | 90 | 4 | 21 | 1509 | 28 | 0.82 | 4 | 11 | 210 | 3 |
| 2026-12-14 15:00 | lifebrained perf-etc | ok | 80 | 7 | 28 | 1676 | 25 | 0.76 | 4 | 24 | 322 | 2 |
| 2026-12-14 16:15 | portent-companion backlog | ok | 90 | 1 | 10 | 474 | 9 | 0.32 | 4 | 10 | 62 | 2 |
| 2026-12-14 17:30 | portent-companion perf-etc | ok | 82 | 5 | 23 | 1661 | 21 | 0.77 | 6 | 11 | 156 | 3 |
| 2026-12-14 18:45 | poly-runner backlog | ok | 80 | 16 | 57 | 6002 | 56 | 1.77 | 8 | 25 | 348 | 3 |
| 2026-12-14 20:00 | poly-runner bugs | ok | 80 | 9 | 38 | 3591 | 33 | 1.38 | 3 | 20 | 255 | 3 |
| 2026-12-14 21:15 | poly-runner perf | ok | 82 | 6 | 24 | 1462 | 16 | 0.68 | 3 | 6 | 54 | 2 |
| 2026-12-14 22:30 | poly-runner gameplay-edges | ok | 65 | 28 | 75 | 7661 | 65 | 2.18 | 2 | 20 | 286 | 3 |

## Backlog trends
Each repo's open questions ("Nightly Sweep Questions") and open items in BACKLOG.md at the end of each night's run, and how many of each the run added and removed: the average over all nights, then the trend (the last 7 nights less the 7 before). From `tools/sweep-stats.py backlog-trends` over "Backlog by nights"; rebuilt each night.

| Repo | Nights | Questions | Items | Q added | Q removed | Items added | Items removed |
|---|---|---|---|---|---|---|---|
| bsh-companion | 4 | 4 | 17 | 3 | 1 | 1 | 2 |
| lifebrained | 4 | 3 | 3 | 3 | 2 | 0 | 2 |
| poly-runner | 4 | 9 | 76 | 9 | 8 | 5 | 5 |
| portent-companion | 4 | 2 | 0 | 2 | 0 | 0 | 0 |
| tavern-manager | 4 | 9 | 18 | 7 | 2 | 3 | 3 |
| All (night totals) | 4 | 28 | 115 | 24 | 14 | 10 | 12 |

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
| 2026-12-11 | portent-companion | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-12-12 | portent-companion | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-12-12 run 2 | portent-companion | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026-12-13 | bsh-companion | 9 | 13 | 8 | 3 | 1 | 7 |
| 2026-12-13 | lifebrained | 5 | 0 | 5 | 5 | 0 | 3 |
| 2026-12-13 | poly-runner | 9 | 81 | 9 | 14 | 10 | 4 |
| 2026-12-13 | portent-companion | 7 | 1 | 7 | 0 | 0 | 2 |
| 2026-12-13 | tavern-manager | 16 | 16 | 11 | 8 | 2 | 7 |

## Progress trends
The work the sweeps do each night, per repo: items completed in the run, Ricky's answers since the night before, and the contributions from the sweeps' own `Counts:` lines (built + added + asked + resolved + own; own = changes on their own, never on the backlog); each its average a night (with the trend once there are 8 nights) and last night's. From `tools/sweep-stats.py progress-trends` over "Progress by nights"; rebuilt each night. The Docs page's Trends tab shows it as the readout, with the efficiency health HUD.

| Repo | Nights | Completed | Completed last | Answered | Answered last | Contributions | Contributions last | Own | Own last |
|---|---|---|---|---|---|---|---|---|---|
| bsh-companion | 4 | 2.0 | 6 | 3.8 | 10 | 19.0 | 19 | 3.0 | 3 |
| lifebrained | 4 | 1.2 | 3 | 2.8 | 5 | 12.0 | 12 | 1.0 | 1 |
| poly-runner | 4 | 5.2 | 4 | 10.8 | 12 | 20.0 | 20 | 8.0 | 8 |
| portent-companion | 4 | 0.5 | 2 | 1.8 | 7 | 11.0 | 11 | 3.0 | 3 |
| tavern-manager | 4 | 3.8 | 7 | 6.5 | 15 | 38.0 | 38 | 2.0 | 2 |
| All (night totals) | 4 | 12.8 | 22 | 25.5 | 49 | 100.0 | 100 | 17.0 | 17 |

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
| 2026-12-11 | portent-companion | 0 | 0 | - | - | - | - | - |
| 2026-12-12 | portent-companion | 0 | 0 | - | - | - | - | - |
| 2026-12-12 run 2 | portent-companion | 0 | 0 | - | - | - | - | - |
| 2026-12-13 | bsh-companion | 6 | 10 | 5 | 0 | 9 | 2 | 3 |
| 2026-12-13 | lifebrained | 3 | 5 | 5 | 0 | 6 | 0 | 1 |
| 2026-12-13 | poly-runner | 4 | 12 | 4 | 0 | 8 | 0 | 8 |
| 2026-12-13 | portent-companion | 2 | 7 | 3 | 0 | 5 | 0 | 3 |
| 2026-12-13 | tavern-manager | 7 | 15 | 15 | 0 | 21 | 0 | 2 |

## Usage trends
The weekly usage limit (seven-day percent) per day, midnight to midnight (Chicago): what the sweeps themselves used (each from its own session's first and last reading), what other use took before and between them (interactive sessions, chat), and the week's percent at the end of the day; then the averages and trends over the days that are over (today is "(so far)"). Goal: sweeps about 12% a day, 85% a week (Ricky, 2026-12-12); the health HUD judges it per day. From `tools/sweep-stats.py usage-trends` over "Usage by nights"; rebuilt each run.

| Day | Sweeps | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|
| 2026-12-11 | 1 | 1 | - | 5 |
| 2026-12-12 | 13 | 12 | 13 | 30 |
| 2026-12-12 run 2 | 13 | 10 | 5 | 45 |
| 2026-12-13 | 22 | 15.1 | 20 | 77 |
| 2026-12-14 (so far) | 18 | 12 | 1 | 90 |
| Average (trend) | 4 | 10 | 13 | 39 |

### Usage by cycles
The same per round of the sweep cycle (every sweep but the docs benchmark once; before the cycle, each night was one): its first and last run, hours to the next round's start, the sweeps' total, other use and the week at its end. The docs benchmark runs once a day, so its own use counts per day only. The round still going is "(so far)" and out of the averages. From `tools/sweep-stats.py usage-cycles`; rebuilt each run (Ricky, 2026-12-13).

| Cycle | Last run | Sweeps | Hours | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|---|---|
| 2026-12-12 | 2026-12-12 | 12 | - | 11 | 13 | 30 |
| 2026-12-12 run 2 | 2026-12-12 run 2 | 12 | - | 7 | 5 | 45 |
| 2026-12-13 00:45 | 2026-12-13 15:00 | 14 | 15.5 | 9.7 | 17 | 71 |
| 2026-12-13 16:15 | 2026-12-14 08:45 | 14 | 17.8 | 8.5 | 3 | 81 |
| 2026-12-14 10:00 (so far) | 2026-12-14 22:30 | 10 | - | 7.2 | 1 | 90 |
| Average (trend) |  | 4 | 16.6 | 9 | 10 | 57 |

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
| 2026-12-13 06:00 | tavern-manager docs | 59 | 60 | 1 | 0 |
| 2026-12-13 06:45 | poly-runner gameplay-edges | 60 | 61 | 0.8 | 0 |
| 2026-12-13 07:30 | poly-runner path-editor-edges | 62 | 64 | 2 | 1 |
| 2026-12-13 08:45 | portent-companion backlog | 65 | 65 | 0.4 | 1 |
| 2026-12-13 10:00 | portent-companion perf-etc | 68 | 68 | 0.3 | 3 |
| 2026-12-13 11:15 | poly-runner tests | 69 | 69 | 0.6 | 1 |
| 2026-12-13 13:45 | tavern-manager backlog | 70 | 71 | 1.1 | 1 |
| 2026-12-13 15:00 | tavern-manager perf-etc | 71 | 71 | 0.5 | 0 |
| 2026-12-13 16:15 | bsh-companion backlog | 72 | 73 | 1.3 | 1 |
| 2026-12-13 17:30 | bsh-companion perf-etc | 74 | 75 | 0.5 | 1 |
| 2026-12-13 18:45 | lifebrained backlog | 75 | 75 | 0.8 | 0 |
| 2026-12-13 20:00 | lifebrained perf-etc | 76 | 76 | 0.4 | 1 |
| 2026-12-13 21:15 | portent-companion backlog | 76 | 76 | 0.5 | 0 |
| 2026-12-13 22:30 | portent-companion perf-etc | 76 | 76 | 0.2 | 0 |
| 2026-12-13 23:45 | tavern-manager docs | 76 | 77 | 0.7 | 0 |
| 2026-12-14 00:00 | poly-runner backlog | 77 | 78 | 1 | 0 |
| 2026-12-14 01:15 | poly-runner bugs | 78 | 79 | 0.5 | 0 |
| 2026-12-14 02:30 | poly-runner perf | 79 | 79 | 0.5 | 0 |
| 2026-12-14 03:45 | poly-runner gameplay-edges | 79 | 80 | 0.5 | 0 |
| 2026-12-14 05:00 | poly-runner path-editor-edges | 80 | 80 | 0.4 | 0 |
| 2026-12-14 06:15 | poly-runner tests | 80 | 80 | 0.5 | 0 |
| 2026-12-14 07:30 | tavern-manager backlog | 80 | 81 | 1 | 0 |
| 2026-12-14 08:45 | tavern-manager perf-etc | 81 | 81 | 0.4 | 0 |
| 2026-12-14 10:00 | bsh-companion backlog | 81 | 82 | 0.6 | 0 |
| 2026-12-14 11:15 | bsh-companion perf-etc | 82 | 82 | 0.6 | 0 |
| 2026-12-14 13:45 | lifebrained backlog | 83 | 84 | 0.5 | 1 |
| 2026-12-14 15:00 | lifebrained perf-etc | 84 | 84 | 0.5 | 0 |
| 2026-12-14 16:15 | portent-companion backlog | 84 | 85 | 0.2 | 0 |
| 2026-12-14 17:30 | portent-companion perf-etc | 85 | 86 | 0.5 | 0 |
| 2026-12-14 18:45 | poly-runner backlog | 86 | 87 | 1 | 0 |
| 2026-12-14 20:00 | poly-runner bugs | 87 | 88 | 0.8 | 0 |
| 2026-12-14 21:15 | poly-runner perf | 88 | 88 | 0.5 | 0 |
| 2026-12-14 22:30 | poly-runner gameplay-edges | 88 | 90 | 2 | 0 |

### Old efficiency by nights
The blended efficiency used until 2026-12-12 (0.4 x own + 0.6 x the benchmark's Result, less time points), kept for the record.
- 2026-12-12: bsh-companion backlog 69 (33 min, own 60), bsh-companion perf-etc 68 (21 min, own 72), lifebrained backlog 82 (5 min, own 85), lifebrained perf-etc 82 (16 min, own 78), poly-runner backlog 76 (180 min, own 55), poly-runner bugs 76 (37 min, own 78), poly-runner perf 67 (46 min, own 62), poly-runner gameplay-edges 65 (13 min, own 70), poly-runner path-editor-edges 77 (2 min, own 88), poly-runner tests 80 (32 min, own 80), tavern-manager backlog 59 (1 min, own 80), tavern-manager tests 79 (4 min, own 85), tavern-manager perf-etc 79 (2 min, own 85), tavern-manager docs 76 (8 min, own 78)

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison.

**2026-12-14 23:45.** Checks scored: 9 per project. Change since 2026-12-13 23:45: Lifebrained 9/9 -> 8/9, Poly Runner 8/9 -> 8/9, BSH Companion 9/9 -> 8/9, Tavern 5/9 -> 8/9, Portent Companion 5/9 -> 8/9. Rule counts: Lifebrained 27, Poly 27, BSH 26, Tavern 25, Portent 27. Ricky's answers: 8 applied (Tavern 4, Portent 3, Poly 1); 2 left for the Tavern backlog sweep (`sweep-stats.py` own score, `tools/docs-checks.sh`); 2 docs ones stay marked Needs a session and parked. Portent's pushes to `main` and `next` were not copied to GitHub.

### Failing and warning checks
**Lifebrained (8/9)**, **Poly Runner (8/9)**, **BSH Companion (8/9)**
- Sweep docs, warn: SWEEPS.md and SWEEP-DIALS.md still say "Docs page, Dials tab"; the tab is on Sweeps/Trends since landing v14.1.

**Tavern (8/9)**
- HANDOFF.md, warn: "Live (landing v14)" against `APP_VERSION` 14.2, published 2026-12-14 09:19, which Done doesn't list; Next step 1 is a check dated 2026-12-14.

**Portent Companion (8/9)**
- Sweep docs, warn: the same "Docs page, Dials tab" lines, and SWEEP-PERF-ETC.md says to run `tests/guideui.js`, which doesn't exist.

All passed elsewhere: every CLAUDE.md within 22 to 28 rules and naming only files that exist; BACKLOG.md entries in form with no duplicates; no HISTORY.md lost a line, and no commit since the last run is missing one; every SWEEPS.md table matches its SWEEP-*.md files.

### Comparison of the shared rules
No shared rule changed since the last run (the one CLAUDE.md change, Poly Runner dropping `poly-runner.html`'s size, is its own line).
- Session economy, "Unattended: write the question in the report...": BSH, Poly and Portent have the sentence, Lifebrained and Tavern don't: drift.
- Docs: Poly Runner adds GLOSSARY and `audit-notes.md`: intended. HISTORY start dates differ: intended. Lifebrained "The nightly sweep adds its own line" (singular): drift.
- Testing: each project's own checks: intended.
- Shipping: version and `CACHE` names, SQL file names and Poly's labels: intended. Portent "unless asked", the others "unless he asks": harmless drift.
- Rules maintenance: the same.

### Best example of each doc
- CLAUDE.md: Portent Companion. 27 rules in the shared set, adapted cleanly.
- HANDOFF.md: BSH Companion. Every publish listed and next steps current.
- BACKLOG.md: Lifebrained. Few entries, answers under each question.
- HISTORY.md: Poly Runner. Every commit of a busy day has its line.
- ARCHITECTURE.md: BSH Companion. Each file named once, matching the code.
- README.md: BSH Companion. A section per feature, with the SQL re-runs said.
- Sweep docs: Poly Runner. Six sweeps, table and files agreeing.

Recommendation questions tonight: Portent Companion 2, Lifebrained 1, Poly Runner 1, BSH Companion 1, Tavern 1 (plus 1 efficiency).
