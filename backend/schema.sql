-- Enable UUID extension
create extension if not exists "uuid-ossp";

-- Repos Table
create table public.repos (
  id uuid default uuid_generate_v4() primary key,
  repo_url text not null,
  repo_hash text not null unique,
  clone_path text,
  language_summary jsonb,
  last_scanned_at timestamp with time zone,
  latest_analysis_id uuid,
  created_at timestamp with time zone default now()
);

-- User Repos Table (Many-to-Many)
create table public.user_repos (
  user_id uuid references auth.users not null,
  repo_id uuid references public.repos not null,
  active boolean default true,
  created_at timestamp with time zone default now(),
  primary key (user_id, repo_id)
);

-- Analyses Table
create table public.analyses (
  id uuid default uuid_generate_v4() primary key,
  repo_id uuid references public.repos not null,
  score_summary jsonb,
  report_path text,
  created_at timestamp with time zone default now()
);

-- Embeddings Metadata Table
create table public.embeddings_meta (
  id uuid default uuid_generate_v4() primary key,
  repo_id uuid references public.repos not null,
  file_path text not null,
  chunk_id text not null,
  metadata jsonb,
  created_at timestamp with time zone default now()
);

-- RLS Policies
alter table public.repos enable row level security;
alter table public.user_repos enable row level security;
alter table public.analyses enable row level security;
alter table public.embeddings_meta enable row level security;

-- User Repos Policies
create policy "Users can view their own user_repos"
  on public.user_repos for select
  using (auth.uid() = user_id);

create policy "Users can insert their own user_repos"
  on public.user_repos for insert
  with check (auth.uid() = user_id);

create policy "Users can update their own user_repos"
  on public.user_repos for update
  using (auth.uid() = user_id);

-- Repos Policies
create policy "Users can view repos they are linked to"
  on public.repos for select
  using (
    exists (
      select 1 from public.user_repos
      where user_repos.repo_id = repos.id
      and user_repos.user_id = auth.uid()
      and user_repos.active = true
    )
  );

create policy "Authenticated users can insert repos"
  on public.repos for insert
  with check (auth.role() = 'authenticated');

-- Analyses Policies
create policy "Users can view analyses for their repos"
  on public.analyses for select
  using (
    exists (
      select 1 from public.user_repos
      where user_repos.repo_id = analyses.repo_id
      and user_repos.user_id = auth.uid()
      and user_repos.active = true
    )
  );

-- Embeddings Meta Policies
create policy "Users can view embeddings meta for their repos"
  on public.embeddings_meta for select
  using (
    exists (
      select 1 from public.user_repos
      where user_repos.repo_id = embeddings_meta.repo_id
      and user_repos.user_id = auth.uid()
      and user_repos.active = true
    )
  );
