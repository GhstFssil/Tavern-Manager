-- Lifebrained check (Task: Tavern server, phase A3). READ-ONLY: it changes nothing.
-- Run it in BOTH projects (old Lifebrained, then the Tavern project) after the import:
-- SQL Editor > New query > paste all > put the email on the marked line > Run.
-- The two results must be identical, row for row (the account ids differ, so they are not shown).
with params as (
  select 'you@example.com'::text as email   -- <<< EMAIL: edit this line only
),
u as (
  select au.id from auth.users au join params p on lower(au.email) = lower(p.email)
)
select 'data row' as part, count(*) as rows, coalesce(sum(octet_length(s.data::text)), 0) as bytes,
       max(s.rev) as rev, max(s.updated_at) as latest,
       md5(coalesce(string_agg(s.data::text, '|'), '')) as fingerprint
from public.lifebrained_state s join u on s.user_id = u.id
union all
select 'backups', count(*), coalesce(sum(octet_length(b.data::text)), 0),
       null, max(b.created_at),
       md5(coalesce(string_agg(b.data::text || '#' || coalesce(b.note, '') || '#' || b.created_at::text, '|'
                               order by b.created_at, b.data::text), ''))
from public.lifebrained_backups b join u on b.user_id = u.id;
