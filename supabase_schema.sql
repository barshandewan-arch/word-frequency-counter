-- Run this SQL in your Supabase SQL Editor to create the analysis history table and RLS policies.

create table if not exists public.word_analyses (
    id uuid primary key default gen_random_uuid(),
    user_id uuid not null references auth.users(id) on delete cascade,
    text_preview text not null,
    total_words integer not null,
    unique_words integer not null,
    top_words jsonb not null default '[]'::jsonb,
    created_at timestamptz not null default now()
);

create index if not exists idx_word_analyses_user_created
    on public.word_analyses (user_id, created_at desc);

alter table public.word_analyses enable row level security;

create policy "Users can view their own analyses"
    on public.word_analyses
    for select
    using (auth.uid() = user_id);

create policy "Users can insert their own analyses"
    on public.word_analyses
    for insert
    with check (auth.uid() = user_id);

create policy "Users can delete their own analyses"
    on public.word_analyses
    for delete
    using (auth.uid() = user_id);
