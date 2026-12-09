-- Tavern account: roles shared by every Tavern app (Task: Tavern server, phase A2; design: docs/tavern-account.md).
-- Run it in the Tavern Supabase project (the BSH-Companion project), AFTER BSH's SQL:
-- SQL Editor > New query > paste this whole file > Run. Safe to run again.
--
-- Rules:
--   * A row in tavern_roles makes that account a dev; no row means an ordinary user account.
--   * Each signed-in person can read only their own row. Nobody can add, change or remove rows
--     from an app (no write rules, no write grants): roles are set only here, in the SQL editor.
--   * public.is_dev() tells the signed-in person whether they are a dev (false when signed out).
--   * BSH's profiles table and its sign-up trigger are not touched.
--
-- To make an account a dev (SQL editor; put the real email in):
--   insert into public.tavern_roles (user_id, role)
--   select id, 'dev' from auth.users where email = 'someone@example.com'
--   on conflict do nothing;
-- To take it away:
--   delete from public.tavern_roles where role = 'dev'
--   and user_id = (select id from auth.users where email = 'someone@example.com');

create table if not exists public.tavern_roles (
  user_id    uuid not null references auth.users (id) on delete cascade,
  role       text not null check (role in ('dev')),
  created_at timestamptz not null default now(),
  primary key (user_id, role)
);

alter table public.tavern_roles enable row level security;

drop policy if exists "Own role: read" on public.tavern_roles;
create policy "Own role: read" on public.tavern_roles
  for select to authenticated using ((select auth.uid()) = user_id);

-- Supabase grants everything on new public tables to anon and authenticated by default: take it back.
revoke all on public.tavern_roles from anon, authenticated;
grant select on public.tavern_roles to authenticated;

-- Is the signed-in person a dev? (security definer so it works the same wherever it is called from)
create or replace function public.is_dev()
returns boolean
language sql stable security definer set search_path = public
as $$
  select exists (
    select 1 from public.tavern_roles
    where user_id = auth.uid() and role = 'dev'
  );
$$;

revoke all on function public.is_dev() from public;
grant execute on function public.is_dev() to anon, authenticated;
