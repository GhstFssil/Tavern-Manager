-- Lifebrained export (Task: Tavern server, phase A3). READ-ONLY: it changes nothing here.
-- Run it in the OLD Lifebrained Supabase project: SQL Editor > New query > paste all > Run.
-- 1. Put Ricky's email in place of you@example.com on the marked line below (the only line to edit).
-- 2. The result is one cell holding a block of SQL. Copy that cell's whole value (not a CSV export).
-- 3. In the Tavern (BSH) project, after Lifebrained's supabase-setup.sql has been run there, paste the
--    block into a new query and Run it. It copies the Lifebrained data row (data, rev, updated_at
--    exactly) and every backup (data, note, created_at exactly) to the account with the same email.
--    It runs as one statement, so it adds everything or nothing. It refuses to run if that account
--    already has Lifebrained data there, or if no account has that email.
-- 4. Run tools/lifebrained-check.sql in both projects: the two results must match.
with params as (
  select 'you@example.com'::text as email   -- <<< EMAIL: edit this line only
),
u as (
  select au.id, p.email from auth.users au join params p on lower(au.email) = lower(p.email)
),
s as (
  select st.* from public.lifebrained_state st join u on st.user_id = u.id
),
b as (
  select bk.* from public.lifebrained_backups bk join u on bk.user_id = u.id
),
rows as (
  select
    (select string_agg(format(
        '  insert into public.lifebrained_state (user_id, data, rev, updated_at) values (u, %s::jsonb, %s, %s::timestamptz);',
        quote_literal(s.data::text), s.rev, quote_literal(s.updated_at::text)), E'\n') from s) as state_sql,
    (select string_agg(format(
        '  insert into public.lifebrained_backups (user_id, data, note, created_at) values (u, %s::jsonb, %s, %s::timestamptz);',
        quote_literal(b.data::text), quote_nullable(b.note), quote_literal(b.created_at::text)), E'\n'
        order by b.created_at, b.id) from b) as backups_sql,
    (select count(*) from b) as n_backups
),
body as (
  select format($t$declare u uuid;
begin
  select id into u from auth.users where lower(email) = lower(%s);
  if u is null then
    raise exception 'Lifebrained import refused: no account with that email in this project.';
  end if;
  if exists (select 1 from public.lifebrained_state where user_id = u) then
    raise exception 'Lifebrained import refused: this account already has Lifebrained data here. Nothing was changed.';
  end if;
%s
%s
  raise notice 'Lifebrained import done: 1 data row, %s backups.';
end$t$, quote_literal(u.email), r.state_sql, coalesce(r.backups_sql, '  -- no backups'), r.n_backups) as txt
  from u, rows r
)
select case
  when not exists (select 1 from u) then '-- EXPORT STOPPED: no account with that email in this (old) project. Check the email line.'
  when not exists (select 1 from s) then '-- EXPORT STOPPED: that account has no Lifebrained data row in this project.'
  else (
    -- the DO block's quote tag is built from a hash of its own contents, so the data can never contain it
    select format(E'-- Lifebrained import (made by tools/lifebrained-export.sql). Run it once, in the Tavern project.\ndo $%s$\n%s\n$%s$;',
                  'lb' || md5(body.txt), body.txt, 'lb' || md5(body.txt))
    from body)
  end as import_sql;
