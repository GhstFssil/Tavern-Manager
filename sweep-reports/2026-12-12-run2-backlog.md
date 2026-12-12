# Backlog sweep, 2026-12-12 run 2 (Nightly-backlog)

Setup: branch existed; merged `main` in; `Nightly-perf-etc` and `Nightly-tests` were already in. No conflicts. Second run of the day (Ricky's exception), so every name carries `run 2`.

## Share
Answered questions first (Nightly Sweep Questions, top to bottom); no open question had been asked twice with a Rec of 80%+, so none was taken from its Rec. Two items built, then stopped.

## Looked at
- **Email sign-in fails (R261208), answered "It does, but it contains a period."** Not built: the landing's `acctSignIn()` (app.js) and Poly Runner's `tavern-account.js` send an email as typed (trimmed, lowercased); nothing treats a period specially, and the existing test already covers an email with periods (`Dev@X.Test`). Bloodsoup Hell's `signIn()` (bsh-companion `backend.js`) sends every entry to the username lookup, so an email can never sign in there. That's another repo, so it goes back as a narrower question.

## Built
1. **The sign-in library loads lazily** (perf-etc question, answered yes with a test guarding the session key). app.js: `acctSessionKey()`/`acctHasSession()` look for the library's saved session (`sb-<project ref>-auth-token`); without one, the Sign in chip shows and the 220 KB library loads only when the panel opens (`acctClient()`, one shared load, retried after a failure); sign-in waits for it. Tests: `node tests/account-smoke.js .`, 32/32 (new: library not loaded before Sign in at both widths; the library's saved key equals `acctSessionKey()`). This is also the quick check (390/1280, no console errors, three doors). ARCHITECTURE.md updated.
2. **tests/overflow-check.js** (backlog Efficiency question, answered yes). `node tests/overflow-check.js . [page] [--long "<selector>"]`: at 390/1280px, reports any element whose content spills out of its box (overflow visible) or a page that scrolls sideways; `--long` puts long text into the matched elements first. Checked: index.html clean; with `--long '#doors a'` it flags the buttons (an unbroken 96-letter run), so it finds real overflow. Named in ARCHITECTURE.md (Run and test) and SWEEP-BACKLOG.md (The work, step 4; takes effect when merged).

## BACKLOG.md on main
- Removed the two built questions; parked both under "Built on Nightly-backlog".
- Email sign-in question replaced by a narrower one (which app; Rec: Bloodsoup Hell's sign-in, 70%).
- Left for later nights (answered, not yet built): the perf-etc measurement script, `tools/docs-checks.sh`, the SWEEP-DOCS.md HISTORY wording.
- `asked` notes: open questions get `2026-12-12 run 2`.

## For Ricky
- Email sign-in: Q: which app did it fail in? Rec: Bloodsoup Hell, whose sign-in box treats every entry as a username; a BSH session adds the email path the landing uses (70%).

## Time and efficiency
2 min, efficiency 85. Biggest waste: tracing the email question through three repos' sign-in code to end with another question. No improvement worth proposing tonight.

Failing tests outside the change: none run.
