-- OPERATIONS TEMPLATE ONLY. Not applied to any Supabase project.
-- Review and run in a development project first. No secrets belong in this file.
begin;
create table if not exists public.platform_admins (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.platform_admins enable row level security;
revoke all on public.platform_admins from anon, authenticated;
grant select on public.platform_admins to authenticated;
create policy admin_self_read on public.platform_admins for select to authenticated using (user_id = auth.uid());
-- Provision the first admin server-side; no client may grant itself a role.
create or replace function public.platform_is_admin() returns boolean
language sql stable security definer set search_path = pg_catalog, public
as $$ select exists(select 1 from public.platform_admins where user_id = auth.uid()); $$;
revoke all on function public.platform_is_admin() from public;
grant execute on function public.platform_is_admin() to anon, authenticated;
create table if not exists public.platform_documents (
  id uuid primary key default gen_random_uuid(),
  title text not null check (length(title) between 1 and 400),
  document_type text not null,
  field text not null,
  agency text not null,
  region text not null default '부산광역시 영도구',
  summary text not null default '',
  source_url text check (source_url is null or source_url ~ '^https://'),
  published_date date,
  speech_date date,
  statistic_reference_date date,
  checked_date date,
  verification_state text not null default '원문 확인 필요',
  verification_limit text not null default '',
  member_name text,
  session_name text,
  ordinance_state text,
  effective_date date,
  tags text[] not null default '{}',
  is_sample boolean not null default false,
  visibility text not null default 'private' check (visibility in ('public','private')),
  created_by uuid references auth.users(id),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.platform_documents enable row level security;
revoke all on public.platform_documents from anon, authenticated;
grant select on public.platform_documents to anon, authenticated;
grant insert,update,delete on public.platform_documents to authenticated;
create policy documents_read on public.platform_documents for select to anon, authenticated
  using (visibility='public' or public.platform_is_admin());
create policy documents_admin_insert on public.platform_documents for insert to authenticated
  with check (public.platform_is_admin());
create policy documents_admin_update on public.platform_documents for update to authenticated
  using (public.platform_is_admin()) with check (public.platform_is_admin());
create policy documents_admin_delete on public.platform_documents for delete to authenticated
  using (public.platform_is_admin());
create table if not exists public.platform_attachments (
 id uuid primary key default gen_random_uuid(),
 document_id uuid not null references public.platform_documents(id) on delete cascade,
 file_name text not null,
 storage_path text not null unique,
 mime_type text not null,
 size_bytes bigint not null check(size_bytes >= 0),
 created_at timestamptz not null default now()
);
alter table public.platform_attachments enable row level security;
revoke all on public.platform_attachments from anon, authenticated;
grant select on public.platform_attachments to anon, authenticated;
grant insert,update,delete on public.platform_attachments to authenticated;
create policy attachments_read on public.platform_attachments for select to anon, authenticated
using (exists (select 1 from public.platform_documents d where d.id=document_id and (d.visibility='public' or public.platform_is_admin())));
create policy attachments_admin_write on public.platform_attachments for all to authenticated
using(public.platform_is_admin()) with check(public.platform_is_admin());
-- Keep storage private even when metadata is public. Use short-lived signed URLs
-- from a server endpoint that rechecks the parent document visibility on each request.
insert into storage.buckets(id,name,public) values ('yd-documents','yd-documents',false)
on conflict(id) do nothing;
create policy platform_storage_admin on storage.objects for all to authenticated
using(bucket_id='yd-documents' and public.platform_is_admin())
with check(bucket_id='yd-documents' and public.platform_is_admin());
create table if not exists public.platform_followups (
 id uuid primary key default gen_random_uuid(),
 document_id uuid references public.platform_documents(id) on delete set null,
 department text not null,
 project_name text,
 fiscal_year integer check (fiscal_year between 1900 and 2200),
 finding text not null default '',
 response text not null default '',
 followup_state text not null default '확인 필요',
 requested_date date,
 due_date date,
 budget_allocated numeric(20,0),
 budget_spent numeric(20,0),
 budget_settled numeric(20,0),
 budget_unit text not null default '원',
 funding_breakdown jsonb not null default '{}',
 created_at timestamptz not null default now()
);
alter table public.platform_followups enable row level security;
revoke all on public.platform_followups from anon, authenticated;
grant select,insert,update,delete on public.platform_followups to authenticated;
create policy followups_admin_only on public.platform_followups for all to authenticated
using(public.platform_is_admin()) with check(public.platform_is_admin());
create or replace function public.platform_touch_updated() returns trigger
language plpgsql set search_path=pg_catalog,public as $$ begin new.updated_at=now(); return new; end; $$;
create trigger documents_touch before update on public.platform_documents
for each row execute function public.platform_touch_updated();
create index if not exists platform_documents_filters on public.platform_documents(visibility,document_type,field,published_date);
commit;
