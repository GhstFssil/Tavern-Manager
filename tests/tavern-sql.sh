#!/bin/sh
# Smoke test for the Tavern project's SQL (Task: Tavern server). Needs a local Postgres (16 here) and
# the sibling repos checked out next to this one (../BSH-Companion, ../Lifebrained).
# Run: sh tests/tavern-sql.sh   (as root in a cloud session: it uses the postgres user via su)
# Loads, into a throwaway database, a stub of Supabase's auth pieces, then BSH's SQL, then
# supabase/tavern-account.sql and Lifebrained's supabase-setup.sql (each twice), then checks the rules.
set -e
here=$(cd "$(dirname "$0")/.." && pwd)
root=$(dirname "$here")
db=tavern_smoke
tmp=$(mktemp -d)
cp "$root/BSH-Companion/supabase/schema.sql" "$root/BSH-Companion/supabase/campaigns.sql" \
   "$root/BSH-Companion/supabase/username-login.sql" "$root/Lifebrained/supabase-setup.sql" \
   "$here/supabase/tavern-account.sql" "$tmp/"
chmod -R a+rX "$tmp"
pg() { su postgres -c "psql -X -q -v ON_ERROR_STOP=1 -d $db $*"; }
su postgres -c "dropdb --if-exists $db && createdb $db"

cat > "$tmp/stub.sql" <<'SQL'
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
end $$;
create schema auth;
create table auth.users (id uuid primary key default gen_random_uuid(), email text, raw_user_meta_data jsonb default '{}', created_at timestamptz default now());
create table auth.identities (id uuid primary key default gen_random_uuid(), user_id uuid references auth.users(id) on delete cascade, provider text);
create function auth.uid() returns uuid language sql stable as $f$ select nullif(current_setting('request.jwt.claim.sub', true), '')::uuid $f$;
grant usage on schema auth to anon, authenticated;
grant execute on function auth.uid() to anon, authenticated;
grant usage on schema public to anon, authenticated;
-- like Supabase: new public tables and functions are open to anon/authenticated unless the SQL takes it back
alter default privileges in schema public grant all on tables to anon, authenticated;
alter default privileges in schema public grant all on sequences to anon, authenticated;
alter default privileges in schema public grant execute on functions to anon, authenticated;
SQL
for f in stub schema campaigns campaigns username-login tavern-account tavern-account supabase-setup supabase-setup; do
  pg -f "$tmp/$f.sql" >/dev/null 2>"$tmp/err" || { echo "FAIL loading $f.sql"; cat "$tmp/err"; exit 1; }
done
echo "PASS BSH SQL + tavern-account.sql + Lifebrained supabase-setup.sql load (ours twice)"

cat > "$tmp/check.sql" <<'SQL'
\set QUIET on
create temp table r (ok boolean, msg text);
grant all on r to anon, authenticated;
insert into auth.users (id, email, raw_user_meta_data) values
  ('00000000-0000-0000-0000-00000000000a', 'dev@x.test',  '{"username":"dev_1","name":"Dev"}'),
  ('00000000-0000-0000-0000-00000000000b', 'user@x.test', '{"username":"user_2","name":"User"}');
insert into r select count(*) = 2, 'BSH profile trigger still makes profiles' from public.profiles;
insert into public.tavern_roles (user_id, role) select id, 'dev' from auth.users where email = 'dev@x.test' on conflict do nothing;
insert into public.tavern_roles (user_id, role) select id, 'dev' from auth.users where email = 'dev@x.test' on conflict do nothing;
insert into r select count(*) = 1, 'SQL editor sets a dev (idempotent)' from public.tavern_roles;
do $$ begin insert into public.tavern_roles values ('00000000-0000-0000-0000-00000000000b', 'admin');
  insert into r values (false, 'role other than dev rejected');
exception when check_violation then insert into r values (true, 'role other than dev rejected'); end $$;
insert into r select bool_and(c.relrowsecurity), 'RLS on: tavern_roles, lifebrained_state, lifebrained_backups'
  from pg_class c where c.relname in ('tavern_roles','lifebrained_state','lifebrained_backups') and c.relnamespace = 'public'::regnamespace;
insert into r select count(*) = 0, 'every public table has RLS on'
  from pg_class c where c.relkind = 'r' and c.relnamespace = 'public'::regnamespace and not c.relrowsecurity;

-- as the dev
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000a';
insert into r select public.is_dev(), 'dev: is_dev() true';
insert into r select count(*) = 1, 'dev: reads own row' from public.tavern_roles;
do $$ begin insert into public.tavern_roles values ('00000000-0000-0000-0000-00000000000a', 'dev');
  insert into r values (false, 'dev: cannot insert from an app');
exception when insufficient_privilege then insert into r values (true, 'dev: cannot insert from an app'); end $$;
do $$ begin delete from public.tavern_roles;
  insert into r values (false, 'dev: cannot delete from an app');
exception when insufficient_privilege then insert into r values (true, 'dev: cannot delete from an app'); end $$;
insert into public.lifebrained_state (user_id, data) values (auth.uid(), '{"a":1}');
insert into public.lifebrained_backups (data, note) values ('{"a":1}', 'smoke');
insert into r select count(*) = 1, 'Lifebrained: own state row written and read' from public.lifebrained_state;
reset role;

-- as the user
set role authenticated; set request.jwt.claim.sub = '00000000-0000-0000-0000-00000000000b';
insert into r select not public.is_dev(), 'user: is_dev() false';
insert into r select count(*) = 0, 'user: sees no role rows (not even the dev''s)' from public.tavern_roles;
do $$ begin insert into public.tavern_roles values ('00000000-0000-0000-0000-00000000000b', 'dev');
  insert into r values (false, 'user: cannot make self dev');
exception when insufficient_privilege then insert into r values (true, 'user: cannot make self dev'); end $$;
do $$ begin update public.tavern_roles set user_id = '00000000-0000-0000-0000-00000000000b';
  insert into r values (false, 'user: cannot update roles');
exception when insufficient_privilege then insert into r values (true, 'user: cannot update roles'); end $$;
insert into r select count(*) = 0, 'Lifebrained: user cannot see the dev''s state or backups'
  from (select user_id from public.lifebrained_state union all select user_id from public.lifebrained_backups) x;
insert into r select count(*) = 2, 'BSH: profiles readable as before' from public.profiles;
reset role;

-- signed out
set role anon; set request.jwt.claim.sub = '';
insert into r select not public.is_dev(), 'anon: is_dev() false';
do $$ begin perform 1 from public.tavern_roles;
  insert into r values (false, 'anon: cannot read tavern_roles');
exception when insufficient_privilege then insert into r values (true, 'anon: cannot read tavern_roles'); end $$;
reset role;

delete from auth.users where email = 'dev@x.test';
insert into r select count(*) = 0, 'deleting the account removes its role' from public.tavern_roles;
\pset tuples_only on
\pset format unaligned
select case when ok then 'PASS ' else 'FAIL ' end || msg from r;
SQL
out=$(pg -f "$tmp/check.sql" 2>&1) || { echo "$out"; exit 1; }
echo "$out"
su postgres -c "dropdb $db"
rm -rf "$tmp"
echo "$out" | grep -q '^FAIL' && exit 1 || exit 0
