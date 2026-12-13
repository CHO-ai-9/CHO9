// 격리된 메모리 DB만 사용한다.
import {PGlite} from '@electric-sql/pglite';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
const db=new PGlite();
const exec=sql=>db.exec(sql);
const users=[1,2,3].map(n=>'00000000-0000-0000-0000-00000000000'+n);
await exec(`create role anon; create role authenticated; create schema auth; create schema storage;
create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as $$select current_setting('test.uid',true)::uuid$$;
grant usage on schema auth,storage to anon,authenticated;
create table storage.buckets(id text primary key,name text,public boolean);
create table storage.objects(bucket_id text);
alter table storage.objects enable row level security;
grant select on storage.objects to authenticated,anon;
insert into storage.objects values('yd-documents');`);
for(const file of ['001_platform_schema','002_platform_access'])
 await exec(readFileSync('supabase/'+file+'.sql','utf8'));
await exec(`insert into auth.users values('${users.join("'),('")}');
insert into platform_roles values('${users[0]}','member'),('${users[1]}','staff');
insert into platform_admins values('${users[2]}');
insert into platform_documents(title,document_type,field,agency,visibility)
 values('공개','자료','분야','기관','public'),('비공개','자료','분야','기관','private');
insert into platform_attachments(document_id,file_name,storage_path,mime_type,size_bytes)
 select id,'자료',id::text,'text/plain',1 from platform_documents;`);
const rows=async q=>(await db.query(q)).rows;
for(const [i,role] of ['anon','member','staff','admin'].entries()){
 await exec('reset role;'+(i?"set test.uid='"+users[i-1]+"';":"")+'set role '+(i?'authenticated':'anon'));
 for(const table of ['platform_documents','platform_attachments'])
  assert.equal((await rows('select id from '+table)).length,i===3?2:1);
 assert.equal((await rows('select * from storage.objects')).length,i===3?1:0);
 await assert.rejects(rows('select storage_path from platform_attachments'),{code:'42501'});
 await assert.rejects(rows('select created_by from platform_documents'),{code:'42501'});
 if(i){
  assert.equal((await rows('select * from platform_favorites')).length,0);
  await exec("insert into platform_favorites select auth.uid(),id from platform_documents where visibility='public'");
  assert.equal((await rows('select * from platform_favorites')).length,1);
  assert.equal((await rows('select * from platform_roles')).length,i===3?0:1);
 }
 const update=await (i?rows("update platform_documents set title='수정' returning id"):Promise.resolve([]));
 assert.equal(update.length,i===3?2:0);
 console.log(role,'PASS');
}
await db.close();
