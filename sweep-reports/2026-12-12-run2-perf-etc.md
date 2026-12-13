# Nightly 2026-12-12 run 2 perf-etc

**Share:** slice 2, the backlog editor and the Nightly Sweep Questions page (`backlog.html`, `backlog.js`, `backlog.css`, `questions.html`, `questions.js`). Setup: `main` and `Nightly-backlog` merged in cleanly; `Nightly-tests` already in.

## Measured (headless Chromium 1280px, mocked Supabase and service; the real BACKLOG.md files, and each repeated 10x for "long")
- Editor, one Move down on Poly Runner's backlog (102 entries, 1770 elements): 151 ms redraw and paint (median of 5). At 10x (1020 entries, 91140 elements, since every entry's "Move to" menu lists every heading): 6.5 s. The whole list is redrawn for each change; the time is layout and paint, not script: building the menu once and copying it changed nothing (149 vs 147 ms), so not kept.
- Editor, replaying 20 unsaved edits on every redraw: 0.27 ms (1 ms at 10x). Not worth changing.
- Questions page, one keystroke in an answer: the four backlogs were parsed 9 times (tab counts, unsaved marks, bar). Model work 0.31 ms (2.6 ms at 10x).

## Built
- `questions.js` `model()`: keeps each repo's parsed backlog with its loaded text (the state object is replaced whenever the text changes: load, save, 409), so nothing is parsed per keystroke.
  - Keystroke handler: 2.9 ms before, 2.4 ms after; at 10x 4.9 ms before, 2.4 ms after. Same page and saved text.
  - Test: `node tests/questions-page-smoke.js .` 34/34 (390px and 1280px, no console errors, answers, Take the Rec, save, 409).

## Economy
- No unused CSS: the classes a grep flags (`lv3`, `lv4`, `dc-todo-*`) are built at runtime.
- `token()`, `api()`, `stop()` and the boot sign-in and dev check with the repo sort are copied in `backlog.js`, `questions.js` and `docs.js`: For Ricky.

## For Ricky
- Editor: redraw only the sections an edit touches instead of the whole list. Gain: most of the 151 ms per edit on Poly Runner's backlog, and it stops growing badly with length; risk: the open editor and section menus drifting out of step. Rec: yes, guarded by the backlog page test (60%). `backlog.js`, `render()`.
- Share the sign-in and service helpers (`token`, `api`, `stop`, the dev check and repo order) from `backlog.js` instead of three copies. Rec: yes (65%). `backlog.js`, `questions.js`, `docs.js` page parts.
- Efficiency: move the mocked Supabase and backlog service setup the page tests copy into one `tests/` helper, so measurement nights require it instead of copying it. Rec: yes (70%). `tests/questions-page-smoke.js`, `tests/backlog-page-smoke.js`, `setup()`.

## Time and efficiency
5 min, efficiency 80. Biggest waste: the measurement script failed once on a relative path in the copy, and the passing test was run a second time just to count passes.
