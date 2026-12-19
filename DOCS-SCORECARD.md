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
| 2026-12-18 09:20 | 8/9 | 8/9 | 8/9 | 7/9 | 8/9 | Tavern HANDOFF.md is 40 lines (rule: under 40); the benchmark itself did not run 12-16 to 12-18 (three code-1 runs while sweeps were paused) |
| 2026-12-18 23:12 | 8/9 | 8/9 | 8/9 | 7/9 | 8/9 | Tavern HANDOFF.md Next step 2 (hand-run sweep check, due 12-18) looks done; HISTORY.md lines missing for 7 days of non-sweep commits in every repo |

## Sweep efficiency
Each nightly sweep's stats, from `tools/sweep-stats.py trends` over "Stats by nights" (SWEEP-DOCS.md, Sweep efficiency): each cell is the average over all its nights, then the trend (the mean of the last 7 nights less the 7 before; none under 8 nights). Own: the sweep's own score; Stat: the stat score (the script's header has the formula); Gap: own less stat. Rebuilt each night.

| Sweep | Nights | Own | Stat | Gap | Min | Turns | Tokens k | Cost $ | Commits | Lines | Impact |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bsh-companion backlog | 9 | 75 +0 | 94 +16 | -17 -31 | 10 -10 | 52 -10 | 4173 -1417 | 1.56 -0.83 | 5 +0 | 164 +30 | 2.8 +0.9 |
| bsh-companion perf-etc | 9 | 85 +6 | 74 -6 | 12 +5 | 4 -9 | 23 -13 | 1275 -674 | 0.72 -0.48 | 3 -2 | 56 -35 | 1.8 -0.3 |
| lifebrained backlog | 9 | 86 -1 | 78 -2 | 8 +0 | 4 +0 | 24 -5 | 1380 -350 | 0.83 -0.52 | 4 +0 | 132 -57 | 2.0 +0.0 |
| lifebrained perf-etc | 9 | 84 +11 | 72 -32 | 13 +44 | 5 -11 | 21 -15 | 1128 -1032 | 0.67 -0.75 | 3 +0 | 109 -74 | 1.6 -1.6 |
| poly-runner backlog | 9 | 82 +0 | 96 -5 | -14 +5 | 10 -1 | 44 -2 | 3916 +406 | 1.44 -0.68 | 7 +3 | 201 +22 | 2.9 -0.1 |
| poly-runner bugs | 8 | 79 | 73 | 7 | 11 -32 | 29 -32 | 2234 -2384 | 1.08 -1.15 | 3 -2 | 131 +28 | 1.7 |
| poly-runner gameplay-edges | 8 | 69 -1 | 83 | -14 | 14 +1 | 37 -3 | 3037 +433 | 1.26 -0.41 | 2 -2 | 93 +10 | 2.3 |
| poly-runner path-editor-edges | 8 | 76 -14 | 79 | -5 | 6 +4 | 31 +7 | 2274 +808 | 1.09 -0.04 | 3 +1 | 82 +43 | 2.1 |
| poly-runner perf | 8 | 77 +17 | 76 | 3 | 12 -41 | 26 -19 | 1716 -1187 | 0.89 -0.73 | 3 -6 | 70 -116 | 1.9 |
| poly-runner tests | 8 | 80 -1 | 82 | -3 | 16 -33 | 33 -21 | 1933 -1256 | 0.94 -0.66 | 3 -4 | 101 -111 | 2.1 |
| portent-companion backlog | 7 | 90 | 80 | 10 | 1 | 17 | 828 | 0.44 | 5 | 60 | 2.0 |
| portent-companion perf-etc | 7 | 84 | 63 | 12 | 2 | 18 | 914 | 0.47 | 3 | 50 | 1.6 |
| tavern-manager backlog | 9 | 83 +4 | 76 -4 | 1 | 4 -1 | 25 -4 | 1654 +353 | 0.92 -0.24 | 5 +0 | 191 +77 | 2.1 +0.1 |
| tavern-manager docs | 9 | 72 | 69 | -9 | 4 -2 | 34 -4 | 2697 -483 | 1.41 -0.91 | 1 -2 | 135 +0 | 1.7 |
| tavern-manager perf-etc | 8 | 82 | 63 | 10 | 2 -1 | 14 -2 | 686 -11 | 0.51 -0.26 | 3 -1 | 86 -37 | 1.4 |
| All (night totals; scores and impact: means) | 9 | 80 +5 | 78 | 3 | 99 -39 | 395 +157 | 27601 +10366 | 13.19 +2.82 | 50 +27 | 1573 +810 | 2.0 |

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
| 2026-12-15 20:00 | tavern-manager docs | ok | 80 | 4 | 31 | 2154 | 29 | 0.97 | 1 | 3 | 144 | 2 |
| 2026-12-16 | tavern-manager backlog | ok | 83 | 2 | 18 | 1123 | 14 | 0.46 | 4 | 7 | 97 | 2 |
| 2026-12-16 00:00 | poly-runner bugs | ok | - | 21 | 27 | 1912 | 21 | 0.82 | 4 | 9 | 475 | 2 |
| 2026-12-16 01:15 | poly-runner perf | ok | 80 | 5 | 20 | 1473 | 20 | 0.80 | 2 | 9 | 141 | 2 |
| 2026-12-16 02:30 | poly-runner gameplay-edges | ok | 70 | 14 | 37 | 2705 | 29 | 1.07 | 2 | 10 | 104 | 3 |
| 2026-12-16 03:45 | poly-runner path-editor-edges | ok | 70 | 3 | 30 | 1888 | 18 | 0.75 | 2 | 7 | 86 | 2 |
| 2026-12-16 05:00 | poly-runner tests | ok | 78 | 9 | 27 | 1861 | 23 | 0.80 | 2 | 7 | 111 | 2 |
| 2026-12-16 06:15 | tavern-manager backlog | ok | 82 | 6 | 30 | 2726 | 34 | 1.17 | 6 | 11 | 269 | 2 |
| 2026-12-16 07:30 | tavern-manager perf-etc | ok | 80 | 2 | 15 | 902 | 14 | 0.50 | 4 | 12 | 250 | 2 |
| 2026-12-16 08:45 | bsh-companion backlog | ok | 75 | 12 | 51 | 5062 | 42 | 1.31 | 7 | 17 | 371 | 3 |
| 2026-12-16 10:00 | bsh-companion perf-etc | ok | 80 | 5 | 24 | 1272 | 24 | 0.66 | 5 | 12 | 153 | 2 |
| 2026-12-16 10:40 | lifebrained backlog | ok | 80 | 7 | 26 | 1484 | 18 | 0.54 | 4 | 7 | 118 | 1 |
| 2026-12-16 12:00 | lifebrained perf-etc | ok | 82 | 3 | 22 | 1266 | 20 | 0.53 | 6 | 13 | 136 | 2 |
| 2026-12-16 20:30 | poly-runner backlog | ok | 85 | 1 | 18 | 942 | 9 | 0.35 | 6 | 9 | 83 | 2 |
| 2026-12-17 18:00 | bsh-companion backlog | ok | 80 | 3 | 55 | 4174 | 26 | 0.93 | 7 | 19 | 234 | 3 |
| 2026-12-17 18:15 | bsh-companion perf-etc | ok | 85 | 0 | 11 | 431 | 4 | 0.18 | 3 | 2 | 17 | 1 |
| 2026-12-17 18:30 | lifebrained backlog | ok | 85 | 1 | 17 | 777 | 9 | 0.29 | 4 | 6 | 107 | 2 |
| 2026-12-17 18:45 | lifebrained perf-etc | ok | 88 | 1 | 12 | 467 | 4 | 0.20 | 3 | 6 | 44 | 2 |
| 2026-12-17 19:00 | portent-companion backlog | ok | 92 | 0 | 12 | 459 | 4 | 0.20 | 3 | 5 | 26 | 2 |
| 2026-12-17 19:15 | portent-companion perf-etc | cap | - | 0 | - | - | - | - | 0 | 0 | 0 | 0 |
| 2026-12-17 21:45 | portent-companion perf-etc | ok | 85 | 1 | 20 | 879 | 5 | 0.27 | 3 | 2 | 18 | 1 |
| 2026-12-17 22:00 | poly-runner backlog | ok | 85 | 3 | 46 | 3183 | 23 | 0.78 | 11 | 17 | 161 | 3 |
| 2026-12-17 22:15 | poly-runner bugs | ok | 80 | 0 | 13 | 761 | 5 | 0.31 | 3 | 3 | 15 | 1 |
| 2026-12-17 22:30 | poly-runner perf | ok | 85 | 0 | 13 | 595 | 3 | 0.23 | 2 | 3 | 19 | 1 |
| 2026-12-17 22:45 | poly-runner gameplay-edges | ok | 60 | 1 | 16 | 703 | 7 | 0.27 | 3 | 8 | 75 | 2 |
| 2026-12-17 23:00 | poly-runner path-editor-edges | ok | 80 | 1 | 15 | 926 | 6 | 0.35 | 5 | 7 | 52 | 2 |
| 2026-12-17 23:15 | poly-runner tests | ok | 88 | 7 | 19 | 987 | 11 | 0.36 | 3 | 6 | 104 | 2 |
| 2026-12-17 23:30 | tavern-manager backlog | code 1 | - | 1 | 11 | 422 | 3 | 0.19 | 3 | 2 | 19 | 1 |
| 2026-12-17 23:45 | tavern-manager perf-etc | code 1 | - | 0 | 1 | 0 | 0 | 0.00 | 0 | 0 | 0 | 0 |
| 2026-12-18 00:00 | tavern-manager docs | code 1 | - | 0 | 1 | 0 | 0 | 0.00 | 0 | 0 | 0 | 0 |
| 2026-12-18 09:20 | tavern-manager docs | ok | 30 | 4 | 31 | 2052 | 18 | 0.73 | 1 | 3 | 222 | 2 |
| 2026-12-18 09:36 | portent-companion backlog | ok | 95 | 2 | 21 | 999 | 7 | 0.36 | 6 | 6 | 38 | 1 |
| 2026-12-18 10:24 | portent-companion perf-etc | ok | 85 | 2 | 16 | 683 | 5 | 0.27 | 5 | 3 | 24 | 2 |
| 2026-12-18 11:12 | poly-runner backlog | ok | 85 | 1 | 16 | 746 | 6 | 0.32 | 5 | 6 | 44 | 3 |
| 2026-12-18 12:00 | poly-runner bugs | ok | 85 | 0 | 14 | 822 | 5 | 0.42 | 3 | 3 | 15 | 1 |
| 2026-12-18 14:24 | poly-runner perf | ok | 85 | 1 | 14 | 624 | 4 | 0.29 | 3 | 2 | 14 | 1 |
| 2026-12-18 15:12 | poly-runner gameplay-edges | ok | 75 | 1 | 14 | 754 | 6 | 0.37 | 3 | 5 | 38 | 2 |
| 2026-12-18 16:00 | poly-runner path-editor-edges | ok | 70 | 1 | 17 | 907 | 7 | 0.42 | 4 | 4 | 51 | 1 |
| 2026-12-18 16:48 | poly-runner tests | ok | 78 | 10 | 23 | 1104 | 10 | 0.41 | 3 | 5 | 58 | 2 |
| 2026-12-18 17:36 | tavern-manager backlog | ok | 80 | 0 | 10 | 404 | 5 | 0.26 | 3 | 3 | 27 | 1 |
| 2026-12-18 18:24 | tavern-manager perf-etc | ok | 85 | 0 | 9 | 330 | 4 | 0.22 | 3 | 2 | 16 | 1 |
| 2026-12-18 19:12 | bsh-companion backlog | ok | 80 | 2 | 37 | 2411 | 18 | 0.73 | 4 | 12 | 99 | 2 |
| 2026-12-18 20:00 | bsh-companion perf-etc | ok | 90 | 0 | 10 | 378 | 3 | 0.22 | 3 | 2 | 18 | 1 |
| 2026-12-18 20:48 | lifebrained backlog | ok | 85 | 2 | 16 | 761 | 8 | 0.37 | 6 | 6 | 80 | 1 |
| 2026-12-18 21:36 | lifebrained perf-etc | ok | 90 | 0 | 9 | 312 | 3 | 0.18 | 3 | 2 | 15 | 1 |
| 2026-12-18 22:24 | portent-companion backlog | ok | 85 | 0 | 15 | 703 | 6 | 0.31 | 5 | 4 | 30 | 2 |

## Backlog trends
Each repo's open questions ("Nightly Sweep Questions") and open items in BACKLOG.md at the end of each night's run, and how many of each the run added and removed: the average over all nights, then the trend (the last 7 nights less the 7 before). From `tools/sweep-stats.py backlog-trends` over "Backlog by nights"; rebuilt each night.

| Repo | Nights | Questions | Items | Q added | Q removed | Items added | Items removed |
|---|---|---|---|---|---|---|---|
| bsh-companion | 8 | 6 +7 | 17 +0 | 3 +4 | 3 +3 | 4 +5 | 4 +4 |
| lifebrained | 8 | 4 +4 | 2 -5 | 3 +3 | 3 +3 | 0 +0 | 1 +1 |
| poly-runner | 8 | 9 +10 | 64 -17 | 8 +9 | 8 +10 | 8 +9 | 12 +14 |
| portent-companion | 8 | 2 +2 | 1 +1 | 2 +2 | 1 +2 | 0 +0 | 0 +0 |
| tavern-manager | 8 | 10 +11 | 17 -4 | 5 +6 | 4 +4 | 4 +2 | 4 +5 |
| All (night totals) | 8 | 30 +35 | 101 -25 | 20 +23 | 19 +22 | 16 +16 | 21 +24 |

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
| 2026-12-15 | bsh-companion | 12 | 17 | 3 | 5 | 5 | 0 |
| 2026-12-15 | lifebrained | 6 | 0 | 1 | 1 | 0 | 0 |
| 2026-12-15 | poly-runner | 10 | 51 | 6 | 7 | 0 | 12 |
| 2026-12-15 | portent-companion | 2 | 1 | 2 | 3 | 0 | 0 |
| 2026-12-15 | tavern-manager | 11 | 15 | 2 | 7 | 1 | 0 |
| 2026-12-16 | bsh-companion | 5 | 21 | 4 | 9 | 6 | 3 |
| 2026-12-16 | lifebrained | 5 | 2 | 4 | 5 | 2 | 0 |
| 2026-12-16 | poly-runner | 10 | 47 | 9 | 9 | 3 | 7 |
| 2026-12-16 | portent-companion | 2 | 1 | 0 | 0 | 0 | 0 |
| 2026-12-16 | tavern-manager | 6 | 17 | 3 | 5 | 1 | 4 |
| 2026-12-17 | bsh-companion | 3 | 21 | 2 | 4 | 4 | 4 |
| 2026-12-17 | lifebrained | 1 | 0 | 0 | 4 | 0 | 2 |
| 2026-12-17 | poly-runner | 2 | 46 | 1 | 9 | 7 | 8 |
| 2026-12-17 | portent-companion | 1 | 1 | 0 | 1 | 0 | 0 |
| 2026-12-17 | tavern-manager | 6 | 18 | 0 | 0 | 0 | 0 |

## Progress trends
The work the sweeps do each night, per repo: items completed in the run, Ricky's answers since the night before, and the contributions from the sweeps' own `Counts:` lines (built + added + asked + resolved + own; own = changes on their own, never on the backlog); each its average a night (with the trend once there are 8 nights) and last night's. From `tools/sweep-stats.py progress-trends` over "Progress by nights"; rebuilt each night. The Docs page's Trends tab shows it as the readout, with the efficiency health HUD.

| Repo | Nights | Completed | Completed last | Answered | Answered last | Contributions | Contributions last | Own | Own last |
|---|---|---|---|---|---|---|---|---|---|
| bsh-companion | 8 | 3.5 +4.0 | 4 | 3.4 +3.9 | 4 | 12.2 | 7 | 1.0 | 0 |
| lifebrained | 8 | 1.6 +1.9 | 4 | 3.0 +3.4 | 4 | 7.4 | 5 | 1.0 | 0 |
| poly-runner | 8 | 11.2 +12.9 | 10 | 9.5 +10.9 | 9 | 27.4 | 15 | 5.0 | 4 |
| portent-companion | 8 | 1.0 +1.1 | 1 | 2.1 +2.4 | 0 | 5.5 | 1 | 1.5 | 0 |
| tavern-manager | 8 | 4.4 +5.0 | 0 | 5.5 +6.3 | 2 | 19.8 | - | 1.2 | - |
| All (night totals) | 8 | 21.8 +24.9 | 19 | 23.5 +26.9 | 19 | 84.0 | - | 12.3 | - |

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
| 2026-12-15 | bsh-companion | 0 | 3 | 3 | 5 | 2 | 0 | 0 |
| 2026-12-15 | lifebrained | 0 | 6 | 0 | 0 | 0 | 0 | 1 |
| 2026-12-15 | poly-runner | 12 | 7 | 12 | 0 | 5 | 0 | 2 |
| 2026-12-15 | portent-companion | 1 | 4 | 1 | 0 | 1 | 0 | 2 |
| 2026-12-15 | tavern-manager | 0 | 2 | 4 | 0 | 6 | 0 | 2 |
| 2026-12-16 | bsh-companion | 3 | 1 | 7 | 2 | 4 | 0 | 0 |
| 2026-12-16 | lifebrained | 0 | 1 | 3 | 0 | 4 | 0 | 3 |
| 2026-12-16 | poly-runner | 9 | 4 | 11 | 1 | 7 | 0 | 2 |
| 2026-12-16 | portent-companion | 0 | 1 | - | - | - | - | - |
| 2026-12-16 | tavern-manager | 4 | 4 | 7 | 1 | 4 | 0 | 0 |
| 2026-12-17 | bsh-companion | 4 | 4 | 4 | 0 | 2 | 1 | 0 |
| 2026-12-17 | lifebrained | 4 | 4 | 4 | 0 | 0 | 1 | 0 |
| 2026-12-17 | poly-runner | 10 | 9 | 10 | 0 | 1 | 0 | 4 |
| 2026-12-17 | portent-companion | 1 | 0 | 1 | 0 | 0 | 0 | 0 |
| 2026-12-17 | tavern-manager | 0 | 2 | - | - | - | - | - |

## Usage trends
The weekly usage limit (seven-day percent) per day, midnight to midnight (Chicago): what the sweeps themselves used (each from its own session's first and last reading), what other use took before and between them (interactive sessions, chat), and the week's percent at the end of the day; then the averages and trends over the days that are over (today is "(so far)"). Goal: sweeps about 12% a day, 85% a week (Ricky, 2026-12-12); the health HUD judges it per day. From `tools/sweep-stats.py usage-trends` over "Usage by nights"; rebuilt each run.

| Day | Sweeps | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|
| 2026-12-11 | 1 | 1 | - | 5 |
| 2026-12-12 | 13 | 12 | 13 | 30 |
| 2026-12-12 run 2 | 13 | 10 | 5 | 45 |
| 2026-12-13 | 22 | 15.1 | 20 | 77 |
| 2026-12-14 | 19 | 12.7 | 1 | 90 |
| 2026-12-15 | 12 | 4.8 | 1 | 95 |
| 2026-12-16 | 13 | 3.7 | 2 | 100 |
| 2026-12-17 | 15 | 0 | 0 | 100 |
| 2026-12-18 (so far) | 17 | 4.4 | 2 | 4 |
| Average (trend) | 8 | 7 +7 | 6 | 68 +72 |

### Usage by cycles
The same per round of the sweep cycle (every sweep but the docs benchmark once; before the cycle, each night was one): its first and last run, hours to the next round's start, the sweeps' total, other use and the week at its end. The docs benchmark runs once a day, so its own use counts per day only. The round still going is "(so far)" and out of the averages. From `tools/sweep-stats.py usage-cycles`; rebuilt each run (Ricky, 2026-12-13).

| Cycle | Last run | Sweeps | Hours | Sweeps % | Other use % | Week at end % |
|---|---|---|---|---|---|---|
| 2026-12-12 | 2026-12-12 | 12 | - | 11 | 13 | 30 |
| 2026-12-12 run 2 | 2026-12-12 run 2 | 12 | - | 7 | 5 | 45 |
| 2026-12-13 00:45 | 2026-12-13 15:00 | 14 | 15.5 | 9.7 | 17 | 71 |
| 2026-12-13 16:15 | 2026-12-14 08:45 | 14 | 17.8 | 8.5 | 3 | 81 |
| 2026-12-14 10:00 | 2026-12-15 03:45 | 14 | 19.0 | 8.7 | 1 | 92 |
| 2026-12-15 05:00 | 2026-12-16 07:30 | 14 | 27.8 | 6.4 | 3 | 100 |
| 2026-12-16 08:45 | 2026-12-16 12:00 | 4 | - | 0 | 0 | 100 |
| 2026-12-16 | 2026-12-16 | 1 | - | 0 | 0 | 100 |
| 2026-12-16 20:30 | 2026-12-17 19:15 | 7 | 25.2 | 0 | 0 | 100 |
| 2026-12-17 21:45 | 2026-12-18 09:36 | 10 | 12.7 | 0.4 | 1 | 1 |
| 2026-12-18 10:24 (so far) | 2026-12-18 22:24 | 14 | - | 3.4 | 1 | 4 |
| Average (trend) |  | 10 | 19.7 | 5 -6 | 4 -11 | 72 +33 |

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
| 2026-12-15 20:00 | tavern-manager docs | 95 | 95 | 0.6 | 1 |
| 2026-12-16 00:00 | poly-runner bugs | 97 | 97 | 0.5 | 2 |
| 2026-12-16 01:15 | poly-runner perf | 97 | 98 | 0.5 | 0 |
| 2026-12-16 02:30 | poly-runner gameplay-edges | 98 | 98 | 0.6 | 0 |
| 2026-12-16 03:45 | poly-runner path-editor-edges | 98 | 99 | 0.5 | 0 |
| 2026-12-16 05:00 | poly-runner tests | 99 | 99 | 0.5 | 0 |
| 2026-12-16 06:15 | tavern-manager backlog | 99 | 99 | 0.7 | 0 |
| 2026-12-16 07:30 | tavern-manager perf-etc | 99 | 100 | 0.4 | 0 |
| 2026-12-16 08:45 | bsh-companion backlog | 100 | 100 | 0 | 0 |
| 2026-12-16 10:00 | bsh-companion perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-16 10:40 | lifebrained backlog | 100 | 100 | 0 | 0 |
| 2026-12-16 12:00 | lifebrained perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-16 | tavern-manager backlog | 100 | 100 | 0 | 0 |
| 2026-12-16 20:30 | poly-runner backlog | 100 | 100 | 0 | 0 |
| 2026-12-17 18:00 | bsh-companion backlog | 100 | 100 | 0 | 0 |
| 2026-12-17 18:15 | bsh-companion perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-17 18:30 | lifebrained backlog | 100 | 100 | 0 | 0 |
| 2026-12-17 18:45 | lifebrained perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-17 19:00 | portent-companion backlog | 100 | 100 | 0 | 0 |
| 2026-12-17 19:15 | portent-companion perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-17 21:45 | portent-companion perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-17 22:00 | poly-runner backlog | 100 | 100 | 0 | 0 |
| 2026-12-17 22:15 | poly-runner bugs | 100 | 100 | 0 | 0 |
| 2026-12-17 22:30 | poly-runner perf | 100 | 100 | 0 | 0 |
| 2026-12-17 22:45 | poly-runner gameplay-edges | 100 | 100 | 0 | 0 |
| 2026-12-17 23:00 | poly-runner path-editor-edges | 100 | 100 | 0 | 0 |
| 2026-12-17 23:15 | poly-runner tests | 100 | 100 | 0 | 0 |
| 2026-12-17 23:30 | tavern-manager backlog | 100 | 100 | 0 | 0 |
| 2026-12-17 23:45 | tavern-manager perf-etc | 100 | 100 | 0 | 0 |
| 2026-12-18 00:00 | tavern-manager docs | 100 | 100 | 0 | 0 |
| 2026-12-18 09:20 | tavern-manager docs | 0 | 0 | 0.6 | 0 |
| 2026-12-18 09:36 | portent-companion backlog | 1 | 1 | 0.4 | 1 |
| 2026-12-18 10:24 | portent-companion perf-etc | 1 | 1 | 0.2 | 0 |
| 2026-12-18 11:12 | poly-runner backlog | 1 | 1 | 0.3 | 0 |
| 2026-12-18 12:00 | poly-runner bugs | 1 | 1 | 0.4 | 0 |
| 2026-12-18 14:24 | poly-runner perf | 1 | 2 | 0.1 | 0 |
| 2026-12-18 15:12 | poly-runner gameplay-edges | 2 | 2 | 0.3 | 0 |
| 2026-12-18 16:00 | poly-runner path-editor-edges | 2 | 2 | 0.3 | 0 |
| 2026-12-18 16:48 | poly-runner tests | 2 | 2 | 0.3 | 0 |
| 2026-12-18 17:36 | tavern-manager backlog | 2 | 2 | 0.2 | 0 |
| 2026-12-18 18:24 | tavern-manager perf-etc | 2 | 3 | 0.1 | 0 |
| 2026-12-18 19:12 | bsh-companion backlog | 3 | 3 | 0.5 | 0 |
| 2026-12-18 20:00 | bsh-companion perf-etc | 3 | 3 | 0.2 | 0 |
| 2026-12-18 20:48 | lifebrained backlog | 3 | 3 | 0.2 | 0 |
| 2026-12-18 21:36 | lifebrained perf-etc | 3 | 3 | 0.1 | 0 |
| 2026-12-18 22:24 | portent-companion backlog | 4 | 4 | 0.2 | 1 |

### Old efficiency by nights
The blended efficiency used until 2026-12-12 (0.4 x own + 0.6 x the benchmark's Result, less time points), kept for the record.
- 2026-12-12: bsh-companion backlog 69 (33 min, own 60), bsh-companion perf-etc 68 (21 min, own 72), lifebrained backlog 82 (5 min, own 85), lifebrained perf-etc 82 (16 min, own 78), poly-runner backlog 76 (180 min, own 55), poly-runner bugs 76 (37 min, own 78), poly-runner perf 67 (46 min, own 62), poly-runner gameplay-edges 65 (13 min, own 70), poly-runner path-editor-edges 77 (2 min, own 88), poly-runner tests 80 (32 min, own 80), tavern-manager backlog 59 (1 min, own 80), tavern-manager tests 79 (4 min, own 85), tavern-manager perf-etc 79 (2 min, own 85), tavern-manager docs 76 (8 min, own 78)

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison.

**2026-12-18 23:12.** Checks scored: 9 per project. Change since 2026-12-18 09:20: no score moved (Lifebrained 8, Poly Runner 8, BSH 8, Tavern 7, Portent 8). Rule counts: Lifebrained 27, Poly 27, BSH 26, Tavern 25, Portent 27. Ricky's answers: 2 applied in Tavern (HANDOFF.md back to 39 lines; SWEEP-DOCS.md says `sweep close` writes the HISTORY.md line); 2 marked `Needs a session` (Poly Runner Q: notation move, which changes another repo; the docs cleanup session Ricky starts). Scores are after those commits. Recommendation questions: Tavern 1 (plus 1 efficiency).

### Failing and warning checks
**Lifebrained (8/9)**
- HISTORY.md, warn: `c4c42ae`, `3813adb` (sweep report commits) and HANDOFF/test-only commits of 12-12 and 12-15 have no line of their own.

**Poly Runner (8/9)**
- HISTORY.md, warn: 17 non-merge commits in 7 days listed without a line, most sweep report/state commits (sweeps' lines come from `sweep close`).

**BSH Companion (8/9)**
- HISTORY.md, warn: `93e7516`, `922a0d5` (test fixes), a service worker commit of 12-12 and report commits have no line.

**Tavern (7/9)**
- HANDOFF.md, warn: Next step 2 (Friday 12-18 hand-run sweep check) looks done; the 40-line overrun was fixed tonight.
- HISTORY.md, warn: `cc28b84` and six HANDOFF-only commits (12-12 to 12-15) have no line.

**Portent Companion (8/9)**
- HISTORY.md, warn: `fca1765`, `d1a50d1` and HANDOFF-only commits have no line.

All passed elsewhere: CLAUDE.md within 22 to 28 rules, no named file missing; BACKLOG.md in form, no duplicates; ARCHITECTURE.md versions match; SWEEPS.md tables match their sweep files; HANDOFF and ARCHITECTURE agree on version everywhere; every HANDOFF updated within a day of its newest `next` commit.

### Comparison of the shared rules
No CLAUDE.md changed since the last run.
- Session economy "Ambiguous requirements": reworded in Poly, BSH and Portent: harmless drift.
- Docs: Poly adds GLOSSARY: intended. "Read HANDOFF.md first" and HISTORY.md bullets reworded in four repos (start dates, repo-specific files): mostly intended; Portent's BACKLOG.md bullet reworded: drift.
- Testing: each project's own checks: intended.
- Shipping: BSH, Lifebrained and Portent reword "Work on `next`" and "A push that makes a release" for their version and `CACHE` names: intended. Poly has its own release wording and lacks the docs-only and unpublished-work bullets as written here: drift to check.
- Rules maintenance: identical.

### Best example of each doc
- CLAUDE.md: Portent Companion. 27 rules, shared set adapted cleanly.
- HANDOFF.md: Lifebrained. Short entries, version and cache current.
- BACKLOG.md: Lifebrained. Two entries, answers under each question.
- HISTORY.md: Poly Runner. A line for most changes of a busy day.
- ARCHITECTURE.md: Lifebrained. Names only files that exist and matches the code.
- README.md: BSH Companion. A section per feature, SQL re-runs said.
- Sweep docs: Poly Runner. Six sweeps, table and files agreeing.

Recommendation questions tonight: Tavern 1 (plus 1 efficiency); the other four repos 0.
