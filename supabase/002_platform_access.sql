-- 독립 개발 프로젝트에서 001 다음에 적용. 사용자 배정은 포함하지 않는다.
begin;
do $$
begin
 if not exists(select 1 from storage.buckets where id='yd-documents' and public=false)
 then raise exception '비공개 버킷 확인 필요'; end if;
end $$;
create table public.platform_roles (
 user_id uuid primary key references auth.users(id) on delete cascade,
 role_name text not null check(role_name in ('member','staff'))
);
alter table public.platform_roles enable row level security;
revoke all on public.platform_roles from anon, authenticated;
grant select on public.platform_roles to authenticated;
create policy role_self on public.platform_roles for select to authenticated using(user_id=auth.uid());

-- 문서의 내부 필드와 첨부 경로는 관리자용 서버에서만 처리
revoke select on public.platform_documents,public.platform_attachments from anon,authenticated;
grant select(id,title,document_type,field,agency,region,summary,source_url,published_date,
 speech_date,statistic_reference_date,checked_date,verification_state,verification_limit,
 member_name,session_name,ordinance_state,effective_date,tags,is_sample,visibility,updated_at)
 on public.platform_documents to anon,authenticated;
grant select(id,document_id,mime_type,size_bytes) on public.platform_attachments to anon,authenticated;

create table public.platform_favorites (
 user_id uuid references auth.users(id) on delete cascade,
 document_id uuid references public.platform_documents(id) on delete cascade,
 primary key(user_id,document_id)
);
alter table public.platform_favorites enable row level security;
revoke all on public.platform_favorites from anon,authenticated;
grant select,insert,delete on public.platform_favorites to authenticated;
create policy favorites_owner on public.platform_favorites for all to authenticated
 using(user_id=auth.uid() and exists(select 1 from public.platform_documents d where d.id=document_id))
 with check(user_id=auth.uid() and exists(select 1 from public.platform_documents d where d.id=document_id));

create table public.platform_runs (
 id bigint generated always as identity primary key,
 ran_at timestamptz not null default now(),
 outcome text not null check(outcome in ('ok','failed','limited')),
 item_count integer not null check(item_count>=0)
);
alter table public.platform_runs enable row level security;
revoke all on public.platform_runs from anon,authenticated;
grant select on public.platform_runs to authenticated;
create policy runs_admin on public.platform_runs for select to authenticated using(public.platform_is_admin());
create index platform_attachment_doc on public.platform_attachments(document_id);
create index platform_followup_doc on public.platform_followups(document_id);
create index platform_runs_recent on public.platform_runs(ran_at desc);
commit;
