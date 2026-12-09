#!/bin/sh
# Smoke test for the Lifebrained move (Task: Tavern server, A3). Needs a local Postgres (16 here) and
# ../BSH-Companion, ../Lifebrained next to this repo. Run: sh tests/tavern-migrate.sh (as root; uses su postgres).
# OLD = stub auth + Lifebrained SQL with sample data (awkward JSON); NEW = stub auth + BSH SQL +
# tavern-account.sql + Lifebrained SQL, same email under another id. Export from OLD, import into NEW,
# compare, import again (must be refused), and run the check query on both sides.
# no set -e: each check reports its own result
here=$(cd "$(dirname "$0")/.." && pwd)
root=$(dirname "$here")
tmp=$(mktemp -d)
email='ricky@x.test'
cp "$root/BSH-Companion/supabase/schema.sql" "$root/BSH-Companion/supabase/campaigns.sql" \
   "$root/BSH-Companion/supabase/username-login.sql" "$root/Lifebrained/supabase-setup.sql" \
   "$here/supabase/tavern-account.sql" "$tmp/"
cp "$here/tests/supabase-stub.sql" "$tmp/stub.sql"
sed "s/you@example.com/$email/" "$here/tools/lifebrained-export.sql" > "$tmp/export.sql"
sed "s/you@example.com/$email/" "$here/tools/lifebrained-check.sql" > "$tmp/check.sql"
chmod -R a+rwX "$tmp"
pg() { db=$1; shift; su postgres -c "psql -X -q -v ON_ERROR_STOP=1 -d $db $*"; }
fails=0
ok() { if [ "$1" = 0 ]; then echo "PASS $2"; else echo "FAIL $2"; fails=$((fails+1)); fi; }
for d in lb_old lb_new; do su postgres -c "dropdb --if-exists $d 2>/dev/null; createdb $d"; done
load() { db=$1; shift; for f in "$@"; do pg $db -f "$tmp/$f.sql" >/dev/null 2>"$tmp/err" || { echo "FAIL loading $f.sql into $db"; cat "$tmp/err"; exit 1; }; done; }
load lb_old stub supabase-setup
load lb_new stub schema campaigns username-login tavern-account supabase-setup

cat > "$tmp/old-data.sql" <<SQL
insert into auth.users (id, email) values ('11111111-1111-1111-1111-111111111111', 'other@x.test'),
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '$email');
insert into public.lifebrained_state (user_id, data, rev, updated_at) values
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
   jsonb_build_object('q', \$j\$it's "quoted" \\ back\slash \$\$ dollar \$lb\$ tag; drop table x; --\$j\$,
     'uni', 'Ünïcødé ☕ 🍺 日本', 'nl', E'line1\nline2\ttab',
     'nest', (select jsonb_agg(jsonb_build_object('i', g, 'v', repeat('x', 200), 'n', 1.5e-7)) from generate_series(1, 3000) g)),
   4242, '2026-12-01 10:11:12.345678+00');
insert into public.lifebrained_state (user_id, data) values ('11111111-1111-1111-1111-111111111111', '{"not":"his"}');
insert into public.lifebrained_backups (user_id, data, note, created_at)
  select 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', jsonb_build_object('day', g, 'q', \$j\$a'b"c\$\$\$j\$),
         case when g % 3 = 0 then null when g = 1 then \$j\$conflict: it's the "loser"\$j\$ else 'daily' end,
         timestamptz '2026-11-01 00:00:00.000001+00' + g * interval '1 day'
  from generate_series(1, 17) g;
insert into public.lifebrained_backups (user_id, data, note) values ('11111111-1111-1111-1111-111111111111', '{}', 'other');
SQL
pg lb_old -f "$tmp/old-data.sql" >/dev/null
# NEW: same email under another id (made by BSH's sign-up trigger, so it has a profile), plus another player
pg lb_new -c "\"insert into auth.users (id, email, raw_user_meta_data) values
  ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '$email', '{\\\"username\\\":\\\"ricky_1\\\",\\\"name\\\":\\\"Ricky\\\"}'),
  ('22222222-2222-2222-2222-222222222222', 'p@x.test', '{\\\"username\\\":\\\"pl_2\\\",\\\"name\\\":\\\"P\\\"}')\"" >/dev/null

pg lb_old -At -f "$tmp/export.sql" > "$tmp/import.sql"
head -c 60 "$tmp/import.sql" | grep -q '^-- Lifebrained import' ; ok $? "export makes an import block ($(wc -c < "$tmp/import.sql") bytes)"
pg lb_new -f "$tmp/import.sql" >/dev/null 2>"$tmp/err"; ok $? "import runs in the Tavern project"

cmp_q() { # same query on both sides, keyed by email
  pg lb_old -At -c "\"$1\"" > "$tmp/a"; pg lb_new -At -c "\"$1\"" > "$tmp/b"; cmp -s "$tmp/a" "$tmp/b" && [ -s "$tmp/a" ]; }
uid="(select id from auth.users where email = '$email')"
cmp_q "select data::text, rev, updated_at from public.lifebrained_state where user_id = $uid"; ok $? "data row equal (data, rev, updated_at exact)"
cmp_q "select data::text, coalesce(note, '<null>'), created_at from public.lifebrained_backups where user_id = $uid order by created_at"; ok $? "17 backups equal (data, note incl. null, created_at exact)"
n=$(pg lb_new -At -c "\"select count(*) from public.lifebrained_backups where user_id = $uid\""); [ "$n" = 17 ]; ok $? "backup count 17 in NEW"
n=$(pg lb_new -At -c "\"select count(*) from public.lifebrained_state s join public.lifebrained_backups b using (user_id) where s.user_id <> $uid\""); [ "$n" = 0 ]; ok $? "nothing written for other accounts"

pg lb_new -f "$tmp/import.sql" >/dev/null 2>"$tmp/err"; r=$?
[ $r != 0 ] && grep -q 'already has Lifebrained data' "$tmp/err"; ok $? "second import refused"
n=$(pg lb_new -At -c "\"select count(*) from public.lifebrained_backups\""); [ "$n" = 17 ]; ok $? "refused import added nothing (all or nothing)"

pg lb_new -c "\"delete from auth.users where email = '$email'\"" >/dev/null
pg lb_new -f "$tmp/import.sql" >/dev/null 2>"$tmp/err"; r=$?
[ $r != 0 ] && grep -q 'no account with that email' "$tmp/err"; ok $? "import refused when the email has no account"
pg lb_new -c "\"insert into auth.users (id, email, raw_user_meta_data) values ('cccccccc-cccc-cccc-cccc-cccccccccccc', '$email', '{\\\"username\\\":\\\"ricky_9\\\",\\\"name\\\":\\\"R\\\"}')\"" >/dev/null
pg lb_new -f "$tmp/import.sql" >/dev/null 2>"$tmp/err"; ok $? "import works again after the account is re-made"

pg lb_old -At -F, -f "$tmp/check.sql" > "$tmp/ca"; pg lb_new -At -F, -f "$tmp/check.sql" > "$tmp/cb"
cmp -s "$tmp/ca" "$tmp/cb" && [ "$(wc -l < "$tmp/ca")" = 2 ]; ok $? "check query: same result both sides"
grep -q '^backups,17,' "$tmp/ca" && grep -q '^data row,1,.*,4242,' "$tmp/ca"; ok $? "check query: 1 data row (rev 4242), 17 backups"

sed "s/$email/nobody@x.test/" "$tmp/export.sql" > "$tmp/export2.sql"
pg lb_old -At -f "$tmp/export2.sql" | grep -q '^-- EXPORT STOPPED: no account'; ok $? "export stops on an unknown email"

for d in lb_old lb_new; do su postgres -c "dropdb $d"; done
rm -rf "$tmp"
[ $fails = 0 ]
