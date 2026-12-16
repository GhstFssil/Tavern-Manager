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
| 2026-12-15 20:00 | 7/9 | 7/9 | 7/9 | 7/9 | 7/9 | Portent HANDOFF.md still calls version 6's work unpublished and is 40 lines |

## Sweep efficiency
Each nightly sweep's stats, from `tools/sweep-stats.py trends` over "Stats by nights" (SWEEP-DOCS.md, Sweep efficiency): each cell is the average over all its nights, then the trend (the mean of the last 7 nights less the 7 before; none under 8 nights). Own: the sweep's own score; Stat: the stat score (the script's header has the formula); Gap: own less stat. Rebuilt each night.

| Sweep | Nights | Own | Stat | Gap | Min | Turns | Tokens k | Cost $ | Commits | Lines | Impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bsh-companion backlog | 6 | 73 | 95 | -19 | 12 | 54 | 4318 | 1.84 | 4 | 129 | 2.8 |
| bsh-companion perf-etc | 6 | 85 | 80 | 8 | 6 | 27 | 1566 | 0.91 | 3 | 52 | 2.0 |
| lifebrained backlog | 6 | 87 | 85 | 2 | 4 | 26 | 1567 | 1.04 | 4 | 147 | 2.4 |
| lifebrained perf-etc | 6 | 83 | 72 | 12 | 6 | 25 | 1351 | 0.85 | 3 | 131 | 1.6 |
| poly-runner backlog | 6 | 80 | 98 | -17 | 15 | 54 | 5292 | 2.02 | 6 | 253 | 3.0 |
| poly-runner bugs | 5 | 78 | 79 | 0 | 14 | 36 | 2876 | 1.42 | 3 | 109 | 2.0 |
| poly-runner gameplay-edges | 5 | 69 | 80 | -11 | 20 | 46 | 4026 | 1.68 | 2 | 105 | 2.2 |
| poly-runner path-editor-edges | 5 | 77 | 84 | -9 | 9 | 37 | 2894 | 1.45 | 3 | 93 | 2.5 |
| poly-runner perf | 5 | 73 | 83 | -8 | 18 | 32 | 2207 | 1.16 | 3 | 77 | 2.2 |
| poly-runner tests | 5 | 78 | 84 | -6 | 21 | 39 | 2303 | 1.19 | 3 | 107 | 2.2 |
| portent-companion backlog | 4 | 89 | 85 | 4 | 2 | 17 | 909 | 0.56 | 4 | 82 | 2.2 |
| portent-companion perf-etc | 4 | 84 | 75 | 10 | 3 | 19 | 980 | 0.56 | 4 | 77 | 2.0 |
| tavern-manager backlog | 5 | 84 | 91 | -6 | 5 | 31 | 2041 | 1.24 | 5 | 261 | 2.8 |
| tavern-manager docs | 6 | 78 | 80 | -1 | 5 | 40 | 3344 | 1.83 | 2 | 141 | 2.0 |
| tavern-manager perf-etc | 5 | 82 | 73 | 8 | 3 | 18 | 852 | 0.67 | 3 | 85 | 1.8 |
| All (night totals; scores and impact: means) | 6 | 80 | 83 | -2 | 125 | 440 | 32147 | 16.25 | 46 | 1657 | 2.3 |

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
| 2026-12-14 23:45 | tavern-manager docs | ok | 80 | 4 | 37 | 3553 | 33 | 1.19 | 1 | 7 | 180 | 2 |
| 2026-12-15 00:00 | poly-runner path-editor-edges | ok | 78 | 10 | 32 | 2887 | 30 | 1.11 | 4 | 10 | 164 | 3 |
| 2026-12-15 01:15 | poly-runner tests | ok | 85 | 16 | 21 | 1040 | 7 | 0.37 | 2 | 5 | 28 | 2 |
| 2026-12-15 02:30 | tavern-manager backlog | ok | 90 | 1 | 17 | 868 | 10 | 0.40 | 5 | 8 | 61 | 3 |
| 2026-12-15 03:45 | tavern-manager perf-etc | ok | 80 | 1 | 15 | 647 | 7 | 0.32 | 2 | 5 | 128 | 2 |
| 2026-12-15 05:00 | bsh-companion backlog | ok | 70 | 5 | 54 | 3866 | 21 | 0.94 | 5 | 12 | 97 | 3 |
| 2026-12-15 06:15 | bsh-companion perf-etc | ok | 90 | 0 | 12 | 567 | 5 | 0.30 | 2 | 2 | 24 | 1 |
| 2026-12-15 07:30 | lifebrained backlog | ok | 90 | 3 | 15 | 630 | 7 | 0.30 | 4 | 6 | 58 | 2 |
| 2026-12-15 08:45 | lifebrained perf-etc | ok | 92 | 0 | 10 | 411 | 4 | 0.23 | 2 | 2 | 16 | 1 |
| 2026-12-15 10:00 | portent-companion backlog | ok | 93 | 1 | 17 | 787 | 7 | 0.33 | 4 | 7 | 33 | 2 |
| 2026-12-15 15:00 | portent-companion perf-etc | ok | 85 | 4 | 19 | 926 | 14 | 0.50 | 4 | 6 | 70 | 3 |
| 2026-12-15 17:30 | poly-runner backlog | ok | 82 | 17 | 50 | 5456 | 46 | 1.63 | 6 | 28 | 250 | 3 |

## Backlog trends
Each repo's open questions ("Nightly Sweep Questions") and open items in BACKLOG.md at the end of each night's run, and how many of each the run added and removed: the average over all nights, then the trend (the last 7 nights less the 7 before). From `tools/sweep-stats.py backlog-trends` over "Backlog by nights"; rebuilt each night.

| Repo | Nights | Questions | Items | Q added | Q removed | Items added | Items removed |
|---|---|---|---|---|---|---|---|
| bsh-companion | 5 | 6 | 16 | 4 | 1 | 3 | 4 |
| lifebrained | 5 | 4 | 2 | 4 | 2 | 0 | 1 |
| poly-runner | 5 | 9 | 74 | 9 | 9 | 11 | 14 |
| portent-companion | 5 | 2 | 0 | 2 | 1 | 0 | 1 |
| tavern-manager | 5 | 11 | 18 | 7 | 3 | 5 | 6 |
| All (night totals) | 5 | 32 | 110 | 25 | 17 | 20 | 26 |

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
| 2026-12-14 | bsh-companion | 14 | 12 | 5 | 0 | 12 | 13 |
| 2026-12-14 | lifebrained | 6 | 0 | 6 | 5 | 0 | 0 |
| 2026-12-14 | poly-runner | 11 | 63 | 11 | 9 | 33 | 51 |
| 2026-12-14 | portent-companion | 3 | 1 | 3 | 7 | 1 | 1 |
| 2026-12-14 | tavern-manager | 16 | 14 | 7 | 7 | 14 | 16 |

## Progress trends
The work the sweeps do each night, per repo: items completed in the run, Ricky's answers since the night before, and the contributions from the sweeps' own `Counts:` lines (built + added + asked + resolved + own; own = changes on their own, never on the backlog); each its average a night (with the trend once there are 8 nights) and last night's. From `tools/sweep-stats.py progress-trends` over "Progress by nights"; rebuilt each night. The Docs page's Trends tab shows it as the readout, with the efficiency health HUD.

| Repo | Nights | Completed | Completed last | Answered | Answered last | Contributions | Contributions last | Own | Own last |
|---|---|---|---|---|---|---|---|---|---|
| bsh-companion | 5 | 4.2 | 13 | 3.8 | 4 | 15.5 | 12 | 2.5 | 2 |
| lifebrained | 5 | 1.8 | 4 | 2.6 | 2 | 10.5 | 9 | 0.5 | 0 |
| poly-runner | 5 | 11.8 | 38 | 11.2 | 13 | 41.0 | 62 | 8.5 | 9 |
| portent-companion | 5 | 1.2 | 4 | 2.4 | 5 | 8.5 | 6 | 2.0 | 1 |
| tavern-manager | 5 | 6.2 | 16 | 7.2 | 10 | 27.5 | 17 | 1.5 | 1 |
| All (night totals) | 5 | 25.2 | 75 | 27.2 | 34 | 103.0 | 106 | 15.0 | 13 |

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
| 2026-12-14 | bsh-companion | 13 | 4 | 3 | 3 | 4 | 0 | 2 |
| 2026-12-14 | lifebrained | 4 | 2 | 4 | 0 | 5 | 0 | 0 |
| 2026-12-14 | poly-runner | 38 | 13 | 32 | 5 | 16 | 0 | 9 |
| 2026-12-14 | portent-companion | 4 | 5 | 4 | 0 | 1 | 0 | 1 |
| 2026-12-14 | tavern-manager | 16 | 10 | 4 | 0 | 12 | 0 | 1 |

## Usage trends
The weekly usage limit (seven-day percent) per day, midnight to midnight (Chicago): what the sweeps themselves used (each from its own session's first and last reading), what other use took before and between them (interactive sessions, chat), and the week's percent at the end of the day; then the averages and trends over the days that are over (today is "(so far)"). Goal: sweeps about 12% a day, 85% a week (Ricky, 2026-12-12); the health HUD judges it per day. From `tools/sweep-stats.py usage-trends` over "Usage by nights"; rebuilt each run.

| Day | Sweeps | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|
| 2026-12-11 | 1 | 1 | - | 5 |
| 2026-12-12 | 13 | 12 | 13 | 30 |
| 2026-12-12 run 2 | 13 | 10 | 5 | 45 |
| 2026-12-13 | 22 | 15.1 | 20 | 77 |
| 2026-12-14 | 19 | 12.7 | 1 | 90 |
| 2026-12-15 (so far) | 11 | 4.2 | 0 | 94 |
| Average (trend) | 5 | 10 | 10 | 49 |

### Usage by cycles
The same per round of the sweep cycle (every sweep but the docs benchmark once; before the cycle, each night was one): its first and last run, hours to the next round's start, the sweeps' total, other use and the week at its end. The docs benchmark runs once a day, so its own use counts per day only. The round still going is "(so far)" and out of the averages. From `tools/sweep-stats.py usage-cycles`; rebuilt each run (Ricky, 2026-12-13).

| Cycle | Last run | Sweeps | Hours | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|---|---|
| 2026-12-12 | 2026-12-12 | 12 | - | 11 | 13 | 30 |
| 2026-12-12 run 2 | 2026-12-12 run 2 | 12 | - | 7 | 5 | 45 |
| 2026-12-13 00:45 | 2026-12-13 15:00 | 14 | 15.5 | 9.7 | 17 | 71 |
| 2026-12-13 16:15 | 2026-12-14 08:45 | 14 | 17.8 | 8.5 | 3 | 81 |
| 2026-12-14 10:00 | 2026-12-15 03:45 | 14 | 19.0 | 8.7 | 1 | 92 |
| 2026-12-15 05:00 (so far) | 2026-12-15 17:30 | 7 | - | 2.7 | 0 | 94 |
| Average (trend) |  | 5 | 17.4 | 9 | 8 | 64 |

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
| 2026-12-14 23:45 | tavern-manager docs | 90 | 90 | 0.7 | 0 |
| 2026-12-15 00:00 | poly-runner path-editor-edges | 90 | 91 | 0.7 | 0 |
| 2026-12-15 01:15 | poly-runner tests | 91 | 91 | 0.3 | 0 |
| 2026-12-15 02:30 | tavern-manager backlog | 91 | 91 | 0.2 | 0 |
| 2026-12-15 03:45 | tavern-manager perf-etc | 91 | 92 | 0.3 | 0 |
| 2026-12-15 05:00 | bsh-companion backlog | 92 | 92 | 0.5 | 0 |
| 2026-12-15 06:15 | bsh-companion perf-etc | 92 | 92 | 0.1 | 0 |
| 2026-12-15 07:30 | lifebrained backlog | 92 | 92 | 0.3 | 0 |
| 2026-12-15 08:45 | lifebrained perf-etc | 92 | 93 | 0.2 | 0 |
| 2026-12-15 10:00 | portent-companion backlog | 93 | 93 | 0.3 | 0 |
| 2026-12-15 15:00 | portent-companion perf-etc | 93 | 93 | 0.3 | 0 |
| 2026-12-15 17:30 | poly-runner backlog | 93 | 94 | 1 | 0 |

### Old efficiency by nights
The blended efficiency used until 2026-12-12 (0.4 x own + 0.6 x the benchmark's Result, less time points), kept for the record.
- 2026-12-12: bsh-companion backlog 69 (33 min, own 60), bsh-companion perf-etc 68 (21 min, own 72), lifebrained backlog 82 (5 min, own 85), lifebrained perf-etc 82 (16 min, own 78), poly-runner backlog 76 (180 min, own 55), poly-runner bugs 76 (37 min, own 78), poly-runner perf 67 (46 min, own 62), poly-runner gameplay-edges 65 (13 min, own 70), poly-runner path-editor-edges 77 (2 min, own 88), poly-runner tests 80 (32 min, own 80), tavern-manager backlog 59 (1 min, own 80), tavern-manager tests 79 (4 min, own 85), tavern-manager perf-etc 79 (2 min, own 85), tavern-manager docs 76 (8 min, own 78)

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison.

**2026-12-15 20:00.** Checks scored: 9 per project. Change since 2026-12-14 23:45: all five 8/9 -> 7/9 (Tavern 8/9 -> 7/9). Rule counts: Lifebrained 27, Poly 27, BSH 26, Tavern 25, Portent 27. Ricky's answers: 6 applied (Lifebrained 1, Poly 1, BSH 1, Portent 2, Tavern 1); 1 left for the Tavern backlog sweep (`sweep-stats.py new` printing HISTORY lines); 6 answers in all repos stay marked Needs a session. Portent's pushes to `main` and `next` were not copied to GitHub.

### Failing and warning checks
**Lifebrained (7/9)**
- HANDOFF.md, warn: says version 8.4 (`lifebrained-v12`); 8.5 (`lifebrained-v13`) was published 11:37.
- HISTORY.md, warn: `a2842bb` (handoff trim, 18:49) adds no line.

**Poly Runner (7/9)**
- HANDOFF.md, warn: the newest publish it lists is v218.8; v218.12 and v218.13 are live.
- HISTORY.md, warn: `8e93f7e` (handoff trim, 18:49) adds no line.

**BSH Companion (7/9)**
- HANDOFF.md, warn: misses 8.4; Next steps still give `bloodsoup-v71` to the next release, and it is live.
- HISTORY.md, warn: `5d01af6` (handoff trim, 18:49) adds no line.

**Tavern (7/9)**
- HANDOFF.md, warn: says the 2026-12-14 readout work is not on `main`; the 2026-12-15 11:35 publish put it there.
- HISTORY.md, warn: `6dc4822` (handoff trim, 18:49) adds no line.

**Portent Companion (7/9)**
- HANDOFF.md, fail: work published as version 6 (18:50) still "unpublished", Next step 1 still says to publish it; 40 lines.
- HISTORY.md, warn: `bc891d7` and three HANDOFF-only commits (18:35 to 18:43) add no line of their own.

All passed elsewhere: every CLAUDE.md within 22 to 28 rules and naming only files that exist; BACKLOG.md entries in form with no duplicates; no HISTORY.md lost a line; SWEEPS.md tables match their sweep files; the Dials-tab wording and Portent's `tests/guideui.js` are fixed.

### Comparison of the shared rules
No CLAUDE.md changed since the last run.
- Session economy, "Unattended: write the question in the report...": BSH, Poly and Portent have the sentence, Lifebrained and Tavern don't: drift.
- Docs: Poly Runner adds GLOSSARY and `audit-notes.md`: intended. HISTORY start dates differ: intended. Lifebrained "The nightly sweep adds its own line" (singular): drift.
- Testing: each project's own checks: intended.
- Shipping: version and `CACHE` names, SQL file names and Poly's labels: intended. Portent "unless asked", the others "unless he asks": harmless drift.
- Rules maintenance: the same.

### Best example of each doc
- CLAUDE.md: Portent Companion. 27 rules in the shared set, adapted cleanly.
- HANDOFF.md: Lifebrained. Short, readable entries; only the version is behind.
- BACKLOG.md: Lifebrained. Few entries, answers under each question.
- HISTORY.md: Poly Runner. Every change of a busy day has its line.
- ARCHITECTURE.md: Lifebrained. Took in the new fonts and offline behaviour the same day.
- README.md: BSH Companion. A section per feature, with the SQL re-runs said.
- Sweep docs: Poly Runner. Six sweeps, table and files agreeing.

Recommendation questions tonight: Lifebrained 1, Poly Runner 1, BSH Companion 1, Portent Companion 1, Tavern 1 (plus 1 efficiency).
