# Tavern account: design (Task: Tavern server, Part A)
Status: draft 2026-12-08, for Ricky's approval (ends phase A1). This repo is public: no emails or account ids here.

## What the inventory showed (2026-12-08)
- **BSH project**: Postgres 17, 14 MB. 4 accounts (Ricky + 3 players), all email sign-in, each with a `profiles` row (username, name). 9 tables in `public`, all with row security; 70+ functions; triggers on `auth.users` create the profile (`handle_new_user`) and clean up campaigns on account delete.
- **Lifebrained project**: Postgres 17, 12 MB. 1 account (Ricky, same email as his BSH account, no username). `lifebrained_state` 1 row, `lifebrained_backups` 17 rows.
- No name clashes: Lifebrained's tables are `lifebrained_*`; BSH has none with that prefix. Same extensions in both. No storage buckets in either.

## Decisions (recommended; Ricky approves)
1. **The BSH project becomes the Tavern project.** The other players stay put; nothing in BSH moves or changes.
2. **Tables stay in `public`, named per app.** Moving BSH into its own schema would mean rewriting 70+ functions and the app's API settings, for no gain. Rule from now on: each app's tables carry its prefix (`lifebrained_`, `polyrunner_`, `tavern_`); BSH keeps its existing names.
3. **A Tavern account is email + password, with a username and display name.** BSH already requires both at sign-up (its trigger fails without them), so every app's sign-up form asks for them too. Bonus: username sign-in (`login_email`) works in every app.
4. **Roles**: new table `tavern_roles (user_id, role)`, role `dev` only; no row means a user account. Each person can read only their own row; nobody can write it from an app (no write rules), so roles are set only in the SQL editor. Helper `public.is_dev()` for later checks (landing, backlog editor). A separate table, not a `profiles` column, because players may edit their own profile row.
5. **Sign-in stays local to each app** (Ricky, 2026-12-07): same account, signed in separately per app.
6. **Every app uses the BSH project's publishable key** in its `config.js`.

## Migration (Lifebrained into the Tavern project)
Ricky's account already exists in the Tavern project (his BSH account), so no account is copied: only his Lifebrained data moves, matched by email.
1. **Before**: every device that uses Lifebrained shows "Synced"; Ricky also exports a copy from Lifebrained's Settings. The old Lifebrained project is left untouched (it is the rollback).
2. Run Lifebrained's tables SQL in the Tavern project (A2).
3. In the **old** project, run an export query (A3) that writes one block of SQL text: his `lifebrained_state` row (data, `rev`, `updated_at` exactly as they are) and all 17 backups, with the user looked up by email (`select id from auth.users where email = ...`), not by id.
4. Paste that block into the **Tavern** project's SQL editor and run it. It refuses to run if a Lifebrained row already exists for him, so it can't overwrite.
5. Check query: row count and data size match the old project.
6. Publish Lifebrained pointing at the Tavern project. Each device has to sign in again, now with his **BSH password** (or he resets it). On first sign-in the device sees a different account id than before and takes the server copy: that is the existing "foreign data" path in `app.js`. It is safe because step 1 left nothing unsynced. A4 adds one extra guard: before the server copy replaces local data that has unsynced changes, the local copy is saved as a backup.
7. A week later, if all is well, Ricky pauses or deletes the old Lifebrained project.

**Rollback**: put the old project's URL and key back in Lifebrained's `config.js` and publish. Nothing in the old project was changed.

## Logins per app
- **BSH**: unchanged, apart from saying "Tavern account".
- **Lifebrained**: sign-up gains username and display name; it says "Tavern account".
- **Landing** (A5): sign in/out, shows the username and a dev badge. It needs `vendor/supabase.js` (same file the other apps use) and the Tavern project in `config.js`; locked while blank. Needs Ricky's OK on the landing's "no backend" rule (plan Q1).
- **Poly Runner** (A5): sign in/out in the menus, nothing stored yet. Same library, vendored.

## Open points for Ricky
- Approve decisions 1-6.
- Lifebrained sign-in after the move: is your BSH password fine, or will you reset it?
