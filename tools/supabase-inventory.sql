-- Tavern account inventory (Task: Tavern server, phase A1). READ-ONLY: it changes nothing.
-- Run it in EACH Supabase project (Lifebrained and BSH-Companion): SQL Editor > New query > paste all > Run.
-- Then copy the result table (or download it as CSV) and give it to Claude, saying which project it came from.
with t as (
  select n.nspname as sch, c.relname as tbl, c.relrowsecurity as rls, pg_total_relation_size(c.oid) as bytes
  from pg_class c join pg_namespace n on n.oid = c.relnamespace
  where c.relkind = 'r' and n.nspname = 'public'
)
select '1 project' as section, 'postgres' as name, split_part(version(), ' on ', 1) as value
union all select '1 project', 'database size', pg_size_pretty(pg_database_size(current_database()))
union all select '2 accounts', 'count', count(*)::text from auth.users
union all
select '2 accounts', u.email, concat_ws(' | ',
    'id ' || u.id,
    'created ' || u.created_at::date,
    'last sign-in ' || coalesce(u.last_sign_in_at::date::text, 'never'),
    'confirmed ' || (u.email_confirmed_at is not null)::text,
    'sign-in by ' || coalesce((select string_agg(distinct i.provider, ',') from auth.identities i where i.user_id = u.id), 'none'),
    'metadata keys ' || coalesce((select string_agg(k, ',') from jsonb_object_keys(u.raw_user_meta_data) k), 'none'))
from auth.users u
union all
select '3 tables', t.tbl, concat_ws(' | ',
    'rows ' || (xpath('/row/c/text()', query_to_xml(format('select count(*) as c from %I.%I', t.sch, t.tbl), false, true, '')))[1]::text,
    'size ' || pg_size_pretty(t.bytes),
    'row security ' || t.rls::text,
    'policies ' || (select count(*) from pg_policies p where p.schemaname = t.sch and p.tablename = t.tbl)::text)
from t
union all
select '4 functions', p.proname, '(' || pg_get_function_identity_arguments(p.oid) || ')' || case when p.prosecdef then ' security definer' else '' end
from pg_proc p join pg_namespace n on n.oid = p.pronamespace
where n.nspname = 'public'
union all
select '5 triggers', c.relname::text, n.nspname || '.' || c.relname || ': ' || tg.tgname || ' -> ' || tg.tgfoid::regproc::text
from pg_trigger tg join pg_class c on c.oid = tg.tgrelid join pg_namespace n on n.oid = c.relnamespace
where not tg.tgisinternal and n.nspname in ('public', 'auth')
union all select '6 storage', 'buckets', count(*)::text from storage.buckets
union all select '7 extensions', e.extname, e.extversion from pg_extension e
order by 1, 2;
