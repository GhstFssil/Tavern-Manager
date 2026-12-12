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
| 2026-12-12 | 8/9 | 8/9 | 7/9 | 6/9 | BSH Companion HANDOFF.md Next steps still say merge `Nightly-backlog` and publish 8 / `bloodsoup-v65`; 7.3 / `bloodsoup-v67` shipped this morning |

## Sweep efficiency
Each nightly sweep's stats, from `tools/sweep-stats.py trends` over "Stats by nights" (SWEEP-DOCS.md, Sweep efficiency): each cell is the average over all its nights, then the trend (the mean of the last 7 nights less the 7 before; none under 8 nights). Own: the sweep's own score; Stat: the stat score (the script's header has the formula); Gap: own less stat. Rebuilt each night.

(Filled in from the first night with Impact judged.)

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

## Backlog trends
Each repo's open questions ("Nightly Sweep Questions") and open items in BACKLOG.md at the end of each night's run, and how many of each the run added and removed: the average over all nights, then the trend (the last 7 nights less the 7 before). From `tools/sweep-stats.py backlog-trends` over "Backlog by nights"; rebuilt each night.

| Repo | Nights | Questions | Items | Q added | Q removed | Items added | Items removed |
|---|---|---|---|---|---|---|---|
| bsh-companion | 2 | 2 | 18 | 2 | 0 | 2 | 0 |
| lifebrained | 2 | 2 | 4 | 2 | 0 | 0 | 2 |
| poly-runner | 2 | 6 | 75 | 6 | 4 | 1 | 6 |
| tavern-manager | 2 | 4 | 18 | 4 | 0 | 1 | 3 |
| All (night totals) | 2 | 14 | 115 | 14 | 4 | 4 | 10 |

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

### Old efficiency by nights
The blended efficiency used until 2026-12-12 (0.4 x own + 0.6 x the benchmark's Result, less time points), kept for the record.
- 2026-12-12: bsh-companion backlog 69 (33 min, own 60), bsh-companion perf-etc 68 (21 min, own 72), lifebrained backlog 82 (5 min, own 85), lifebrained perf-etc 82 (16 min, own 78), poly-runner backlog 76 (180 min, own 55), poly-runner bugs 76 (37 min, own 78), poly-runner perf 67 (46 min, own 62), poly-runner gameplay-edges 65 (13 min, own 70), poly-runner path-editor-edges 77 (2 min, own 88), poly-runner tests 80 (32 min, own 80), tavern-manager backlog 59 (1 min, own 80), tavern-manager tests 79 (4 min, own 85), tavern-manager perf-etc 79 (2 min, own 85), tavern-manager docs 76 (8 min, own 78)

## Declined
Recommendations Ricky said no to; the benchmark never raises them again (SWEEP-DOCS.md). Kept across nights.
- 2026-12-07: Lifebrained, README.md: adding Pattern View and the week-start setting to the feature list (asked 2026-12-06 and 2026-12-07).

## Latest night
Overwritten each night: every failing and warning check, by project, with its evidence, then the cross-project comparison and the numbered recommendations.

**2026-12-12 (09:34, second run: the 03:40 run stopped at once on the usage limit, and the Tavern sweeps ran after 09:00).** Checks scored: 9 per project now (Economy is scored, and Lifebrained has sweeps), against 8 (7) before. Change since 2026-12-11: Lifebrained 7/7 -> 8/9, Poly Runner 7/8 -> 8/9, BSH Companion 6/8 -> 7/9, Tavern 5/8 -> 6/9. Rule counts: Lifebrained 27, Poly 27, BSH 26, Tavern 25. Yesterday's warnings about the nightly timer are gone (`nightly-sweeps.timer` is installed and ran at 0:00); yesterday's recommendations 1, 4, 5 and 6 were not applied, 2 and 3 were overtaken by the docs rewrite, 7 half applied.

### Failing and warning checks
**Tavern (6/9)**
- HISTORY.md, warn: five non-merge commits have no line: 22e4611, e599fbd, 2af8bd8 (2026-12-11, HANDOFF edits; raised yesterday), e232d08 (2026-12-11 16:47, "claude-remote.service runs without approval prompts") and 52fe262 (2026-12-12 08:21, HANDOFF under 40 lines).
- BACKLOG.md, warn: line 10, B5 step 1 still says "first, the landing must serve the latest SQL files, see Ideas"; v9 did that this morning (HANDOFF Done: "B5 step 1 is unblocked") and Ideas is empty.
- Economy, warn: SWEEPS.md, Testing rules, line 67 "A sweep that changes only `.md` files tests nothing." repeats line 66 ("No code changed (only `.md` files, or nothing): no tests."). SWEEPS.md is the longest doc a Tavern sweep reads (about 3,300 words, read by every sweep every night).
- Also seen (not scored): tonight's logs show Poly Runner's backlog sweep ended with code 143 at 01:29 and this benchmark's first run hit the usage limit at 03:40; the Tavern sweeps' minutes (1, 4, 2) look too short for the work, and `/srv/sweeps/nightly` doesn't set `SWEEP_START` yet (HANDOFF In progress: Ricky installs `tools/server/nightly`). HANDOFF Next step 1 (check the first full night) is due now.

**BSH Companion (7/9)**
- HANDOFF.md, fail: Next step 1 ("merge `Nightly-backlog` ...") and 2 ("Next publish is version 8, cache `bloodsoup-v65`") are done or out of date: 7.3 was published 2026-12-12 08:46 (`Nightly-backlog` and `Nightly-perf-etc` merged; `APP_VERSION` 7.3, `CACHE` `bloodsoup-v67`). "Last updated" is 2026-12-11 21:52. In progress still says "BACKLOG.md holds the app-vs-rules mismatch (Bugs)"; Bugs now holds only tonight's failing-test entry. README says 7.3's encounter end needs `campaigns.sql` re-run.
- Cross-doc, warn: HANDOFF's versions (Done: version 7, `bloodsoup-v64`; Next steps: 8 / `bloodsoup-v65`) against the code's 7.3 / `bloodsoup-v67`.

**Lifebrained (8/9)**
- Cross-doc, warn: HANDOFF Gotchas "Version is 7; the next release makes it 8"; the code is 7.2 (`CACHE` `lifebrained-v9`), published 2026-12-12 08:46, and HANDOFF Done doesn't mention it ("Last updated" 2026-12-11 21:52).

**Poly Runner (8/9)**
- ARCHITECTURE.md, warn: Branches and versions still says "The workflow replaces the files of a release with the same label" (yesterday's recommendation 7; the `poly-runner.html` line and GLOSSARY are fixed).
- Also seen (not scored): CLAUDE.md, Project still says `poly-runner.html` is 3.4 MB (it is 6.2 MB). HANDOFF Done doesn't list v218.1 (published 2026-12-11 19:20). HISTORY.md has the 2026-12-09 04:21 path-editor-edges line twice (harmless).

All passed: every CLAUDE.md is within 22 to 28 rules and every file, script and command it names exists. Every HANDOFF is under 40 lines with all six sections, and "Last updated" is within a day of the newest `next` commit (Tavern 08:30 vs 09:28; the others 21:52 vs 09:22). HANDOFF.md and BACKLOG.md match on `main` and `next` in all four. Every BACKLOG entry is in the right form (Poly's C261211 One Surface questions and Tavern's B5 step 3 are interactive entries), no duplicates; Lifebrained's and BSH's "Built on Nightly-backlog" are empty after this morning's merges. Every other non-merge commit since 2026-12-05 has its HISTORY.md line (Ricky's own web edits excepted: Lifebrained 3, Poly 2, Tavern 2), and no HISTORY.md lost a line. All four SWEEPS.md tables, slice counts (perf-etc 5 / 11 / 7; Poly 20, 20, 15, 8 slices, 18 parts) and prompts match their SWEEP-*.md files and `/srv/sweeps/nightly`. Hosting address and branches agree in HANDOFF, ARCHITECTURE and README everywhere.

### Comparison of the shared rules
Session economy, Testing and Rules maintenance: unchanged since 2026-12-10.
- Docs, BACKLOG: all four now add "A question or decision for Ricky logged there gives ... `Rec: <answer> (NN%)`" and "(the sweeps write `(CYYMMDD) <tag>: text`)". Same wording everywhere.
- Docs, HISTORY: Lifebrained "The nightly sweep adds its own line every night."; the other three "The nightly sweeps add their own line". Drift: Lifebrained runs two sweeps now. Start dates (2026-11-20, Tavern 2026-11-21) intended.
- Shipping: "Publishing runs no tests (Ricky, 2026-12-11)" and "Nightly-* merges bump one decimal" are the same in all four. Poly now names "the server's release hook" like the others (yesterday's drift fixed); its end-of-session push and tests/tools-only rules stay folded into other bullets (harmless drift, as before). Tavern alone says what the docs benchmark writes to `main` (intended).

### Best example of each doc
- CLAUDE.md: Tavern. 25 rules, every name exists, the sweeps' write scope said once.
- HANDOFF.md: Tavern. Updated this morning with v9, its tests and what it unblocks; nothing done left in Next steps.
- BACKLOG.md: Lifebrained. Eight entries, answers under each question, "Built on Nightly-backlog" emptied at the publish.
- HISTORY.md: BSH Companion. Every commit this week has its line, the sweeps' and the 7.3 publish included.
- ARCHITECTURE.md: Tavern. Every file listed, including v9's `/sql` and `/logs` routes.
- README.md: BSH Companion. A section per feature, and the 7.3 encounter-end change says to re-run `campaigns.sql`.
- Sweep docs: Poly Runner. Six sweeps; table, slice counts and prompt agree with the nightly script.

### Recommendations
1. [fact] BSH Companion, HANDOFF.md: Done, add "Version 7.3 published 2026-12-12 (cache `bloodsoup-v67`): `Nightly-backlog` and `Nightly-perf-etc` merged; `campaigns.sql` must be re-run (SP back to full at encounter end)." Next steps 1 and 2 -> "1. Ricky: re-run `supabase/campaigns.sql` in the Supabase SQL editor (7.3). 2. Next publish is version 8, cache `bloodsoup-v68` (or 7.4 if a `Nightly-*` merge goes to `main` first)." and drop step 3. In progress: drop "the app-vs-rules mismatch (Bugs) and". Update "Last updated".
2. [fact] Lifebrained, HANDOFF.md: Gotchas "Version is 7; the next release makes it 8." -> "Version is 7.2 (cache `lifebrained-v9`); the next whole release makes it 8."; Done, add "2026-12-12: 7.2 published (`Nightly-backlog` and `Nightly-perf-etc` merged)." Update "Last updated".
3. [fact] Tavern, BACKLOG.md line 10, B5 step 1: "(after about a week side by side; first, the landing must serve the latest SQL files, see Ideas, since GitHub is where Ricky gets them until then)" -> "(after about a week side by side; the landing serves the SQL files since v9)".
4. [fact] Tavern, HISTORY.md: append one correcting line, e.g. `- 2026-12-12 HH:MM | main (docs) | HISTORY: lines missing for 22e4611, e599fbd, 2af8bd8, 52fe262 (HANDOFF trims, part count) and e232d08 (claude-remote.service runs without approval prompts)`.
5. [fact] Tavern, SWEEPS.md, Testing rules: delete "- A sweep that changes only `.md` files tests nothing." (the test budget's "No code changed" bullet already says it).
6. [fact] Poly Runner, ARCHITECTURE.md, Branches and versions: "The workflow replaces the files of a release with the same label" -> "The release hook rebuilds the files of a release with the same label".
7. [fact] Poly Runner, HANDOFF.md Done: add "v218.1 (published 2026-12-11): the six `Nightly-*` branches merged." Update "Last updated".
8. [decision] Poly Runner, CLAUDE.md, Project: "(3.4 MB, generated, committed)" -> "(about 6 MB, generated, committed)".
9. [decision] Lifebrained, CLAUDE.md, Docs (HISTORY.md): "The nightly sweep adds its own line every night." -> "The nightly sweeps add their own line every night."
