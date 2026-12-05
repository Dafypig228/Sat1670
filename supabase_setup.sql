-- Run this once in your Supabase SQL Editor (https://supabase.com)
-- Enables free multi-user PC <-> Phone sync using a personal Sync Key.

create table if not exists public.sat_sync (
  sync_key text primary key,
  payload jsonb not null,
  updated_at timestamptz not null default now()
);

alter table public.sat_sync enable row level security;

-- Allow reading/writing by sync_key from the browser anon client.
-- Tip: tell users to pick a unique unguessable sync key (e.g. name-sat-4829).
create policy "Allow anon read/write sat_sync"
  on public.sat_sync
  for all
  using (true)
  with check (true);
