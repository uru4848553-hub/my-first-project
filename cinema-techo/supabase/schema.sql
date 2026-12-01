-- ヒロキのシネマ手帳：Supabase のテーブル
-- Supabase の「SQL Editor」にこのファイルの中身を全部貼り付けて「Run」を押してください。
-- 何度実行しても壊れないように書いてあります。

create table if not exists public.movies (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  title text not null check (char_length(title) between 1 and 200),
  original_title text not null default '',
  year integer,
  director text not null default '',
  genres text[] not null default '{}',
  runtime integer,
  synopsis text not null default '',
  services text[] not null default '{}',
  services_checked_at timestamptz,
  services_note text not null default '',
  status text not null check (status in ('watched', 'want')),
  score numeric(3, 1) check (score is null or (score >= 0 and score <= 10)),
  comment text not null default '',
  watched_on date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists movies_user_status_idx on public.movies (user_id, status);

alter table public.movies enable row level security;

drop policy if exists "movies: read own" on public.movies;
drop policy if exists "movies: insert own" on public.movies;
drop policy if exists "movies: update own" on public.movies;
drop policy if exists "movies: delete own" on public.movies;
create policy "movies: read own" on public.movies for select to authenticated using ((select auth.uid()) = user_id);
create policy "movies: insert own" on public.movies for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "movies: update own" on public.movies for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
create policy "movies: delete own" on public.movies for delete to authenticated using ((select auth.uid()) = user_id);

create table if not exists public.app_state (
  user_id uuid primary key default auth.uid() references auth.users (id) on delete cascade,
  name text not null default 'ヒロキ',
  last_result jsonb,
  updated_at timestamptz not null default now()
);

alter table public.app_state enable row level security;

drop policy if exists "app_state: read own" on public.app_state;
drop policy if exists "app_state: insert own" on public.app_state;
drop policy if exists "app_state: update own" on public.app_state;
create policy "app_state: read own" on public.app_state for select to authenticated using ((select auth.uid()) = user_id);
create policy "app_state: insert own" on public.app_state for insert to authenticated with check ((select auth.uid()) = user_id);
create policy "app_state: update own" on public.app_state for update to authenticated using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);

grant select, insert, update, delete on public.movies to authenticated;
grant select, insert, update on public.app_state to authenticated;
